
"""Command-line interface for Uwezo Bora."""

import math
from datetime import date

from drug import Drug
from storage import load_data, save_data


MENU = """
========== Uwezo Bora ==========
1. Add / Update Drug
2. View Inventory
3. Search Drug
4. Record Sale
5. View Alerts & Reorder List
6. Daily Sales Report
7. Remove Drug
0. Exit
===============================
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

        print(
            f"Enter a valid number that is at least {minimum}."
        )


def ask_date(prompt):
    """Request a date in YYYY-MM-DD format."""
    while True:
        try:
            return date.fromisoformat(input(prompt).strip())

        except ValueError:
            print(
                "Invalid date. Use YYYY-MM-DD "
                "(for example, 2027-08-15)."
            )


def find_by_id(system, drug_id):
    """Find a medicine using its ID, ignoring letter case."""
    return next(
        (
            drug for drug in system.inventory
            if drug.drug_id.lower() == drug_id.lower()
        ),
        None
    )


def add_or_update(system):
    """Add a new medicine or update an existing one."""

    drug_id = ask_text("Drug ID: ").upper()

    drug = find_by_id(system, drug_id)

    if drug:
        print(f"Updating {drug.name}")

    else:
        name = ask_text("Name: ")
        category = ask_text("Category: ")

    quantity = ask_number("Quantity: ", int, 0)

    price = ask_number(
        "Unit price (KES): ",
        float,
        0.01
    )

    expiry = ask_date("Expiry date (YYYY-MM-DD): ")

    if drug:
        system.update_drug(
            drug.drug_id,
            quantity=quantity,
            unit_price=price,
            expiry_date=expiry
        )

    else:
        system.add_drug(
            Drug(
                drug_id,
                name,
                category,
                quantity,
                price,
                expiry
            )
        )

    print("Drug information saved.")


def view_inventory(system):
    """Display all medicines in the inventory."""

    if not system.inventory:
        print("Inventory is empty.")
        return

    print("\n-- Current Inventory --")

    for drug in system.inventory:
        drug.display_details()


def search(system):
    """Search for a medicine by ID or name."""

    keyword = ask_text(
        "Enter drug ID or part of its name: "
    )

    drug = system.search_drug(keyword)

    if drug:
        drug.display_details()

    else:
        print("No matching drug found.")


def sell(system):
    """Record a sale after checking medicine availability."""

    drug_id = ask_text("Drug ID: ")

    drug = find_by_id(system, drug_id)

    if drug is None:
        print("No drug with that ID.")
        return

    if drug.is_expired():
        print(
            "This medicine has expired and cannot be sold."
        )
        return

    quantity = ask_number(
        "Quantity: ",
        int,
        1
    )

    if quantity > drug.quantity:
        print(
            f"Not enough stock. Only {drug.quantity} available."
        )
        return

    try:
        system.record_sale(drug.drug_id, quantity)

    except ValueError as error:
        print(f"Sale could not be completed: {error}")


def alerts(system):
    """Display low-stock and expiry alerts."""

    print("\n-- Alerts --")

    system.check_alerts()

    print("\n-- Reorder List --")

    system.generate_reorder_list()


def remove_drug(system):
    """Remove a medicine from the inventory."""

    drug_id = ask_text("Drug ID to remove: ")

    if system.remove_drug(drug_id):
        print("Drug removed.")

    else:
        print("No drug found with that ID.")


# Connect menu choices to their functions.
ACTIONS = {
    "1": add_or_update,
    "2": view_inventory,
    "3": search,
    "4": sell,
    "5": alerts,
    "6": lambda system: system.view_daily_report(),
    "7": remove_drug
}


def main():
    """Start and control the Uwezo Bora application."""

    try:
        system = load_data()

    except ValueError as error:
        print(error)
        print(
            "Please correct or restore the data file "
            "before continuing."
        )
        return

    except OSError as error:
        print(f"Unable to access the data file: {error}")
        return

    print("Welcome to Uwezo Bora.")

    while True:
        try:
            print(MENU)

            choice = input("Choose an option: ").strip()

            if choice == "0":
                break

            action = ACTIONS.get(choice)

            if action is None:
                print(
                    "Invalid option. Choose a number from 0 to 7."
                )
                continue

            try:
                action(system)

                # Save after every operation that changes data.
                if choice in ("1", "4", "7"):
                    save_data(system)

            except (ValueError, OSError) as error:
                print(f"Operation failed: {error}")

        except (KeyboardInterrupt, EOFError):
            print("\nInput cancelled.")
            break

    print("Goodbye.")


if __name__ == "__main__":
    main()
