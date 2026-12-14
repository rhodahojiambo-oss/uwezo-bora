"""Tests for Uwezo Bora storage, authentication, reports, and menu functions.
Run using:
python -m unittest test_uwezobora -v
"""
import json
import os
import tempfile
import unittest
from datetime import date, timedelta
from unittest.mock import patch
import main
from inventory import Inventory
from reports import ReportGenerator
from storage import load_data, sample_system, save_data
from user import Pharmacist

class StorageTests(unittest.TestCase):
    """Tests for saving and loading pharmacy data."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "data.json")

    def test_first_run_loads_sample_data(self):
        system = load_data(self.path)
        self.assertEqual(len(system.drugs), 3)
        self.assertEqual(len(system.users), 1)

    def test_save_then_load_keeps_drugs_sales_and_users(self):
        system = sample_system()
        with patch("builtins.input", side_effect=["D001", "5"]):
            with patch("builtins.print"):
                main.sell(system)
        save_data(system, self.path)
        loaded = load_data(self.path)
        self.assertEqual(loaded.drugs[0].quantity, 40)
        self.assertEqual(loaded.drugs[0].expiry_date, date(2027, 8, 15))
        self.assertEqual(loaded.sales_history[0].total, 500.0)
        self.assertEqual(loaded.sales_history[0].date.date(), date.today())
        self.assertTrue(loaded.users[0].login("admin", "admin123"))

    def test_damaged_file_raises_error(self):
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("not json")
        with self.assertRaises(ValueError):
            load_data(self.path)

    def test_wrong_json_structure_raises_error(self):
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump({"inventory": "not a list", "sales": []}, file)
        with self.assertRaises(ValueError):
            load_data(self.path)

    def test_empty_system_can_be_saved_and_loaded(self):
        system = Inventory()
        save_data(system, self.path)
        loaded = load_data(self.path)
        self.assertEqual(loaded.drugs, [])
        self.assertEqual(loaded.sales_history, [])

@patch("builtins.print")
class MenuAndFeatureTests(unittest.TestCase):
    """Tests for menu operations, authentication, and reports."""

    def setUp(self):
        self.system = sample_system()
        for drug in self.system.drugs:
            drug.expiry_date = date.today() + timedelta(days=200)

    def run_with(self, function, *answers):
        """Simulate user input."""
        with patch("builtins.input", side_effect=answers):
            function(self.system)

    def test_sale_reduces_stock(self, _):
        self.run_with(main.sell, "d002", "3")
        self.assertEqual(self.system.drugs[1].quantity, 5)
        self.assertEqual(len(self.system.sales_history), 1)

    def test_cannot_sell_more_than_stock(self, _):
        self.run_with(main.sell, "D002", "9")
        self.assertEqual(self.system.drugs[1].quantity, 8)
        self.assertEqual(self.system.sales_history, [])

    def test_cannot_sell_expired_drug(self, _):
        self.system.drugs[0].expiry_date = date.today() - timedelta(days=1)
        self.run_with(main.sell, "D001")
        self.assertEqual(self.system.sales_history, [])

    def test_add_drug_rejects_bad_input(self, _):
        self.run_with(
            main.add_or_update,
            "D004",
            "Ibuprofen",
            "Painkiller",
            "-1",
            "20",
            "abc",
            "50",
            "31/12/2027",
            "2027-12-31",
        )
        drug = self.system.drugs[-1]
        self.assertEqual((drug.drug_id, drug.quantity, drug.price), ("D004", 20, 50.0))

    def test_update_does_not_duplicate(self, _):
        self.run_with(main.add_or_update, "D001", "60", "110", "2028-01-01")
        self.assertEqual(len(self.system.drugs), 3)
        self.assertEqual(self.system.drugs[0].quantity, 60)

    def test_low_stock_alert_identifies_drug(self, _):
        result = self.system.check_alerts()
        self.assertIn(self.system.drugs[1], result["low_stock"])

    def test_expiry_alert_identifies_drug(self, _):
        self.system.drugs[0].expiry_date = date.today() + timedelta(days=10)
        result = self.system.check_alerts()
        self.assertIn(self.system.drugs[0], result["expiring"])

    def test_invalid_menu_choice_does_not_call_action(self, _):
        with patch("builtins.input", side_effect=["admin", "admin123", "invalid", "0"]):
            with patch.object(main, "load_data", return_value=self.system):
                with patch.object(main, "save_data") as save_mock:
                    main.main()
        # save_data is called once on clean exit ("0"), not on "invalid"
        self.assertEqual(save_mock.call_count, 1)

    def test_remove_drug_removes_matching_item(self, _):
        self.run_with(main.remove_drug, "D001")
        self.assertIsNone(self.system.search_drug("D001"))
        self.assertEqual(len(self.system.drugs), 2)

    def test_pharmacist_authentication(self, _):
        user = Pharmacist(1, "Head Pharmacist", "admin", Pharmacist.hash_password("admin123"))
        self.assertFalse(user.login("admin", "wrongpassword"))
        self.assertFalse(user.is_logged_in)
        self.assertTrue(user.login("admin", "admin123"))
        self.assertTrue(user.is_logged_in)
        user.logout()
        self.assertFalse(user.is_logged_in)

    def test_report_generator_metrics(self, _):
        self.run_with(main.sell, "D001", "4")  # 4 * 100.0 = 400.0
        reports = ReportGenerator(self.system)
        count, revenue = reports.daily_sales()
        self.assertEqual(count, 1)
        self.assertEqual(revenue, 400.0)
        top = reports.best_sellers()
        self.assertEqual(top[0], ("Paracetamol 500mg", 4))

if __name__ == "__main__":
    unittest.main()