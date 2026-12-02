"""Entry point for the Budget & Credit Tracker.

Run this file to start the app:  python main.py
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from budget_controller import BudgetController

# profile.csv and expenses.csv are kept next to this file, so they are found
# no matter which folder the app is started from.
DATA_FOLDER: Path = Path(__file__).resolve().parent


def main() -> None:
    """Create the Qt application, show the budget window, and start the event loop."""
    application = QApplication(sys.argv)
    application.setStyle("Fusion")  # Same look on Windows, macOS, and Linux.
    window = BudgetController(DATA_FOLDER)
    window.show()
    sys.exit(application.exec())


if __name__ == "__main__":
    main()
