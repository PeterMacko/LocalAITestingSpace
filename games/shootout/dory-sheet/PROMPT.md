Create a mini spreadsheet as ONE self-contained file: index.html (HTML + CSS + vanilla JS, no external libraries). Use your file-writing tool to save it. Test it, then reply with a short summary of how each requirement is met.

GRID
1. 8 columns A-H and 12 rows 1-12 (96 cells). Column letters are shown above the grid, row numbers on the left.
2. Each cell can be edited by clicking it and typing. When a cell is being edited it shows its raw content (e.g. "=A1+1"); otherwise it shows the computed value. Enter or leaving the cell commits the edit.

VALUES
3. Empty raw content -> empty value "". A raw content that is a plain number (e.g. "3", "-2.5", "0.75") is a number. Any other raw content that does not start with "=" is text and is shown as typed.
4. Number display: integers without decimals ("14", not "14.0"); other numbers rounded to at most 10 decimal places with trailing zeros removed (1/3 -> "0.3333333333", 0.1+0.2 -> "0.3").

FORMULAS (raw content starting with "=")
5. Supported: number literals, cell references A1..H12 (case-insensitive, "a1" = "A1"), parentheses, binary + - * / with normal precedence (* and / before + and -, left to right), and unary minus (e.g. "=-A1*2", "=2*-3").
6. Functions (case-insensitive names): SUM, AVG, MIN, MAX. Arguments are separated by commas; each argument is a range (e.g. A1:B3, any corner order) or an expression. In functions, text cells and empty cells inside a RANGE are ignored. SUM of nothing = 0, MIN/MAX of nothing = 0, AVG of nothing = "#DIV/0!".
7. In plain arithmetic (outside function ranges) an empty cell counts as 0 and a text cell gives "#VALUE!".

ERRORS (shown as the cell's value)
8. Division by zero -> "#DIV/0!".
9. Bad syntax (e.g. "=1+", "=SUM(A1", "=FOO(1)") or a reference outside the grid (e.g. I1, A13, A0) -> "#ERROR!".
10. Circular references: every cell that is part of a cycle (e.g. A1 "=A1", or A1 "=B1" with B1 "=A1") shows "#CYCLE!", and so does every cell whose formula depends on a cell in a cycle.
11. Error propagation: a formula that uses a cell holding an error (also inside a function range) shows that same error. If several errors are involved, show the first one in left-to-right evaluation order.

BEHAVIOUR
12. Changing any cell immediately recomputes every cell that depends on it, directly or indirectly. Removing a cycle (editing one of its cells) makes all affected cells compute normally again.
13. The raw contents are saved in localStorage under the key "sheet-v1" and restored after a page reload.

TEST API (required, used by automated tests)
14. window.sheet = { set(ref, raw), get(ref), raw(ref), clear() }:
    - set("B2", "=A1*2") sets the raw content of a cell exactly as if the user typed it, and recomputes;
    - get("B2") returns the displayed value as a STRING ("" for empty, "14", "0.3333333333", "hello", "#DIV/0!", ...);
    - raw("B2") returns the raw content string;
    - clear() empties all cells (and the saved data).
    References in the API are case-insensitive.

Keep the code readable with comments.
