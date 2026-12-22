# Independent review: local model shootout, 22 Dec 2026

**Verdict:** Keeping Qwen4 is right for this laptop. The evidence supports "best model + engine setup here", not "best model". I read files and session logs; I reran nothing.

## 1. Fairness (biggest issues first)

1. **Engine and model are mixed (high impact).** Local `benchmarks.md` has Qwen4 on llama.cpp at ~36 tok/s writing, 476 reading (32K context). Cascade on llama.cpp gets 37–40 / 600. Qwen's speed lead over Cascade is therefore mostly Strata.
2. **Tests were edited after seeing results (high for trust).** Three first scores rose after suite fixes: Qwen sheet 20→22, Qwen pagoda 15→16, Cascade treasure 16→17. Each fix looks justified, but the README does not mention them, and Inkling's similar case (below) was not fixed.
3. **Single agent runs (high for scores).** Gaps of 1–2 checks are noise. Qwen's large time lead probably is not.
4. **Uneven coverage (medium).** Only Qwen ran all four tasks.
5. **Home advantage (medium).** Treasure, expense and the reasoning probe were used on Qwen before, and its reasoning level was chosen with that probe.
6. **Time limits (low to medium).** Inkling got 60 min, Ornith and Cascade 45. More time might have saved Ornith's expense run.
7. **Newer engine for Qwen (low).** On 0.1.84 it took 11m25s and 4m44s, still the fastest.
8. **Quantization and sampling (unknown).** Quants differ; sampling is not reported.

## 2. Spot checks

**Inkling treasure, 15/17: too strict.** Checks 09 and 12 fail for one reason: the player returns to start 250 ms after the run. Steps, bump and result are correct, and the prompt never says where the player must stay. I would give 17/17 with a usability note.

**Ornith expense, 15/17: one defect counted twice.** With no month selected, the budget inputs disappear. That is a real failure, but `feat_budget_persisted` also fails although the budget was saved and works after reload. 16/17 is fairer.

**Cascade expense, 3/17: correct, but really zero progress.** The file is identical to the buggy original, which gets 3 for free.

**Qwen expense, 17/17: correct, but the suite is too lenient.**
- `no_js_errors` can never fail: page reloads erase the error recorder.
- A budget of 0 is treated as "no budget", though the prompt says only empty means that. Inkling has the same bug.

## 3. README claims

**Supported:** Qwen finished all its tasks; Inkling is slow; Ornith re-reads long conversations; Cascade spent its expense run on a browser script.

**Needs correction:**
- **"Scoring at least as well"**: not on reasoning (Ornith and Cascade 28/28, Qwen 26–27). NOTES.md says 26–28, so call it a tie.
- **"3–8× faster"**: finished runs give 2.8× (treasure) and 8.9× (expense). Pagoda is only a lower bound (>2.9×).
- **Inkling's "code … answers were all correct"**: contradicts 15/17 in the table.
- **Suites "validated both ways"**: I found no broken version for pagoda.
- **Speed depends "mostly on how much of the model fits on the GPU"**: not tested. Inkling has the smallest listed file and writes slowest.
- **Omitted:** Qwen's tetris result (35/36, older engine), and writing speed at ~47K context: Qwen 55, Cascade 35, Ornith 13.5, Inkling 8.2. Agents work at these lengths.
- **Camera 12/12**: one day, 12 events, AI-made labels. Both can do the job; it does not show they are equal.

## 4. Next tests

1. Three runs each of treasure and expense for Qwen and Cascade, with equal limits and logged settings.
2. Qwen on llama.cpp for the same tasks, to separate model from engine.
3. Sheet for Cascade.
4. Suites repaired, given broken versions, then frozen before any run.
5. A harder camera set: several days, rain, two cars moving.

**Keep Qwen4 in production: yes.** It is fastest here, completed everything, reuses its cache and has vision. Cascade deserves a retest. Inkling and Ornith can wait for better engine support.
