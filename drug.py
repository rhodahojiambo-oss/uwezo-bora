from datetime import datetime, timedelta


class Drug:
    """Represents a single medicine product in the Uwezo Bora pharmacy inventory."""

    def __init__(self, drug_id, name, category, quantity, price, expiry_date):
        self.drug_id = drug_id
        self.name = name
        self.category = category
        self.quantity = quantity
        self.price = price
        if isinstance(expiry_date, str):
            self.expiry_date = datetime.strptime(expiry_date, "%Y-%m-%d").date()
        else:
            self.expiry_date = expiry_date

    def is_low_stock(self, low_stock_limit=10):
        """Returns True if stock is at or below the low-stock threshold."""
        return self.quantity <= low_stock_limit

    def is_expired(self):
        """Returns True if the drug's expiry date has already passed."""
        return self.expiry_date < datetime.today().date()

    def is_near_expiry(self, warning_days=30):
        """Returns True if the drug expires within the given warning window."""
        today = datetime.today().date()
        return self.expiry_date <= (today + timedelta(days=warning_days))

    def reduce_stock(self, amount):
        """Deducts sold units if sufficient stock exists; returns True on success."""
        if 0 < amount <= self.quantity:
            self.quantity -= amount
            return True
        return False

    def to_dict(self):
        """Serializes the Drug object into a dictionary for JSON storage."""
        return {
            "drugId": self.drug_id,
            "name": self.name,
            "category": self.category,
            "quantity": self.quantity,
            "price": self.price,
            "expiryDate": self.expiry_date.strftime("%Y-%m-%d"),
        }

    @classmethod
    def from_dict(cls, data):
        """Reconstructs a Drug object from a JSON dictionary."""
        return cls(
            data["drugId"],
            data["name"],
            data["category"],
            data["quantity"],
            data["price"],
            data["expiryDate"],
        )

    def __str__(self):
        return (
            f"[{self.drug_id}] {self.name} | Cat: {self.category} | "
            f"Qty: {self.quantity} | Price: KES {self.price:.2f} | "
            f"Expiry: {self.expiry_date}"
        )


if __name__ == "__main__":
    sample = Drug(1, "Flugone 500mg", "Painkiller", 180, 10.00, "2027-09-15")
    print("Testing Drug class:")
    print(sample)
    print("Low stock?", sample.is_low_stock())
    print("Expired?", sample.is_expired())