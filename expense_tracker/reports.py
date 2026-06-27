"""
reports.py - Data analysis and formatted reporting
"""

import calendar
from database import DatabaseManager


class ReportGenerator:
    def __init__(self, db: DatabaseManager):
        self.db = db

    # ─────────────────────────────────────────
    # Monthly Summary
    # ─────────────────────────────────────────
    def monthly_summary(self, year: int, month: int):
        """Print a full monthly report with daily breakdown."""
        month_name = calendar.month_name[month]
        print(f"\n{'='*55}")
        print(f"  MONTHLY SUMMARY — {month_name} {year}")
        print(f"{'='*55}")

        expenses = self.db.get_monthly_expenses(year, month)
        if not expenses:
            print(f"No expenses recorded for {month_name} {year}.")
            return

        total = self.db.get_monthly_total(year, month)
        days_in_month = calendar.monthrange(year, month)[1]
        avg_per_day = total / days_in_month

        print(f"\n  Total Spent     : Rs.{total:,.2f}")
        print(f"  No. of Entries  : {len(expenses)}")
        print(f"  Avg per Day     : Rs.{avg_per_day:,.2f}")
        print(f"  Days in Month   : {days_in_month}")

        # Daily breakdown
        print(f"\n--- Daily Spending ---")
        daily_data = self.db.get_daily_breakdown(year, month)
        for day_date, day_total in daily_data:
            bar_len = int((day_total / total) * 30)
            bar = "#" * bar_len
            print(f"  {day_date}  Rs.{day_total:>8.2f}  {bar}")

        # Category summary for this month
        print(f"\n--- Category Breakdown for {month_name} ---")
        cat_data = self.db.get_category_totals(year, month)
        self._print_category_table(cat_data, total)

        # Transaction list
        print(f"\n--- All Transactions ---")
        print(f"{'ID':<5} {'Date':<12} {'Description':<22} {'Category':<18} {'Amount':>10}")
        print("-" * 67)
        for exp in expenses:
            exp_id, desc, amount, cat, exp_date = exp
            print(f"{exp_id:<5} {exp_date:<12} {desc[:21]:<22} {cat[:17]:<18} Rs.{amount:>8.2f}")

        print(f"\n  TOTAL: Rs.{total:,.2f}")

    # ─────────────────────────────────────────
    # Category Breakdown
    # ─────────────────────────────────────────
    def category_breakdown(self, year: int = None, month: int = None):
        """Print a category-wise spending report."""
        if year and month:
            period = f"{calendar.month_name[month]} {year}"
        elif year:
            period = str(year)
        else:
            period = "All Time"

        print(f"\n{'='*55}")
        print(f"  CATEGORY SPENDING — {period}")
        print(f"{'='*55}")

        cat_data = self.db.get_category_totals(year, month)
        if not cat_data:
            print(f"No expenses found for {period}.")
            return

        grand_total = sum(row[1] for row in cat_data)
        self._print_category_table(cat_data, grand_total)
        print(f"\n  GRAND TOTAL: Rs.{grand_total:,.2f}")

    # ─────────────────────────────────────────
    # Internal helpers
    # ─────────────────────────────────────────
    def _print_category_table(self, cat_data: list, grand_total: float):
        """Print a formatted table with percent bars for each category."""
        print(f"\n  {'Category':<22} {'Amount':>10}  {'%':>6}  Bar")
        print("  " + "-" * 55)
        for cat, total in cat_data:
            pct = (total / grand_total * 100) if grand_total else 0
            bar = "#" * int(pct / 5)          # each '#' = 5%
            print(f"  {cat:<22} Rs.{total:>8.2f}  {pct:>5.1f}%  {bar}")
