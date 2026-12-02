# Budget & Credit Tracker (Project 2)

A PyQt6 desktop app for planning a monthly budget. You save your take-home
income, credit score, and savings goal, log every expense, and the app compares
the month against the 50/30/20 rule (50% needs, 30% wants, 20% savings and
debt). Everything is saved to CSV files, so your history is still there next time.

It tracks spending over time instead of doing one-off math, so it is not a
calculator.

**Status: in progress.** The base app works; the features under
"Still to build" are not done yet.

## Working now

**Financial Profile tab**
- Enter monthly take-home income, credit score, and monthly savings goal.
  Saved to `profile.csv` and filled back in when the app starts.
- Shows your credit tier (Poor 300-579, Fair 580-669, Good 670-739,
  Very Good 740-799, Exceptional 800-850) and a tip for that tier.

**Expenses tab**
- Add an expense with a date (blank means today), description, category, and
  amount. Saved to `expenses.csv`.
- Each category belongs to a 50/30/20 group: Housing, Groceries,
  Transportation, and Utilities are Needs; Dining Out, Entertainment, and
  Shopping are Wants; Savings and Debt Payment are Savings/Debt.
- The table lists expenses in the order they were added, with the count and total.

**Budget Report tab (current month)**
- Target, amount spent, and a progress bar for each group. Needs and Wants
  bars turn red when they go over their target.
- Money left to spend this month (shown in red if you spent more than your income).
- Credit score tip.

Pressing Enter in any text box clicks that form's button.

## Still to build

| Feature | Where |
| --- | --- |
| "Show category" filter on the Expenses tab | `filter_by_category` in `finance_models.py` |
| Delete Selected button, with confirmation | `delete_selected_expense` in `budget_controller.py`, plus new methods in `budget_storage.py` and `finance_models.py` |
| Month picker on the report: list past months, not just this one | `__refresh_month_choices` in `budget_controller.py` |
| Spending and savings tips (over budget, biggest want, savings goal progress) | `get_tips` in `budget_advisor.py` |
| Reject expense dates in the future or before 2000 | `parse_expense_date` in `input_validator.py` |

Each spot is marked with a `TODO (my part)` comment that describes what it needs to do.

## Running the app

Requires Python 3.10 or newer.

```
pip install -r requirements.txt
python main.py
```

`profile.csv` and `expenses.csv` are created next to `main.py` the first time
you save.

## Project files

| File | Role |
| --- | --- |
| `main.py` | Entry point: creates the `QApplication` and shows the window |
| `budget_gui.ui` | The window layout, made in Qt Designer |
| `budget_gui.py` | Python code generated from `budget_gui.ui` by `pyuic6` (do not edit by hand) |
| `budget_controller.py` | Controller: connects buttons and inputs to the logic, updates the three tabs |
| `finance_models.py` | `FinancialProfile`, `Expense`, and `ExpenseLedger` classes, plus the category list |
| `budget_advisor.py` | `BudgetReport` (50/30/20 math and tips) and credit tiers |
| `budget_storage.py` | `BudgetStorage` class that reads and writes the two CSV files |
| `input_validator.py` | Validation for every value typed on the keyboard |
| `budget_errors.py` | Custom exceptions: `BudgetError`, `InvalidInputError`, `BudgetStorageError` |

After changing the layout in Qt Designer, regenerate the Python file:

```
pyuic6 budget_gui.ui -o budget_gui.py
```

## Input validation (so far)

| Field | Rule | Example error |
| --- | --- | --- |
| Income, savings goal, amount | Number more than $0 and at most $1,000,000, at most 2 decimals. A leading `$` and commas are allowed | "Amount must be a number, like 45.99." |
| Savings goal | Cannot be more than monthly income | "Savings goal ($5,000.00) cannot be more than your monthly income ($3,200.00)." |
| Credit score | Whole number from 300 to 850 | "Credit score must be between 300 and 850." |
| Date | Real date in YYYY-MM-DD; blank means today (range checks still to build) | "Date must be a real date in YYYY-MM-DD format, like 2026-12-02." |
| Description | Not blank, at most 50 characters, has a letter or number | "Description is required." |

Errors appear in red at the bottom of the window, and the cursor moves to the
box that needs fixing.

## Error handling

- **Saving fails** (for example a CSV file is open in Excel): nothing changes
  in the app, and a message asks you to close the file and try again.
- **Bad rows in `expenses.csv`** (from hand edits): those rows are skipped and
  the app says how many.
- **Bad `profile.csv`**: the app asks you to re-enter your profile.
- **`expenses.csv` cannot be read at all**: adding expenses is turned off, so
  the file is not overwritten.
- **Anything unexpected** while saving is caught and shown in a message box
  instead of crashing the app.

## Data format

```
profile.csv
monthly_income,credit_score,savings_goal
3200.00,690,400.00

expenses.csv
date,description,category,amount
2026-12-01,Rent,Housing,1150.00
```

## Disclaimer

Tips are general budgeting information, not professional financial advice.

## AI disclosure

The project idea came from a brainstorming chat with Gemini (Google AI). The
base code was drafted with Claude, an AI assistant from Anthropic. Files that
include AI-assisted code are marked with a comment at the top. The features
listed under "Still to build" are mine to write.
