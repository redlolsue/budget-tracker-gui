"""Saving and loading the profile and expenses as CSV files.

profile.csv  has one row:  monthly_income, credit_score, savings_goal
expenses.csv has one row per expense:  date, description, category, amount

Problems with the files themselves (permission denied, file open in Excel,
unreadable contents) are turned into BudgetStorageError, so the controller
only has one storage error type to handle.
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

import csv
from datetime import date
from pathlib import Path

from budget_errors import BudgetError, BudgetStorageError
from finance_models import Expense, FinancialProfile
from input_validator import (parse_credit_score, parse_money_amount, parse_savings_goal,
                             validate_category, validate_description)

PROFILE_FILE_NAME: str = "profile.csv"
EXPENSES_FILE_NAME: str = "expenses.csv"
PROFILE_FIELD_NAMES: tuple[str, ...] = ("monthly_income", "credit_score", "savings_goal")
EXPENSE_FIELD_NAMES: tuple[str, ...] = ("date", "description", "category", "amount")
CLOSE_FILE_HINT: str = ("If the file is open in another program (such as Excel), "
                        "close it and try again.")


class BudgetStorage:
    """Read and write the app's two CSV files in one folder."""

    def __init__(self, data_folder: Path) -> None:
        """Create a storage object for a folder.

        The files do not need to exist yet; they are created on the first save.

        :param data_folder: The folder that holds profile.csv and expenses.csv.
        """
        self.__profile_path: Path = data_folder / PROFILE_FILE_NAME
        self.__expenses_path: Path = data_folder / EXPENSES_FILE_NAME

    def load_profile(self) -> FinancialProfile | None:
        """Read the saved profile.

        :return: The profile, or None if none has been saved yet.
        :raises BudgetStorageError: If the file cannot be read or has invalid data.
        """
        if not self.__profile_path.exists():
            return None

        try:
            with self.__profile_path.open("r", newline="", encoding="utf-8-sig") as csv_file:
                rows = list(csv.DictReader(csv_file))
        except (OSError, csv.Error, UnicodeDecodeError) as error:
            raise BudgetStorageError(f"Could not read {PROFILE_FILE_NAME}: {error}") from error

        if not rows:
            return None
        try:
            # The same checks used for keyboard input, since the file could
            # have been edited by hand. "or ''" covers missing columns.
            row = rows[0]
            monthly_income = parse_money_amount(row.get("monthly_income") or "", "Income")
            credit_score = parse_credit_score(row.get("credit_score") or "")
            savings_goal = parse_savings_goal(row.get("savings_goal") or "", monthly_income)
        except BudgetError as error:
            raise BudgetStorageError(
                f"{PROFILE_FILE_NAME} has invalid data ({error}). Please re-enter your profile."
            ) from error
        return FinancialProfile(monthly_income, credit_score, savings_goal)

    def save_profile(self, profile: FinancialProfile) -> None:
        """Write the profile, replacing any saved before.

        :param profile: The profile to save.
        :raises BudgetStorageError: If the file cannot be written.
        """
        try:
            with self.__profile_path.open("w", newline="", encoding="utf-8") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=PROFILE_FIELD_NAMES)
                writer.writeheader()
                writer.writerow({
                    "monthly_income": f"{profile.monthly_income:.2f}",
                    "credit_score": str(profile.credit_score),
                    "savings_goal": f"{profile.savings_goal:.2f}",
                })
        except OSError as error:
            raise BudgetStorageError(
                f"Could not save {PROFILE_FILE_NAME}. {CLOSE_FILE_HINT}"
            ) from error

    def load_expenses(self) -> tuple[list[Expense], int]:
        """Read every valid expense from the CSV file.

        Rows with missing or invalid data are skipped and counted rather than
        stopping the whole load.

        :return: A tuple of (valid expenses, number of rows skipped).
        :raises BudgetStorageError: If the file cannot be read, or its header
            row does not have the expected columns.
        """
        if not self.__expenses_path.exists():
            return [], 0

        expenses: list[Expense] = []
        skipped_rows = 0
        try:
            with self.__expenses_path.open("r", newline="", encoding="utf-8-sig") as csv_file:
                reader = csv.DictReader(csv_file)
                if reader.fieldnames is None:
                    return [], 0  # The file is empty.
                if not set(EXPENSE_FIELD_NAMES).issubset(reader.fieldnames):
                    raise BudgetStorageError(
                        f"{EXPENSES_FILE_NAME} does not have the expected columns "
                        f"({', '.join(EXPENSE_FIELD_NAMES)}). Fix or remove the file "
                        "and restart the app."
                    )
                for row in reader:
                    try:
                        expenses.append(self.__row_to_expense(row))
                    except (ValueError, BudgetError):
                        skipped_rows += 1
        except (OSError, csv.Error, UnicodeDecodeError) as error:
            raise BudgetStorageError(f"Could not read {EXPENSES_FILE_NAME}: {error}") from error

        return expenses, skipped_rows

    def append_expense(self, expense: Expense) -> None:
        """Add one expense to the end of the CSV file, creating it if needed.

        :param expense: The expense to save.
        :raises BudgetStorageError: If the file cannot be written.
        """
        try:
            needs_header = (not self.__expenses_path.exists()
                            or self.__expenses_path.stat().st_size == 0)
            with self.__expenses_path.open("a", newline="", encoding="utf-8") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=EXPENSE_FIELD_NAMES)
                if needs_header:
                    writer.writeheader()
                writer.writerow(self.__expense_to_row(expense))
        except OSError as error:
            raise BudgetStorageError(
                f"Could not save the expense to {EXPENSES_FILE_NAME}. {CLOSE_FILE_HINT}"
            ) from error

    @staticmethod
    def __expense_to_row(expense: Expense) -> dict[str, str]:
        """Convert an expense into a dictionary for csv.DictWriter.

        :param expense: The expense to convert.
        :return: One CSV row, keyed by column name.
        """
        return {
            "date": expense.expense_date.isoformat(),
            "description": expense.description,
            "category": expense.category,
            "amount": f"{expense.amount:.2f}",
        }

    @staticmethod
    def __row_to_expense(row: dict[str, str]) -> Expense:
        """Convert one CSV row back into an expense, checking every field.

        :param row: One row from csv.DictReader.
        :return: The expense described by the row.
        :raises BudgetError: If the description, category, or amount is invalid.
        :raises ValueError: If the date is not in YYYY-MM-DD format.
        """
        expense_date = date.fromisoformat((row.get("date") or "").strip())
        description = validate_description(row.get("description") or "")
        category = validate_category(row.get("category") or "")
        amount = parse_money_amount(row.get("amount") or "", "Amount")
        return Expense(expense_date, description, category, amount)
