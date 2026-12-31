# R1 measurement and vintage change log

| ID | Series | What changed | Effect | Handling |
| --- | --- | --- | --- | --- |
| R1-M001 | BLS productivity series | First draft used October 2026 values. Current vintage is December 8, 2026 | 2025 Q1: productivity +0.66%, nominal and real compensation -0.45%, output price -0.08%. The other seven Q1 anchors and all price anchors are unchanged ([old_anchor_reconciliation.csv](data/processed/old_anchor_reconciliation.csv)) | Old exhibit superseded and kept in `exhibits/superseded-2026-10-24/`. Annual averages replace Q1 anchors |
| R1-M002 | Headline growth, 1973 to 2025 | Was Q1 to Q1: productivity 151.1%, real compensation 62.3%, output price 120.8%, PCE 91.6%. Now annual means: 157.8%, 63.8%, 120.2%, 92.6% | Mostly the change from Q1 to full-year averages | Do not quote the old figures |
| R1-M003 | CPI to CPI-U-RS inside COMPRNFB | BLS uses CPI-U-RS from 1978 and other CPI series before | Real pay grows more than under raw CPI-U: 64% to 2025 against 48% to 2024, from 1973 | Both shown. Never mixed |
| R1-M004 | BLS printed annual levels | BLS annual hours are not the mean of quarterly hours. 2025 printed 118.4, mean of quarters 118.6 | Up to 0.17% in 2025, under 0.005 pp a year from 1973 | Mean of quarters used for every year |
| R1-M005 | Business-sector series | FRED served output per hour and price in the September vintage, pay and unit cost in the December one | Up to 0.4% in 2025 | Productivity derived from the two December series |
| R1-M006 | EPI typical compensation | 1979 to 2018 growth 11.6% (2021 paper), 21.8% (current page). EPI now uses one spliced CPI for pay, health benefits and productivity. Its 2015 paper used three different price measures | Halves the published contrast in relative terms. EPI's productivity line is no longer real net output | Current table used. Reported as E020. Date of the change not published |
| R1-M007 | EPI and Census deflator | Census moved its income reports to the chained CPI from 2000 on; EPI says it followed | Median wage growth from 1979: 30.0% against 21.0% under CPI-U-RS | All deflators in the grid |
| R1-M008 | BEA employee hours | Series last updated October 2023, ends 2022 | E009 cut short | No extension |
| R1-M009 | ECEC | SIC basis to 2003, NAICS from 2004 | Not comparable without care | Only used as a cross-check |
| R1-M010 | SSA | Data edits changed in 2010. Deferred pay coverage changed in 2019. 2024 median missing | Small steps in the ratio | Flagged in E011 |
| R1-M011 | R-CPI-U-RS file | BLS withdrew wrong values posted March 31, 2026 and reposted | None here. The file could not be read | COMPRNFB vintage postdates the fix |

| R1-M012 | Census full-time medians | Four tables in 2013, 2020, 2021 and 2022 dollars. Census moved from CPI-U-RS to the chained CPI in the last one. 2013 is from the old questions in P60-249 and from the new questions later | Men 1973 to 2013: -4.6% (P60-249), -4.7% (2021 table), -1.3% (chained CPI) | Never spliced. Each is its own series |

## Changes after the independent review of December 31, 2026

See [review-response.md](review-response.md). First review, in short: Census medians from 1960 added, the 1973 finding split by sex, EPI's deflator corrected, a multiple-testing table added, and rows that set EPI's net productivity against pay at other prices removed. Second review: the slope test reported beside the growth test, the multiple-testing table extended to it, the 2025 CPI-U choice stated. No raw file changed.

## First changes to this pack on December 31, 2026

- Replaced eight Q1 anchors by full series, 37 raw files.
- Replaced the unrun break scan by tests with bootstrap inference, a date set, multiple breaks and power.
- Added net productivity, benefits, medians, total economy, decomposition, replication of published claims, UK context.
- Removed text saying that decisions #1 and #2 were pending. They are recorded in `data/methodology.md`.
- Removed `sources.csv` and `review-status.md`. Their content moved to the manifest, source-inventory.md and README.md.
- Removed the script's network download mode. It could not run here and would have mixed vintages.
