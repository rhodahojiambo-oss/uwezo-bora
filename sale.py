from datetime import datetime


class SaleItem:
    def __init__(self, drug, quantity):
        self.drug = drug
        self.quantity = quantity
        self.subtotal = 0.0

    def calculate_subtotal(self):
        self.subtotal = self.quantity * self.drug.price
        return self.subtotal


class Sale:
    def __init__(self, sale_id):
        self.sale_id = sale_id
        self.date = datetime.now()
        self.items = []
        self.total = 0.0
        self.completed = False

    def add_item(self, drug, quantity):
        if self.completed:
            raise ValueError("Sale is already completed.")

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        if drug.isExpired():
            raise ValueError("Cannot sell an expired drug.")

        # Account for quantities already added to this sale
        already_added = sum(
            item.quantity for item in self.items
            if item.drug == drug
        )

        if drug.quantity < already_added + quantity:
            raise ValueError("Not enough stock available.")

        item = SaleItem(drug, quantity)
        item.calculate_subtotal()
        self.items.append(item)

    def calculate_total(self):
        self.total = sum(
            item.calculate_subtotal() for item in self.items
        )
        return self.total

    def complete(self):
        if self.completed:
            raise ValueError("Sale has already been completed.")

        if not self.items:
            raise ValueError("Cannot complete an empty sale.")

        # Deduct stock after validating all sale items
        for item in self.items:
            success = item.drug.reduceStock(item.quantity)

            if success is False:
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
            print("Drug:", item.drug.name)
            print("Quantity:", item.quantity)
            print("Subtotal: KES", item.subtotal)
            print("---------------------------------------")

        print("TOTAL: KES", self.total)
        print("=======================================")