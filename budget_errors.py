"""Custom exceptions for the Budget & Credit Tracker."""


class BudgetError(Exception):
    """Base class for every expected error in the budget app."""


class InvalidInputError(BudgetError):
    """Raised when typed text is missing or not valid."""


class BudgetStorageError(BudgetError):
    """Raised when a data file cannot be read or written."""
