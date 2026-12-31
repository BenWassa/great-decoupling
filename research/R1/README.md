# R1: Productivity and compensation

**Question:** what diverged from what, when, and under which definitions? United States, 1947 to 2025, with limited peer context. Data as of December 31, 2026.

**Status:** full-series evidence pack. An independent review on December 31, 2026 asked for revisions. They are made and listed in [review-response.md](review-response.md). A second review is still to come. The pack describes measurements. It does not say why anything happened, who is responsible, or what to do.

## Answer in brief

1. **What diverged.** From 1973 to 2025, US nonfarm business output per hour rose 158%. Average pay including benefits rose between 64% and 120%, or 48% to 2024 with raw CPI-U, depending only on the price index. The median hourly wage (from 1979) rose 21% to 39% against 140% for productivity over the same years, using consumer prices. (R1-E001, E003)
2. **How robust.** For average pay in nonfarm business, a positive gap appears from every start year 1947 to 2010 when the end year is 2025. Its size ranges from 0.2 to 1.1 percentage points a year. (R1-E002)
3. **When.** It depends on whose pay. For mean pay and production-worker pay, 1973 is never the best-supported break year in the gap. For the median man working full-time all year it is, with every price index. For the median woman it is not. No break in any gap series that reaches back to 1973 passes the usual 5% test, for men either (p = 0.055 with data to 2013, 0.10 to 0.31 with data to 2021 or later), and it is one of 25 gap tests. (R1-E013, E024)
4. **Median pay since 1960.** From 1973 to 2025 the full-time median rose 3% less to 14% more for men and 44% to 69% for women, by consumer price index, against 158% for productivity. No combined median for both sexes is printed. (R1-E023)
5. **Where the answer flips.** Across the whole economy, average pay kept close to *net* output from 1973 to 2019: 78% against 82%. This needs both PCE prices for pay and hours of employees only. With BLS consumer prices the gap returns. (R1-E009)

Rates in this pack are average log growth in percentage points (pp) a year unless a cumulative percent is stated.

## Findings that support a divergence

| ID | Finding | Limit |
| --- | --- | --- |
| E001 | 1973 to 2025: productivity +158%; mean compensation +120% (output prices), +93% (PCE), +80% (chained CPI), +64% (BLS consumer deflator). To 2024 with raw CPI-U: +152% and +48% | Mean pay, not typical pay |
| E003 | 1979 to 2025: median hourly wage +39% (PCE), +30% (chained CPI), +21% (BLS consumer) against productivity +140% | Wages only, no benefits. Research construction by EPI |
| E004 | The BLS median for full-time workers, a separate official series, gives almost the same gap: 1.50 pp a year against 1.48 for the EPI median (BLS consumer deflator) | Weekly, full-time only |
| E023 | Census median pay, full-time all year, 1973 to 2025: men -2.8% (BLS consumer), +6.6% (chained CPI), +14.3% (PCE); women +44.1%, +58.0%, +69.4%. Productivity +158%. The gap is positive for both sexes from every start year (1960 to 2010) when the end year is 2025 | Annual pay without employer benefits. The three latest years come from later reports |
| E024 | For the median full-time man, 1973 is the best-supported break year in the gap in all six versions tested. His pay alone slowed from 2.7% a year to about zero after 1973 (p = 0.0045 to 2013, 0.02 to 2022) | The gap break is not significant (p 0.055 to 0.31). Not true for women |
| E006 | EPI typical-worker compensation, benefits included, against *net* productivity: gap 0.75 pp a year from 1973, 0.79 from 1979. EPI deflates both lines by the same consumer price index, so no part of this gap is a price wedge | Constructed series. "Net productivity" here is net output at consumer prices, not real net output |
| E008 | The nonfarm business labor share index fell from 111.6 (2000) to 96.0 (2025) | Proprietors' pay is imputed |

## Findings that cut against a simple decoupling story

| ID | Finding | Limit |
| --- | --- | --- |
| E012 | About two thirds of the 1973 to 2025 gap for mean pay under BLS consumer prices is the difference between two price indexes (0.57 of 0.87 pp a year), not a lower share going to labor | From 2000 the price part is under half |
| E009 | Whole economy, employees only: from 1973, mean compensation per hour grew within 0.04 (to 2019) and 0.06 (to 2022) pp a year of net output per hour, using PCE | Employee hours only. The fall in self-employment raises the employee share |
| E002 | The end year matters. From 2010 to 2019 the gap for mean pay is about zero under PCE (-0.03) and output prices (-0.06) | Short window |
| E013 | No statistically supported break in the growth of the gap in any full-sample test that spans 1973. That covers 22 gap series, 1973 being the best year only for the six on full-time men | Test power is low (see uncertainty.md) |
| E016 | The median-wage gap grew more slowly after 2012, and stopped growing between 2012 and 2019 | The slowdown is not significant with data to 2025 |
| E024 | For the median full-time woman, 1973 ranks 28th to 40th among 40 to 52 candidate years, and the gap was already growing before it | Low power here too |
| E011 | In Social Security records the mean-to-median pay ratio peaked at 1.54 in 2012. It was 1.48 in 2023 and 1.49 in 2025 | Annual pay, so hours matter. The 2025 median has one source and could not be read again in review |
| E018 | Year to year, pay and productivity growth still move together after 1973: slopes 0.5 to 0.8 | Correlation only. Shared data create some of it |
| E020 | EPI's own estimate of typical compensation growth for 1979 to 2018 was +11.6% as published in 2021 and is +21.8% in its current table | EPI now names one spliced consumer price index for both lines and says it no longer deflates health benefits separately. It gives no date for the change |
| E019 | United Kingdom, 1997 to 2025: mean compensation per hour grew faster than output per hour | Different sector and concepts |

## Files

| File | Use |
| --- | --- |
| [evidence-review.md](evidence-review.md) | Each finding with period, unit, population, deflator, source, sensitivity, status and limit. Contested findings and literature |
| [evidence-values.csv](evidence-values.csv) | Every quoted number mapped to a processed file, row and column. Checked by a unit test |
| [definitions.md](definitions.md) | Measures, denominators, deflators, disallowed comparisons |
| [methods.md](methods.md) | Formulas, break tests, decomposition, reproduction |
| [source-inventory.md](source-inventory.md) | Major sources: reviewed, unreachable or out of scope |
| [uncertainty.md](uncertainty.md) | Coverage gaps, uncertainty, rejected measures, open questions |
| [measurement-change-log.md](measurement-change-log.md) | Vintages, method changes, superseded numbers |
| [review-response.md](review-response.md) | What was done about each point of the December 31 review |
| [data/raw](data/raw) | 42 extracts, [manifest](data/raw/manifest.csv), [verification log](data/raw/verification.csv) |
| [data/processed](data/processed) | 15 tables, rebuilt by script only |
| [exhibits](exhibits) | Three charts. Old Q1 anchor tables are kept in a dated superseded folder |

## Reproduce

```sh
python3 research/R1/scripts/r1_analysis.py --check
python3 -m unittest discover -s research/R1/scripts -p 'test_*.py' -v
```

No network and no packages needed. The check takes about a minute and fails if a hash, a row count, a source identity or any committed output differs.

## Against the research plan

| Requirement | State |
| --- | --- |
| Definitions of productivity, pay and inflation | Done: definitions.md |
| Divergence timeline under several definitions | Done: growth_grid.csv, 56 definitions, every start year to 2010 |
| Benefits, median against mean, deflators, net against gross | Done, with limits stated |
| 1973 tested without assuming it | Done: 39 series, every trimmed year, with a correction for multiple testing |
| Rejected measures and open disagreements | Done: uncertainty.md, evidence-review.md |
| Peer countries | Partial. UK computed. Canada, France, Germany and Japan only as published by OECD |
| Independent review | First review: revise. Answered in [review-response.md](review-response.md). Second review not yet done |
