"""Controller that connects the Qt Designer window to the budget logic.

This is the controller in MVC: it reads what the user typed or clicked in the
window (the view, from budget_gui.py), validates it, passes it to the models
and storage, then updates all three tabs with the results.
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from datetime import date
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QHeaderView, QLabel, QLineEdit, QMainWindow, QMessageBox,
                             QProgressBar, QTableWidgetItem, QWidget)

from budget_advisor import BudgetReport, get_credit_tier
from budget_errors import BudgetStorageError, InvalidInputError
from budget_gui import Ui_MainWindow
from budget_storage import BudgetStorage
from finance_models import (CATEGORY_GROUPS, NEED, SAVINGS_DEBT, WANT, Expense, ExpenseLedger,
                            FinancialProfile)
from input_validator import (parse_credit_score, parse_expense_date, parse_money_amount,
                             parse_savings_goal, validate_category, validate_description)

ALL_CATEGORIES: str = "All"
DESCRIPTION_COLUMN: int = 1
AMOUNT_COLUMN: int = 4
SUCCESS_STYLE: str = "color: #1e7b34; font-weight: bold;"
ERROR_STYLE: str = "color: #c0392b; font-weight: bold;"
OVER_BUDGET_BAR_STYLE: str = "QProgressBar::chunk { background-color: #c0392b; }"


class BudgetController(QMainWindow, Ui_MainWindow):
    """Main window: profile, expense log, and monthly budget report."""

    def __init__(self, data_folder: Path) -> None:
        """Build the window, connect every control, and load saved data.

        :param data_folder: The folder where profile.csv and expenses.csv are kept.
        """
        super().__init__()
        self.setupUi(self)

        self.__storage: BudgetStorage = BudgetStorage(data_folder)
        self.__ledger: ExpenseLedger = ExpenseLedger()
        self.__profile: FinancialProfile | None = None
        # The expenses currently shown in the table, in row order, so a
        # selected row can be matched back to its Expense object.
        self.__displayed_expenses: list[Expense] = []
        # The target label, spent label, and progress bar for each budget group.
        self.__plan_widgets: dict[str, tuple[QLabel, QLabel, QProgressBar]] = {
            NEED: (self.label_needs_target, self.label_needs_spent, self.bar_needs),
            WANT: (self.label_wants_target, self.label_wants_spent, self.bar_wants),
            SAVINGS_DEBT: (self.label_savings_target, self.label_savings_spent,
                           self.bar_savings),
        }

        # Categories come from CATEGORY_GROUPS so they are listed in one place only.
        self.combo_category.addItems(list(CATEGORY_GROUPS))
        self.combo_filter_category.addItem(ALL_CATEGORIES)
        self.combo_filter_category.addItems(list(CATEGORY_GROUPS))

        header = self.table_expenses.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(DESCRIPTION_COLUMN, QHeaderView.ResizeMode.Stretch)

        self.button_save_profile.clicked.connect(self.save_profile)
        self.button_add_expense.clicked.connect(self.add_expense)
        self.button_delete_expense.clicked.connect(self.delete_selected_expense)
        self.combo_filter_category.currentIndexChanged.connect(self.__refresh_expense_table)
        self.combo_report_month.currentIndexChanged.connect(self.__refresh_report)
        # Pressing Enter in a text box clicks that form's button. click() does
        # nothing if the button has been disabled.
        for profile_input in (self.input_income, self.input_credit_score,
                              self.input_savings_goal):
            profile_input.returnPressed.connect(self.button_save_profile.click)
        for expense_input in (self.input_expense_date, self.input_description,
                              self.input_amount):
            expense_input.returnPressed.connect(self.button_add_expense.click)

        self.__load_saved_data()
        self.__refresh_month_choices()
        self.__refresh_credit_check()
        self.__refresh_expense_table()
        self.__refresh_report()

    def save_profile(self) -> None:
        """Validate the three profile boxes, save them to profile.csv, and update the report."""
        # current_field tracks which box is being checked, so the cursor can be
        # moved to the right one if it has an error.
        current_field: QWidget = self.input_income
        try:
            monthly_income = parse_money_amount(self.input_income.text(), "Monthly income")
            current_field = self.input_credit_score
            credit_score = parse_credit_score(self.input_credit_score.text())
            current_field = self.input_savings_goal
            savings_goal = parse_savings_goal(self.input_savings_goal.text(), monthly_income)

            profile = FinancialProfile(monthly_income, credit_score, savings_goal)
            self.__storage.save_profile(profile)
        except InvalidInputError as error:
            self.__show_input_error(str(error), current_field)
            return
        except BudgetStorageError as error:
            self.__show_storage_error("Could Not Save Profile", error)
            return
        except Exception as error:  # Last-resort safety net.
            self.__show_unexpected_error(error)
            return

        self.__profile = profile
        self.__fill_profile_fields(profile)
        self.__refresh_credit_check()
        self.__refresh_report()
        self.__show_status("Profile saved.", is_error=False)

    def add_expense(self) -> None:
        """Validate the expense boxes, append the expense to expenses.csv, and refresh."""
        current_field: QWidget = self.input_expense_date
        try:
            expense_date = parse_expense_date(self.input_expense_date.text())
            current_field = self.input_description
            description = validate_description(self.input_description.text())
            current_field = self.input_amount
            amount = parse_money_amount(self.input_amount.text(), "Amount")
            current_field = self.combo_category
            category = validate_category(self.combo_category.currentText())

            expense = Expense(expense_date, description, category, amount)
            # Save first, then add to the ledger: if saving fails, nothing changes.
            self.__storage.append_expense(expense)
        except InvalidInputError as error:
            self.__show_input_error(str(error), current_field)
            return
        except BudgetStorageError as error:
            self.__show_storage_error("Could Not Save Expense", error)
            return
        except Exception as error:  # Last-resort safety net.
            self.__show_unexpected_error(error)
            return

        self.__ledger.add(expense)
        self.input_expense_date.clear()
        self.input_description.clear()
        self.input_amount.clear()
        self.input_expense_date.setFocus()
        self.__refresh_month_choices()
        self.__refresh_expense_table()
        self.__refresh_report()
        self.__show_status(f"Added {description} (${amount:,.2f}) on "
                           f"{expense_date.isoformat()}.", is_error=False)

    def delete_selected_expense(self) -> None:
        """Delete the expense selected in the table (not built yet)."""
        # TODO (my part): build Delete Selected.
        #   1. Get the selected row from self.table_expenses. If nothing is
        #      selected, show an error in the status line and stop.
        #   2. self.__displayed_expenses[row] is the Expense object in that row.
        #   3. Ask "Are you sure?" with QMessageBox.question (Yes/No, default No).
        #   4. Add a save_all_expenses(expenses) method to BudgetStorage that
        #      rewrites expenses.csv, and a remove(expense) method to ExpenseLedger.
        #      Save the file first, then remove from the ledger.
        #   5. Refresh the table and the report, and show a success message.
        self.__show_status("Delete Selected is not built yet.", is_error=True)

    def __load_saved_data(self) -> None:
        """Load the profile and expenses, and report any problems in the status line."""
        problems: list[str] = []

        try:
            self.__profile = self.__storage.load_profile()
        except BudgetStorageError as error:
            problems.append(str(error))
        if self.__profile is not None:
            self.__fill_profile_fields(self.__profile)

        try:
            expenses, skipped_rows = self.__storage.load_expenses()
        except BudgetStorageError as error:
            # Turn off changes so a file that could not be read is not overwritten.
            self.button_add_expense.setEnabled(False)
            self.button_delete_expense.setEnabled(False)
            problems.append(f"{error} Adding and deleting expenses is turned off.")
        else:
            self.__ledger = ExpenseLedger(expenses)
            if skipped_rows > 0:
                row_word = "row was" if skipped_rows == 1 else "rows were"
                problems.append(f"{skipped_rows} {row_word} skipped in expenses.csv "
                                "because of invalid data.")

        if problems:
            self.__show_status(" ".join(problems), is_error=True)

    def __fill_profile_fields(self, profile: FinancialProfile) -> None:
        """Show a profile's values in the three profile boxes.

        :param profile: The profile to display.
        """
        self.input_income.setText(f"{profile.monthly_income:.2f}")
        self.input_credit_score.setText(str(profile.credit_score))
        self.input_savings_goal.setText(f"{profile.savings_goal:.2f}")

    def __refresh_credit_check(self) -> None:
        """Show the credit score tier and tip for the saved profile."""
        if self.__profile is None:
            self.label_credit_tier.setText("Tier: not entered yet")
            self.label_credit_tip.setText(
                "Save your profile to see tips for your credit score range.")
            return

        tier_label, credit_tip = get_credit_tier(self.__profile.credit_score)
        self.label_credit_tier.setText(f"Tier: {tier_label}")
        self.label_credit_tip.setText(f"Tip: {credit_tip}")

    def __refresh_expense_table(self) -> None:
        """Fill the table with expenses in the chosen category, newest first."""
        chosen_category = self.combo_filter_category.currentText()
        category_filter = None if chosen_category == ALL_CATEGORIES else chosen_category
        self.__displayed_expenses = self.__ledger.filter_by_category(category_filter)

        self.table_expenses.setRowCount(len(self.__displayed_expenses))
        for row, expense in enumerate(self.__displayed_expenses):
            cell_texts = [expense.expense_date.isoformat(), expense.description,
                          expense.category, expense.budget_group, f"${expense.amount:,.2f}"]
            for column, cell_text in enumerate(cell_texts):
                table_item = QTableWidgetItem(cell_text)
                if column == AMOUNT_COLUMN:
                    table_item.setTextAlignment(Qt.AlignmentFlag.AlignRight
                                                | Qt.AlignmentFlag.AlignVCenter)
                self.table_expenses.setItem(row, column, table_item)

        shown_total = sum(expense.amount for expense in self.__displayed_expenses)
        expense_word = "expense" if len(self.__displayed_expenses) == 1 else "expenses"
        self.label_table_total.setText(
            f"Showing {len(self.__displayed_expenses)} {expense_word}, "
            f"total ${shown_total:,.2f}")

    def __refresh_month_choices(self) -> None:
        """Fill the report's month picker. Each item stores its (year, month)."""
        # TODO (my part): also list every month that has expenses, newest
        # first, so past months can be reported on. Keep the user's current
        # choice selected after the list is rebuilt. Hint: blockSignals(True)
        # stops the report from refreshing once per item while the list is
        # rebuilt. Right now only the current month is listed.
        if self.combo_report_month.count() == 0:
            today = date.today()
            self.combo_report_month.addItem(today.strftime("%B %Y"), (today.year, today.month))

    def __refresh_report(self) -> None:
        """Rebuild the 50/30/20 bars, money left, and tips for the chosen month."""
        if self.__profile is None:
            for target_label, spent_label, progress_bar in self.__plan_widgets.values():
                target_label.setText("$0.00")
                spent_label.setText("$0.00")
                progress_bar.setValue(0)
                progress_bar.setFormat("0%")
                progress_bar.setStyleSheet("")
            self.label_remaining.setStyleSheet("")
            self.label_remaining.setText("Save your profile to see your budget.")
            self.list_advice.clear()
            self.list_advice.addItem("Enter your income, credit score, and savings goal "
                                     "on the Financial Profile tab.")
            return

        year, month = self.combo_report_month.currentData()
        month_name = self.combo_report_month.currentText()
        report = BudgetReport(self.__profile, self.__ledger.get_expenses_in_month(year, month))

        self.group_plan.setTitle(f"50/30/20 Plan for {month_name}")
        for budget_group, (target_label, spent_label, progress_bar) in self.__plan_widgets.items():
            percent_used = report.get_percent_used(budget_group)
            target_label.setText(f"${report.get_target(budget_group):,.2f}")
            spent_label.setText(f"${report.get_spent(budget_group):,.2f}")
            progress_bar.setValue(min(round(percent_used), 100))  # The bar stops at 100.
            progress_bar.setFormat(f"{percent_used:.0f}%")  # The text shows the real percent.
            progress_bar.setStyleSheet(
                OVER_BUDGET_BAR_STYLE if report.is_over_budget(budget_group) else "")

        if report.remaining >= 0:
            self.label_remaining.setStyleSheet("")
            self.label_remaining.setText(
                f"Left to spend in {month_name}: ${report.remaining:,.2f}")
        else:
            self.label_remaining.setStyleSheet(ERROR_STYLE)
            self.label_remaining.setText(
                f"Over your income in {month_name} by ${-report.remaining:,.2f}")

        self.list_advice.clear()
        self.list_advice.addItems(report.get_tips())

    def __show_status(self, message: str, is_error: bool) -> None:
        """Show a message at the bottom of the window, red for errors, green otherwise.

        :param message: The text to show.
        :param is_error: True to style the message as an error.
        """
        self.label_status.setStyleSheet(ERROR_STYLE if is_error else SUCCESS_STYLE)
        self.label_status.setText(message)

    def __show_input_error(self, message: str, field: QWidget) -> None:
        """Show a validation error and move the cursor to the field that caused it.

        :param message: The error message.
        :param field: The input widget with the invalid value.
        """
        self.__show_status(message, is_error=True)
        field.setFocus()
        if isinstance(field, QLineEdit):
            field.selectAll()

    def __show_storage_error(self, title: str, error: BudgetStorageError) -> None:
        """Show a file error in the status line and in a pop-up box.

        :param title: The pop-up window's title.
        :param error: The storage error that was raised.
        """
        self.__show_status(str(error), is_error=True)
        QMessageBox.critical(self, title, str(error))

    def __show_unexpected_error(self, error: Exception) -> None:
        """Report an error nobody planned for, instead of letting the app crash.

        PyQt6 closes the whole app if an exception escapes a button handler.

        :param error: The unexpected exception.
        """
        self.__show_status("An unexpected error occurred. Nothing was saved.", is_error=True)
        QMessageBox.critical(self, "Unexpected Error", f"{type(error).__name__}: {error}")
