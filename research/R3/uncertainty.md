# R3 uncertainty, gaps and rejected measures

## Coverage

| ID | Series | Have | Missing | Effect |
| --- | --- | --- | --- | --- |
| R3-U001 | BEA income components | 1929-2025, all 97 years | None | 2023-2025 will be revised |
| R3-U002 | BLS labor share, percent | 1947Q1-2026Q2 (September 2026) | December 2026 revision in percent | Recent years about 0.2 to 0.3 lower on the new index |
| R3-U003 | Self-employed head counts | 1998-2022 used | 2023 on; earlier years on older industry codes | Rule D is short |
| R3-U004 | CBO shares | 1979-2020 before tax | Full 2021-2023 and after-tax series (.xlsx) | After-tax CBO is known only at 1979, 2018, 2022, 2023 |
| R3-U005 | Census quintile shares | 1967-2013 | 2014 on (.xlsx) | Gini covers the gap |
| R3-U006 | SCF top 1% wealth | 1989-2019 | 2022, 2025; all standard errors | No sampling interval on wealth shares |
| R3-U007 | Gross buybacks, all firms | 1997-2016 | 2017 on; split of buybacks and mergers | S&P 500 only for recent years |
| R3-U008 | S&P 500 buybacks | Quarterly 2006Q4-2019Q4, 2022Q3-2025Q3; annual 2007-2024 | 2020Q1-2022Q2 quarters; before 2006 | No S&P view of the 1980s and 1990s |
| R3-U009 | CEO pay before 1992 | Six benchmark years | All others | Annual changes before 1992 are not data |
| R3-U014 | CPI-U, 2025 | BLS average of 11 months | October 2025, not collected | Real minimum wage in CPI-U (E021). Flagged there |
| R3-U010 | Union survey | 1973-2025 | 1982; October 2025 | Small |
| R3-U011 | Right-to-work laws | Enacted to 2012 | Later changes from an official page | Chronology stops in 2012 |
| R3-U012 | Peers | Three labor share sources, see E024 | A yearly OECD series; OECD changes after 2014; Japan top shares for a common period | Context only. The sources disagree on Japan and Canada |
| R3-U013 | Net business investment, BEA | 1960-2025 | Before 1960 on FRED; BEA's own table note on coverage | Nonresidential net covers 1929-2025 |

## Size of uncertainty

| Estimate | Known size | Kind |
| --- | --- | --- |
| Labor share level | Between self-employment bounds: 14 points in 1948, 7 in 2025 | Definition |
| Top 1% after-tax share, 2019 | 5.9 points between the two research teams | Assignment of income not on tax returns |
| Fed top 1% wealth share | 3.4 points between two releases of one quarter | Revision |
| CEO ratio, 2025 | 219 to 325 | Sample and valuation |
| Net investment, fall from 1960-1981 to 1983-2025 | 1.2 to 2.0 points of GDP across three measures | Definition |
| Peer labor share, same country and years | 1.6 to 3.2 points between two sources (Germany, Canada, UK, Japan) | Source |
| BLS labor share, 2025 | 0.3 points between two releases | Revision |
| Net equity issuance, 2007 | 1.1 points of GDP between 2017 and 2026 vintages | Revision |
| Census Gini | Published standard errors not captured | Sampling: unknown here |

## Statistical limits

- 26 yearly points after 2000. Newey-West errors are too small in samples like this. The 1% results in E001 should be read with the stricter test beside them, and that test with its small-sample version. One result (corporate gross) moves from just under to just over 5%.
- Start years overlap. Counting how many are significant describes the data. It is not a set of separate tests.
- The bend scan always returns a best year. No corrected critical values were applied.
- The same holds for net investment: trends from many start years, but no significant average yearly change from any (E018).
- National accounts have no sampling error published. None is implied.

## Rejected measures

| ID | Item | Why |
| --- | --- | --- |
| R3-R001 | "After-tax share" table in the Tax Policy Center income file | Shows the top 1% at 8.6 in 1979 and 17.2 in 2020. CBO prints 7 and about 13. Contradicts its own source |
| R3-R002 | A public site that reprints the full 2026 CBO series | Copy of unknown standing. Our data rules bar it |
| R3-R003 | WID US values repeated at the end (pretax 2023-2024, wealth 2024) | Carried forward by the producer, not estimated |
| R3-R004 | Penn World Table early years for Canada, Germany, Japan, UK | Held flat by the producer |
| R3-R005 | EPI granted ratio for 1978 | Two values on one page: 24.8 in the figure, 22.8 in the table |
| R3-R006 | Minimum wage cell for Feb 1970, 1966 amendment workers | Printed as $1.00, lower than the year before. Column not used |
| R3-R007 | GDI without imputations (FRED W516RC1) | Older 2023 vintage, cannot be mixed |
| R3-R008 | S&P trailing 12-month totals as calendar years | Different periods |

## Major sources: reviewed or not

The full list with reasons is the `evidence_status` column of [source-inventory.csv](source-inventory.csv).

- **Unreachable here, need a browser or file download:** CBO data workbook; Census P60-289 share tables (.xlsx); BEA distribution of personal income file; Fed equity issuance file (.csv, live); S&P buyback history (.xlsx); OECD ICTWSS; BEA interactive tables; WID's own site; PSZ data appendix.
- **Read only in part:** papers marked in the `evidence_status` column. Most were read through an automated page reader, some as abstracts or drafts. Numbers taken from them are *reported*, not checked by us.
- **Out of scope for this pass:** household and tax microdata, ExecuComp (licensed), firm filings, state-level labor law.
