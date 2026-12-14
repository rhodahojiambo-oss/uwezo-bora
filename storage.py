"""Save and load Uwezo Bora data as JSON."""
import json
import os
from datetime import date, datetime
from drug import Drug
from inventory import Inventory
from sale import Sale
from user import Pharmacist

DATA_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "uwezobora_data.json"
)

def default_users():
    """Creates the default administrator pharmacist account."""
    return [
        Pharmacist(
            1, "Head Pharmacist", "admin", Pharmacist.hash_password("admin123")
        )
    ]

def sample_system():
    """Create the three sample medicines in the project specification."""
    system = Inventory()
    system.users = default_users()
    system.add_drug(
        Drug("D001", "Paracetamol 500mg", "Painkiller", 45, 100.0, date(2027, 8, 15))
    )
    system.add_drug(
        Drug("D002", "Amoxicillin 250mg", "Antibiotic", 8, 250.0, date(2027, 3, 20))
    )
    system.add_drug(
        Drug("D003", "Cetirizine 10mg", "Antihistamine", 30, 150.0, date(2026, 12, 28))
    )
    return system

def save_data(system, path=DATA_FILE):
    """Convert system objects into JSON and save them."""
    users_list = getattr(system, "users", default_users())
    data = {
        "inventory": [d.to_dict() for d in system.drugs],
        "sales": [s.to_dict() for s in system.sales_history],
        "users": [u.to_dict() for u in users_list],
        "settings": {
            "low_stock_limit": system.low_stock_limit,
            "expiry_warning_days": system.expiry_warning_days,
            "target_stock_level": system.target_stock_level,
        },
    }
    path = os.fspath(path)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    temp_path = path + ".tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
            file.write("\n")
        os.replace(temp_path, path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

def load_data(path=DATA_FILE):
    """Load saved data or create sample data on the first run."""
    path = os.fspath(path)
    if not os.path.exists(path):
        return sample_system()

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("The JSON root must be an object.")
        if not isinstance(data.get("inventory"), list):
            raise ValueError("'inventory' must be a list.")
        if not isinstance(data.get("sales"), list):
            raise ValueError("'sales' must be a list.")

        settings = data.get("settings", {})
        if not isinstance(settings, dict):
            raise ValueError("'settings' must be an object.")

        system = Inventory(
            low_stock_limit=settings.get("low_stock_limit", 10),
            expiry_warning_days=settings.get("expiry_warning_days", 30),
            target_stock_level=settings.get("target_stock_level", 50),
        )

        raw_users = data.get("users", [])
        system.users = (
            [Pharmacist.from_dict(u) for u in raw_users]
            if raw_users
            else default_users()
        )

        for item in data["inventory"]:
            if not isinstance(item, dict):
                raise ValueError("Each inventory record must be an object.")
            system.add_drug(Drug.from_dict(item))

        for item in data["sales"]:
            if not isinstance(item, dict):
                raise ValueError("Each sale record must be an object.")
            sale_dt = datetime.strptime(item["date"], "%Y-%m-%d %H:%M:%S")
            sale = Sale(item["saleId"], sale_dt)
            for s_item in item.get("items", []):
                drug = system.search_by_id(s_item["drugId"])
                if not drug:
                    unit_p = s_item["subtotal"] / max(s_item["quantity"], 1)
                    drug = Drug(
                        s_item["drugId"],
                        s_item.get("drugName", "Archived"),
                        "Archived",
                        s_item["quantity"],
                        unit_p,
                        "2099-12-31",
                    )
                sale.add_item(drug, s_item["quantity"])
            sale.completed = True
            sale.total = item["total"]
            system.sales_history.append(sale)

        return system
    except (json.JSONDecodeError, KeyError, TypeError, ValueError, OSError) as error:
        raise ValueError(f"Could not load data file '{path}': {error}") from error