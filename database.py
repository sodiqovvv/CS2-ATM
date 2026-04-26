import sqlite3
import json
import os
from datetime import datetime

class DatabaseHandler:
    def __init__(self, db_name="atm_system.db"):
        self.db_name = db_name
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    amount INTEGER NOT NULL,
                    notes_dispensed_json TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS refills (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    denomination INTEGER NOT NULL,
                    count_added INTEGER NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def record_refill(self, denomination, count):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO refills (denomination, count_added) VALUES (?, ?)",
                (denomination, count)
            )
            conn.commit()

    def record_transaction(self, amount, notes_dispensed):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO transactions (amount, notes_dispensed_json) VALUES (?, ?)",
                (amount, json.dumps(notes_dispensed))
            )
            conn.commit()

    def get_current_stock(self):
        denominations = [200000, 100000, 50000, 20000, 10000, 5000, 2000, 1000]
        stock = {d: 0 for d in denominations}

        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Sum all refills
            cursor.execute("SELECT denomination, SUM(count_added) FROM refills GROUP BY denomination")
            for denom, total_added in cursor.fetchall():
                if denom in stock:
                    stock[denom] += total_added

            # Subtract all dispensed
            cursor.execute("SELECT notes_dispensed_json FROM transactions")
            for (notes_json,) in cursor.fetchall():
                notes_dispensed = json.loads(notes_json)
                for denom_str, count in notes_dispensed.items():
                    denom = int(denom_str)
                    if denom in stock:
                        stock[denom] -= count

        return stock

if __name__ == "__main__":
    # Simple test
    db = DatabaseHandler("test_atm.db")
    db.record_refill(100000, 10)
    db.record_refill(50000, 20)
    print("Initial stock:", db.get_current_stock())

    db.record_transaction(150000, {"100000": 1, "50000": 1})
    print("Stock after transaction:", db.get_current_stock())

    os.remove("test_atm.db")
