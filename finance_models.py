"""Data classes for the user's financial profile and expenses.

FinancialProfile holds the monthly numbers. Expense is one purchase or payment.
ExpenseLedger holds all expenses and answers questions about them, such as
"which expenses are in December 2026?".
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from datetime import date

# The three groups of the 50/30/20 budget rule.
NEED: str = "Need"
WANT: str = "Want"
SAVINGS_DEBT: str = "Savings/Debt"

# Every category the user can pick, and which budget group it belongs to.
CATEGORY_GROUPS: dict[str, str] = {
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
        """Create a profile from values that have already been validated.

        :param monthly_income: Take-home pay per month, in dollars.
        :param credit_score: Credit score from 300 to 850.
        :param savings_goal: How much the user wants to save per month, in dollars.
        """
        self.__monthly_income: float = monthly_income
        self.__credit_score: int = credit_score
        self.__savings_goal: float = savings_goal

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

    def __init__(self, expense_date: date, description: str, category: str,
                 amount: float) -> None:
        """Create an expense from values that have already been validated.

        :param expense_date: The day the money was spent.
        :param description: A short note, such as "Rent".
        :param category: One of the keys in CATEGORY_GROUPS.
        :param amount: How much was spent, in dollars.
        """
        self.__expense_date: date = expense_date
        self.__description: str = description
        self.__category: str = category
        self.__amount: float = amount

    @property
    def expense_date(self) -> date:
        """Return the day the money was spent."""
        return self.__expense_date

    @property
    def description(self) -> str:
        """Return the expense description."""
        return self.__description

    @property
    def category(self) -> str:
        """Return the expense category."""
        return self.__category

    @property
    def amount(self) -> float:
        """Return the amount spent."""
        return self.__amount

    @property
    def budget_group(self) -> str:
        """Return the 50/30/20 group (Need, Want, or Savings/Debt) for this expense."""
        return CATEGORY_GROUPS[self.__category]

    def is_in_month(self, year: int, month: int) -> bool:
        """Return True if this expense happened in the given month.

        :param year: The four-digit year.
        :param month: The month number, 1 to 12.
        """
        return self.__expense_date.year == year and self.__expense_date.month == month


class ExpenseLedger:
    """All of the user's expenses, with ways to filter and total them."""

    def __init__(self, expenses: list[Expense] | None = None) -> None:
        """Create a ledger, optionally starting with expenses loaded from a file.

        :param expenses: Expenses to start with. Defaults to none.
        """
        self.__expenses: list[Expense] = list(expenses) if expenses is not None else []

    @property
    def expenses(self) -> tuple[Expense, ...]:
        """Return every expense, in the order they were added."""
        return tuple(self.__expenses)

    def add(self, expense: Expense) -> None:
        """Add an expense to the ledger.

        :param expense: The expense to add.
        """
        self.__expenses.append(expense)

    def filter_by_category(self, category: str | None) -> list[Expense]:
        """Return expenses in one category (or all of them), newest first.

        :param category: The category to keep, or None for every category.
        """
        # TODO (my part): only keep expenses whose category matches. When
        # category is None, keep them all. Right now every expense is returned
        # no matter which category is picked in "Show category".
        return sorted(self.__expenses, key=lambda expense: expense.expense_date, reverse=True)

    def get_expenses_in_month(self, year: int, month: int) -> list[Expense]:
        """Return the expenses that happened in one month.

        :param year: The four-digit year.
        :param month: The month number, 1 to 12.
        """
        return [expense for expense in self.__expenses if expense.is_in_month(year, month)]
