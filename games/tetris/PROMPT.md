Create a Tetris game as ONE self-contained file: index.html (HTML + CSS + vanilla JS, no external libraries). Use your file-writing tool to save it. Test it, then reply with a short summary of how each requirement is met.

GAME RULES (all required):
1. Board: 10 columns x 20 rows. Row 0 is the top, column 0 is the left.
2. The 7 tetrominoes I, O, T, S, Z, J, L, each with its own color. Pieces come from a "7-bag" randomizer: every group of 7 consecutive pieces contains each type exactly once (shuffled).
3. Spawn: a new piece appears with its cells in rows 0-1 (the I piece: horizontal, in row 0). Columns: I in columns 3-6, O in columns 4-5, the other pieces (3 cells wide) in columns 3-5. Spawn orientations: T has its single cell on top (cells (0,4),(1,3),(1,4),(1,5)); S = (0,4),(0,5),(1,3),(1,4); Z = (0,3),(0,4),(1,4),(1,5); J = (0,3),(1,3),(1,4),(1,5); L = (0,5),(1,3),(1,4),(1,5).
4. Controls (keydown, use event.key): ArrowLeft / ArrowRight move by one column; ArrowDown = soft drop by one row; ArrowUp or "x" = rotate clockwise; "z" = rotate counter-clockwise; Space (" ") = hard drop; "p" = pause / resume; "r" = restart.
5. Rotation: pieces rotate inside their bounding box (3x3, the I piece 4x4, like standard SRS); O does not rotate. Four clockwise rotations return the piece to the original cells. If the rotated position collides with a wall or blocks, try shifting it horizontally by 0, -1, +1, -2, +2 columns (in this order) and use the first position that fits; if none fits, the rotation does not happen. A piece may never leave the board or overlap locked blocks.
6. Gravity: the piece falls one row automatically every 800 ms at level 1; each level is faster (interval = max(100, 800 - (level-1)*70) ms).
7. Locking: when gravity or a soft drop tries to move the piece down and it cannot move, the piece locks immediately. Hard drop moves the piece to the lowest possible position and locks it immediately.
8. Lines: full rows are removed and the rows above move down. Score for lines cleared at once: 1 = 100, 2 = 300, 3 = 500, 4 = 800, multiplied by the current level (the level before the clear). Soft drop gives +1 point per row actually moved, hard drop +2 points per row moved.
9. Level = 1 + floor(total lines / 10).
10. After locking, the next piece spawns. If a newly spawned piece overlaps locked blocks, the game is over: show the text "Game Over" and stop the game until restart.
11. Pause ("p"): while paused, gravity stops and movement keys are ignored; show the text "Paused". Press "p" again to resume.
12. Restart ("r"): empty board, score 0, lines 0, level 1, new 7-bag, not paused, not game over.
13. UI: the board drawn on a canvas or as a DOM grid; show score in an element with id "score", lines in id "lines", level in id "level", a preview of the next piece in id "next", and status messages ("Paused", "Game Over") in id "message". Show a short controls help. Nice clean look, board centered.

TEST API (required, automated tests use it): expose window.tetris with these methods:
- state() -> { board: array of 20 strings of 10 chars ('.' = empty, otherwise the letter of the locked piece type), piece: { type, cells: [[row, col], ...4 items] } (the falling piece, absolute board coordinates), next: the type of the next piece, score, lines, level, paused, gameOver }
- autoDrop(on): turn automatic gravity on (true) or off (false). Default on.
- tick(): perform exactly one gravity step (move the piece down one row, or lock it if it cannot move), regardless of the timer. Does nothing while paused or game over.
- setBoard(rows): replace the locked blocks with 20 strings of 10 chars ('.' = empty, any other char = filled). The falling piece is not changed.
- setQueue(types): e.g. setQueue(["I","O"]): discard the falling piece and spawn "I" right now at its spawn position; the following pieces are taken from the list ("O" next), and after the list is used up the 7-bag randomizer continues.

Keep the code readable with comments.
