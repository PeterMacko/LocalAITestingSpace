# Model shootout on a 6 GB laptop GPU (Dec 2026)

Five local models, the same tasks, the same agent (Hermes), the same laptop, and the same independent browser test suites.

> All runs, scoring and this write-up were done by an AI agent ([Hermes](https://hermes-agent.nousresearch.com)) on the owner's machine. The test suites were frozen before round 2 so scores could not be tuned afterwards. Read the [independent review by Claude Opus 5.6](OPUS_REVIEW.md) for the weaknesses of this comparison.

**In short**
- **Qwen4-35B-A3B on the Strata engine stays the daily model.** It is the only one that finished every task by itself, every time, and it is the fastest.
- **Cascade-3** can match Qwen's scores, but not reliably, and its finished runs took about 3.5× (treasure) to 13× (expense) longer.
- **Inkling 2 Mini** is accurate but very slow on this card. **Ornith 1.5** reasons well but only fits 64K (deleted after round 1).
- **Dory 2.0 (4B)** is impressive for its size on pure reasoning (14/14), but weak as a coding agent, and only faster than Qwen at its lowest setting.
- **The engine matters as much as the model:** the same Qwen4 builds equally good apps on llama.cpp, but Strata gets through the same amount of written text about 2.1× faster, even against a tuned llama.cpp.

## Scoreboard

Score = checks passed by our browser suite. Time = wall time of the agent run. "limit" = the agent ran out of time (45–60 min); the score is for the file it had written by then. Several numbers = repeated runs. For Qwen4 on llama.cpp the first number is the default setup and the others are the tuned one⁸. "–" = not run.

| Task (checks) | Qwen4 · Strata | Qwen4 · llama.cpp | Cascade-3 30B | Inkling 2 Mini | Ornith 1.5 35B | Dory 2.0 4B |
|---|---|---|---|---|---|---|
| **Treasure game** (17) | **17 · 17 · 17**<br>7.6–8.9 min | 17 · 17 · 17<br>15.7 · 32.5 · 19.1 min | 17 · 5¹ · 15²<br>limit · 32 · 28 min | 15³<br>limit | 17<br>21.5 min | 8⁴<br>8.4 min |
| **Expense bug fix** (18) | **17 · 18 · 17**<br>3.0–3.5 min | 17 · 17 · 17<br>10.9 · 12.5 · 8.4 min | 3 · **18 · 18**<br>limit · 34 · 42 min | 17<br>26 min | 16<br>limit | 10⁵<br>limit |
| **Spreadsheet** (22) | **22**<br>7.2 min | 22 · 22<br>24.1 min · limit | 0<br>no file | – | – | 4⁶<br>limit |
| **3D pagoda** (16) | **16**<br>20.4 min | 16 · 12⁹<br>20.4 · 23.7 min | – | 16<br>limit | – | – |
| **Camera**, 31 gate events | **31/31**<br>17–18 s each | – | no vision | 31/31<br>101–105 s each | no vision | no vision |
| **Reasoning probe** (14 questions) | 13–14 | – | 14 | 13 | 14 | 14 |

Result folders (code, prompt, test output):

| Model | Treasure | Expense | Spreadsheet | 3D pagoda |
|---|---|---|---|---|
| Qwen4 · Strata | [r1](qwen4-treasure/) · [r2](qwen4-r2-treasure/) · [r3](qwen4-r3-treasure/) | [r1](qwen4-expense/) · [r2](qwen4-r2-expense/) · [r3](qwen4-r3-expense/) | [r1](qwen4-sheet/) | [r1](qwen4-pagoda/) |
| Qwen4 · llama.cpp, default | [r1](qwen4-llama-treasure/) | [r1](qwen4-llama-expense/) | [r1](qwen4-llama-sheet/) | [r1](qwen4-llama-pagoda/) |
| Qwen4 · llama.cpp, tuned | [r1](qwen4-llama-tuned-treasure/) · [r2](qwen4-llama-tuned-r2-treasure/) | [r1](qwen4-llama-tuned-expense/) · [r2](qwen4-llama-tuned-r2-expense/) | [r1](qwen4-llama-tuned-sheet/) | [r1](qwen4-llama-tuned-pagoda/) |
| Cascade-3 | [r1](cascade3-treasure/) · [r2](cascade3-r2-treasure/) · [r3](cascade3-r3-treasure/) | [r1](cascade3-expense/) · [r2](cascade3-r2-expense/) · [r3](cascade3-r3-expense/) | – | – |
| Inkling 2 Mini | [r1](inkling-treasure/) | [r1](inkling-expense/) | – | [r1](inkling-pagoda/) |
| Ornith 1.5 | [r1](ornith-treasure/) | [r1](ornith-expense/) | – | – |
| Dory 2.0 4B | [r1](dory-treasure/) | [r1](dory-expense/) | [r1](dory-sheet/) | – |

## Speed

Reasoning off, measured through the OpenAI-compatible API on the same laptop. Qwen4 on llama.cpp is shown as default / tuned⁸.

| | Qwen4 · Strata | Qwen4 · llama.cpp | Cascade-3 | Inkling 2 Mini | Ornith 1.5 | Dory 4B, 1 loop | Dory 4B, 2 loops |
|---|---|---|---|---|---|---|---|
| Writing (tok/s) | **65–75** | ~36 / 28 | 37–40 | 15–17 | 45–48 | **82** | 52 |
| Reading a 9K prompt (tok/s) | 1,950 | 440–476 / ~900 | 600 | 156 | 160 | **2,327** | 1,371 |
| Wait before the answer, ~47K prompt | **26 s** | 125 s / 58 s | 84 s | 315 s | 260 s | – | 39 s |
| Writing at ~47K context (tok/s) | **55** | ~30 / 27 | 35 | 8.2 | 13.5 | – | 36 |
| Repeated prompt (conversation cache) | 0.15 s | 0.2 s | 0.13 s | 0.4 s | no reuse | – | – |

## The models

| Model | Engine | File | Context that fits | VRAM |
|---|---|---|---|---|
| **Qwen4-35B-A3B** (daily model) | Strata 0.2.37, engine 0.1.89 | GSQ-RCO IQ3_XXS + Q6_K_XL engram | 128K | 5.2 GB |
| **Nemotron-Labs Cascade-3 30B-A3B** (NVIDIA) | llama.cpp b13559 | IQ4_NL, 18.9 GB | 128K | 5.2 GB |
| **Inkling 2 Mini** (Thinking Machines) | Strata, inkling engine 0.1.83 | SQ-15, 14.4 GB, vision on CPU | 128K | 4.6 GB |
| **Ornith 1.5 35B-A3B** (Qwen3.6 fine-tune) | Strata, generic engine 0.1.84 | Q4_K_M, 21.7 GB | **64K** only | 5.1 GB |
| **Nemotron-Labs Dory 2.0 4B** (NVIDIA, looped) | NVIDIA's llama.cpp fork⁷ | DMix Q4_K_M, 2.7 GB | 128K at 1–2 loops | 4.9 GB (1 loop) / 5.7 GB (2 loops) |

Hardware: Dell G15 laptop, RTX 3060 Laptop **6 GB**, i7-11800H, 32 GB DDR4-3200, Ubuntu. The MoE models keep most weights in RAM; Dory fits fully on the GPU.

## What we learned
- **Qwen4 on Strata:** over 3 runs never below 17/17 treasure and 17/18 expense, always under 9 minutes. Only weak spot: a budget of 0 counted as "no budget" in 2 of 3 runs.
- **Engine vs model:** the same Qwen4 files build equally good apps on llama.cpp, only slower. Run times jump around because the model writes a different amount each time (22K to 47K tokens for the same game), so the fair measure is tokens written per second of the whole run: **Strata 51, llama.cpp 24, with either batch size**. That also explains the 3D task, where both engines took 20 minutes: on Strata the model wrote twice as much.
- **A larger read batch helps long prompts, not these tasks:** it halves the wait on llama.cpp (47K tokens: 125 s → 58 s) but writes a little slower, and an agent that thinks a lot spends most of its time writing.
- **Cascade-3:** across 3 runs it scored 3, 18, 18 on expense and 17, 5, 15 on treasure, and wrote nothing for the spreadsheet. It overthinks (32K tokens of thinking in its first turn) and its Slovak drifts into Czech and English.
- **Inkling 2 Mini:** everything it finished was correct, but at 15 tok/s writing every agent task takes 25–60 minutes.
- **Ornith 1.5:** strong reasoning, but with an agent every long turn re-reads the whole conversation (about 6 minutes per turn at 50K tokens).
- **Dory 2.0 4B:** a looped model, where more loops means more thinking but slower output. At 2 loops it solved all 14 reasoning questions, but it was slower than Qwen. Its treasure game was one bug away from working (16/17 after clicking "New game"), while the bug-fix and spreadsheet tasks ran out of time with large parts missing or broken. Its Slovak is broken, it has no vision, and normal llama.cpp/Ollama can't run it yet. Possible niche: simple English tasks at 1 loop, where it is faster than Qwen.
- **Camera:** Qwen4 and Inkling both got all 31 events over 4 days right, including night false alarms from insects and cobwebs and a foggy morning. Qwen is ~6× faster.
- Big claims from videos and model cards did not carry over to a 6 GB card. Engine support and conversation-cache reuse mattered more than headline benchmarks.

## How we tested
- **Agent:** Hermes, one prompt per task (`PROMPT.md` in each result folder), full file and browser tools, no human help. Time limit 45 min (60 min in round 1 for Inkling).
- **Scoring:** our own suites in [`../../tests/`](../../tests/) drive a real browser against the file the model left on disk; the models' own "all tests pass" claims are ignored. Treasure, expense and spreadsheet suites pass a reference solution and fail deliberately broken versions. The 3D suite cannot detect a missing depth sort and cannot read pixels from a WebGL canvas⁹.
- **Frozen suites:** before round 2 the suites were repaired and frozen ([`FROZEN.md`](../../tests/FROZEN.md), sha256 per suite). Expense now has 18 checks: a real JS-error check, and a budget of 0 must count as a budget. All round-1 expense results were rescored with it.
- **Changes before freezing:** three checks were loosened after the first runs because they rejected behaviour the prompt allows (editable spreadsheet cells, perspective 3D camera, labels around the board).
- **Rounds:** round 1 (22 Dec), all models once; round 2 (22 Dec, after the [Opus review](OPUS_REVIEW.md)), repeat runs, Qwen4 on llama.cpp and the 31-event camera set ([`round2.sh`](round2.sh), [ground truth](./)); Dory (23 Dec), 2 loops, Q8 KV cache, sampling temp 1.0 / top-p 0.95; tuned llama.cpp (25 Dec), same prompts, sampling and 45-minute limit ([`llama_tuned.sh`](llama_tuned.sh)).
- **Reasoning probe:** 14 math, logic and coding questions, reasoning high. Every model scores 13–14, so this test does not separate them.

## Notes
¹ The game works, but its cells are 81×97 px instead of square, so the frozen suite can't find the board. With cell height ignored it scores 16/17. The frozen number stands.  
² Real defects: the treasure appears in only 2 places, and the first arrow isn't highlighted at the start of a run.  
³ Both misses come from one design choice (the player jumps back to the start after the run), which the prompt doesn't forbid; arguably 17/17.  
⁴ All 9 misses come from one real bug: no treasure is placed when the page loads (it sits hidden under the player until you click "New game"), and the suite's run checks need one. With "New game" clicked first, the same checks give [16/17](dory-treasure/test-results-newgame-variant.json); only "Moves: 0" after a reset is missing. The frozen number stands. *(Corrected: an earlier version of this note wrongly said the first run reports "Success!".)*  
⁵ 4 of the 5 bugs fixed (CSV quoting not); the monthly budget feature was not built at all.  
⁶ Raw values are stored, but the grid is laid out wrong (cells stacked inside column B) and almost every formula evaluates to `0` or `#ERROR!`.  
⁷ [`shan18/llama.cpp`](https://github.com/shan18/llama.cpp) branch `nemotron-academia` at `c7a2009`, built with CUDA 13.1; upstream support ([llama.cpp PR #32766](https://github.com/ggml-org/llama.cpp/pull/32766)) is not merged yet. Loops are set with `--override-kv dory2.num_loops=int:N`. At 4 loops the 128K cache does not fit in 6 GB unless the "last loop" cache mode is used (35 tok/s).  
⁸ Default: build b13559 (the 47K numbers: b13707). Tuned: build b13707 with `-b 2048 -ub 2048`. An even larger batch of 4096 halved the writing speed. The tuned spreadsheet run hit the 45-minute limit, but its file was already complete.  
⁹ The pagoda is drawn correctly. The app uses WebGL, which the prompt allows, and the frozen suite reads its pixels as black. With the WebGL buffer preserved, the same checks give [16/16](qwen4-llama-tuned-pagoda/test-results-webgl-variant.json). The frozen number stands.
