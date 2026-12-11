# Uwezo Bora — Smart Pharmacy Inventory Tracker

**Uwezo Bora** is an object-oriented pharmacy management system built in Python. It replaces manual notebook tracking with automated stock deduction during sales, low-stock and expiry alerts, reorder list generation, and persistent JSON storage (`uwezobora_data.json`).

## Group Members & Module Ownership

| Member | Full Name | Registration No. | Assigned Module(s) |
| :--- | :--- | :--- | :--- |
| **Member 1 (Lead)** | Rhodah Michelle Ojiambo | ENE221-0198/2025 | `drug.py`, `README.md`, Repository Setup |
| **Member 2** | Kefas Mutethia | ENE221-0123/2025 | `inventory.py` (`Inventory` class & alerts) |
| **Member 3** | Sean James Masila | ENE221-0121/2025 | `sale.py` (`Sale` & `SaleItem` classes) |
| **Member 4** | Maurice Waweru | ENE221-0109/2025 | `user.py` & `reports.py` (`Pharmacist` & `ReportGenerator`) |
| **Member 5** | Michelle Wacuka  |  ENE221-0105/2025| `storage.py`, `main.py`, & `test_uwezobora.py` |

## Project Architecture
The system follows a modular 7-class design:
1. **`Drug` (`drug.py`):** Models individual medicines, expiry checks, and stock deduction.
2. **`Inventory` (`inventory.py`):** Manages the drug catalog, search, low-stock/near-expiry filtering, and reorder lists.
3. **`SaleItem` & `Sale` (`sale.py`):** Handles multi-item customer transactions, validation, and receipt generation.
4. **`Pharmacist` (`user.py`):** Manages user login with SHA-256 password hashing.
5. **`ReportGenerator` (`reports.py`):** Produces daily revenue, stock valuation, and best-seller summaries.
6. **`StorageHandler` (`storage.py`):** Saves and loads all records using `uwezobora_data.json`.
7. **`main.py`:** Runs the interactive command-line menu.

## How to Run
```bash
python main.py