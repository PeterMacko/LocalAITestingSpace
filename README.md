# Local AI Testing Space

Small apps and games written end to end by **Qwen4-35B-A3B running locally** on a Dell G15 laptop (RTX 3060 Laptop 6 GB, i7-11800H, 32 GB DDR4 dual channel), driven by the [Hermes](https://hermes-agent.nousresearch.com) agent.

**Live page:** https://petermacko.github.io/LocalAITestingSpace/

Each folder has the exact `PROMPT.md` the model got. The model wrote the code with its own file tools; nothing was edited by hand afterwards. Every result was checked by an independent browser test suite (Python + a real browser), not by the model's own claims.

| App | Setup | Result | Time |
|---|---|---|---|
| [Tetris](games/tetris/) | Strata, GSQ-RCO IQ3_XXS, reasoning high | 35 / 36 tests | 18.5 min |
| [Expense tracker bug fix](games/expense-tracker/) | same | 17 / 17 tests (5 bugs + 1 feature) | 4 min 44 s |
| [Treasure path](games/treasure-path-iq3/) | same | 17 / 17 rules | 11 min 25 s |
| [Treasure path](games/treasure-path-opus56/) | **Cloud:** Claude Opus 5.6 via Hermes | 17 / 17 rules | 1 min 58 s, $0.44 |
| [Treasure path](games/treasure-path-opus55/) | **Cloud:** Claude Opus 5.5 via Hermes | 17 / 17 rules | 3 min 1 s, $0.43 |
| [Treasure path](games/treasure-path-iq2/) | llama.cpp, UD-IQ2_XXS, 16 GB RAM | 3 bugs, 1 rule missed | ~7 min |

## Model shootout (22 Dec 2026)
Qwen4-35B-A3B vs Inkling 2 Mini vs Ornith 1.5 35B-A3B vs Nemotron Cascade-3 30B-A3B on the same laptop, same agent, same tasks (treasure game, expense bug fix, formula spreadsheet, 3D voxel viewer, camera footage), all scored by the browser suites in [`tests/`](tests/). Qwen4 on Strata won clearly. Full tables, code and an independent review by Claude Opus 5.6: [`games/shootout/`](games/shootout/).

## Local vs cloud: the treasure-path task
The same `PROMPT.md` (17 rules) through the same Hermes agent, checked by the same independent browser suite ([`tests/treasure_path_suite.py`](tests/treasure_path_suite.py): 17 checks incl. a 400 ms step-timing measurement inside the page; validated to pass the IQ3 reference and to fail an earlier buggy build).

| | Qwen4-35B-A3B local (Strata, IQ3, high) | Claude Opus 5.5 | Claude Opus 5.6 |
|---|---|---|---|
| Tests | 17 / 17 | 17 / 17 | 17 / 17 |
| Wall time | 11 min 25 s | 3 min 1 s | 1 min 58 s |
| Code | 461 lines | 473 lines | 383 lines |
| Tokens | – (local) | 225K (182K cached reads, 11.9K output), 8 API calls | 162K (111K cached reads, 11.1K output), 5 API calls |
| Cost | electricity only | $0.43 | $0.44 |

- Both Opus models have the same API price ($4 / $20 per million input / output tokens, $0.20 cached reads). Most of the input is the agent's own system prompt and tool definitions, re-read from cache on every call; the game itself is about 11K output tokens.
- Both models played their game in a headless browser before answering. Opus 5.5 needed more API calls for it (8 vs 5). Opus 5.6 drew the player and treasure as layers that glide between cells with a CSS animation and documented edge cases (bump on the last move while on the treasure, key repeat).
- The local Qwen run was done on an earlier Strata engine (0.1.84); prompt reading is about 2× faster on the current engine.

## Notes on the tests
- **Tetris** – the spec includes a test API (`window.tetris.state()`, `setQueue()`, `setBoard()`, `tick()`, `autoDrop()`) so the game can be tested deterministically. The single failure is real: the I piece sits in row 0 of its 4×4 box instead of SRS row 1, so a vertical I at the left wall needs a 3-column kick and cannot rotate.
- **Expense tracker** – the original has 5 planted bugs described like user reports (amount stored as a string, delete by row index under a filter, month off by one, edit creates duplicates, CSV not quoted) plus a new feature request. The model fixed them with targeted edits; one of its explanations of a root cause was wrong even though the fix was right.
- **Treasure path** – the same prompt run on the first setup (2-bit model), on the final one (3-bit model on the Strata engine) and on two cloud models for comparison.

## SK
Hry a aplikácie, ktoré napísal lokálny model Qwen4 na notebooku so 6 GB grafikou. V každom priečinku je presné zadanie (`PROMPT.md`). Výsledky overili nezávislé testy v prehliadači.

License: MIT