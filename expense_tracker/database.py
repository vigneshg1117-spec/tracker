"""
database.py - Handles all SQLite database operations (CRUD)
"""

import sqlite3
from typing import Optional


class DatabaseManager:
    def __init__(self, db_name: str):
        """Initialize with a database filename."""
        self.db_name = db_name
        self.conn = None
        self.cursor = None

    def initialize(self):
        """Connect to SQLite and create the expenses table if it doesn't exist."""
        self.conn = sqlite3.connect(self.db_name)
        self.cursor = self.conn.cursor()

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT    NOT NULL,
                amount      REAL    NOT NULL,
                category    TEXT    NOT NULL,
                date        TEXT    NOT NULL,
                created_at  TEXT    DEFAULT (datetime('now','localtime'))
            )
        """)
        self.conn.commit()
        print(f"Database '{self.db_name}' ready.")

    # ─────────────────────────────────────────
    # CREATE
    # ─────────────────────────────────────────
    def add_expense(self, description: str, amount: float,
                    category: str, date: str) -> int:
        """Insert a new expense and return its auto-generated ID."""
        self.cursor.execute("""
            INSERT INTO expenses (description, amount, category, date)
            VALUES (?, ?, ?, ?)
        """, (description, amount, category, date))
        self.conn.commit()
        return self.cursor.lastrowid

    # ─────────────────────────────────────────
    # READ
    # ─────────────────────────────────────────
    def get_all_expenses(self) -> list:
        """Return all expenses ordered by date descending."""
        self.cursor.execute("""
            SELECT id, description, amount, category, date
            FROM expenses
            ORDER BY date DESC, id DESC
        """)
        return self.cursor.fetchall()

    def get_expense_by_id(self, expense_id: int) -> Optional[tuple]:
        """Return a single expense row by ID, or None if not found."""
        self.cursor.execute("""
            SELECT id, description, amount, category, date
            FROM expenses
            WHERE id = ?
        """, (expense_id,))
        return self.cursor.fetchone()

    def get_monthly_expenses(self, year: int, month: int) -> list:
        """Return all expenses for a specific year-month."""
        month_str = f"{year}-{month:02d}"
        self.cursor.execute("""
            SELECT id, description, amount, category, date
            FROM expenses
            WHERE strftime('%Y-%m', date) = ?
            ORDER BY date
        """, (month_str,))
        return self.cursor.fetchall()

    def get_monthly_total(self, year: int, month: int) -> float:
        """Return the total spending amount for a specific month."""
        month_str = f"{year}-{month:02d}"
        self.cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM expenses
            WHERE strftime('%Y-%m', date) = ?
        """, (month_str,))
        return self.cursor.fetchone()[0]

    def get_category_totals(self, year: int = None, month: int = None) -> list:
        """
        Return (category, total) pairs.
        If year+month given, filter to that period; otherwise return all-time.
        """
        if year and month:
            month_str = f"{year}-{month:02d}"
            self.cursor.execute("""
                SELECT category, SUM(amount) AS total
                FROM expenses
                WHERE strftime('%Y-%m', date) = ?
                GROUP BY category
                ORDER BY total DESC
            """, (month_str,))
        else:
            self.cursor.execute("""
                SELECT category, SUM(amount) AS total
                FROM expenses
                GROUP BY category
                ORDER BY total DESC
            """)
        return self.cursor.fetchall()

    def get_daily_breakdown(self, year: int, month: int) -> list:
        """Return (date, total) for each day in the given month."""
        month_str = f"{year}-{month:02d}"
        self.cursor.execute("""
            SELECT date, SUM(amount) AS daily_total
            FROM expenses
            WHERE strftime('%Y-%m', date) = ?
            GROUP BY date
            ORDER BY date
        """, (month_str,))
        return self.cursor.fetchall()

    # ─────────────────────────────────────────
    # UPDATE
    # ─────────────────────────────────────────
    def update_expense(self, expense_id: int, description: str,
                       amount: float, category: str, date: str) -> bool:
        """Update all fields of an expense. Returns True if a row was changed."""
        self.cursor.execute("""
            UPDATE expenses
            SET description = ?, amount = ?, category = ?, date = ?
            WHERE id = ?
        """, (description, amount, category, date, expense_id))
        self.conn.commit()
        return self.cursor.rowcount > 0

    # ─────────────────────────────────────────
    # DELETE
    # ─────────────────────────────────────────
    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by ID. Returns True if a row was removed."""
        self.cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0

    # ─────────────────────────────────────────
    # UTILITY
    # ─────────────────────────────────────────
    def close(self):
        """Close the database connection cleanly."""
        if self.conn:
            self.conn.close()
