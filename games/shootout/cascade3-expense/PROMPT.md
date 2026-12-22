You are maintaining a small existing web app: index.html (a single-file expense tracker: HTML + CSS + vanilla JS, data in localStorage).

Read the file first. Then fix the bugs below and add the new feature by editing the file in place with targeted changes. Do NOT rewrite the whole file from scratch. Keep the existing element IDs, CSS classes and function names (automated tests use them, e.g. buildCSV(), #total, #filter-month, #cat-summary, .edit-btn, .delete-btn).

BUG REPORTS FROM USERS (symptoms only; find the causes yourself):
1. "When I add two or three expenses, the Total at the bottom shows 'NaN €' or a strange number. The CSV export also stopped working."
2. "I filtered the list by category and deleted one row, but a DIFFERENT expense disappeared from my data."
3. "When I choose December 2026 in the Month filter, I see my November expenses, and December shows nothing."
4. "When I edit an expense and press Save, the old row stays and a new copy is added, so I get a duplicate."
5. "When a description contains a comma or quotes (e.g. Pizza, "drinks"), the exported CSV has broken columns in Excel." The CSV must follow standard CSV quoting (fields with comma, quote or newline wrapped in double quotes, inner quotes doubled).

NEW FEATURE: monthly budgets per category
- In the "By category" section, every category row (the existing li elements, which should have data-cat="<Category>") gets a number input with class "budget-input" and attribute data-cat="<Category>" (amount in EUR; empty = no budget).
- Budgets are stored in localStorage under the key "budgets-v1" and restored after a page reload.
- When a month is selected in the Month filter: a category row that has a budget shows "<spent> / <budget>" (e.g. "35.90 € / 30.00 €"), where spent = that category's total for the visible (filtered) expenses of that month. If spent is greater than the budget, the li gets the CSS class "over-budget" and is shown in red; otherwise it must not have that class.
- When no month is selected: no row has the "over-budget" class, and the section shows the hint text "Select a month to compare with budgets".
- Changing a budget value updates the summary immediately (no reload needed).

When done, verify your changes (re-read the edited parts; test in a browser if you can), then reply with a short list: each bug -> root cause -> fix, and how the feature is implemented.
