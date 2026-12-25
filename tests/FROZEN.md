# Frozen test suites (round 2, 22 Dec 2026)

These suites were frozen **before** the round-2 runs (repeat runs, Qwen4 on llama.cpp, Cascade-3 spreadsheet). They are not changed until round 2 is scored.

| Suite | Checks | Validated against | sha256 |
|---|---|---|---|
| `treasure_path_suite.py` | 17 | reference passes 17; an early buggy model build fails 8 | `5874845d038f3bb403eda9b6f762c77f338949312c49e919bc3a88d1ceeaf6f9` |
| `expense_suite.py` | 18 | reference passes 18; buggy original fails 15; a version with a planted JS error fails exactly `no_js_errors` | `3cd8dc14a3b23043bdadf430c5463979c17d4f24510c80e3493daf9e3d8e915e` |
| `spreadsheet_suite.py` | 22 | reference passes 22; a broken version (no cycle detection, raw float display, text in ranges) fails 7 | `792e723057eb4ff53cf558cb55ad68b417c121146cc69349f26a09343fd1a020` |
| `pagoda_suite.py` | 16 | reference passes 16; a broken version (missing voxel, wrong clamping, no depth sort) fails 3 | `bebfdec13acdaecd0b864a824ecf762cf5d9365459ccfa426f04c53c51466866` |

## Changes since round 1 (from the Opus 5.6 review)
- **Expense:** `no_js_errors` could never fail (reloads cleared the recorder). The recorder is now installed before the page's own scripts on every load and errors are collected before each reload. New check `feat_budget_zero_is_a_budget`: a budget of 0 is a real budget, only an empty field means "no budget" (the prompt says so). 17 → 18 checks.
- **3D pagoda:** now validated with a broken version too.

## Known limitation
- The 3D suite does **not** detect a missing depth sort in this scene: the order the voxels are listed in happens to match what is visible from the allowed camera angles. The broken version without depth sorting still passes the occlusion check.

**Known gap (found 25 Dec 2026, suite unchanged):** the pagoda suite cannot read pixels from a WebGL canvas created without `preserveDrawingBuffer`, so checks 09, 11, 12 and 13 fail for correct WebGL apps.
