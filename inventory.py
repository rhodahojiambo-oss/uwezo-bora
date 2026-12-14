from datetime import date
from drug import Drug


class Inventory:
    """Manages the pharmacy's drug inventory and alerts."""

    def __init__(self, low_stock_limit=10, expiry_warning_days=30, target_stock_level=50):
        self.drugs = []
        self.sales_history = []
        self.low_stock_limit = low_stock_limit
        self.expiry_warning_days = expiry_warning_days
        self.target_stock_level = target_stock_level

    def add_drug(self, drug):
        """Adds a Drug object to the inventory."""
        if not isinstance(drug, Drug):
            raise TypeError("Only Drug objects can be added.")
        if self.search_by_id(drug.drug_id) is not None:
            raise ValueError("A drug with this ID already exists.")
        self.drugs.append(drug)
        return True

    def update_drug(self, drug_id, quantity=None, price=None, expiry_date=None):
        """Updates an existing drug's quantity, price, or expiry date."""
        drug = self.search_by_id(drug_id)
        if not drug:
            return False
        if quantity is not None:
            drug.quantity = quantity
        if price is not None:
            drug.price = price
        if expiry_date is not None:
            drug.expiry_date = expiry_date
        return True

    def remove_drug(self, drug_id):
        """Removes a drug by ID."""
        drug = self.search_by_id(drug_id)
        if drug:
            self.drugs.remove(drug)
            return True
        return False

    def search_by_id(self, drug_id):
        """Finds a drug using the drug ID (case-insensitive)."""
        for drug in self.drugs:
            if str(drug.drug_id).lower() == str(drug_id).lower():
                return drug
        return None

    def search_by_name(self, name):
        """Find drugs by name, ignoring letter case."""
        return [
            drug for drug in self.drugs
            if name.lower() in drug.name.lower()
        ]

    def search_drug(self, keyword):
        """Search by exact ID first, then partial name match."""
        by_id = self.search_by_id(keyword)
        if by_id:
            return by_id
        matches = self.search_by_name(keyword)
        return matches[0] if matches else None

    def low_stock_alerts(self, limit=None):
        """Shows drugs at or below the stock threshold."""
        threshold = limit if limit is not None else self.low_stock_limit
        return [
            drug for drug in self.drugs
            if drug.quantity <= threshold
        ]

    def near_expiry_alerts(self, warning_days=None):
        """Return drugs nearing expiry, excluding already expired drugs."""
        days = warning_days if warning_days is not None else self.expiry_warning_days
        today = date.today()
        return [
            drug for drug in self.drugs
            if not drug.is_expired()
            and drug.expiry_date <= date.fromordinal(today.toordinal() + days)
        ]

    def check_alerts(self):
        """Prints and returns low-stock and near-expiry alerts."""
        low = self.low_stock_alerts()
        expiring = self.near_expiry_alerts()
        if not low and not expiring:
            print("No low-stock or expiry alerts.")
        for d in low:
            print(f"[LOW STOCK] {d.name} ({d.drug_id}) - Qty: {d.quantity}")
        for d in expiring:
            print(f"[EXPIRING SOON] {d.name} ({d.drug_id}) - Expiry: {d.expiry_date}")
        return {"low_stock": low, "expiring": expiring}

    def reorder_list(self, limit=None):
        """Shows drugs that need restocking."""
        return self.low_stock_alerts(limit)

    def generate_reorder_list(self):
        """Prints suggested restock quantities."""
        items = self.reorder_list()
        if not items:
            print("All stock levels are healthy.")
            return []
        for d in items:
            needed = max(self.target_stock_level - d.quantity, 10)
            print(f"{d.drug_id} | {d.name} | Current: {d.quantity} | Reorder: +{needed}")
        return items

    def display_inventory(self):
        """Display all drugs in the inventory."""
        if not self.drugs:
            print("The inventory is empty.")
            return
        for drug in self.drugs:
            print(drug)

