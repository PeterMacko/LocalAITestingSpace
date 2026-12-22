# Model shootout on a 6 GB laptop GPU (22 Dec 2026)

Four local models in the 30–35B MoE class, the same tasks, the same agent (Hermes), the same hardware, and the same independent browser test suites.

**Hardware:** Dell G15 laptop, RTX 3060 Laptop **6 GB**, i7-11800H, 32 GB DDR4-3200 dual channel, Ubuntu.
**Agent:** Hermes, one prompt per task (`PROMPT.md` in each folder), full file and browser tools, no human help. Time limit 45–60 min per task.
**Scoring:** our own test suites in [`../../tests/`](../../tests/) drive a real browser against the file the model left on disk. Treasure, expense and spreadsheet suites pass a reference solution and fail deliberately broken versions; the 3D suite was only checked against a reference (no broken version yet). The models' own "all tests pass" claims are ignored.

**Read the [independent review by Claude Opus 5.6](OPUS_REVIEW.md) before drawing conclusions** – it lists the weaknesses of this comparison.

## The models

| Model | Engine | Quant / file | Context that fits | VRAM / RAM |
|---|---|---|---|---|
| **Qwen4-35B-A3B** (current production) | Strata 0.2.37, engine 0.1.89 (`STRATA_PREFILL_LAYER_MAJOR=0`) | GSQ-RCO IQ3_XXS + Q6_K_XL engram | 128K | 5.2 GB / ~17.7 GB |
| **Inkling 2 Mini** (Thinking Machines) | Strata, inkling engine 0.1.83 | SQ-15 (14.35 GB), vision on CPU | 128K | 4.6 GB / ~14.6 GB |
| **Ornith 1.5 35B-A3B** (Qwen3.6 fine-tune) | Strata, generic engine 0.1.84 | Q4_K_M (21.7 GB) | **64K** (128K does not fit, needs 5.8 GB of KV on the GPU) | 5.1 GB / ~20 GB |
| **Nemotron-Labs Cascade-3 30B-A3B** (NVIDIA) | llama.cpp b13559 | Patriot IQ4_NL (18.9 GB) | 128K | 5.2 GB / ~19 GB |

## Speed (tok/s, reasoning off)

| | Qwen4 | Inkling 2 Mini | Ornith 1.5 | Cascade-3 |
|---|---|---|---|---|
| Writing (code / Slovak prose) | **65–72 / 70–75** | 15–17 / 16–17 | 45–48 / 45 | 37 / 40 |
| Reading a 9K prompt | **~1,950** | 156 | 160 | 600 |
| Reading a 47K prompt (time to first token) | **1,814 (26 s)** | 150 (315 s) | 182 (260 s) | 547 (84 s) |
| Writing at ~47K context | **55** | 8.2 | 13.5 | 35 |
| Repeated prompt (conversation cache) | 0.15 s | 0.4 s | **no reuse** (re-read in 58 s) | 0.13 s |

## Tasks

| Task (checks) | Qwen4 | Inkling 2 Mini | Ornith 1.5 | Cascade-3 |
|---|---|---|---|---|
| Hard reasoning probe (28 = 14 × 2, reasoning high) | 26–28/28 | 13/14 (1 run) | **28/28** | **28/28** |
| Treasure path game (17) | [**17/17, 7.6 min**](qwen4-treasure/) | [15/17\*, limit 60 min](inkling-treasure/) | [17/17, 21.5 min](ornith-treasure/) | [17/17, limit 45 min](cascade3-treasure/) |
| Expense tracker bug fix + feature (17) | [**17/17, 3.0 min**](qwen4-expense/) | [17/17, 26 min](inkling-expense/) | [15/17\*\*, limit 45 min](ornith-expense/) | [**3/17**\*\*\*, limit 45 min](cascade3-expense/) |
| Mini spreadsheet with formulas, cycles, errors (22) | [**22/22, 7.2 min**](qwen4-sheet/) | – | – | – |
| 3D voxel pagoda (16) | [**16/16, 20.4 min**](qwen4-pagoda/) | [16/16, limit 60 min](inkling-pagoda/) | – | – |
| Camera: 12 car-gate events, did a car leave/arrive? | **12/12, 18 s each** | 12/12, 102 s each | no vision | no vision |

"Limit" = the agent was still testing when its time ran out; the score is for the file it had written by then. "–" = not run (too slow on this machine to be worth it). Every task is a **single run**, so differences of 1–2 checks are noise.

\* Both failures come from one design choice: the player jumps back to the start 250 ms after the run. Steps, bumps and results are correct, and the prompt doesn't say where the player must stay; arguably 17/17.  
\*\* One real defect (budget inputs disappear when no month is selected) counted twice; 16/17 is fairer.  
\*\*\* The file is identical to the buggy original, which already scores 3 – i.e. zero progress.

**Test changes after seeing results:** three suite checks were loosened after first runs because they rejected behaviour the prompt allows (spreadsheet cells editable on click, a perspective 3D camera, row/column labels around the board). This raised Qwen sheet 20→22, Qwen pagoda 15→16 and Cascade treasure 16→17. Known lenient spots: the expense suite's `no_js_errors` check cannot fail (reloads clear the recorder), and a budget of 0 is not tested.

## What we learned
- **Qwen4 on Strata stays.** It was the only model that finished every task on its own, and on finished runs it was about 3× (treasure) to 9× (expense) faster than the best alternative, with task scores as good or better. On the reasoning probe it is a tie (Ornith and Cascade 28/28, Qwen 26–28).
- **Much of Qwen's speed lead is the engine, not the model.** On llama.cpp Qwen4 writes ~36 tok/s and reads ~476 tok/s – about the same as Cascade-3 on llama.cpp. Strata is what makes the difference on this card.
- **Inkling 2 Mini is accurate but slow here.** Expense, 3D and camera were fully correct and its treasure misses were a design choice, but at 15 tok/s writing and 150 tok/s reading every agent task takes 25–60 minutes.
- **Ornith 1.5 reasons well (28/28)** but on this machine only fits 64K, and with an agent every long turn re-reads the whole conversation (about 6 minutes per turn at 50K tokens).
- **Cascade-3 reasons well (28/28) but overthinks:** its first agent turn alone was 32K tokens of thinking, it spent a whole 45-minute bug-fix run debugging a home-made browser script instead of the app, and its Slovak drifts into Czech and English.
- Big claims from videos and model cards did not carry over to a 6 GB card. Engine support (Strata vs llama.cpp) and conversation-cache reuse mattered more than the model's headline benchmarks.
- **Camera:** both vision models got 12/12 on one day of 12 events, labelled by an AI reviewer. That shows both can do the job, not that they are equal.

## Next tests (from the review)
1. Three runs each of treasure and expense for Qwen and Cascade-3, with equal limits and logged sampling.
2. Qwen4 on llama.cpp for the same tasks, to separate model from engine.
3. Spreadsheet for Cascade-3.
4. Repair the lenient checks, add a broken 3D version, then freeze the suites before any run.
5. A harder camera set: several days, rain, two cars moving.