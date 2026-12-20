# Local AI Testing Space

Small apps and games written end to end by **Qwen4-35B-A3B running locally** on a Dell G15 laptop (RTX 3060 Laptop 6 GB, i7-11800H, 32 GB DDR4 dual channel), driven by the [Hermes](https://hermes-agent.nousresearch.com) agent.

**Live page:** https://petermacko.github.io/LocalAITestingSpace/

Each folder has the exact `PROMPT.md` the model got. The model wrote the code with its own file tools; nothing was edited by hand afterwards. Every result was checked by an independent browser test suite (Python + a real browser), not by the model's own claims.

| App | Setup | Result | Time |
|---|---|---|---|
| [Tetris](games/tetris/) | Strata, GSQ-RCO IQ3_XXS, reasoning high | 35 / 36 tests | 18.5 min |
| [Expense tracker bug fix](games/expense-tracker/) | same | 17 / 17 tests (5 bugs + 1 feature) | 4 min 44 s |
| [Treasure path](games/treasure-path-iq3/) | same | 17 / 17 rules | 11 min 25 s |
| [Treasure path](games/treasure-path-iq2/) | llama.cpp, UD-IQ2_XXS, 16 GB RAM | 3 bugs, 1 rule missed | ~7 min |

## Notes on the tests
- **Tetris** – the spec includes a test API (`window.tetris.state()`, `setQueue()`, `setBoard()`, `tick()`, `autoDrop()`) so the game can be tested deterministically. The single failure is real: the I piece sits in row 0 of its 4×4 box instead of SRS row 1, so a vertical I at the left wall needs a 3-column kick and cannot rotate.
- **Expense tracker** – the original has 5 planted bugs described like user reports (amount stored as a string, delete by row index under a filter, month off by one, edit creates duplicates, CSV not quoted) plus a new feature request. The model fixed them with targeted edits; one of its explanations of a root cause was wrong even though the fix was right.
- **Treasure path** – the same prompt run on the first setup (2-bit model) and on the final one (3-bit model on the Strata engine).

## SK
Hry a aplikácie, ktoré napísal lokálny model Qwen4 na notebooku so 6 GB grafikou. V každom priečinku je presné zadanie (`PROMPT.md`). Výsledky overili nezávislé testy v prehliadači.

License: MIT
