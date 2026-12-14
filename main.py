"""Command-line interface for Uwezo Bora."""
import math
from datetime import date
from drug import Drug
from reports import ReportGenerator
from sale import Sale
from storage import default_users, load_data, save_data

MENU = """
========== Uwezo Bora ==========
1. Add / Update Drug
2. View Inventory
3. Search Drug
4. Record Sale
5. View Alerts & Reorder List
6. Full Sales & Stock Report
7. Remove Drug
0. Exit
================================
"""

def ask_text(prompt):
    """Request non-empty text from the user."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")

def ask_number(prompt, kind=int, minimum=0):
    """Request a valid number above the specified minimum."""
    while True:
        try:
            value = kind(input(prompt).strip())
            if math.isfinite(value) and value >= minimum:
                return value
        except (ValueError, TypeError, OverflowError):
            pass
        print(f"Enter a valid number that is at least {minimum}.")

def ask_date(prompt):
    """Request a date in YYYY-MM-DD format."""
    while True:
        try:
            return date.fromisoformat(input(prompt).strip())
        except ValueError:
            print("Invalid date. Use YYYY-MM-DD (for example, 2027-08-15).")

def authenticate(system):
    """Prompts user to log in (up to 3 attempts). Returns authenticated Pharmacist or None."""
    users = getattr(system, "users", default_users())
    print("====================================")
    print("   WELCOME TO UWEZO BORA SYSTEM")
    print("====================================")
    for attempt in range(3):
        username = input("Username: ").strip()
        password = input("Password: ").strip()
        for user in users:
            if user.login(username, password):
                print(f"\nLogin successful. Welcome, {user.name}!")
                return user
        print(f"Invalid credentials. Attempts remaining: {2 - attempt}\n")
    return None

def add_or_update(system):
    """Add a new medicine or update an existing one."""
    drug_id = ask_text("Drug ID: ").upper()
    drug = system.search_by_id(drug_id)
    if drug:
        print(f"Updating {drug.name}")
    else:
        name = ask_text("Name: ")
        category = ask_text("Category: ")

    quantity = ask_number("Quantity: ", int, 0)
    price = ask_number("Unit price (KES): ", float, 0.01)
    expiry = ask_date("Expiry date (YYYY-MM-DD): ")

    if drug:
        system.update_drug(
            drug.drug_id,
            quantity=quantity,
            price=price,
            expiry_date=expiry,
        )
    else:
        system.add_drug(Drug(drug_id, name, category, quantity, price, expiry))
    print("Drug information saved.")

def view_inventory(system):
    """Display all medicines in the inventory."""
    if not system.drugs:
        print("Inventory is empty.")
        return
    print("\n-- Current Inventory --")
    for drug in system.drugs:
        drug.display_details()

def search(system):
    """Search for a medicine by ID or name."""
    keyword = ask_text("Enter drug ID or part of its name: ")
    drug = system.search_drug(keyword)
    if drug:
        drug.display_details()
    else:
        print("No matching drug found.")

def sell(system):
    """Record a sale after checking medicine availability."""
    drug_id = ask_text("Drug ID: ")
    drug = system.search_by_id(drug_id)
    if drug is None:
        print("No drug with that ID.")
        return
    if drug.is_expired():
        print("This medicine has expired and cannot be sold.")
        return

    quantity = ask_number("Quantity: ", int, 1)
    if quantity > drug.quantity:
        print(f"Not enough stock. Only {drug.quantity} available.")
        return

    try:
        sale_id = len(system.sales_history) + 1
        sale = Sale(sale_id)
        sale.add_item(drug, quantity)
        sale.complete()
        system.sales_history.append(sale)
        sale.print_receipt()
    except ValueError as error:
        print(f"Sale could not be completed: {error}")

def alerts(system):
    """Display low-stock and expiry alerts."""
    print("\n-- Alerts --")
    system.check_alerts()
    print("\n-- Reorder List --")
    system.generate_reorder_list()

def show_reports(system):
    """Display full sales, stock value, and best-seller report."""
    generator = ReportGenerator(system)
    generator.display_full_report()

def remove_drug(system):
    """Remove a medicine from the inventory."""
    drug_id = ask_text("Drug ID to remove: ")
    if system.remove_drug(drug_id):
        print("Drug removed.")
    else:
        print("No drug found with that ID.")

ACTIONS = {
    "1": add_or_update,
    "2": view_inventory,
    "3": search,
    "4": sell,
    "5": alerts,
    "6": show_reports,
    "7": remove_drug,
}

def main():
    """Start and control the Uwezo Bora application."""
    try:
        system = load_data()
    except ValueError as error:
        print(error)
        print("Please correct or restore the data file before continuing.")
        return
    except OSError as error:
        print(f"Unable to access the data file: {error}")
        return

    current_user = authenticate(system)
    if current_user is None:
        print("Too many failed login attempts. Exiting.")
        return

    # Display automatic alerts immediately upon login
    alerts(system)

    while True:
        try:
            print(MENU)
            choice = input("Choose an option: ").strip()
            if choice == "0":
                current_user.logout()
                save_data(system)
                break
            action = ACTIONS.get(choice)
            if action is None:
                print("Invalid option. Choose a number from 0 to 7.")
                continue
            try:
                action(system)
                if choice in ("1", "4", "7"):
                    save_data(system)
            except (ValueError, OSError) as error:
                print(f"Operation failed: {error}")
        except (KeyboardInterrupt, EOFError):
            print("\nInput cancelled.")
            break
    print("Logged out safely. Goodbye.")

if __name__ == "__main__":
    main()