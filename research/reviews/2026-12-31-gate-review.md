# Independent gate review, December 31, 2026

**Issue:** [#11](https://github.com/BenWassa/great-decoupling/issues/11) · **Commit reviewed:** `2ba74ff493559d626b2e57e96be68692f1e6ab9d` on `claude/evidence-gate`

**Reviewer:** an AI agent that wrote none of the three packs. This is not a human sign-off.

## Result

| Pack | Grade | Why |
| --- | --- | --- |
| R1 productivity and pay | **REVISE** | Two blockers. A median pay table back to 1960 is marked unreachable but can be read, and it changes the 1973 answer. EPI's deflator is said to be unnamed, but EPI names it |
| R2 household costs | **REVISE** | Two blockers. One wrong number in the reader file. CBO middle-income growth is marked unreachable but is printed on a CBO page |
| R3 distribution | **REVISE** | One blocker. "Investment did not fall" is true for gross investment only. Net investment fell by more than a third |

**Gate: not passed.** Issue #12 (claim ledger) stays blocked.

- The numbers are good. I found no copying error in the raw values I re-read, and no wrong headline number in what I recomputed.
- The problems are in what was left out, one caveat, and how some results are described. All five blockers can be fixed without new tools.

## 1. Checks and tests

Python 3.13.18, no network.

| Pack | Check | Tests |
| --- | --- | --- |
| R1 | Pass: 37 raw files, 14 source checks, 16 outputs | 21 pass |
| R2 | Pass: 141 raw files, 21 outputs | 21 pass |
| R3 | Pass: 101 raw files, 30 outputs, 534 second reads | 20 pass |

GitHub Actions also passed on the three pack branches on December 31, 2026 (runs 52917013649, 52917017750, 52917019064). The merged commit reviewed here has no run of its own that I could see.

**Do the tests catch errors?** I damaged copies outside the repository.

| Damage | Caught by check | Caught by tests |
| --- | --- | --- |
| One raw digit changed, hash left alone (one file per pack) | Yes, 3 of 3 | Not run |
| R1 processed table edited | Yes | Not run |
| Raw value, hash and outputs all changed together: R1 productivity, R3 compensation, R3 net equity | Yes, 3 of 3, by an accounting identity | Yes |
| Same: R1 EPI pay, R1 SSA pay, R2 income, R2 shelter, R2 mortgage rate | No | Yes, 5 of 5, by pinned values |
| Same: R3 CEO ratio for 2000 (379.6 to 397.6) | **No** | **No** |

- The checks are real. They would catch most capture errors in headline inputs.
- Pinned values catch later drift. They do not catch an error that was there when the value was pinned.
- R3 has no pinned value for CEO pay, so an error there would pass if hashes were refreshed.

## 2. Raw values re-read

Every value below matches the saved file. Different page = not the page used for capture.

**Limit:** the web reader often serves a stored copy, sometimes the same one the authors read. A match proves careful copying. It does not prove that the publisher's page is right.

### R1

| File | Period | Saved and re-read | Match | Page |
| --- | --- | --- | --- | --- |
| fred_OPHNFB | 1947Q1, 1956Q4, 1973Q1-Q4, 1979Q2, 1991Q3, 2012Q1, 2025Q1-Q4 | 22.256, 29.037, 46.272, 46.289, 45.855, 45.570, 49.523, 59.553, 95.077, 116.958, 118.160, 119.464, 119.823 | 13 of 13 | [FRED](https://fred.stlouisfed.org/data/OPHNFB.txt) |
| fred_COMPRNFB | 1947Q1, 1964Q3, 1973Q1-Q4, 1999Q4, 2025Q1-Q4 | 34.386, 55.762, 67.460, 67.001, 66.841, 66.509, 86.020, 108.972, 109.343, 109.724, 110.643 | 11 of 11 | [FRED](https://fred.stlouisfed.org/data/COMPRNFB.txt) |
| fred_COMPNFB | 1947Q1, 1973Q1-Q4, 2000Q1, 2025Q4 | 3.334, 12.972, 13.153, 13.380, 13.651, 61.041, 147.268 | 7 of 7 | [FRED](https://fred.stlouisfed.org/data/COMPNFB) |
| fred_IPDNBS | same dates | 12.915, 25.191, 25.471, 25.798, 26.404, 75.961, 128.504 | 7 of 7 | [FRED](https://fred.stlouisfed.org/data/IPDNBS) |
| fred_DPCERG3A086NBEA | 1947, 1973, 1979, 1984, 2000, 2019, 2025 | 11.809, 22.455, 35.143, 48.439, 73.822, 103.509, 126.866 | 7 of 7, in all three packs | [FRED](https://fred.stlouisfed.org/data/DPCERG3A086NBEA) |
| bls_prod2_t02 | 2024 and 2025 annual, 2026Q3, five measures | for example 118.4, 144.4, 109.5, 121.9, 127.1 for 2025 | 15 of 15 | [BLS](https://www.bls.gov/news.release/prod2.t02.htm) |
| epi_productivity_pay_quarterly | 13 quarters, 1948Q3 to 2026Q3, two columns | 1973Q1: 193.8 and 214.8. 2025Q4: 254.0 and 417.6 | 26 of 26 | [EPI](https://www.epi.org/productivity-pay-gap/) |
| ssa_net_compensation | 1991, 1996, 2000, 2007, 2012, 2019, 2023 | 2012: 42,498.21 and 27,519.10 | 14 of 14 | [SSA](https://www.ssa.gov/oact/COLA/central.html) |
| ssa_net_compensation, mean only | 2024, 2025 | 67,027.24 and 69,861.77 | 2 of 2 | Different page: [Federal Register](https://public-inspection.federalregister.gov/2026-21796.pdf) |
| fred_B4701C0A222NBEA | 1948, 1973, 1987, 2000, 2019, 2022 | 99,119; 150,314; 184,787; 230,609; 257,352; 259,928 | 6 of 6 | [FRED](https://fred.stlouisfed.org/data/B4701C0A222NBEA.txt) |
| fred_cps_median_weekly | 2025, 2024 | 1,204; 1,159 | 2 of 2 | Different pages: [BLS 2025](https://www.bls.gov/opub/ted/2026/median-weekly-earnings-were-1204-in-2025.htm), [BLS 2024](https://www.bls.gov/opub/reports/womens-earnings/2024/home.htm) |

**Not confirmed:** the 2025 SSA median (46,797.90). My copy of the page ends in 2023. R1-E011 uses it.

### R2

| File | Period | Saved and re-read | Match | Page |
| --- | --- | --- | --- | --- |
| MEHOINUSA672N | 2024, 2025 | 85,210; 87,460 | 2 of 2 | Different page: [Census P60-289](https://www2.census.gov/library/publications/2026/demo/p60-289.pdf) |
| MEHOINUSA672N | 1984, 1993, 1999, 2014, 2019 | 61,910; 64,240; 73,760; 70,760; 85,320 | 5 of 5 | [FRED](https://fred.stlouisfed.org/data/MEHOINUSA672N) |
| MEFAINUSA672N | 1953, 1973, 1984, 2000, 2025 | 41,880; 73,000; 73,010; 88,880; 110,500 | 5 of 5 | [FRED](https://fred.stlouisfed.org/data/MEFAINUSA672N) |
| MSPUS | all quarters of 1984, 2000, 2022, 2025 | 1984: 78,200, 80,700, 81,000, 79,900 | 16 of 16 | [FRED](https://fred.stlouisfed.org/data/MSPUS) |
| USSTHPI | all quarters of 1984, 2000, 2012, 2025 | 2025: 688.12, 698.28, 702.65, 707.39 | 16 of 16 | [FRED](https://fred.stlouisfed.org/data/USSTHPI) |
| HUD exhibit 14, mortgage rate | 1984, 1990, 2000, 2010 | 13.88, 10.13, 8.05, 4.69 | 4 of 4 | Different issue: [HUD 1Q2012](https://www.huduser.gov/portal/periodicals/ushmc/spring12/USHMC_1q12_historical.pdf) |
| HUD exhibit 9, existing homes | 1984, 1990, 2000, 2010 | 72,400; 96,400; 143,600; 172,900 | 4 of 4 | Same |
| NCES public four-year, tuition and total | 1984-85, 2000-01, 2017-18, 2022-23 | 1,228 and 3,682; 3,501 and 8,653; 9,036 and 20,049; 9,750 and 22,389 | 8 of 8 | Different edition: [Digest 2023](https://nces.ed.gov/programs/digest/d23/tables/dt23_330.10.asp) |
| CXUTOTALEXPLB0104M | 2025 | 68,983 | Yes | Different page: [BLS release](https://www.bls.gov/news.release/archives/cesan_10292026.htm) |
| CXUTOTALEXPLB0104M, CXUSHELTERLB0104M | 1984, 1996, 2007, 2014, 2022, 2025, plus 2024 total | shelter: 3,014; 5,047; 8,446; 8,913; 12,895; 15,619 | 13 of 13 | [Total](https://fred.stlouisfed.org/data/CXUTOTALEXPLB0104M), [shelter](https://fred.stlouisfed.org/data/CXUSHELTERLB0104M) |
| Middle quintile, eight spending groups | 2022 | food 8,555; utilities 4,413; clothing 1,719; transport 10,749; education 660; personal services 266; insurance and pensions 5,423 | 7 of 8 | Different page: [BLS table with standard errors](https://www.bls.gov/cex/tables/calendar-year/mean-item-share-average-standard-error/cu-income-quintiles-before-taxes-2022.pdf) |
| SCF_2025_bulletin, four debt rows | 2013 to 2025 | 60 days late: 6.9, 5.8, 4.6, 4.9, 8.2 | 20 of 20 | [Fed](https://www.federalreserve.gov/publications/files/scf26.pdf) |
| SHED_by_year | $400 question 2021 to 2025; doing okay 2013 to 2025 | 68, 63, 63, 63, 63 | 18 of 18 | Different format: [Fed PDF](https://www.federalreserve.gov/publications/files/2025-report-economic-well-being-us-households-202605.pdf) |
| JCHS_renter_burden | 1960, 1980, 2008, 2011, 2014, 2019, 2022 | 24, 35, 47, 51, 49, 46, 50 | 7 of 7 | [Harvard](https://jchs.harvard.edu/blog/rental-housing-unaffordability-how-did-we-get-here) |

**One difference:** 2022 health spending is 5,956 in the saved file and 5,951 in the BLS PDF. The total differs by about the same amount (61,956 and 61,950). This looks like a BLS correction, not a copying error. It should be logged.

### R3

| File | Period | Saved and re-read | Match | Page |
| --- | --- | --- | --- | --- |
| fred_GDICOMPA | 1929, 1948, 1970, 1979, 2000, 2014, 2019, 2025 | 2000: 5,854.629. 2025: 15,718.937 | 8 of 8 | [FRED](https://fred.stlouisfed.org/data/GDICOMPA) |
| fred_GDIA | same years | 2000: 10,346.717. 2025: 30,907.713 | 8 of 8 | [FRED](https://fred.stlouisfed.org/data/GDIA) |
| fred_A460RC1A027NBEA | 1948, 1970, 1979, 2000, 2014, 2025 | 87.467 to 8,811.794 | 6 of 6 | [FRED](https://fred.stlouisfed.org/data/A460RC1A027NBEA) |
| fred_NCBCEBA027N | 1946, 1968, 1981, 1984, 1992, 2000, 2007, 2016, 2021, 2025 | 2007: -540,969 | 10 of 10 | [FRED](https://fred.stlouisfed.org/data/NCBCEBA027N) |
| fred_B467RC1A027NBEA | 1946, 1981, 1984, 2005, 2007, 2018, 2021, 2025 | 2005: 175.995. 2018: 282.406 | 8 of 8 | [FRED](https://fred.stlouisfed.org/data/B467RC1A027NBEA) |
| bls_ted_nfb_labor_share_pct | 1947Q1, four quarters each of 1979, 2000, 2019, 2025 | 65.5; 2025: 55.3, 54.7, 54.2, 54.1 | 17 of 17 | [BLS](https://www.bls.gov/opub/ted/2026/labor-share-at-its-lowest-level-52-8-percent-in-second-quarter-2026.htm) |
| auten_splinter_2025_update_a1 | 1962, 1979, 2000, 2007, 2019, 2022, before and after tax | 0.094 and 0.073 (1979); 0.143 and 0.092 (2019) | 12 of 12 | [Authors](https://davidsplinter.com/AS-Update-2025.pdf) |
| cbo_published_top1 | 1979 and 2023, before and after | 9 and 16; 7 and 13 | 4 of 4 | Different format: [CBO PDF](https://www.cbo.gov/system/files/2026-09/62761-Household-Income-2023.pdf) |
| Fed wealth shares, five groups | 2026Q3 | 12.9, 29.0, 38.6, 29.9, 2.5 | 5 of 5 | Different page: [FRED release table](https://fred.stlouisfed.org/release/tables?eid=813804&rid=453) |
| epi_ceo_fig_a | 13 years, 1965 to 2025, both measures | 2000: 379.6 and 393. 2025: 324.7 and 246.9 | 26 of 26 | Different page: [EPI blog](https://www.epi.org/blog/ceo-pay-surged-in-2025-ceos-are-paid-325-times-as-much-as-the-typical-worker/) |
| unionstats_all | 1983, 1995, 2000, 2012, 2025, members and covered | 20.1 and 23.3; 10.0 and 11.2 | 10 of 10 | [unionstats](https://www.unionstats.com/members/htm/members_all_files/sheet001.htm); 2025 also at [BLS](https://www.bls.gov/news.release/union2.nr0.htm) |
| bls_work_stoppages, counts | 1952, 1974, 2009, 2023, 2024, 2025 | 470, 424, 5, 33, 31, 30 | 6 of 6 | Different page: [BLS factsheet](https://www.bls.gov/wsp/factsheets/summary-of-work-stoppages-in-the-united-states.htm) |
| fred_GINIALLRH | 1967, 1992, 1993, 2012, 2013, 2021, 2024, 2025 | 0.397, 0.433, 0.454, 0.477, 0.482, 0.494, 0.489, 0.490 | 8 of 8 | [FRED](https://fred.stlouisfed.org/data/GINIALLRH) |
| dol_minimum_wage | eight dates, 1938 to 2009 | 0.25 to 7.25 | 8 of 8 | [DOL](https://www.dol.gov/agencies/whd/minimum-wage/history/chart) |
| spdji_buybacks_quarterly | 2025Q3 | buybacks 249.0, dividends 168.1 | 2 of 2 | [S&P](https://www.spglobal.com/spdji/en/corporate-news/article/sp-500-q3-2025-buybacks-post-modest-62-gain-to-249-0-billion-after-declining-20-1-amidst-uncertainty-in-q2) |
| Penn World Table, Japan and Canada | seven years each, 1961 to 2023 | Japan 2000: 0.57385. Canada 1980: 0.66791. Canada 1961: 0.72064 | 14 of 14 | [Japan](https://fred.stlouisfed.org/data/LABSHPJPA156NRUG), [Canada](https://fred.stlouisfed.org/data/LABSHPCAA156NRUG) |

**Not confirmed:** World Inequality Database values and CBO tax rates by year. The pages I could open show charts without values. The logged Canada row shift is fixed.

## 3. Headline numbers recomputed with my own code

### R1

| Number | Pack | Mine |
| --- | --- | --- |
| Productivity, 1973 to 2025; 1979 to 2025 | 157.8%; 139.6% | 157.8%; 139.6% |
| Mean pay, 1973 to 2025: output price, PCE, chained CPI, BLS consumer | 120.2, 92.6, 79.6, 63.8 | 120.2, 92.6, 79.6, 63.8 |
| Gap a year, same order | 0.30, 0.56, 0.70, 0.87 | 0.30, 0.56, 0.70, 0.87 |
| CPI-U to 2024: pay, gap | 47.7%, 1.05 | 47.7%, 1.05 |
| Range of gaps, all 64 start years | 0.63 to 1.10; 0.25 to 0.76; 0.19 to 0.63 | same |
| Median hourly wage, 1979 to 2025: PCE, chained CPI, BLS consumer | 39.3, 30.0, 21.0 | 39.3, 30.0, 21.0 |
| Whole economy 1973 to 2019: net output, pay, gap (PCE) | 82.0, 78.5, 0.04 | 82.0, 78.5, 0.04 |
| Start years with a positive gap: to 2019, to 2022 | 17 of 63, 30 of 63 | same |
| Mean pay split, 1973, BLS consumer: total, price, labor share | 0.87, 0.57, 0.30 | 0.87, 0.57, 0.30 |
| Weekly full-time median, 1979 to 2025: growth and gap, BLS consumer | 20.2%, 1.50 | 20.2%, 1.50 |
| Median split, 1979, PCE, five parts | 0.06, 0.26, 0.31, 0.06, 0.50 | same, sums exactly |

Break in gap growth, my own scan with 1,999 simulated samples:

| Gap measure | Best year, mine | p, mine | Rank of 1973 | Agrees with pack |
| --- | --- | --- | --- | --- |
| Mean pay, output price | 2001 | 0.59 | 30 of 63 | Yes |
| Mean pay, PCE | 1957 | 0.32 | 24 of 63 | Yes |
| Mean pay, BLS consumer | 1960 | 0.16 | 25 of 63 | Yes |
| Mean pay, CPI-U | 1960 | 0.10 | 17 of 62 | Yes |
| EPI typical pay | 1956 | 0.27 | 19 of 62 | Yes |
| Median hourly wage, chained CPI, to 2025 and to 2019 | 2012 | 0.08, 0.015 | Not covered | Yes |
| Productivity alone; mean pay alone (PCE) | 1973 | 0.20; 0.05 | 1 | Yes |

### R2

| Number | Pack | Mine |
| --- | --- | --- |
| Real household income, 1984 to 2025: Census, CPI-U, PCE | 41.3, 25.9, 48.9 | 41.3, 25.9, 48.9 |
| Home prices (FHFA) against household income; family income | +47.6%; +37.7% | same |
| Payment over income: 1984, 2000, 2025 | 36.4, 24.2, 29.0 | 36.4, 24.2, 29.0 |
| Same-home payment index: 1984, 2000, 2025 | 100, 65.1, 80.1 | 100, 65.1, 80.1 |
| Down payment, 1984 and 2025 | 71.3, 95.0 | 71.3, 95.0 |
| Premium over income, 1996 and 2024 | 14.0, 29.5 | 14.0, 29.5 |
| Middle budget, narrow commitments: 1984, 2024 | 30.7, 39.8 | 30.7, 39.8 |
| Narrow commitments, 2025 | 40.2 | 40.2 (sum of saved parts) |
| Food; clothing, 1984 and 2025 | 16.2 to 14.1; 6.5 to 2.2 | same |
| Rent against household; family income | +5.8%; -1.3% | same |
| California; Ohio index | 199.9; 126.9 | same |

Stress test, one earner, base case. I wrote the tax rules again. Basket costs were taken from the pack's table.

| Year | Federal tax, pack and mine | Left after tax, pack and mine | Weeks of pay, pack and mine |
| --- | --- | --- | --- |
| 1985 | 1,344 | 9.0% | 40.4 |
| 1990 | 1,166 | 1.8% | 44.4 |
| 2000 | 458 | 9.1% | 42.9 |
| 2019 | -2,607 | 15.7% | 42.9 |
| 2024 | -1,245 | 10.4% | 44.0 |

### R3

| Labor share, change 1948-2000, then 2000-2025 | Pack | Mine |
| --- | --- | --- |
| BLS nonfarm business | -1.6, -8.5 | -1.6, -8.5 |
| Employees / gross domestic income | +4.1, -5.7 | same |
| Employees / net domestic income | +7.0, -5.5 | same |
| Self-employed rule A, gross; net | -0.6, -7.1; +1.9, -7.0 | same |
| Rule B; rule C; all labor | -0.7, -6.7; -0.6, -6.2; -2.9, -6.5 | same |
| Rule A net, without households | +4.9, -7.0 | same |
| Corporate gross; net | +2.1, -10.8; +6.8, -11.4 | same |
| Nonfinancial corporate gross; net | +2.8, -9.3; +7.5, -9.2 | same |

| Other | Pack | Mine |
| --- | --- | --- |
| Income parts add to 100%, 97 years, largest residual | $0.004 billion | $0.004 billion |
| After-tax profit, share of income: 1979, 2000, 2025 | 5.2, 4.3, 9.3 | 5.2, 4.3, 9.3 |
| Payout over after-tax profit: 1946-1981, 1983-2025 | 34%, 89% | 34%, 89% |
| Same: 1983-2000, 2001-2019, 2020-2025 | 79, 95, 84 | 79, 95, 84 |
| Gross investment over GDP: 1960-1981, 1983-2025 | 9.4, 9.8 | 9.4, 9.8 |
| Top 1% before tax, 1979-2019: WID, Auten-Splinter | +8.2, +4.9 | +8.2, +4.9 |
| Top 1% after tax, same | +6.5, +1.9 | +6.5, +1.9 |
| CEO ratio, 2000 to 2025: realized, granted | -14%, -37% | -14%, -37% |

**Not recomputed:** R1 power figures, date sets, hinge tests and block bootstrap. R2 two-earner and high-cost tax cases. R3 trend p-values, bend scan and rule D.

## 4. What must change

Severity: **blocker** stops a PASS. **Should fix** is needed before claims are written. **Note** is small.

### R1: REVISE

| # | Severity | Where | Problem and fix |
| --- | --- | --- | --- |
| 1 | **Blocker** | `source-inventory.md` line 37; `uncertainty.md` R1-U001 and open question 1; README point 3; E013 | **A median back to 1960 can be read.** The pack says "unreachable" and calls it the most useful missing file. Census prints it as [P60-249, Table A-4](https://www2.census.gov/programs-surveys/demo/tables/p60/249/tablea4.pdf): median earnings of full-time, year-round men and women, 1960 to 2013. It changes the timing answer. See the table below. Add the file, run the same tests, and rewrite point 3 and E013 |
| 2 | **Blocker** | `definitions.md` D003; E006, E020, E022; `uncertainty.md` question 4; `measurement-change-log.md` M006 | **EPI's deflator is named.** The pack says it is not. [EPI's page](https://www.epi.org/productivity-pay-gap/) says both lines use one spliced CPI: CPI-U to 1966, CPI-U-X1 to 1977, CPI-U-RS to 1999, chained CPI from 2000. So EPI's "net productivity" is nominal net output over a consumer price, not normal real net output. D003 does not say so. The data agree: EPI's line grew 1.20 a year from 1973 to 2019, and nominal net product over the same CPI grew 1.20 per employee hour. Real net product grew 1.30. E006 therefore has no price wedge in it, which makes it stronger evidence of a gap, not weaker. In E020 both lines may have changed deflator |
| 3 | Should fix | README point 1 | "Between 64% and 120%, depending only on the price index" leaves out CPI-U (+48% to 2024). Say so in the sentence |
| 4 | Should fix | README E020 | Says "consistent with a switch to a chained CPI". EPI now states the deflator. Say what is known and what is not (the date) |
| 5 | Should fix | E011 | Say that the 2025 SSA median had one source and could not be re-read in review |
| 6 | Note | README, "where the answer flips" | The match with net output needs PCE prices and employee hours only. The text says the first. Add the second there |
| 7 | Note | README status and "Independent review" row | Update after this review |

What item 1 shows. My calculation, using the printed 2013-dollar medians (BLS consumer prices) and nonfarm output per hour. The printed female-to-male ratio matches the two columns in all 54 years.

| Full-time, year-round workers | Growth a year, 1960-1973 | 1973-2013 | Total, 1973-2013 | Gap growth before and after 1973 | Best break year in the gap |
| --- | --- | --- | --- | --- | --- |
| Men | 2.7 | -0.1 | **-4.6%** | 0.2, then 1.9 | **1973**, first of 42, p = 0.05 |
| Women | 2.2 | 0.7 | +31.9% | 0.7, then 1.1 | 1998, p = 0.40. 1973 ranks 36th |
| Productivity | 2.9 | 1.8 | +108.3% | | |
| Mean pay, same years | | | | 0.8, then 1.0 | 2001, p = 0.21 |

- For men, 1973 is the best year, and pay alone breaks there with p = 0.001. For women it is not.
- So "1973 is never the best-supported year" holds only for the measures the pack chose. It should become: for mean pay no, for the median full-time man yes, for the median full-time woman no.
- Limits: annual earnings, not hourly. Wages only. Ends in 2013. p = 0.05 is borderline and one of many tests. No combined median for both sexes is printed.

### R2: REVISE

| # | Severity | Where | Problem and fix |
| --- | --- | --- | --- |
| 1 | **Blocker** | `evidence-pack.md` line 65 | **Wrong number.** "About 3 percent of the 1984 to 2025 gain may be the new questionnaire." The 3 percent is of the income *level*. The jump is 2,150 of a gain of 23,310, so about **9 percent of the gain** (range about 3 to 16). E001 in the register says it correctly |
| 2 | **Blocker** | `evidence-pack.md` line 100 | **CBO middle-income growth can be read.** The pack marks CBO as unreachable. [CBO's 2019 report](https://www.cbo.gov/publication/58781) prints it: average income of the middle three fifths grew 43% before and **59% after** transfers and taxes, 1979 to 2019, in PCE dollars. Every cost ratio in R2 divides by pretax cash income. A left critic will say income is overstated by more earners. A right critic will say it is understated by taxes, transfers and benefits. Only the first is tested. Add the CBO figures as a stated alternative, and say which results might change. Rent (+5.8%) could change sign. The premium and home price results are too large for that |
| 3 | Should fix | `definitions-methods.md` line 79; `evidence-pack.md` line 92; E019 limit | Standard errors for the spending survey are said to be spreadsheets only. BLS posts [PDFs for 2012 to 2022](https://www.bls.gov/cex/tables/calendar-year/mean-item-share-average-standard-error.htm). For 2022: total 1,011.94, shelter 307.20, health 338.92. They support the pack's own margin of about 1 point. Use them |
| 4 | Should fix | `evidence-pack.md` lines 10 and 47 | "About the same share is left" rests on two years. The five years are 9.0, 1.8, 9.1, 15.7 and 10.4%. Print all five |
| 5 | Should fix | E001 | No start-year test, though it is the lead finding. 1984 is a low start. Total growth to 2024 is 38.6% from 1984 and 34.7% from 1973 or 1979 |
| 6 | Should fix | `evidence-pack.md`, $400 line | 50% to 63% leaves out the peak of 68% in 2021 and no change since 2022. The register has both |
| 7 | Should fix | `evidence-pack.md` line 8 | Paid childcare is in the short answer with no dates. The series ends in 2011 and covers the third of families who paid |
| 8 | Note | `evidence-pack.md` line 7; E011 and E016 titles | "Better off", "squeeze" and "soared" are judgement words. Use "higher", "costs rose more in some states", "rose" |
| 9 | Note | `measurement-uncertainty.md` | Log the 2022 BLS correction (section 2 above) |

### R3: REVISE

| # | Severity | Where | Problem and fix |
| --- | --- | --- | --- |
| 1 | **Blocker** | README line 22; `evidence.md` lines 30, 274 to 278, 378; `competing-measures.md`, Payouts | **The investment result flips.** Gross investment was 9.4% of GDP in 1960-1981 and 9.8% in 1983-2025. Net of depreciation it fell. BEA's [net private business investment](https://fred.stlouisfed.org/data/W790RC1A027NBEA) went from **5.3%** to **3.2%** of GDP, and 2.6% in 2001-2019. The pack's own files show the same: capital spending less depreciation was 3.5% of GDP in 1946-1981 and 2.5% in 1983-2025 (a rough match, because the two series come from different accounts). The pack insists on gross against net for the labor share, then gives only gross here and lists it as evidence against decoupling. The text says net "looks weaker" with no number. Add the net series, retitle E018, and move it to "depends on the measure" |
| 2 | Should fix | E024; `evidence.md` line 380 | "Fell clearly after 2000 only in the US" rests on one source and one start year. From 1980 to 2019 the same table has France -7.4, Japan -3.6, Germany -3.5 and the US -3.3. OECD (2017) has Japan -6.1 and Canada -5.3 against the US at -4.0, late 1990s to about 2013. Say this. R1 quotes the OECD figures, so the packs disagree |
| 3 | Should fix | `competing-measures.md`, R3-C002 | Work on markups and profit shares is missing (Barkai; De Loecker, Eeckhout and Unger), as is work on weak investment (Gutierrez and Philippon) and on unions and inequality (Farber, Herbst, Kuziemko and Naidu). Review them or list them as not reviewed. These are leads from my own knowledge. I did not read them for this review |
| 4 | Should fix | README line 20 | "Fell under all 18 definitions" should carry the pack's own caution: the stricter test reaches 5% for two of them |
| 5 | Should fix | README, "1973 is not the best break year" | The scan is a fit, not a test. The register says so. The README does not |
| 6 | Should fix | `test_reproduce.py` | Pin CEO ratios and one wealth and one top-share value. A changed CEO value passes today |
| 7 | Note | README line 21; E013 title | "That fight" and "erased the record" are story words |
| 8 | Note | `VALIDATION.md` | CI has now passed on GitHub |

## 5. Do the packs contradict each other?

| Topic | Finding |
| --- | --- |
| 1973 | R1 tests gaps, R3 tests labor shares. Both say 1973 is not special. R1 item 1 now limits that |
| Labor share | R1 index 111.6 to 96.0 (2000 to 2025) is -14%. R3 63.1 to 54.6 is also about -14%. Consistent |
| Weekly pay | R2 +19.2% from 1984 (CPI-U). R1 +20.2% from 1979 (BLS consumer). Different years and prices. Consistent |
| Peers | **Conflict** on Canada and Japan. See R3 item 2 |
| Income growth | No conflict. R2's lead number starts in a low year |

## 6. October blockers

| Run | Asked for | State |
| --- | --- | --- |
| R1 | Tests run and inspected | Resolved |
| R1 | Full series with hashes | Resolved. Hashes cover extracts only, as stated |
| R1 | Start years and break candidates on full data | Resolved for the series held. **Unresolved** for medians before 1979 |
| R1 | Wages against compensation; mean against median; net and gross; deflator | Resolved, except EPI's deflator |
| R1 | Peers | Bounded |
| R2 | Tests run | Resolved |
| R2 | Matched historical panels | Resolved |
| R2 | Regions and owners against renters | Resolved for regions. Owner cost burden bounded as a gap |
| R2 | Household structure | Bounded. No size-adjusted income |
| R2 | Childcare breaks | Resolved. Good handling |
| R2 | Alternative budgets | Resolved |
| R2 | Uncertainty ranges | Partly. Wrong caveat on the lead finding. Published errors missed |
| R3 | Validator run | Resolved |
| R3 | Continuous series | Resolved |
| R3 | Self-employment, gross and net | Resolved for labor share. **Unresolved** for investment |
| R3 | Top-income dispute | Resolved. The best part of the three packs |
| R3 | Wealth implicates | Bounded. No sampling errors |
| R3 | Gross and net payouts; vintages | Resolved |
| All | Owner decisions | Resolved in `data/methodology.md` |
| All | CI seen running | Resolved for the pack branches |

## 7. What holds up

### Evidence for the thesis that survived

| Finding | Strength |
| --- | --- |
| Mean pay grew more slowly than productivity from every start year 1947 to 2010, with every price index tested, to 2025 (R1-E001, E002) | Strong |
| Median hourly wages: 21% to 39% against 140% for productivity since 1979 (R1-E003), backed by a separate BLS series (E004) | Strong |
| Labor's share fell after 2000 under every definition: 4.6 to 11.4 points to 2025 (R3-E001) | Strong in size. Mixed in the stricter test |
| After-tax profit rose from 4.3% to 9.3% of income, 2000 to 2025 (R3-E006). Also above 1965 (7.4%) | Strong as accounting |
| Payouts rose from 34% to 89% of after-tax profit (R3-E016) | Strong |
| Same-home prices up 48% against income since 1984 (R2-E005). Premiums doubled against income since 1996 (R2-E013) | Strong |

### Evidence against the thesis that survived

| Finding | Strength |
| --- | --- |
| About two thirds of the mean-pay gap since 1973, in BLS consumer prices, is two price indexes growing apart (R1-E012) | Strong, as an identity |
| Whole-economy mean pay kept up with net output, 1973 to 2019, in PCE prices (R1-E009) | Holds, but fragile |
| Real median household income rose 26% to 49% from 1984, by deflator (R2-E001) | Strong, once the caveat is fixed |
| Before 2000, most labor share measures did not fall (R3-E002) | Strong |
| Payment on a median home took less of income in 2025 than in 1984 (R2-E006) | Holds only from high-rate years |
| Food, clothing, vehicles and durables fell against income (R2-E012) | Strong |
| After-tax top 1% rise is 1.9 points in one leading series and 6.5 in another (R3-E009) | Strong as a dispute |
| CEO pay ratios are below 2000 (R3-E014) | Holds. 2000 was a peak |

**It did not survive as written:** "1973 is never the best-supported year" (R1) and "investment did not fall" (R3).

### Ready to become claims, once the gate passes

- **Strong enough:** R1-E001, E002, E003, E004, E012. R2-E005, E006, E012, E013, E019, E020. R3-E001, E002, E003, E004, E006, E009 (as a dispute), E016, E019, E020.
- **After a fix:** R1-E006, E013, E014, E020. R2-E001, E021, E026. R3-E018, E024.
- **Only with their limits in the same sentence:** R1-E009, E016, E018, E019. R2-E010, E016, E018, E022, E027. R3-E008, E010 to E014, E021, E022.
- **Not strong enough for a claim:** R1-E010, E011, E017, E022. R2-E023, E028, E031, E032, E033. R3-E005, E015, E023.

## 8. Next step

1. R1 adds Census Table A-4, reruns the tests and fixes the EPI definition.
2. R2 fixes the 3 percent line and adds the CBO figures.
3. R3 adds net investment and rewrites E018.
4. A second review looks at these five items and the should-fix list. It does not need to repeat the full audit if raw files are otherwise unchanged.

**Limits of this review.** One AI reviewer. Sampled raw values, not all of them. No microdata. No spreadsheets could be opened. Papers were not re-read, so the literature tables are unchecked.
