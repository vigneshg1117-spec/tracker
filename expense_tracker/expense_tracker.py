"""
Personal Expense Tracker
A command-line application using Python and SQLite
"""

from datetime import datetime, date
from database import DatabaseManager
from reports import ReportGenerator


def display_menu():
    print("\n" + "="*50)
    print("       PERSONAL EXPENSE TRACKER")
    print("="*50)
    print("  1. Add Expense")
    print("  2. View All Expenses")
    print("  3. Monthly Summary")
    print("  4. Category-wise Spending")
    print("  5. Delete an Expense")
    print("  6. Update an Expense")
    print("  7. Exit")
    print("="*50)


def get_categories():
    return [
        "Food & Dining",
        "Transportation",
        "Shopping",
        "Entertainment",
        "Health & Medical",
        "Bills & Utilities",
        "Education",
        "Travel",
        "Other"
    ]


def select_category():
    categories = get_categories()
    print("\nSelect a Category:")
    for i, cat in enumerate(categories, 1):
        print(f"  {i}. {cat}")

    while True:
        try:
            choice = int(input("\nEnter category number: "))
            if 1 <= choice <= len(categories):
                return categories[choice - 1]
            print("Invalid choice. Try again.")
        except ValueError:
            print("Please enter a valid number.")


def add_expense(db: DatabaseManager):
    print("\n--- ADD NEW EXPENSE ---")

    description = input("Description: ").strip()
    if not description:
        print("Description cannot be empty.")
        return

    while True:
        try:
            amount = float(input("Amount (Rs.): "))
            if amount <= 0:
                print("Amount must be positive.")
                continue
            break
        except ValueError:
            print("Enter a valid number.")

    category = select_category()

    date_input = input("Date (YYYY-MM-DD) [Leave blank for today]: ").strip()
    if not date_input:
        expense_date = date.today().isoformat()
    else:
        try:
            datetime.strptime(date_input, "%Y-%m-%d")
            expense_date = date_input
        except ValueError:
            print("Invalid date format. Using today's date.")
            expense_date = date.today().isoformat()

    expense_id = db.add_expense(description, amount, category, expense_date)
    print(f"\nExpense added! (ID: {expense_id})")
    print(f"  {description} | Rs.{amount:.2f} | {category} | {expense_date}")


def view_expenses(db: DatabaseManager):
    print("\n--- ALL EXPENSES ---")
    expenses = db.get_all_expenses()

    if not expenses:
        print("No expenses found. Start by adding one!")
        return

    print(f"\n{'ID':<5} {'Date':<12} {'Description':<25} {'Category':<20} {'Amount':>10}")
    print("-" * 72)
    total = 0
    for exp in expenses:
        exp_id, desc, amount, cat, exp_date = exp
        print(f"{exp_id:<5} {exp_date:<12} {desc[:24]:<25} {cat[:19]:<20} Rs.{amount:>8.2f}")
        total += amount

    print("-" * 72)
    print(f"{'TOTAL':<63} Rs.{total:>8.2f}")
    print(f"\nTotal Entries: {len(expenses)}")


def monthly_summary(db: DatabaseManager, reporter: ReportGenerator):
    print("\n--- MONTHLY SUMMARY ---")

    year = input("Enter Year (e.g., 2025) [blank for current]: ").strip()
    month = input("Enter Month number (1-12) [blank for current]: ").strip()

    if not year:
        year = date.today().year
    if not month:
        month = date.today().month

    try:
        year, month = int(year), int(month)
        if not (1 <= month <= 12):
            raise ValueError
    except ValueError:
        print("Invalid year/month.")
        return

    reporter.monthly_summary(year, month)


def category_spending(db: DatabaseManager, reporter: ReportGenerator):
    print("\n--- CATEGORY-WISE SPENDING ---")

    year = input("Enter Year [blank for current]: ").strip()
    month = input("Enter Month (1-12) [blank = all time]: ").strip()

    year = int(year) if year else None
    month = int(month) if month else None

    reporter.category_breakdown(year, month)


def delete_expense(db: DatabaseManager):
    view_expenses(db)
    print("\n--- DELETE EXPENSE ---")

    try:
        exp_id = int(input("Enter Expense ID to delete: "))
    except ValueError:
        print("Invalid ID.")
        return

    confirm = input(f"Are you sure you want to delete expense #{exp_id}? (yes/no): ").lower()
    if confirm == "yes":
        if db.delete_expense(exp_id):
            print(f"Expense #{exp_id} deleted successfully.")
        else:
            print(f"Expense #{exp_id} not found.")
    else:
        print("Deletion cancelled.")


def update_expense(db: DatabaseManager):
    view_expenses(db)
    print("\n--- UPDATE EXPENSE ---")

    try:
        exp_id = int(input("Enter Expense ID to update: "))
    except ValueError:
        print("Invalid ID.")
        return

    expense = db.get_expense_by_id(exp_id)
    if not expense:
        print(f"Expense #{exp_id} not found.")
        return

    exp_id, desc, amount, cat, exp_date = expense
    print(f"\nCurrent: {desc} | Rs.{amount:.2f} | {cat} | {exp_date}")
    print("(Press Enter to keep current value)")

    new_desc = input(f"New description [{desc}]: ").strip() or desc

    amount_input = input(f"New amount [Rs.{amount:.2f}]: ").strip()
    new_amount = float(amount_input) if amount_input else amount

    print(f"Current category: {cat}")
    change_cat = input("Change category? (yes/no): ").lower()
    new_cat = select_category() if change_cat == "yes" else cat

    date_input = input(f"New date [{exp_date}]: ").strip()
    new_date = date_input if date_input else exp_date

    db.update_expense(exp_id, new_desc, new_amount, new_cat, new_date)
    print(f"Expense #{exp_id} updated successfully.")


def main():
    db = DatabaseManager("expenses.db")
    db.initialize()
    reporter = ReportGenerator(db)

    print("\nWelcome to your Personal Expense Tracker!")

    while True:
        display_menu()
        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            add_expense(db)
        elif choice == "2":
            view_expenses(db)
        elif choice == "3":
            monthly_summary(db, reporter)
        elif choice == "4":
            category_spending(db, reporter)
        elif choice == "5":
            delete_expense(db)
        elif choice == "6":
            update_expense(db)
        elif choice == "7":
            print("\nGoodbye! Keep tracking your expenses!")
            break
        else:
            print("Invalid choice. Please enter 1-7.")

    db.close()


if __name__ == "__main__":
    main()
