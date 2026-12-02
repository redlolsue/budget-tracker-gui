"""Budget math (the 50/30/20 rule) and credit score tiers.

The 50/30/20 rule splits take-home income into 50% for needs, 30% for wants,
and 20% for savings and extra debt payments.
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from finance_models import NEED, SAVINGS_DEBT, WANT, Expense, FinancialProfile

TARGET_SHARES = {NEED: 0.50, WANT: 0.30, SAVINGS_DEBT: 0.20}


def get_credit_tier(credit_score: int) -> tuple[str, str]:
    """Return the tier and a tip for a credit score from 300 to 850.

    :param credit_score: The credit score.
    :return: The tier, such as "Good (670-739)", and a tip for that tier.
    """
    if credit_score >= 800:
        return ("Exceptional (800-850)",
                "Keep making on-time payments and keeping balances low.")
    elif credit_score >= 740:
        return ("Very Good (740-799)",
                "Keeping balances low and your oldest accounts open helps protect your score.")
    elif credit_score >= 670:
        return ("Good (670-739)",
                "Keeping card balances under 30% of your limits can help you reach Very Good (740+).")
    elif credit_score >= 580:
        return ("Fair (580-669)",
                "Paying down card balances and avoiding several new credit applications "
                "at once can help raise your score.")
    else:
        return ("Poor (300-579)",
                "Paying every bill on time is the biggest factor. A secured credit card "
                "can help rebuild your history.")


class BudgetReport:
    """One month of spending compared with the 50/30/20 targets."""

    def __init__(self, profile: FinancialProfile, month_expenses: list[Expense]) -> None:
        """Create the report.

        :param profile: The user's income, credit score, and savings goal.
        :param month_expenses: Every expense from the month.
        """
        self.__profile = profile
        self.__month_expenses = month_expenses

    def get_total_spent(self) -> float:
        """Return the total of every expense in the month."""
        total = 0.0
        for expense in self.__month_expenses:
            total += expense.amount
        return total

    def get_remaining(self) -> float:
        """Return income minus everything spent. It is negative if the user overspent."""
        return self.__profile.monthly_income - self.get_total_spent()

    def get_amount_saved(self) -> float:
        """Return how much went into the Savings category this month."""
        saved = 0.0
        for expense in self.__month_expenses:
            if expense.category == "Savings":
                saved += expense.amount
        return saved

    def get_target(self, budget_group: str) -> float:
        """Return how much the 50/30/20 rule allows for a group.

        :param budget_group: NEED, WANT, or SAVINGS_DEBT.
        """
        return self.__profile.monthly_income * TARGET_SHARES[budget_group]

    def get_spent(self, budget_group: str) -> float:
        """Return how much was spent in a group this month.

        :param budget_group: NEED, WANT, or SAVINGS_DEBT.
        """
        spent = 0.0
        for expense in self.__month_expenses:
            if expense.budget_group == budget_group:
                spent += expense.amount
        return spent

    def get_percent_used(self, budget_group: str) -> float:
        """Return spending as a percent of the group's target. It can go over 100.

        :param budget_group: NEED, WANT, or SAVINGS_DEBT.
        """
        target = self.get_target(budget_group)
        if target == 0:
            return 0.0
        return self.get_spent(budget_group) / target * 100

    def is_over_budget(self, budget_group: str) -> bool:
        """Return True if Needs or Wants spending is over its target.

        Saving more than the target is a good thing, so Savings/Debt never counts.

        :param budget_group: NEED, WANT, or SAVINGS_DEBT.
        """
        if budget_group == SAVINGS_DEBT:
            return False
        return self.get_spent(budget_group) > self.get_target(budget_group)

    def get_tips(self) -> list[str]:
        """Return tips for the month based on spending, savings, and credit score."""
        tips = []

        # TODO (my part): add spending and savings tips to the list here, such as:
        #   - "No expenses logged for this month yet." when the month is empty
        #   - spending more than your income (get_remaining() is below 0)
        #   - Needs or Wants over their target (is_over_budget), or at 90%
        #     or more of it (get_percent_used)
        #   - the biggest "want" category and its share of all Wants spending
        #   - how far get_amount_saved() is from the profile's savings goal

        tier, tip = get_credit_tier(self.__profile.credit_score)
        tips.append(f"Credit score {self.__profile.credit_score} is {tier}. {tip}")
        return tips
