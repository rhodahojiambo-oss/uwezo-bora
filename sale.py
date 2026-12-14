from datetime import datetime


class SaleItem:
    def __init__(self, drug, quantity):
        self.drug = drug
        self.quantity = quantity
        self.subtotal = self.calculate_subtotal()

    def calculate_subtotal(self):
        self.subtotal = self.quantity * self.drug.price
        return self.subtotal

    def to_dict(self):
        return {
            "drugId": self.drug.drug_id,
            "drugName": self.drug.name,
            "quantity": self.quantity,
            "subtotal": self.subtotal,
        }


class Sale:
    def __init__(self, sale_id, sale_date=None):
        self.sale_id = sale_id
        self.date = sale_date if sale_date else datetime.now()
        self.items = []
        self.total = 0.0
        self.completed = False

    def add_item(self, drug, quantity):
        if self.completed:
            raise ValueError("Sale is already completed.")
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")
        if drug.is_expired():
            raise ValueError("Cannot sell an expired drug.")

        already_added = sum(
            item.quantity for item in self.items if item.drug == drug
        )
        if drug.quantity < already_added + quantity:
            raise ValueError("Not enough stock available.")

        item = SaleItem(drug, quantity)
        self.items.append(item)
        self.calculate_total()

    def calculate_total(self):
        self.total = sum(item.calculate_subtotal() for item in self.items)
        return self.total

    def complete(self):
        if self.completed:
            raise ValueError("Sale has already been completed.")
        if not self.items:
            raise ValueError("Cannot complete an empty sale.")

        for item in self.items:
            success = item.drug.reduce_stock(item.quantity)
            if not success:
                raise ValueError("Stock reduction failed.")

        self.calculate_total()
        self.completed = True
        return self.total

    def print_receipt(self):
        print("\n========== UWEZO BORA RECEIPT ==========")
        print("Sale ID:", self.sale_id)
        print("Date:", self.date.strftime("%Y-%m-%d %H:%M:%S"))
        print("---------------------------------------")
        for item in self.items:
            print(f"{item.drug.name} x{item.quantity} = KES {item.subtotal:.2f}")
        print("---------------------------------------")
        print(f"TOTAL: KES {self.total:.2f}")
        print("=======================================\n")

    def to_dict(self):
        return {
            "saleId": self.sale_id,
            "date": self.date.strftime("%Y-%m-%d %H:%M:%S"),
            "items": [item.to_dict() for item in self.items],
            "total": self.total,
        }

   