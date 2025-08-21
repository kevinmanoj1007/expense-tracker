import json
import os
from datetime import datetime

# ==============================
# Decorators
# ==============================
def log_action(func):
    """Decorator to log user actions."""
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        with open("log.txt", "a") as f:
            f.write(f"{datetime.now()} - {func.__name__} executed\n")
        return result
    return wrapper


# ==============================
# Expense Class
# ==============================
class Expense:
    def __init__(self, name: str, amount: float, category: str):
        self.name = name
        self.amount = amount
        self.category = category
        self.date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self):
        return {
            "name": self.name,
            "amount": self.amount,
            "category": self.category,
            "date": self.date
        }


# ==============================
# Expense Manager
# ==============================
class ExpenseManager:
    def __init__(self, filename="expenses.json"):
        self.filename = filename
        self.expenses = []
        self.load_expenses()

    def load_expenses(self):
        """Load expenses from file."""
        if os.path.exists(self.filename):
            with open(self.filename, "r") as f:
                try:
                    self.expenses = json.load(f)
                except json.JSONDecodeError:
                    self.expenses = []
        else:
            self.expenses = []

    def save_expenses(self):
        """Save expenses to file."""
        with open(self.filename, "w") as f:
            json.dump(self.expenses, f, indent=4)

    @log_action
    def add_expense(self, expense: Expense):
        self.expenses.append(expense.to_dict())
        self.save_expenses()

    @log_action
    def delete_expense(self, name: str):
        before = len(self.expenses)
        self.expenses = [e for e in self.expenses if e["name"].lower() != name.lower()]
        after = len(self.expenses)
        self.save_expenses()
        return before - after

    def view_expenses(self):
        return self.expenses

    def summarize_by_category(self):
        summary = {}
        for e in self.expenses:
            summary[e["category"]] = summary.get(e["category"], 0) + e["amount"]
        return summary

    def search_expense(self, keyword: str):
        return [e for e in self.expenses if keyword.lower() in e["name"].lower()]


# ==============================
# Main App (CLI)
# ==============================
def main():
    manager = ExpenseManager()

    while True:
        print("\n--- Expense Tracker ---")
        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. Delete Expense")
        print("4. Summarize by Category")
        print("5. Search Expense")
        print("6. Exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            try:
                name = input("Enter expense name: ")
                amount = float(input("Enter amount: "))
                category = input("Enter category: ")
                expense = Expense(name, amount, category)
                manager.add_expense(expense)
                print("Expense added successfully!")
            except ValueError:
                print("Invalid input. Amount must be a number.")

        elif choice == "2":
            expenses = manager.view_expenses()
            if not expenses:
                print("No expenses found.")
            else:
                for e in expenses:
                    print(f"{e['date']} | {e['name']} - {e['amount']} ({e['category']})")

        elif choice == "3":
            name = input("Enter the name of expense to delete: ")
            deleted = manager.delete_expense(name)
            print(f"{deleted} expense(s) deleted.")

        elif choice == "4":
            summary = manager.summarize_by_category()
            for cat, total in summary.items():
                print(f"{cat}: {total}")

        elif choice == "5":
            keyword = input("Enter keyword to search: ")
            results = manager.search_expense(keyword)
            if results:
                for e in results:
                    print(f"{e['date']} | {e['name']} - {e['amount']} ({e['category']})")
            else:
                print("No matching expenses found.")

        elif choice == "6":
            print("Exiting Expense Tracker. Goodbye!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
