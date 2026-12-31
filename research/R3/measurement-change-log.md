# R3 measurement and vintage change log

## Changes made by publishers

| ID | Series | When | What changed | Size | Our handling |
| --- | --- | --- | --- | --- | --- |
| R3-M001 | Census income | 1993 | Computer interviews, higher recording limits | Gini +0.021 in one year | Three segments, never joined |
| R3-M002 | Census income | 2013 | New income questions | 0.476 old, 0.482 new | Both kept |
| R3-M003 | Census income | 2017 | New processing system | Old-basis value not read | Break noted |
| R3-M004 | Union survey | 1982, 1983 | No 1982 data; monthly questions from 1983 | Unknown | Gap left open |
| R3-M005 | Union records | 1930-2003 | Unions' own counts, nonfarm denominator | 0.4 to 1.1 points below the survey in overlap years | Separate columns |
| R3-M006 | Union survey | 2025 | October missing | Unknown | Noted |
| R3-M007 | Work stoppages | 1981 on | Workers rounded to hundreds, not thousands | None on counts | Noted |
| R3-M008 | Fed wealth accounts | December 2026 | Revision back through the series | Top 1% in 2026Q2: 32.5 to 29.1 | Old values kept in the October snapshot; `wealth_dfa_vintage_revisions.csv` |
| R3-M009 | BLS labor share | December 2026 | Annual revision | 2025: about 54.6 to 54.2 | Both shown; `labor_share_bls_vintages.csv` |
| R3-M010 | Fed equity issuance | 2017 to 2026 vintages | Revised merger and issuance estimates | Up to 1.1 points of GDP (2007) | Gross series labelled 2017 vintage |
| R3-M011 | Auten-Splinter | 2025 update | New data, 2020-2022 added | 2019 pretax 13.8 to 14.3 | Both kept |
| R3-M012 | CBO via Tax Policy Center | May 2024 to September 2026 | Tax rates 2018-2020 revised | Up to 0.4 points | Newer rates; shares only in the older file |
| R3-M013 | EPI CEO series | 2026 edition | Past years revised | 2024: 280.7 to 290.2 | 2026 edition only |

## Changes made here

| ID | Date | Change |
| --- | --- | --- |
| R3-M101 | 2026-12-31 | Forty anchor values replaced as the evidence base by continuous series. The October file `data/verified-observations.csv` is kept unchanged as a dated snapshot |
| R3-M102 | 2026-12-31 | **Transcription error found and fixed.** Our first capture of Canada's Penn World Table labor share lost one repeated row, so every value from 1962 was a year early. Rebuilt from a full re-read. A check for missing years now runs on all FRED files |
| R3-M103 | 2026-12-31 | CRS union table, 1930-1947: the page prints two figures with no clear column. For 1939-1947 the first is the nonfarm percent and the second the percent of employed, which matches membership over employment. For 1930-1938 only percent of employed is used |
| R3-M104 | 2026-12-31 | Fed 2017 gross equity file: unit not printed. Read as quarterly flow over annual-rate GDP, because four quarters add to the known net figure for 1997-1999 |
| R3-M105 | 2026-12-31 | Floating-point tails on Fed wealth values (22.799999999999997) saved as 22.8. Penn World Table values rounded to five decimals |
| R3-M106 | 2026-12-31 | Network download command removed from `reproduce.py`. The check is fully offline |
| R3-M107 | 2026-12-31 | Statements that decisions #1 and #2 were open, and that no data could be retrieved, removed |
| R3-M108 | 2026-12-31 | **Finding changed after review.** E018 said investment did not fall. It used gross figures only. Net series added. The answer now depends on the measure |
| R3-M109 | 2026-12-31 | **Finding narrowed after review.** E024 said the labor share fell clearly after 2000 only in the US. That held for one source and one start year. All start years since 1980 and two more sources added |
| R3-M110 | 2026-12-31 | **Statements corrected after the second review.** The closing section said no corporate, net or employee share fell before 2000. That holds from 1948, not from 1970 or 1980. Start years added wherever a change is quoted. A small-sample p-value added to `labor_share_trend_tests.csv`. No raw value changed |

No series was joined, bridged, interpolated or rebased. Real minimum wages use 2025 = 1 for both price indexes.
