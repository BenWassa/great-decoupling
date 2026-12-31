# R1: Productivity and compensation

**Question:** what diverged from what, when, and under which definitions? United States, 1947 to 2025, with limited peer context. Data as of December 31, 2026.

**Status:** full-series evidence pack, ready for independent review. It describes measurements. It does not say why anything happened, who is responsible, or what to do.

## Answer in brief

1. **What diverged.** From 1973 to 2025, US nonfarm business output per hour rose 158%. Average pay including benefits rose between 64% and 120%, depending only on the price index. The median hourly wage (from 1979) rose 21% to 39% against 140% for productivity over the same years, using consumer prices. (R1-E001, E003)
2. **How robust.** For average pay in nonfarm business, a positive gap appears from every start year 1947 to 2010 when the end year is 2025. Its size ranges from 0.2 to 1.1 percentage points a year. (R1-E002)
3. **When.** The data do not support one clear break year in the gap. 1973 is never the best-supported year for any of the eight gap measures that cover it, and it cannot be ruled out either. What did slow around 1968 to 1973 is pay growth, and with weaker support productivity growth. (R1-E013 to E015)
4. **Where the answer flips.** Across the whole economy, average pay per employee hour kept close to *net* output per hour from 1973 to 2019 when both are compared using PCE prices for pay: 78% against 82%. (R1-E009)

Rates in this pack are average log growth in percentage points (pp) a year unless a cumulative percent is stated.

## Findings that support a divergence

| ID | Finding | Limit |
| --- | --- | --- |
| E001 | 1973 to 2025: productivity +158%; mean compensation +120% (output prices), +93% (PCE), +80% (chained CPI), +64% (BLS consumer deflator). To 2024 with raw CPI-U: +152% and +48% | Mean pay, not typical pay |
| E003 | 1979 to 2025: median hourly wage +39% (PCE), +30% (chained CPI), +21% (BLS consumer) against productivity +140% | Wages only, no benefits. Research construction by EPI |
| E004 | The BLS median for full-time workers, a separate official series, gives almost the same gap: 1.50 pp a year against 1.48 for the EPI median (BLS consumer deflator) | Weekly, full-time only |
| E006 | EPI typical-worker compensation, benefits included, against *net* productivity: gap 0.75 pp a year from 1973, 0.79 from 1979 | Constructed series |
| E008 | The nonfarm business labor share index fell from 111.6 (2000) to 96.0 (2025) | Proprietors' pay is imputed |

## Findings that cut against a simple decoupling story

| ID | Finding | Limit |
| --- | --- | --- |
| E012 | About two thirds of the 1973 to 2025 gap for mean pay under BLS consumer prices is the difference between two price indexes (0.57 of 0.87 pp a year), not a lower share going to labor | From 2000 the price part is under half |
| E009 | Whole economy, employees only: from 1973, mean compensation per hour grew within 0.04 (to 2019) and 0.06 (to 2022) pp a year of net output per hour, using PCE | Employee hours only. The fall in self-employment raises the employee share |
| E002 | The end year matters. From 2010 to 2019 the gap for mean pay is about zero under PCE (-0.03) and output prices (-0.06) | Short window |
| E013 | No statistically supported break in the growth of the gap in any full-sample test that spans 1973 | Test power is low (see uncertainty.md) |
| E016 | The median-wage gap grew more slowly after 2012, and stopped growing between 2012 and 2019 | The slowdown is not significant with data to 2025 |
| E011 | In Social Security records the mean-to-median pay ratio peaked at 1.54 in 2012 and was 1.49 in 2025 | Annual pay, so hours matter |
| E018 | Year to year, pay and productivity growth still move together after 1973: slopes 0.5 to 0.8 | Correlation only. Shared data create some of it |
| E020 | EPI's own estimate of typical compensation growth for 1979 to 2018 was +11.6% as published in 2021 and is +21.8% in its current table | Consistent with a switch to a chained CPI |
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
| [data/raw](data/raw) | 37 extracts, [manifest](data/raw/manifest.csv), [verification log](data/raw/verification.csv) |
| [data/processed](data/processed) | 13 tables, rebuilt by script only |
| [exhibits](exhibits) | Three charts. Old Q1 anchor tables are kept in a dated superseded folder |

## Reproduce

```sh
python3 research/R1/scripts/r1_analysis.py --check
python3 -m unittest discover -s research/R1/scripts -p 'test_*.py' -v
```

No network and no packages needed. The check takes about 30 seconds and fails if a hash, a row count, a source identity or any committed output differs.

## Against the research plan

| Requirement | State |
| --- | --- |
| Definitions of productivity, pay and inflation | Done: definitions.md |
| Divergence timeline under several definitions | Done: growth_grid.csv, 41 definitions, every start year to 2010 |
| Benefits, median against mean, deflators, net against gross | Done, with limits stated |
| 1973 tested without assuming it | Done: 18 series, every trimmed year |
| Rejected measures and open disagreements | Done: uncertainty.md, evidence-review.md |
| Peer countries | Partial. UK computed. Canada, France, Germany and Japan only as published by OECD |
| Independent review | Not yet done |
