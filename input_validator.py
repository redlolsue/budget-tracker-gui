"""Validation for every value the user types on the keyboard.

Each function takes the raw text from a text box, cleans it up, and either
returns a usable value (float, int, date, or str) or raises InvalidInputError
with a message that can be shown straight to the user.
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

import string
from datetime import date, datetime

from budget_errors import InvalidInputError
from finance_models import CATEGORY_GROUPS

MAX_MONEY_AMOUNT: float = 1_000_000.00
MIN_CREDIT_SCORE: int = 300
MAX_CREDIT_SCORE: int = 850
MAX_DESCRIPTION_LENGTH: int = 50
DATE_FORMAT: str = "%Y-%m-%d"


def parse_money_amount(raw_amount: str, field_name: str) -> float:
    """Turn typed text such as "1,200.50" or "$45" into a dollar amount.

    A leading "$" and thousands commas are allowed. The amount must be more
    than $0, at most $1,000,000, and have no more than two decimal places.

    :param raw_amount: The text the user typed.
    :param field_name: The field's name, used in error messages (e.g. "Amount").
    :return: The amount, rounded to cents.
    :raises InvalidInputError: If the text is not a valid dollar amount.
    """
    amount_text = raw_amount.strip().replace(",", "").removeprefix("$").strip()

    if not amount_text:
        raise InvalidInputError(f"{field_name} is required.")
    if amount_text.startswith("-"):
        raise InvalidInputError(f"{field_name} must be more than $0.")
    # Only digits and one decimal point are allowed. This blocks things float()
    # would otherwise accept, such as "1e5", "nan", or "inf".
    if (not all(character in string.digits + "." for character in amount_text)
            or amount_text.count(".") > 1 or amount_text == "."):
        raise InvalidInputError(f"{field_name} must be a number, like 45.99.")
    if "." in amount_text and len(amount_text.split(".")[1]) > 2:
        raise InvalidInputError(f"{field_name} can have at most 2 decimal places.")

    amount = float(amount_text)
    if amount <= 0:
        raise InvalidInputError(f"{field_name} must be more than $0.")
    if amount > MAX_MONEY_AMOUNT:
        raise InvalidInputError(f"{field_name} cannot be more than ${MAX_MONEY_AMOUNT:,.2f}.")
    return round(amount, 2)


def parse_credit_score(raw_score: str) -> int:
    """Turn typed text into a credit score from 300 to 850.

    :param raw_score: The text the user typed.
    :return: The credit score as a whole number.
    :raises InvalidInputError: If the text is not a whole number from 300 to 850.
    """
    score_text = raw_score.strip()

    if not score_text:
        raise InvalidInputError("Credit score is required.")
    if not all(character in string.digits for character in score_text):
        raise InvalidInputError("Credit score must be a whole number, like 690.")

    credit_score = int(score_text)
    if not MIN_CREDIT_SCORE <= credit_score <= MAX_CREDIT_SCORE:
        raise InvalidInputError(
            f"Credit score must be between {MIN_CREDIT_SCORE} and {MAX_CREDIT_SCORE}."
        )
    return credit_score


def parse_savings_goal(raw_goal: str, monthly_income: float) -> float:
    """Turn typed text into a monthly savings goal that fits within income.

    :param raw_goal: The text the user typed.
    :param monthly_income: The already-validated monthly income.
    :return: The savings goal, rounded to cents.
    :raises InvalidInputError: If the text is not a valid amount, or the goal
        is more than the monthly income.
    """
    savings_goal = parse_money_amount(raw_goal, "Savings goal")
    if savings_goal > monthly_income:
        raise InvalidInputError(
            f"Savings goal (${savings_goal:,.2f}) cannot be more than your "
            f"monthly income (${monthly_income:,.2f})."
        )
    return savings_goal


def parse_expense_date(raw_date: str, today: date | None = None) -> date:
    """Turn typed text in YYYY-MM-DD format into a date. Blank means today.

    :param raw_date: The text the user typed.
    :param today: The current date. Defaults to the computer's date; tests
        can pass a fixed date.
    :return: The expense date.
    :raises InvalidInputError: If the text is not a real date in YYYY-MM-DD format.
    """
    current_date = today if today is not None else date.today()
    date_text = raw_date.strip()

    if not date_text:
        return current_date

    try:
        expense_date = datetime.strptime(date_text, DATE_FORMAT).date()
    except ValueError:
        raise InvalidInputError(
            "Date must be a real date in YYYY-MM-DD format, like 2026-12-02."
        ) from None

    # TODO (my part): also raise InvalidInputError for a date after
    # current_date ("Date cannot be in the future.") and for a date before
    # 2000-01-01 ("Date cannot be before the year 2000.").
    return expense_date


def validate_description(raw_description: str) -> str:
    """Check that an expense description is not blank and not too long.

    Extra spaces between words are collapsed.

    :param raw_description: The text the user typed.
    :return: The cleaned-up description.
    :raises InvalidInputError: If the description is blank, too long, or has
        no letters or digits.
    """
    description = " ".join(raw_description.split())

    if not description:
        raise InvalidInputError("Description is required.")
    if len(description) > MAX_DESCRIPTION_LENGTH:
        raise InvalidInputError(
            f"Description can be at most {MAX_DESCRIPTION_LENGTH} characters."
        )
    if not any(character.isalnum() for character in description):
        raise InvalidInputError("Description must contain at least one letter or number.")
    return description


def validate_category(category: str) -> str:
    """Check that a category is one the app knows how to budget.

    :param category: The category name.
    :return: The category name with surrounding whitespace removed.
    :raises InvalidInputError: If the category is not in CATEGORY_GROUPS.
    """
    cleaned_category = category.strip()
    if cleaned_category not in CATEGORY_GROUPS:
        raise InvalidInputError(f"'{cleaned_category}' is not a valid category.")
    return cleaned_category
