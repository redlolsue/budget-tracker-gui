"""Saving and loading the profile and expenses as CSV files.

profile.csv has one row: monthly_income, credit_score, savings_goal
expenses.csv has one row per expense: date, description, category, amount
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

import csv
import os
from datetime import datetime

from budget_errors import BudgetError, BudgetStorageError
from finance_models import Expense, FinancialProfile
from input_validator import (parse_credit_score, parse_money_amount, parse_savings_goal,
                             validate_category, validate_description)

PROFILE_FIELDS = ["monthly_income", "credit_score", "savings_goal"]
EXPENSE_FIELDS = ["date", "description", "category", "amount"]
DATE_FORMAT = "%Y-%m-%d"
CLOSE_FILE_MESSAGE = "If the file is open in another program (such as Excel), close it and try again."


class BudgetStorage:
    """Reads and writes profile.csv and expenses.csv in one folder."""

    def __init__(self, data_folder: str) -> None:
        """Create a storage object for a folder. The files are created on the first save.

        :param data_folder: The folder that holds the two CSV files.
        """
        self.__profile_path = os.path.join(data_folder, "profile.csv")
        self.__expenses_path = os.path.join(data_folder, "expenses.csv")

    def load_profile(self) -> FinancialProfile | None:
        """Read the saved profile.

        :return: The profile, or None if no profile has been saved yet.
        :raises BudgetStorageError: If the file cannot be read or has bad data.
        """
        if not os.path.exists(self.__profile_path):
            return None

        try:
            with open(self.__profile_path, "r", newline="", encoding="utf-8") as csv_file:
                rows = list(csv.DictReader(csv_file))
        except (OSError, csv.Error, UnicodeDecodeError) as error:
            raise BudgetStorageError(f"Could not read profile.csv: {error}")

        if len(rows) == 0:
            return None

        row = rows[0]
        for field_name in PROFILE_FIELDS:
            if row.get(field_name) is None:
                raise BudgetStorageError("profile.csv is missing data. Please re-enter your profile.")

        try:
            monthly_income = parse_money_amount(row["monthly_income"], "Income")
            credit_score = parse_credit_score(row["credit_score"])
            savings_goal = parse_savings_goal(row["savings_goal"], monthly_income)
        except BudgetError as error:
            raise BudgetStorageError(f"profile.csv has bad data ({error}). Please re-enter your profile.")

        return FinancialProfile(monthly_income, credit_score, savings_goal)

    def save_profile(self, profile: FinancialProfile) -> None:
        """Write the profile, replacing the one saved before.

        :param profile: The profile to save.
        :raises BudgetStorageError: If the file cannot be written.
        """
        try:
            with open(self.__profile_path, "w", newline="", encoding="utf-8") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=PROFILE_FIELDS)
                writer.writeheader()
                writer.writerow({
                    "monthly_income": f"{profile.monthly_income:.2f}",
                    "credit_score": str(profile.credit_score),
                    "savings_goal": f"{profile.savings_goal:.2f}",
                })
        except OSError:
            raise BudgetStorageError(f"Could not save profile.csv. {CLOSE_FILE_MESSAGE}")

    def load_expenses(self) -> tuple[list[Expense], int]:
        """Read every valid expense from expenses.csv. Rows with bad data are skipped.

        :return: The valid expenses, and how many rows were skipped.
        :raises BudgetStorageError: If the file cannot be read or has the wrong columns.
        """
        expenses = []
        skipped_rows = 0
        if not os.path.exists(self.__expenses_path):
            return expenses, skipped_rows

        try:
            with open(self.__expenses_path, "r", newline="", encoding="utf-8") as csv_file:
                reader = csv.DictReader(csv_file)
                if reader.fieldnames is None:
                    return expenses, skipped_rows

                for field_name in EXPENSE_FIELDS:
                    if field_name not in reader.fieldnames:
                        raise BudgetStorageError("expenses.csv does not have the right columns. "
                                                 "Fix or delete the file and restart the app.")

                for row in reader:
                    try:
                        expenses.append(self.__row_to_expense(row))
                    except (ValueError, BudgetError):
                        skipped_rows += 1
        except (OSError, csv.Error, UnicodeDecodeError) as error:
            raise BudgetStorageError(f"Could not read expenses.csv: {error}")

        return expenses, skipped_rows

    def append_expense(self, expense: Expense) -> None:
        """Add one expense to the end of expenses.csv, creating the file if needed.

        :param expense: The expense to save.
        :raises BudgetStorageError: If the file cannot be written.
        """
        try:
            write_header = (not os.path.exists(self.__expenses_path)
                            or os.path.getsize(self.__expenses_path) == 0)
            with open(self.__expenses_path, "a", newline="", encoding="utf-8") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=EXPENSE_FIELDS)
                if write_header:
                    writer.writeheader()
                writer.writerow(self.__expense_to_row(expense))
        except OSError:
            raise BudgetStorageError(f"Could not save the expense. {CLOSE_FILE_MESSAGE}")

    def __expense_to_row(self, expense: Expense) -> dict[str, str]:
        """Turn an expense into one CSV row.

        :param expense: The expense to convert.
        :return: The row, with one entry per column.
        """
        return {
            "date": expense.expense_date.strftime(DATE_FORMAT),
            "description": expense.description,
            "category": expense.category,
            "amount": f"{expense.amount:.2f}",
        }

    def __row_to_expense(self, row: dict[str, str]) -> Expense:
        """Turn one CSV row back into an expense, checking every value.

        :param row: One row from expenses.csv.
        :return: The expense in that row.
        :raises BudgetError: If the description, category, or amount is not valid.
        :raises ValueError: If a value is missing or the date is not valid.
        """
        for field_name in EXPENSE_FIELDS:
            if row[field_name] is None:
                raise ValueError("The row is missing a value.")

        expense_date = datetime.strptime(row["date"].strip(), DATE_FORMAT).date()
        description = validate_description(row["description"])
        category = validate_category(row["category"])
        amount = parse_money_amount(row["amount"], "Amount")

        return Expense(expense_date, description, category, amount)
