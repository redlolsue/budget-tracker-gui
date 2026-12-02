"""Classes for the user's financial profile and expenses."""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from datetime import date

NEED = "Need"
WANT = "Want"
SAVINGS_DEBT = "Savings/Debt"
ALL_CATEGORIES = "All"

CATEGORY_GROUPS = {
    "Housing": NEED,
    "Groceries": NEED,
    "Transportation": NEED,
    "Utilities": NEED,
    "Dining Out": WANT,
    "Entertainment": WANT,
    "Shopping": WANT,
    "Savings": SAVINGS_DEBT,
    "Debt Payment": SAVINGS_DEBT,
}


class FinancialProfile:
    """The user's monthly income, credit score, and savings goal."""

    def __init__(self, monthly_income: float, credit_score: int, savings_goal: float) -> None:
        """Create a profile from values that were already checked.

        :param monthly_income: Take-home pay per month, in dollars.
        :param credit_score: Credit score from 300 to 850.
        :param savings_goal: How much the user wants to save per month, in dollars.
        """
        self.__monthly_income = monthly_income
        self.__credit_score = credit_score
        self.__savings_goal = savings_goal

    @property
    def monthly_income(self) -> float:
        """Return the monthly take-home income."""
        return self.__monthly_income

    @property
    def credit_score(self) -> int:
        """Return the credit score."""
        return self.__credit_score

    @property
    def savings_goal(self) -> float:
        """Return the monthly savings goal."""
        return self.__savings_goal


class Expense:
    """One expense: when, what, which category, and how much."""

    def __init__(self, expense_date: date, description: str, category: str, amount: float) -> None:
        """Create an expense from values that were already checked.

        :param expense_date: The day the money was spent.
        :param description: A short note, such as "Rent".
        :param category: One of the categories in CATEGORY_GROUPS.
        :param amount: How much was spent, in dollars.
        """
        self.__expense_date = expense_date
        self.__description = description
        self.__category = category
        self.__amount = amount

    @property
    def expense_date(self) -> date:
        """Return the day the money was spent."""
        return self.__expense_date

    @property
    def description(self) -> str:
        """Return the description."""
        return self.__description

    @property
    def category(self) -> str:
        """Return the category."""
        return self.__category

    @property
    def amount(self) -> float:
        """Return the amount spent."""
        return self.__amount

    @property
    def budget_group(self) -> str:
        """Return the 50/30/20 group for this expense: Need, Want, or Savings/Debt."""
        return CATEGORY_GROUPS[self.__category]

    def is_in_month(self, year: int, month: int) -> bool:
        """Return True if this expense happened in the given month.

        :param year: The year, such as 2026.
        :param month: The month number, 1 to 12.
        """
        return self.__expense_date.year == year and self.__expense_date.month == month


class ExpenseLedger:
    """Holds all of the user's expenses."""

    def __init__(self) -> None:
        """Create an empty ledger."""
        self.__expenses = []

    @property
    def expenses(self) -> list[Expense]:
        """Return a copy of the list of every expense."""
        return list(self.__expenses)

    def add(self, expense: Expense) -> None:
        """Add an expense to the ledger.

        :param expense: The expense to add.
        """
        self.__expenses.append(expense)

    def filter_by_category(self, category: str) -> list[Expense]:
        """Return the expenses in one category, or all of them if category is "All".

        :param category: The category to keep, or "All".
        """
        # TODO (my part): only keep expenses whose category matches. When
        # category is ALL_CATEGORIES, keep them all. Right now every expense
        # is returned no matter which category is picked in "Show category".
        return list(self.__expenses)

    def get_expenses_in_month(self, year: int, month: int) -> list[Expense]:
        """Return the expenses that happened in one month.

        :param year: The year, such as 2026.
        :param month: The month number, 1 to 12.
        """
        month_expenses = []
        for expense in self.__expenses:
            if expense.is_in_month(year, month):
                month_expenses.append(expense)
        return month_expenses
