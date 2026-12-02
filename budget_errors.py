"""Custom exceptions for the Budget & Credit Tracker.

Both inherit from BudgetError, so code that does not care which kind of
problem happened can catch BudgetError once.
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).


class BudgetError(Exception):
    """Base class for every expected error in the budget app."""


class InvalidInputError(BudgetError):
    """Raised when text typed on the keyboard is missing or not valid."""


class BudgetStorageError(BudgetError):
    """Raised when a data file cannot be read from or written to."""
