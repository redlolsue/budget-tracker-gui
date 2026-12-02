"""Budget math and tips: the 50/30/20 rule and credit score tiers.

The 50/30/20 rule splits take-home income into 50% for needs, 30% for wants,
and 20% for savings and extra debt payments. BudgetReport compares one month
of expenses against those targets and writes tips based on the results.
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from finance_models import NEED, SAVINGS_DEBT, WANT, Expense, FinancialProfile

GROUP_TARGET_SHARES: dict[str, float] = {NEED: 0.50, WANT: 0.30, SAVINGS_DEBT: 0.20}
SAVINGS_CATEGORY: str = "Savings"

# (lowest score, highest score, tier name, tip). Ranges follow FICO's tiers.
CREDIT_TIERS: tuple[tuple[int, int, str, str], ...] = (
    (300, 579, "Poor",
     "Paying every bill on time is the biggest factor. A secured credit card "
     "can help rebuild your history."),
    (580, 669, "Fair",
     "Paying down card balances and avoiding several new credit applications "
     "at once can help raise your score."),
    (670, 739, "Good",
     "Keeping card balances under 30% of your limits can help you reach Very Good (740+)."),
    (740, 799, "Very Good",
     "Keeping balances low and your oldest accounts open helps protect your score."),
    (800, 850, "Exceptional",
     "Keep making on-time payments and keeping balances low."),
)


def get_credit_tier(credit_score: int) -> tuple[str, str]:
    """Return the tier name and a tip for a credit score.

    :param credit_score: A score from 300 to 850.
    :return: A tuple of (tier label such as "Good (670-739)", tip text).
    :raises ValueError: If the score is outside 300 to 850.
    """
    for lowest_score, highest_score, tier_name, tip in CREDIT_TIERS:
        if lowest_score <= credit_score <= highest_score:
            return f"{tier_name} ({lowest_score}-{highest_score})", tip
    raise ValueError(f"Credit score {credit_score} is outside 300-850.")


class BudgetReport:
    """One month of spending compared against the 50/30/20 targets."""

    def __init__(self, profile: FinancialProfile, month_expenses: list[Expense]) -> None:
        """Build the report.

        :param profile: The user's financial profile (income, score, goal).
        :param month_expenses: Every expense from the month being reported on.
        """
        self.__profile: FinancialProfile = profile
        self.__month_expenses: list[Expense] = list(month_expenses)

    @property
    def total_spent(self) -> float:
        """Return the total of every expense this month."""
        return sum(expense.amount for expense in self.__month_expenses)

    @property
    def remaining(self) -> float:
        """Return income minus everything spent this month (negative if overspent)."""
        return self.__profile.monthly_income - self.total_spent

    @property
    def amount_saved(self) -> float:
        """Return how much went into the Savings category this month."""
        return sum(expense.amount for expense in self.__month_expenses
                   if expense.category == SAVINGS_CATEGORY)

    def get_target(self, budget_group: str) -> float:
        """Return how much the 50/30/20 rule allows for a group.

        :param budget_group: NEED, WANT, or SAVINGS_DEBT.
        """
        return self.__profile.monthly_income * GROUP_TARGET_SHARES[budget_group]

    def get_spent(self, budget_group: str) -> float:
        """Return how much was spent in a group this month.

        :param budget_group: NEED, WANT, or SAVINGS_DEBT.
        """
        return sum(expense.amount for expense in self.__month_expenses
                   if expense.budget_group == budget_group)

    def get_percent_used(self, budget_group: str) -> float:
        """Return spending as a percent of the group's target (can be over 100).

        :param budget_group: NEED, WANT, or SAVINGS_DEBT.
        """
        target = self.get_target(budget_group)
        if target <= 0:
            return 0.0
        return self.get_spent(budget_group) / target * 100

    def is_over_budget(self, budget_group: str) -> bool:
        """Return True if a Need or Want group has gone over its target.

        Going over the Savings/Debt target is a good thing, so it never counts.

        :param budget_group: NEED, WANT, or SAVINGS_DEBT.
        """
        if budget_group == SAVINGS_DEBT:
            return False
        return self.get_spent(budget_group) > self.get_target(budget_group)

    def get_tips(self) -> list[str]:
        """Return tips for this month based on spending, savings, and credit score."""
        tips: list[str] = []

        # TODO (my part): add spending and savings tips to the list here, such as:
        #   - "No expenses logged for this month yet." when the month is empty
        #   - spending more than your income (self.remaining is below 0)
        #   - Needs or Wants over their target (self.is_over_budget), or at 90%
        #     or more of it (self.get_percent_used)
        #   - the biggest "want" category and its share of all Wants spending
        #   - how far self.amount_saved is from the profile's savings goal

        tier_label, credit_tip = get_credit_tier(self.__profile.credit_score)
        tips.append(f"Credit score {self.__profile.credit_score} is {tier_label}. {credit_tip}")
        return tips
