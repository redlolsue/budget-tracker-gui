"""Controller that connects the Qt Designer window to the budget logic."""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from datetime import date

from PyQt6.QtWidgets import QLabel, QMainWindow, QMessageBox, QProgressBar, QTableWidgetItem

from budget_advisor import BudgetReport, get_credit_tier
from budget_errors import BudgetStorageError, InvalidInputError
from budget_gui import Ui_MainWindow
from budget_storage import BudgetStorage
from finance_models import (ALL_CATEGORIES, CATEGORY_GROUPS, NEED, SAVINGS_DEBT, WANT, Expense,
                            ExpenseLedger, FinancialProfile)
from input_validator import (parse_credit_score, parse_expense_date, parse_money_amount,
                             parse_savings_goal, validate_category, validate_description)

GREEN_TEXT = "color: green; font-weight: bold;"
RED_TEXT = "color: red; font-weight: bold;"
RED_BAR = "QProgressBar::chunk { background-color: red; }"


class BudgetController(QMainWindow, Ui_MainWindow):
    """The main window with the profile, expenses, and budget report tabs."""

    def __init__(self, data_folder: str) -> None:
        """Set up the window, connect the buttons, and load saved data.

        :param data_folder: The folder where profile.csv and expenses.csv are kept.
        """
        super().__init__()
        self.setupUi(self)

        self.__storage = BudgetStorage(data_folder)
        self.__ledger = ExpenseLedger()
        self.__profile = None
        self.__displayed_expenses = []

        self.combo_category.addItems(list(CATEGORY_GROUPS))
        self.combo_filter_category.addItem(ALL_CATEGORIES)
        self.combo_filter_category.addItems(list(CATEGORY_GROUPS))

        self.button_save_profile.clicked.connect(self.save_profile)
        self.button_add_expense.clicked.connect(self.add_expense)
        self.button_delete_expense.clicked.connect(self.delete_selected_expense)
        self.combo_filter_category.currentIndexChanged.connect(self.__refresh_expense_table)
        self.combo_report_month.currentIndexChanged.connect(self.__refresh_report)

        self.input_income.returnPressed.connect(self.button_save_profile.click)
        self.input_credit_score.returnPressed.connect(self.button_save_profile.click)
        self.input_savings_goal.returnPressed.connect(self.button_save_profile.click)
        self.input_expense_date.returnPressed.connect(self.button_add_expense.click)
        self.input_description.returnPressed.connect(self.button_add_expense.click)
        self.input_amount.returnPressed.connect(self.button_add_expense.click)

        self.__load_saved_data()
        self.__refresh_month_choices()
        self.__refresh_credit_check()
        self.__refresh_expense_table()
        self.__refresh_report()

    def save_profile(self) -> None:
        """Check the three profile boxes, save them to profile.csv, and update the report."""
        current_field = self.input_income
        try:
            monthly_income = parse_money_amount(self.input_income.text(), "Monthly income")
            current_field = self.input_credit_score
            credit_score = parse_credit_score(self.input_credit_score.text())
            current_field = self.input_savings_goal
            savings_goal = parse_savings_goal(self.input_savings_goal.text(), monthly_income)

            profile = FinancialProfile(monthly_income, credit_score, savings_goal)
            self.__storage.save_profile(profile)
        except InvalidInputError as error:
            self.__show_message(str(error), True)
            current_field.setFocus()
            return
        except BudgetStorageError as error:
            self.__show_file_error("Could Not Save Profile", error)
            return
        except Exception as error:
            self.__show_unexpected_error(error)
            return

        self.__profile = profile
        self.__fill_profile_fields(profile)
        self.__refresh_credit_check()
        self.__refresh_report()
        self.__show_message("Profile saved.", False)

    def add_expense(self) -> None:
        """Check the expense boxes, save the expense to expenses.csv, and update the tabs."""
        current_field = self.input_expense_date
        try:
            expense_date = parse_expense_date(self.input_expense_date.text())
            current_field = self.input_description
            description = validate_description(self.input_description.text())
            current_field = self.input_amount
            amount = parse_money_amount(self.input_amount.text(), "Amount")
            category = validate_category(self.combo_category.currentText())

            expense = Expense(expense_date, description, category, amount)
            self.__storage.append_expense(expense)
        except InvalidInputError as error:
            self.__show_message(str(error), True)
            current_field.setFocus()
            return
        except BudgetStorageError as error:
            self.__show_file_error("Could Not Save Expense", error)
            return
        except Exception as error:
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
        self.__show_message(f"Added {description} (${amount:,.2f}) on "
                            f"{expense_date.strftime('%Y-%m-%d')}.", False)

    def delete_selected_expense(self) -> None:
        """Delete the expense selected in the table (not built yet)."""
        # TODO (my part): build Delete Selected.
        #   1. Get the selected row from self.table_expenses. If nothing is
        #      selected, show an error message and stop.
        #   2. self.__displayed_expenses[row] is the Expense in that row.
        #   3. Ask "Are you sure?" with QMessageBox.question (Yes/No, default No).
        #   4. Add a remove(expense) method to ExpenseLedger, and a
        #      save_all_expenses(expenses) method to BudgetStorage that rewrites
        #      expenses.csv with every expense that is left.
        #   5. Refresh the table and the report, and show a success message.
        self.__show_message("Delete Selected is not built yet.", True)

    def __load_saved_data(self) -> None:
        """Load the profile and expenses, and show any problems at the bottom of the window."""
        problems = []

        try:
            self.__profile = self.__storage.load_profile()
        except BudgetStorageError as error:
            problems.append(str(error))
        if self.__profile is not None:
            self.__fill_profile_fields(self.__profile)

        try:
            expenses, skipped_rows = self.__storage.load_expenses()
            for expense in expenses:
                self.__ledger.add(expense)
            if skipped_rows > 0:
                problems.append(f"{skipped_rows} row(s) in expenses.csv were skipped because of bad data.")
        except BudgetStorageError as error:
            self.button_add_expense.setEnabled(False)
            self.button_delete_expense.setEnabled(False)
            problems.append(f"{error} Adding expenses is turned off.")

        if len(problems) > 0:
            self.__show_message(" ".join(problems), True)

    def __fill_profile_fields(self, profile: FinancialProfile) -> None:
        """Show a profile's values in the three profile boxes.

        :param profile: The profile to show.
        """
        self.input_income.setText(f"{profile.monthly_income:.2f}")
        self.input_credit_score.setText(str(profile.credit_score))
        self.input_savings_goal.setText(f"{profile.savings_goal:.2f}")

    def __refresh_credit_check(self) -> None:
        """Show the credit score tier and tip for the saved profile."""
        if self.__profile is None:
            self.label_credit_tier.setText("Tier: not entered yet")
            self.label_credit_tip.setText("Save your profile to see tips for your credit score range.")
            return

        tier, tip = get_credit_tier(self.__profile.credit_score)
        self.label_credit_tier.setText(f"Tier: {tier}")
        self.label_credit_tip.setText(f"Tip: {tip}")

    def __refresh_expense_table(self) -> None:
        """Fill the table with the expenses in the chosen category."""
        chosen_category = self.combo_filter_category.currentText()
        self.__displayed_expenses = self.__ledger.filter_by_category(chosen_category)

        self.table_expenses.setRowCount(len(self.__displayed_expenses))
        total = 0.0
        for row in range(len(self.__displayed_expenses)):
            expense = self.__displayed_expenses[row]
            self.table_expenses.setItem(row, 0, QTableWidgetItem(expense.expense_date.strftime("%Y-%m-%d")))
            self.table_expenses.setItem(row, 1, QTableWidgetItem(expense.description))
            self.table_expenses.setItem(row, 2, QTableWidgetItem(expense.category))
            self.table_expenses.setItem(row, 3, QTableWidgetItem(expense.budget_group))
            self.table_expenses.setItem(row, 4, QTableWidgetItem(f"${expense.amount:,.2f}"))
            total += expense.amount

        self.table_expenses.resizeColumnsToContents()
        self.label_table_total.setText(f"Showing {len(self.__displayed_expenses)} expense(s), "
                                       f"total ${total:,.2f}")

    def __refresh_month_choices(self) -> None:
        """Fill the report's month list. Each item stores [year, month]."""
        # TODO (my part): also list every month that has expenses, so past
        # months can be reported on, and keep the user's choice selected after
        # the list is rebuilt. Right now only the current month is listed.
        if self.combo_report_month.count() == 0:
            today = date.today()
            self.combo_report_month.addItem(today.strftime("%B %Y"), [today.year, today.month])

    def __refresh_report(self) -> None:
        """Update the 50/30/20 bars, money left, and tips for the chosen month."""
        if self.__profile is None:
            self.__clear_report()
            return

        month_data = self.combo_report_month.currentData()
        if month_data is None:
            return
        year = month_data[0]
        month = month_data[1]
        month_name = self.combo_report_month.currentText()
        report = BudgetReport(self.__profile, self.__ledger.get_expenses_in_month(year, month))

        self.group_plan.setTitle(f"50/30/20 Plan for {month_name}")
        self.__show_group(report, NEED, self.label_needs_target, self.label_needs_spent, self.bar_needs)
        self.__show_group(report, WANT, self.label_wants_target, self.label_wants_spent, self.bar_wants)
        self.__show_group(report, SAVINGS_DEBT, self.label_savings_target, self.label_savings_spent,
                          self.bar_savings)

        remaining = report.get_remaining()
        if remaining >= 0:
            self.label_remaining.setStyleSheet("")
            self.label_remaining.setText(f"Left to spend in {month_name}: ${remaining:,.2f}")
        else:
            self.label_remaining.setStyleSheet(RED_TEXT)
            self.label_remaining.setText(f"Over your income in {month_name} by ${-remaining:,.2f}")

        self.list_advice.clear()
        self.list_advice.addItems(report.get_tips())

    def __show_group(self, report: BudgetReport, budget_group: str, target_label: QLabel,
                     spent_label: QLabel, bar: QProgressBar) -> None:
        """Show one budget group's target, amount spent, and bar.

        :param report: The report for the chosen month.
        :param budget_group: NEED, WANT, or SAVINGS_DEBT.
        :param target_label: The label for the target amount.
        :param spent_label: The label for the amount spent.
        :param bar: The group's progress bar.
        """
        percent_used = report.get_percent_used(budget_group)
        target_label.setText(f"${report.get_target(budget_group):,.2f}")
        spent_label.setText(f"${report.get_spent(budget_group):,.2f}")

        if percent_used > 100:
            bar.setValue(100)
        else:
            bar.setValue(int(percent_used))
        bar.setFormat(f"{percent_used:.0f}%")

        if report.is_over_budget(budget_group):
            bar.setStyleSheet(RED_BAR)
        else:
            bar.setStyleSheet("")

    def __clear_report(self) -> None:
        """Show an empty report until a profile has been saved."""
        for label in [self.label_needs_target, self.label_needs_spent, self.label_wants_target,
                      self.label_wants_spent, self.label_savings_target, self.label_savings_spent]:
            label.setText("$0.00")
        for bar in [self.bar_needs, self.bar_wants, self.bar_savings]:
            bar.setValue(0)
            bar.setFormat("0%")
            bar.setStyleSheet("")

        self.label_remaining.setStyleSheet("")
        self.label_remaining.setText("Save your profile to see your budget.")
        self.list_advice.clear()
        self.list_advice.addItem("Enter your income, credit score, and savings goal "
                                 "on the Financial Profile tab.")

    def __show_message(self, message: str, is_error: bool) -> None:
        """Show a message at the bottom of the window, red for errors and green otherwise.

        :param message: The text to show.
        :param is_error: True if the message is an error.
        """
        if is_error:
            self.label_status.setStyleSheet(RED_TEXT)
        else:
            self.label_status.setStyleSheet(GREEN_TEXT)
        self.label_status.setText(message)

    def __show_file_error(self, title: str, error: BudgetStorageError) -> None:
        """Show a file error at the bottom of the window and in a pop-up.

        :param title: The pop-up's title.
        :param error: The file error.
        """
        self.__show_message(str(error), True)
        QMessageBox.critical(self, title, str(error))

    def __show_unexpected_error(self, error: Exception) -> None:
        """Show an error nobody planned for, so the app does not crash.

        :param error: The error that happened.
        """
        self.__show_message("Something went wrong. Nothing was saved.", True)
        QMessageBox.critical(self, "Unexpected Error", str(error))
