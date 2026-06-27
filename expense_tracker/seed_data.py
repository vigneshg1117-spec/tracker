"""
seed_data.py - Populate the database with sample expenses for testing
Run this once: python seed_data.py
"""

from database import DatabaseManager

sample_expenses = [
    # June 2025
    ("Lunch at restaurant",    250.00,  "Food & Dining",     "2025-06-01"),
    ("Metro card recharge",    500.00,  "Transportation",    "2025-06-02"),
    ("Grocery shopping",       1200.00, "Food & Dining",     "2025-06-03"),
    ("Netflix subscription",   649.00,  "Entertainment",     "2025-06-04"),
    ("Doctor consultation",    800.00,  "Health & Medical",  "2025-06-05"),
    ("Electricity bill",       1500.00, "Bills & Utilities", "2025-06-07"),
    ("Online course",          2999.00, "Education",         "2025-06-10"),
    ("Dinner with friends",    600.00,  "Food & Dining",     "2025-06-12"),
    ("Petrol",                 1100.00, "Transportation",    "2025-06-15"),
    ("New shoes",              1800.00, "Shopping",          "2025-06-18"),
    ("Medicines",              350.00,  "Health & Medical",  "2025-06-20"),
    ("Weekend trip hotel",     3500.00, "Travel",            "2025-06-22"),
    ("Breakfast",              180.00,  "Food & Dining",     "2025-06-25"),
    ("Mobile recharge",        299.00,  "Bills & Utilities", "2025-06-28"),
    # May 2025
    ("Groceries",              1100.00, "Food & Dining",     "2025-05-03"),
    ("Bus pass",               450.00,  "Transportation",    "2025-05-05"),
    ("Birthday gift",          750.00,  "Shopping",          "2025-05-10"),
    ("Internet bill",          999.00,  "Bills & Utilities", "2025-05-12"),
    ("Movie tickets",          400.00,  "Entertainment",     "2025-05-15"),
    ("Gym membership",         1500.00, "Health & Medical",  "2025-05-18"),
]

def seed():
    db = DatabaseManager("expenses.db")
    db.initialize()
    for desc, amount, cat, date in sample_expenses:
        db.add_expense(desc, amount, cat, date)
    print(f"\nSeeded {len(sample_expenses)} sample expenses into expenses.db")
    db.close()

if __name__ == "__main__":
    seed()
