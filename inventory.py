from datetime import date
from drug import Drug

class Inventory:
    """Manages the pharmacy's drug inventory and alerts."""

    def __init__(self):
        self.drugs = []

    def add_drug(self, drug):
        """Adds a Drug object to the inventory."""
        if not isinstance(drug, Drug):
            raise TypeError("Only Drug objects can be added.")

        if self.search_by_id(drug.drug_id) is not None:
            raise ValueError("A drug with this ID already exists.")

        self.drugs.append(drug)
        return True

    def search_by_id(self, drug_id):
        """Finds a drug using the drug ID."""
        for drug in self.drugs:
            if drug.drug_id == drug_id:
                return drug
        return None

    def search_by_name(self, name):
        """Find drugs by name, ignoring letter case."""
        results = []

        for drug in self.drugs:
            if name.lower() in drug.name.lower():
                results.append(drug)

        return results

    def low_stock_alerts(self, low_stock_limit=10):
        """Shows drugs at or below the stock threshold."""
        return [
            drug for drug in self.drugs
            if drug.quantity <= low_stock_limit
        ]

    def near_expiry_alerts(self, warning_days=30):
        """Return drugs nearing expiry, excluding already expired drugs."""
        today = date.today()

        return [
            drug for drug in self.drugs
            if not drug.is_expired()
            and drug.expiry_date <=
            date.fromordinal(today.toordinal() + warning_days)
        ]

    def reorder_list(self, low_stock_limit=10):
        """Shows drugs that need restocking."""
        return self.low_stock_alerts(low_stock_limit)

    def display_inventory(self):
        """Display all drugs in the inventory."""
        if not self.drugs:
            print("The inventory is empty.")
            return

        for drug in self.drugs:
            print(drug)

""" TEST BLOCK"""
if __name__ == "__main__":
    inventory = Inventory()

    inventory.add_drug(
        Drug(1, "Flugone 500mg", "Painkiller", 5, 100.00, "2027-09-15")
    )
    inventory.add_drug(
        Drug(2, "Amoxicillin", "Antibiotic", 50, 250.00, "2027-12-01")
    )
    inventory.add_drug(
        Drug(3, "Mara moja", "Painkiller", 17, 10.00, "2026-12-21" )
    )

    print("\n--- All Drugs ---")
    inventory.display_inventory()

    print("\n--- Search Results ---")
    for drug in inventory.search_by_name("flugone"):
        print(drug)

    print("\n--- Low Stock Alerts ---")
    for drug in inventory.low_stock_alerts():
        print(drug)

    print("\n--- Near Expiry Alerts ---")
    for drug in inventory.near_expiry_alerts():
        print(drug)

    print("\n--- Reorder List ---")
    for drug in inventory.reorder_list():
        print(drug)
