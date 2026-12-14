from datetime import date

class ReportGenerator:
    """Generates daily sales, best-seller, and stock valuation reports."""

    def __init__(self, inventory):
        self.inventory = inventory

    def daily_sales(self, target_date=None):
        """Returns (transaction_count, total_revenue) for the given date."""
        if target_date is None:
            target_date = date.today()
        todays_sales = [
            s for s in self.inventory.sales_history if s.date.date() == target_date
        ]
        total_revenue = sum(s.total for s in todays_sales)
        return len(todays_sales), total_revenue

    def best_sellers(self):
        """Returns a sorted list of (drug_name, total_units_sold) from highest to lowest."""
        product_counts = {}
        for sale in self.inventory.sales_history:
            for item in sale.items:
                name = item.drug.name
                product_counts[name] = product_counts.get(name, 0) + item.quantity
        return sorted(product_counts.items(), key=lambda x: x[1], reverse=True)

    def stock_summary(self):
        """Returns (total_drug_types, total_units_in_stock, total_stock_value)."""
        total_products = len(self.inventory.drugs)
        total_units = sum(d.quantity for d in self.inventory.drugs)
        total_value = sum(d.quantity * d.price for d in self.inventory.drugs)
        return total_products, total_units, total_value

    def display_full_report(self):
        """Prints a formatted summary of daily revenue, stock value, and top sellers."""
        count, revenue = self.daily_sales()
        prods, units, value = self.stock_summary()
        top = self.best_sellers()

        print("\n========= UWEZO BORA REPORTS =========")
        print(f"Date                 : {date.today()}")
        print(f"Today's Transactions : {count}")
        print(f"Today's Revenue      : KES {revenue:.2f}")
        print("--------------------------------------")
        print(f"Total Drug Types     : {prods}")
        print(f"Total Units in Stock : {units}")
        print(f"Total Stock Value    : KES {value:.2f}")
        print("--------------------------------------")
        print("Top Best-Selling Medicines:")
        if not top:
            print("  No sales recorded yet.")
        else:
            for idx, (name, qty_sold) in enumerate(top[:5], start=1):
                print(f"  {idx}. {name} ({qty_sold} units sold)")
        print("======================================\n")
