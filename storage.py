
"""Save and load Uwezo Bora data as JSON."""

import json
import os
from datetime import date

from drug import Drug
from pharmacy_system import PharmacySystem
from sale import Sale

DATA_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "uwezo-bora_data.json"
)


def sample_system():
    """Create the three sample medicines in the project specification."""
    system = PharmacySystem()

    system.add_drug(
        Drug("D001", "Paracetamol 500mg", "Painkiller",
             45, 100.0, date(2027, 8, 15))
    )

    system.add_drug(
        Drug("D002", "Amoxicillin 250mg", "Antibiotic",
             8, 250.0, date(2027, 3, 20))
    )

    system.add_drug(
        Drug("D003", "Cetirizine 10mg", "Antihistamine",
             30, 150.0, date(2026, 12, 28))
    )

    return system


def save_data(system, path=DATA_FILE):
    """Convert system objects into JSON and save them."""

    data = {
        "inventory": [
            {
                "drug_id": d.drug_id,
                "name": d.name,
                "category": d.category,
                "quantity": d.quantity,
                "unit_price": d.unit_price,
                "expiry_date": d.expiry_date.isoformat()
            }
            for d in system.inventory
        ],

        "sales": [
            {
                "sale_id": s.sale_id,
                "drug_name": s.drug_name,
                "quantity_sold": s.quantity_sold,
                "total_price": s.total_price,
                "sale_date": s.sale_date.isoformat()
            }
            for s in system.sales_history
        ],

        "settings": {
            "low_stock_limit": system.low_stock_limit,
            "expiry_warning_days": system.expiry_warning_days,
            "target_stock_level": system.target_stock_level
        }
    }

    path = os.fspath(path)
    directory = os.path.dirname(os.path.abspath(path))

    os.makedirs(directory, exist_ok=True)

    temp_path = path + ".tmp"

    try:
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
            file.write("\n")

        # Replace the old file only after writing succeeds.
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

        system = PharmacySystem(
            low_stock_limit=settings.get("low_stock_limit", 10),
            expiry_warning_days=settings.get("expiry_warning_days", 30),
            target_stock_level=settings.get("target_stock_level", 50)
        )

        # Reconstruct Drug objects.
        for item in data["inventory"]:
            if not isinstance(item, dict):
                raise ValueError("Each inventory record must be an object.")

            record = dict(item)
            record["expiry_date"] = date.fromisoformat(
                record["expiry_date"]
            )

            system.add_drug(Drug(**record))

        # Reconstruct Sale objects.
        for item in data["sales"]:
            if not isinstance(item, dict):
                raise ValueError("Each sale record must be an object.")

            record = dict(item)
            record["sale_date"] = date.fromisoformat(
                record["sale_date"]
            )

            system.sales_history.append(Sale(**record))

        return system

    except (
        json.JSONDecodeError,
        KeyError,
        TypeError,
        ValueError,
        OSError
    ) as error:

        raise ValueError(
            f"Could not load data file '{path}': {error}"
        ) from error
