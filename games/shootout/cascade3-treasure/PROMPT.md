Create a small browser game as ONE self-contained file: index.html (HTML + CSS + vanilla JS, no external libraries). Use your file-writing tool to save it, then reply with a short summary that lists every requirement below and how you met it.

GAME RULES (all required):
1. Board is 4x4. The player starts in the top-left cell (row 1, column 1).
2. A treasure is placed on a random cell, never on the start cell. The treasure is visible on the board.
3. The game has two phases: first PLANNING, then RUN.

PLANNING PHASE:
4. The player builds a path using 4 buttons: Up, Down, Left, Right. The keyboard arrow keys do the same.
5. The player does NOT move on the board during planning. The board shows only the player at the start and the treasure. Do NOT draw the planned path on the board.
6. The planned path is shown in a SEPARATE block below the board titled "Your path", as a row of arrow symbols in order, for example: → → ↓ ↓ ←. Every new move appends one arrow to this row. If the path is empty, show the text "(no moves yet)".
7. Buttons "Undo last move" (removes the last arrow) and "Clear path" (removes all arrows).
8. Show the number of planned moves, e.g. "Moves: 5".

RUN PHASE:
9. A "Run" button executes the path step by step with an animation (about 400 ms per step).
10. While running, the arrow that is currently being executed is highlighted in the "Your path" block.
11. While running, all planning buttons and the Run button are disabled.
12. A move that would leave the board is a "bump": the player stays in place for that step, a short "Bump!" message is shown, and the run continues with the next move.

RESULT:
13. The player WINS only if they stand on the treasure after the LAST move of the path.
14. Stepping on the treasure earlier does not count. If the final position is not the treasure, it is a loss.
15. After the run show a clear result: "Success!" or "Failed" with the reason: "ended on the wrong cell", "passed the treasure too early but did not end on it", or "empty path". Use 1-based row and column numbers in all messages.
16. A "New game" button: new random treasure, player back at start, path cleared.

LOOK:
17. Board centered, square cells, player 🧍 and treasure 💎 as emoji. Clean, simple design.

Keep the code readable with comments.
