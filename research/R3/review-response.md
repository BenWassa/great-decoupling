# R3 response to the gate review

This answers the [December 31, 2026 gate review](https://github.com/BenWassa/great-decoupling/blob/claude/evidence-gate/research/reviews/2026-12-31-gate-review.md), R3 table. Every point was checked against the source before anything changed. This file does not grade the pack.

| # | Review item | Result | What was done | Where |
| --- | --- | --- | --- | --- |
| 1 | Blocker: investment did not fall only if gross | **Accepted, with a correction below** | Net series added from BEA for nonresidential and for business investment, plus corporate spending less depreciation. Same periods, every start year, every dividing year. E018 retitled and moved to "depends on the measure" | [evidence.md](evidence.md) E018 and closing sections; [README](README.md); [competing-measures.md](competing-measures.md#payouts); D020 to D022 in [definitions-methods.md](definitions-methods.md); `investment_*.csv` |
| 2 | "Only in the US" rests on one source and one start year | **Accepted** | All start years from 1980 shown. OECD (2017) and a Japanese government institute's table (from OECD accounts) added. E024 reworded | E024; `peer_labor_share_start_years.csv`, `peer_labor_share_sources.csv` |
| 3 | Missing papers | **Accepted** | All four reviewed, plus five critiques. Reading depth is stated for each | [R3-C002](competing-measures.md#related-work-on-profits-markups-investment-and-unions); LIT rows in [source-inventory.csv](source-inventory.csv) |
| 4 | "Fell under all 18" needs its caution | **Accepted** | The stricter test (5% level for two of the 16 that reach 2025) is in the same bullet | README |
| 5 | The 1973 scan is a fit, not a test | **Accepted** | Said in the README bullet | README |
| 6 | Pin CEO, wealth and top-share values | **Accepted** | 14 CEO ratios, 5 wealth and 5 top-share values pinned. CEO ratios also read again on a different EPI page (32 values). The review's own damage test now fails both the check and the tests | [test_reproduce.py](test_reproduce.py), [VALIDATION.md](VALIDATION.md) |
| 7 | Story words | **Accepted** | "That fight", "erased the record", "camps", "who is right" and "drain firms" replaced | README, E009, E013, R3-C001, R3-C004, uncertainty |
| 8 | CI has passed | **Accepted** | Confirmed on GitHub and recorded with the run link | VALIDATION |

## Where we differ from the review

**Item 1, size of the fall.** The review's series (W790RC1) is not nonresidential investment. BEA calls it "domestic business". It appears to include rental housing and inventories: it was negative in 2009, when nonresidential net investment was not. The review's numbers are right for it: 5.3% to 3.2% of GDP, a fall of more than a third. For nonresidential investment the fall is smaller, 4.19% to 3.03%, a little over a quarter. The direction is the same, so the review's conclusion stands.

**Two limits the review did not raise.** The net fall does not hold from every start year: a start in 1958-1959, 1989-1993, 2001-2004 or 2007-2015 gives no fall in nonresidential net investment. And the stricter test finds no significant average yearly change, gross or net.

## Still open

- BEA's own note on what "domestic business" covers was not found. The reading above is an inference.
- The published version of De Loecker, Eeckhout and Unger was read as an abstract only. Their reply to the 2026 replication was not read.
- No yearly OECD labor share series could be read.
