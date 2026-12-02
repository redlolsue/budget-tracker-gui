"""Starts the Budget & Credit Tracker. Run it with: python main.py"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

import os
import sys

from PyQt6.QtWidgets import QApplication

from budget_controller import BudgetController

DATA_FOLDER = os.path.dirname(os.path.abspath(__file__))


def main() -> None:
    """Create the app, show the budget window, and run until it is closed."""
    application = QApplication(sys.argv)
    application.setStyle("Fusion")
    window = BudgetController(DATA_FOLDER)
    window.show()
    sys.exit(application.exec())


if __name__ == "__main__":
    main()
