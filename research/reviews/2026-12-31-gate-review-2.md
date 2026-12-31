# Second gate review, December 31, 2026

**Issue:** [#11](https://github.com/BenWassa/great-decoupling/issues/11) · **Commit reviewed:** `468cf88` on `claude/evidence-gate`

**Reviewer:** an AI agent that wrote none of the packs, none of the fixes and not the first review. This is not a human sign-off.

## Result

| Pack | Grade | Why |
| --- | --- | --- |
| R1 productivity and pay | **REVISE** | One blocker. The README says no break in the gap passes the 5% test. The pack's own second test says otherwise for 11 of 22 series |
| R2 household costs | **REVISE** | One blocker. The new home price "flip" is credited to taxes and transfers. Taxes alone do not flip it. It needs Medicaid counted as income |
| R3 distribution | **REVISE** | One blocker. "There is no pre-2000 fall" in employee, net or corporate labor shares is contradicted by the pack's own tables |

**Gate: not passed. Claim-ledger drafting ([#12](https://github.com/BenWassa/great-decoupling/issues/12)) is not authorized.** The rule needs all three to pass.

- All five blockers from the first review are resolved.
- The data are sound: 372 values re-read, no mismatch. Every number I recomputed agrees, apart from small differences in simulated p-values.
- The three new blockers are in the text, not the data. Each needs a few sentences changed and no new source.
- The R3 sentence was already there at the first review, which missed it. The R1 sentence and the R2 finding came with the fixes.

## 1. Blockers

### R1: the README leaves out a test that points the other way

**Where:** `research/R1/README.md` line 11 (point 3), line 25 (E024) and line 36 (E013); `evidence-review.md` line 43 (E017).

The README says: "No break in any gap series that reaches back to 1973 passes the usual 5% test." That is true for test 1 (a shift in yearly growth). The pack also runs test 2 (a change in slope), in `break_tests_level_hinge.csv`. The README never mentions it.

| Slope change, longest sample | Best year | p, gap returns to trend | p, gap wanders (safer) | Mine |
| --- | --- | --- | --- | --- |
| Mean pay, output price | 2000 | 0.048 | 0.29 | 0.036, 0.30 |
| Mean pay, PCE | 1978 | 0.029 | 0.18 | 0.030, 0.18 |
| Mean pay, BLS consumer | 1970 | 0.033 | 0.11 | 0.031, 0.11 |
| Mean pay, CPI-U, to 2024 | 1968 | 0.008 | 0.055 | Not run |
| Full-time men, to 2013 | 1978 | **0.007** | **0.025** | 0.005, 0.022 |
| Full-time men, chained CPI, to 2022 | 1974 | 0.040 | 0.17 | 0.045, 0.20 |
| Full-time women, to 2013 | 1997 | **0.015** | **0.048** | 0.019, 0.048 |

- 11 of the 22 series pass under the first assumption. Two pass under both. Mean pay with CPI-U to 2019 also passes both (0.004, 0.028).
- E017 reports the men's result. It leaves out the women's and the CPI-U result to 2019.
- **Fix:** say that the growth test finds no significant break, the slope test does for half the series if the gap returns to trend, and only two hold under the safer assumption. Say that the dates run from 1968 to 2000. Complete E017. Say that the multiple-testing table covers test 1 only.

### R2: the home price result does not flip on taxes

**Where:** `research/R2/evidence-pack.md` lines 9, 33, 48 and the "Which income" point; `findings.md` E005 and E034 (title and calculation).

The CBO inputs are right and the years and price index line up. The problem is what the text says causes the flip. The same CBO report prints average federal tax rates for the middle three fifths: 19.3% in 1979 and 13.9% in 2019 ([PDF, page 18](https://www.cbo.gov/system/files/2022-11/58353-HouseholdIncome.pdf)). That lets taxes be tested alone.

| Growth of middle income, 1979 to 2019 | Growth | Same-home prices | Rent |
| --- | --- | --- | --- |
| Before transfers and taxes (CBO) | 43% | +9.1% | +6.0% |
| After federal taxes only (my calculation) | 52.4% | **+2.4%** | -0.6% |
| After transfers and taxes (CBO) | 59% | **-1.8%** | -4.7% |

- Rounding moves the home price figure in the middle row between +2.1% and +2.7%, so the sign holds.
- The rest of the step is means-tested transfers. In the middle fifth CBO puts these at 4% of income in 2019, and Medicaid and CHIP also at 4%. In the second fifth it is 14% and 11%. So it is mostly Medicaid, valued at its cost to government. It cannot pay for a house.
- The "before" figure also holds employer premiums and Medicare.
- The register's limit says part of the growth is health spending. It does not say that the home price result depends on it. The short answer says nothing.
- **Fix:** add the taxes-only row. Say "about even, and ahead of income if Medicaid is left out". Change "what flips it" to "counting Medicaid and other transfers as income". Rent is about even on taxes alone and falls behind only with transfers.

### R3: "no pre-2000 fall" is wrong as written

**Where:** `research/R3/evidence.md` lines 401 and 403.

Line 401 says: "There is no pre-2000 fall in corporate, net or employee-compensation labor shares."

| Change to 2000, points | From 1948 | From 1970 | From 1979 | From 1980 | Start years (of 44) that fall |
| --- | --- | --- | --- | --- | --- |
| Employees / gross income | +4.1 | -1.8 | -0.6 | -1.1 | 14 |
| Employees / net income | +7.0 | -0.7 | -0.6 | -1.8 | 12 |
| Rule A, net | +1.9 | -0.4 | -0.1 | -0.6 | 4 |
| Corporate, gross | +2.1 | -0.5 | +0.3 | -0.2 | 3 |
| Corporate, net | +6.8 | +2.2 | +1.8 | +0.6 | 0 |

- E001's own table shows the falls from 1979. E002 counts 8 start years with a significant downward trend for employees over gross income.
- Line 403 says employee pay was a larger share of net income in 2025 than in 1948. True, but only for starts in 1947 to 1951. E001 says so. This line does not.
- **Fix:** "From 1948 these shares held or rose to 2000. From 1970 or 1980 most fell by under 2 points. The corporate net share did not fall from any start." Add the start years to line 403.

## 2. Checks and tests

| Pack | Check | Tests |
| --- | --- | --- |
| R1 | Pass: 42 raw files, 22 source checks, 18 outputs | 26 pass |
| R2 | Pass: 146 raw files, 24 outputs | 26 pass |
| R3 | Pass: 110 raw files, 38 outputs, 586 second reads | 24 pass |

GitHub Actions passed on the three fixed pack branches (runs 52920841871, 52920362555, 52920396945). I saw no run for the merged commit.

**Damage tests.** In copies outside the repository I changed a raw value, refreshed its hash and rebuilt the outputs.

| Changed value | Check | Tests |
| --- | --- | --- |
| R3 CEO ratio 2000, 379.6 to 397.6 (**missed last time**) | **Caught** | **Caught** |
| R3 net nonresidential and net business investment, 1973 | Caught, both | Caught, both |
| R3 OECD Japan; Penn World Table US 2000; WID after tax 2019 | Caught, all three | Caught, all three |
| R1 men's median 1973 | Caught | Caught |
| R1 men's median 2025; R2 CBO 59%; R2 shelter error 2022; R2 rent 1979 | Missed | Caught, all four |
| R3 CEO ratio 2015 | **Missed** | **Missed** |
| R3 JILPT US share 2021 (used in E024) | **Missed** | **Missed** |

## 3. First review items, checked against files and sources

| Pack | Item | State |
| --- | --- | --- |
| R1 | 1 Census medians from 1960 | Resolved. But the new README sentence is wrong (section 1) |
| R1 | 2 EPI deflator | Resolved. EPI's page says what the pack now says |
| R1 | 3 CPI-U in the sentence; 4 E020 wording; 6 employee hours; 7 status | Resolved |
| R1 | 5 SSA 2025 median | Resolved by disclosure. Still one source |
| R2 | 1 Wrong 3 percent | Resolved |
| R2 | 2 CBO income | Added correctly. The reading is the new blocker |
| R2 | 3 BLS standard errors | Resolved |
| R2 | 4 Five years; 5 start years; 6 $400 peak; 7 childcare dates; 8 words; 9 BLS correction | Resolved |
| R3 | 1 Net investment | Resolved. The correction to the first review (5.3 to 3.2 is not nonresidential) is right |
| R3 | 2 Peers | Resolved. No conflict with R1 now |
| R3 | 3 Papers | Resolved as an inventory. Several read only in part, as stated |
| R3 | 4 Stricter test; 5 scan is not a test; 7 words; 8 CI | Resolved |
| R3 | 6 Pinned values | Resolved for the values named. Gaps remain (section 2) |

## 4. Raw values re-read

All match. The web reader serves stored copies, so a match proves careful copying and not that the publisher is right.

| Data | Points | Page |
| --- | --- | --- |
| Census medians to 2013, 15 years, men and women, with errors and ratios | 63 | [Table A-4](https://www2.census.gov/programs-surveys/demo/tables/p60/249/tablea4.pdf) |
| Census medians to 2022, 15 years, men and women, with ratios | 45 | [Census slides 2023](https://www.census.gov/content/dam/Census/newsroom/press-kits/2023/iphi/20230912-iphi-slides-income.pdf) |
| 2025 medians and ratio | 3 | [P60-289](https://www2.census.gov/library/publications/2026/demo/p60-289.pdf) |
| BEA gross, net and depreciation, nonresidential; net private; net business | 83 | FRED [PNFIA](https://fred.stlouisfed.org/data/PNFIA), [A593](https://fred.stlouisfed.org/data/A593RC1A027NBEA), [A753](https://fred.stlouisfed.org/data/A753RC1A027NBEA), [A557](https://fred.stlouisfed.org/data/A557RC1A027NBEA), [W790](https://fred.stlouisfed.org/data/W790RC1A027NBEA) |
| BLS means and standard errors, 12 items, 2012 and 2022 | 48 | [2012](https://www.bls.gov/cex/tables/calendar-year/mean-item-share-average-standard-error/cu-income-quintiles-before-taxes-2012.pdf), [2022](https://www.bls.gov/cex/tables/calendar-year/mean-item-share-average-standard-error/cu-income-quintiles-before-taxes-2022.pdf) |
| OECD labor share changes, seven countries, four columns | 28 | [OECD](https://one.oecd.org/document/ECO/WKP(2017)5/en/pdf) |
| JILPT labor shares, six countries, two measures | 102 | [JILPT](https://www.jil.go.jp/kokunai/statistics/databook/2026/01/d2026_1T-19.pdf) |

Read by eye and also matching, not in the 372: CBO growth of 35 and 49% (to 2017), 37 and 53% (to 2018), 43 and 59% (to 2019), and their dollar averages.

## 5. Recomputed with my own code

| Item | Pack | Mine |
| --- | --- | --- |
| Men, 1973 to 2025: BLS consumer, chained CPI, PCE | -2.8, +6.6, +14.3 | same |
| Women, same | +44.1, +58.0, +69.4 | same |
| Gaps: men; women | 1.88, 1.70, 1.56; 1.12, 0.94, 0.81 | same |
| Men, growth test to 2013 | 1973, p = 0.055, first of 40 | 1973, p = 0.062, first of 42 |
| Men, growth test to 2022 and 2025 (chained) | 1973, p = 0.17, 0.21 | 1973, p = 0.17, 0.22 |
| Men, pay alone, to 2013; 2022 | p = 0.0045; 0.02 | 0.0035; 0.03 |
| Women, growth test to 2013 | 1998, p = 0.38, 1973 is 34th of 40 | 1998, p = 0.37, 36th of 42 |
| Chance of finding a true 1 point shift: men to 2013 | 22% | 24% |
| Same, mean pay: output price; PCE | 63%; 59% | 67%; 60% |
| Costs against CBO income after, to 2019: homes, new homes, rent, tuition | -1.8, +9.0, -4.7, +170.5 | same |
| Same for homes and rent, to 2017 and 2018 | -1.8, -1.1; -2.2, -3.3 | same |
| Household income 1979 in current dollars, derived | consistent | 16,465 |
| Narrow budget share, 2012 to 2022 | +1.4, margin 1.5 | +1.4, margin 1.5 (1.8 if parts move together) |
| Taxes, one and two earners, all cases, five years (30 cases) | | all 30 match within $1.50 |
| Two earners, share left, 1985 and 2024: base; high cost | 48.8, 46.6; 26.3, 19.4 | same |
| Nonresidential investment, 1960-1981 to 1983-2025: gross; net | 11.85 to 13.06; 4.19 to 3.03 | same |
| Business net investment | 5.26 to 3.24 | same |
| Dividing years with lower net investment | 61 of 61; 47 of 47 | same |
| Labor share trend, 2000 to 2025, points a decade: BLS; corporate gross | -2.83; -3.26 | same |
| Stricter test: BLS; corporate gross | p = 0.030; 0.048 | 0.036; **0.055** with small-sample tables |
| Payouts over profit | 34 to 89% | same. Later average is higher at every dividing year from 1955 to 2015 |

**Is the CBO income concept used fairly?** Mostly. Both sides use PCE and the same years. CBO's group is an average of a wide band and is not size-adjusted in dollars, and the pack says so. In PCE prices the Census median rose 41.7%, close to CBO's 43% before taxes. The unfair step is the one in section 1.

## 6. Should fix and notes

| Pack | Severity | Where | Problem |
| --- | --- | --- | --- |
| R1 | Should fix | README line 12 | "The median rose 3% less to 14% more for men" can be misread. Say "changed by -3% to +14%" |
| R1 | Should fix | `definitions.md` D015; `uncertainty.md` U004 | Says no 2025 CPI-U average exists. [BLS](https://www.bls.gov/cpi/additional-resources/2025-federal-government-shutdown-impact-cpi-faq.htm) says it computes one from 11 months. Leaving it out is a choice. Say so |
| R2, R3 | Should fix | R2 E001, E004, E018, E026; R3 E021 | Use a 2025 CPI-U value without saying that October is missing. R1 leaves it out. The packs should agree or explain |
| R3 | Should fix | README line 20; E001 | "Two of 16" at the 5% level is one of 16 with small-sample tables. Say "one or two" |
| R3 | Should fix | `test_reproduce.py` | Pin the JILPT values used in E024 and the CEO years quoted in E014 |
| R3 | Note | `evidence.md` line 289 | Missing comma after "start years" |
| R3 | Note | `evidence.md` line 408 | "Similar" rate for the top 1%: it fell 2.7 points. Give the number |

**Conflicts between packs:** only the 2025 CPI-U handling. The Canada and Japan conflict is gone.

## 7. What may become a claim

**Nothing yet.** This list applies only after all three pass.

| Finding | Limit that must be in the sentence |
| --- | --- |
| R1-E001, E002 | Mean pay, nonfarm business. Name the price index |
| R1-E003, E004 | Wages only, from 1979 |
| R1-E006 | EPI construction. Both lines at consumer prices |
| R1-E012 | Mean pay, BLS consumer prices, from 1973. An identity |
| R1-E023 | Full-time all year, by sex. No benefits. Annual pay |
| R2-E001 | Pretax cash income, start year, price index |
| R2-E006 | Start year. Principal and interest only |
| R2-E007 | Hypothetical buyer, pretax household income |
| R2-E012 | Quality-adjusted prices (not food) |
| R2-E013 | Households with employer coverage. Pretax income |
| R2-E019, E020 | Share of spending, not of income |
| R2-E021 | A modelled family. All five years |
| R2-E026 | From 2013, with the 2021 peak. Not indexed |
| R3-E001 | From 2000, with the stricter test |
| R3-E003, E004 | Start year. Depreciation is estimated |
| R3-E006 | An accounting match. 2000 was a low year for profit |
| R3-E009 | Both series, as a dispute |
| R3-E016 | Nonfinancial corporations. Includes mergers |
| R3-E018 | Gross and net together, with the periods |
| R3-E019, E020 | None beyond the period and unit |
| R3-E024 | Start year and source |

| Group | IDs |
| --- | --- |
| Only after the blockers are fixed | R1-E013, E014, E017, E024. R2-E005, E009, E034. R3-E002 |
| Only with every limit from the register in the same sentence | R1-E005, E007, E008, E009, E015, E016, E018, E019, E020, E021. R2-E002, E003, E004, E008, E010, E011, E014 to E018, E022, E024, E025, E027, E029, E030. R3-E007, E008, E010 to E014, E017, E021, E022 |
| May not become claims | R1-E010, E011, E022. R2-E023, E028, E031, E032, E033. R3-E005, E015, E023 |

## 8. Next step

1. Fix the three blockers. Search each pack for the same statement elsewhere.
2. Fix the CPI-U, wording and test gaps in the same pass.
3. A short third check of those lines and rebuilt outputs is enough. The data and the rest of the packs need no further audit if raw files do not change.

**Limits of this review.** One AI reviewer. A sample of raw values, not all. Stored copies of web pages. No spreadsheets or microdata. The papers were not audited: I opened four abstracts or drafts, and two of the numbers checked (a markup from 21% to 61%, a union premium of 10 to 20 log points) agree with the pack. The taxes-only figure in section 1 uses rounded CBO numbers.
