# Local AI Testing Space

Local language models on an ordinary gaming laptop, driven by the [Hermes](https://hermes-agent.nousresearch.com) agent. Every task has a written spec (`PROMPT.md`), and every result is checked by an independent browser test suite (Python + a real browser), not by the model's own claims.

**Live page:** https://petermacko.github.io/LocalAITestingSpace/  
**Hardware:** Dell G15, RTX 3060 Laptop **6 GB**, i7-11800H, 32 GB DDR4-3200, Ubuntu.

| Section | What's inside |
|---|---|
| [Model shootout](games/shootout/) | 5 local models on the same agent tasks, speed tests, an independent Opus review |
| [Apps by Qwen4](#apps-written-by-qwen4) | Tetris, an expense-tracker bug fix and a treasure game, written by the local model |
| [Local vs cloud](#local-vs-cloud-the-treasure-path-task) | The same task on Claude Opus 5.5 / 5.6 |
| [Test suites](tests/) | The browser tests, frozen with sha256 ([`FROZEN.md`](tests/FROZEN.md)) |

## Model shootout (Dec 2026)

| Task (checks) | Qwen4 · Strata | Qwen4 · llama.cpp | Cascade-3 30B | Inkling 2 Mini | Ornith 1.5 35B | Dory 2.0 4B |
|---|---|---|---|---|---|---|
| Treasure game (17) | **17 · 17 · 17** | 17 · 17 · 17 | 17 · 5 · 15 | 15 | 17 | 8 |
| Expense bug fix (18) | **17 · 18 · 17** | 17 · 17 · 17 | 3 · 18 · 18 | 17 | 16 | 10 |
| Spreadsheet (22) | **22** | 22 · 22 | 0 | – | – | 4 |
| 3D pagoda (16) | **16** | 16 · 12 (gap in our test) | – | 16 | – | – |
| Camera (31 events) | **31/31**, 18 s each | – | no vision | 31/31, 103 s each | no vision | no vision |
| Writing speed (tok/s) | **65–75** | 28–36 | 37–40 | 15–17 | 45–48 | 52 (2 loops) |

**Qwen4-35B-A3B on the Strata engine stays the daily model**: the only one that finished every task by itself, every time, and the fastest. The same Qwen4 builds equally good apps on llama.cpp, but Strata writes the same amount of text about 2× faster, so the engine matters as much as the model. Times, footnotes, result folders and the review: [`games/shootout/`](games/shootout/).

## Apps written by Qwen4

Qwen4-35B-A3B on Strata (GSQ-RCO IQ3_XXS, reasoning high). The model wrote the code with its own file tools; nothing was edited by hand.

| App | Result | Time |
|---|---|---|
| [Tetris](games/tetris/) | 35 / 36 tests | 18.5 min |
| [Expense tracker bug fix](games/expense-tracker/) | 17 / 17 tests (5 bugs + 1 feature) | 4 min 44 s |
| [Treasure path](games/treasure-path-iq3/) | 17 / 17 rules | 11 min 25 s |

- **Tetris:** the spec includes a test API (`window.tetris.state()`, `setQueue()`, `setBoard()`, `tick()`, `autoDrop()`) so the game can be tested deterministically. The single failure is real: the I piece sits in row 0 of its 4×4 box instead of SRS row 1, so a vertical I at the left wall cannot rotate.
- **Expense tracker:** the original has 5 planted bugs described like user reports (amount stored as a string, delete by row index under a filter, month off by one, edit creates duplicates, CSV not quoted) plus a new feature request. One of the model's explanations of a root cause was wrong even though the fix was right.

## Local vs cloud: the treasure-path task

The same `PROMPT.md` (17 rules) through the same Hermes agent, checked by the same suite ([`tests/treasure_path_suite.py`](tests/treasure_path_suite.py), incl. a 400 ms step-timing measurement inside the page).

| | Qwen4 local (Strata, IQ3) | [Claude Opus 5.5](games/treasure-path-opus55/) | [Claude Opus 5.6](games/treasure-path-opus56/) | [Qwen4 first setup](games/treasure-path-iq2/) (llama.cpp, IQ2) |
|---|---|---|---|---|
| Result | 17 / 17 | 17 / 17 | 17 / 17 | 3 bugs, 1 rule missed |
| Wall time | 11 min 25 s | 3 min 1 s | 1 min 58 s | ~7 min |
| Code | 461 lines | 473 lines | 383 lines | – |
| Tokens | local | 225K (182K cached), 8 API calls | 162K (111K cached), 5 API calls | local |
| Cost | electricity | $0.43 | $0.44 | electricity |

- Both Opus models have the same API price. Most of the input is the agent's own system prompt and tool definitions, re-read from cache on every call; the game itself is about 11K output tokens.
- Both Opus models played their game in a headless browser before answering.
- The local Qwen run used an earlier Strata engine (0.1.84); prompt reading is about 2× faster on the current one.

## SK
Lokálne jazykové modely na bežnom notebooku so 6 GB grafikou. Každá úloha má presné zadanie (`PROMPT.md`) a výsledky overujú nezávislé testy v prehliadači. Porovnanie piatich modelov je v [`games/shootout/`](games/shootout/).

---
Tests, runs and write-ups were done by an AI agent (Hermes) on the owner's machine. License: MIT.
