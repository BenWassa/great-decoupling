# Third gate review, December 31, 2026

**Issue:** [#11](https://github.com/BenWassa/great-decoupling/issues/11) · **Commit reviewed:** `acc69d4` on `claude/evidence-gate`

**Reviewer:** an AI agent that wrote none of the packs, none of the fixes and neither earlier review. This is not a human sign-off.

## Result

| Pack | Grade | Why |
| --- | --- | --- |
| R1 productivity and pay | **PASS** | Both break tests are reported together, with the correction for many tests. All answer sentences match the tables |
| R2 household costs | **PASS** | Taxes and transfers are now separate. The home price result is stated as about even, with the cause of the sign change named |
| R3 distribution | **PASS** | The pre-2000 statement now gives start years and matches the tables |

**Gate: passed. Claim-ledger drafting ([#12](https://github.com/BenWassa/great-decoupling/issues/12)) is authorized** under the repo's rule that all three runs must meet the completion criteria.

- This covers drafting the ledger only, from the findings and limits in section 6.
- It does not approve the brief, the narrative or publication. Those keep their own checks in `data/methodology.md`, including the owner's sign-off.

**Blockers:** none. The three from the second review are resolved.

## 1. No old raw value changed

| Compared | Raw files changed | Raw files added |
| --- | --- | --- |
| First review (`2ba74ff`) to now | Logs only: manifests, check logs, one second-read list | 22 |
| Second review (`468cf88`) to now | R2 manifest and check log only | 3 (CBO tax and transfer rates) |

No old manifest line was changed or removed.

## 2. New CBO rates, read again at the source

All 24 values match, and so do the six growth figures they are used with (35, 49; 37, 53; 43, 59%).

| Middle groups | 1979 | 2017 | 2018 | 2019 |
| --- | --- | --- | --- | --- |
| Average federal tax rate, middle three fifths | 19.3 | 14.9 | 13.7 | 13.9 |
| Means-tested transfers: second fifth, middle fifth | 2, 1 | 15, 5 | 15, 4 | 14, 4 |
| Of which Medicaid and CHIP | not printed | 11, 4 | 11, 4 | 11, 4 |

Sources: [2017](https://www.cbo.gov/system/files/2020-10/56575-Household-Income.pdf), [2018](https://www.cbo.gov/publication/57404), [2019](https://www.cbo.gov/system/files/2022-11/58353-HouseholdIncome.pdf). The BLS page also confirms that the 2025 CPI-U average uses 11 months.

## 3. Checks and tests

| Pack | Check | Tests |
| --- | --- | --- |
| R1 | Pass: 42 raw files, 22 source checks, 18 outputs | 28 pass |
| R2 | Pass: 149 raw files, 24 outputs | 28 pass |
| R3 | Pass: 110 raw files, 38 outputs, 586 second reads | 28 pass |

**Damage tests.** In copies outside the repository I changed one value, refreshed its hash and rebuilt the outputs. R3 CEO ratio 2015, R3 Japanese institute US share 2021, R2 CBO tax rate 2019 and 2018: the tests catch all four. The check alone catches none of them. The first two were missed last time.

I saw no GitHub Actions run for this branch.

## 4. Recomputed with my own code

| Item | Pack | Mine |
| --- | --- | --- |
| Home prices against middle income, taxes only, to 2017, 2018, 2019 | +2.9, +3.3, +2.4 | +2.8, +3.3, +2.3 |
| Same, with transfers | -1.8, -1.1, -1.8 | same |
| Rent, taxes only | +2.5, +1.1, -0.6 | +2.4, +1.0, -0.7 |
| Rent, with transfers | -2.2, -3.3, -4.7 | same |
| Widest rounding range, home prices to 2019, taxes only | +2.1 to +2.7 | +1.8 to +2.8 |
| Multiple-testing table, all 117 rows (three p-values for each of 39 series) | | all match |
| Gap series that reach back to 1973 and pass at 5%: growth test; slope test, returns to trend; slope test, wanders | 0, 11, 2 of 22 | same |
| Smallest corrected p-value for a gap, slope test: Holm; false discovery rate | 0.16; 9% | same |
| Direction after the bend, 10 of the 11 passing series rerun | Gap grows faster | same in all 10 |
| Pre-2000 labor share table, start-year counts and the tables in R3-E001 to E003 (164 cells) | | 162 match. See section 5 |

- The pack uses CBO's printed dollar averages for the taxes-only figure. I used the rounded 43%. No sign differs, at any edge of the rounding.
- My own simulations give 0.045 for mean pay with output prices (pack 0.048), and 0.027 and 0.050 for full-time men and women if the gap wanders (pack 0.025 and 0.048).

**Every answer sentence.** I printed the table value beside the numbers in the R1 README, the R2 evidence pack and its register, and the R3 README, register and closing lists. I found no wrong or contradicted sentence.

**Do the packs agree?** Yes.

| Overlap | Result |
| --- | --- |
| PCE price index, all three | Identical in every shared year |
| Median weekly full-time pay, R1 and R2 | Identical, 1979 to 2025 |
| BLS labor share, R1 index and R3 percent | Same to 2019. R1 is 0.6% lower in 2025 because of a later BLS revision, which R3-E007 states |
| CBO tax rates, R2 and R3 | Consistent |
| 2025 CPI-U | One rule. R1 leaves the year out by choice, R2 and R3 use it and flag it |

## 5. Notes, none blocking

| Pack | Where | Note |
| --- | --- | --- |
| R1 | README point 3; E017 | Women, 1997, wandering case: p = 0.048 is on the line (0.050 in my run). In the ledger write "one or two of 22" |
| R2 | Text that says "mostly Medicaid" | CBO prints this for the second and middle fifths, not for the three fifths together. The register says so. Keep it in the ledger |
| R3 | E002 table | BLS "start years that fall" is 21. One of them, 1988, is a tie. The count is 20 without it |
| R3 | E002 table | Nonfinancial corporate net from 1970 is +2.5, not +2.4 (2.454) |
| R2, R3 | CPI-U file | Six early years differ by 0.1 from the BLS table in R1 (1948: 24.0 and 24.1). The minimum wage rise from 1948 is 35 or 36% |
| R1, R3 | READMEs | Status lines still say that a third check is to come |

## 6. What may become a claim

Every sentence must also give its period, unit and population. "Start year" means: name it, and say how the answer moves.

### May become claims

| Finding | Limit the sentence must carry |
| --- | --- |
| R1-E001, E002 | Mean pay, nonfarm business. Name the price index and give the range across indexes. From 2010 to 2019 the gap is about zero with PCE or output prices |
| R1-E003, E004 | Wages only, from 1979. E004 is weekly and full-time |
| R1-E005 | Wages only. A defined job group, not a median |
| R1-E006 | EPI construction. Both lines at consumer prices, so not real net output |
| R1-E007 | An average share. The median worker's benefits are not observed |
| R1-E008 | Before depreciation. Pay of the self-employed is imputed |
| R1-E009 | PCE prices, employees' hours only, to 2019 or 2022. With BLS consumer prices the gap returns |
| R1-E012 | Mean pay, BLS consumer prices, from 1973. An identity. 46% with PCE |
| R1-E013 | Growth test only. Give the slope test beside it. Not proof of no break: the test has low power |
| R1-E014 | Splitting at 1973 is a choice. Not evidence of a break in 1973 |
| R1-E015 | Pay and productivity taken separately. A slowdown in both is not a break in the gap |
| R1-E016 | From 1979. To 2025 it depends on the test |
| R1-E017 | Both assumptions: 11 of 22, and one or two of 22. Dates run from 1968 to 2000. None survives correction |
| R1-E018 | Correlation. No controls. Shared data create part of it |
| R1-E019 | UK only. From 2000 about even, from 2007 pay lags. Do not rank against the US |
| R1-E020 | EPI's published figures. The date and full reason of the change are not known |
| R1-E021 | "Mostly". Name the study and years |
| R1-E023 | By sex, full-time all year, annual pay, no benefits. No combined median |
| R1-E024 | Men only. Best-fitting year, not significant (p 0.055 to 0.31). Not true for women. Give the slope test |
| R2-E001 | Pretax cash income. Start year and price index. 2025 CPI-U has 11 months |
| R2-E002 | Between the named years. Survey margin |
| R2-E003 | Families, not households. No break year is claimed |
| R2-E004 | Full-time workers. Name the price index |
| R2-E005 | Pretax income and the start year. For 1979 to 2019 give +2.4% after taxes and -1.8% with transfers in the same sentence |
| R2-E006 | Start year. Principal and interest only |
| R2-E007 | A hypothetical buyer. Pretax household income |
| R2-E008 | A ratio of two medians. Homes of unchanged size also rose in price |
| R2-E009 | Start year and income measure. All households' income, not renters' |
| R2-E010 | Give the range since 2011 (46 to 51%). Two different surveys |
| R2-E011 | Two states as examples. End year. All households' income |
| R2-E012 | Quality-adjusted prices (not food) |
| R2-E013 | Households with employer coverage. Pretax income. Most of the rise came by 2013 |
| R2-E014 | Those with such coverage. Not to be added to median income |
| R2-E015 | To 2019. Leaves out premiums. An average |
| R2-E016 | List or net, and the 2012-13 peak. Latest net prices are projections |
| R2-E017 | Borrowers only. An average. Lower since 2011-12 |
| R2-E018 | 1985 to 2011. The third of families who paid |
| R2-E019, E020 | Share of spending, not of income. 2012 to 2022 is not significant for E019 |
| R2-E021, E022 | A modelled family. All five years. The high-cost case rests on weaker fee data |
| R2-E024 | Married couples with a child under six. Averages, and their incomes rose fast |
| R2-E025 | Three years only. 2020 is a pandemic year |
| R2-E026 | From 2013, with the 2021 peak. The $400 is not indexed |
| R2-E027 | Families with debt. Survey years shown |
| R2-E029 | To 2022. Same item prices assumed for everyone |
| R2-E030 | Named years only. The end year matters |
| R2-E034 | 1979 to 2019 only. All three income versions together. An average of a wide band. Medicaid is counted at its cost to government. Taxes-only is our calculation |
| R3-E001 | From 2000. Stricter test: one or two of 16 |
| R3-E002 | Definition and start year in the sentence |
| R3-E003 | Name the self-employment rule |
| R3-E004 | Start year (the net rise needs 1947 to 1951). Depreciation is estimated |
| R3-E006 | An accounting match. 2000 was a low year for profit |
| R3-E007 | The 2025 level is implied, not printed by BLS |
| R3-E008, E009 | All sources, as a dispute. End year. 2020 to 2022 is preliminary in one source |
| R3-E010 | CBO, households, 2000 to 2019. Later values are rounded |
| R3-E011 | Never across 1993 or 2013. Before taxes and noncash benefits |
| R3-E012, E013 | Name the vintage. Fed values between surveys are modelled |
| R3-E014 | Both pay measures. Largest firms only. Give the 2021 peak |
| R3-E016 | Nonfinancial corporations. Includes mergers. Dates do not show an effect of the 1982 rule |
| R3-E017 | 1997 to 2016 for all firms. S&P 500 is a different group |
| R3-E018 | Gross and net together, with the periods and the start-year count |
| R3-E019, E020 | Period and unit |
| R3-E021 | Federal rate. Name the price index |
| R3-E022 | Give 1979 and 1986 as starts. Federal taxes only |
| R3-E024 | Start year and source. Context only |

### May not become claims

| Finding | Why |
| --- | --- |
| R1-E010, E011 | Need verification. The split is approximate and the 2025 median has one source |
| R1-E022 | Not usable. Two sectors |
| R2-E023 | Leaves out unemployment benefit, savings and insurance |
| R2-E028 | A national aggregate. It does not describe typical households |
| R2-E031 | Not prices relative to income |
| R2-E032, E033 | Not usable. Method breaks |
| R3-E005 | A comparison of fit, not a test |
| R3-E015 | Needs verification. The samples are not comparable |
| R3-E023 | Two trending series. Shows neither a link nor its absence |

## 7. Limits that remain

- No middle-income figure after taxes exists here for any year after 2019, when home prices rose most.
- No hourly or all-worker median before 1979. No observed median of total pay.
- Break tests have low power. "Not significant" is not "no break".
- Top income shares and CEO pay stay disputed. Peer data are thin.
- Some major tables are spreadsheets or need a browser. Each pack lists them as unreachable, with what it leaves open.
- Raw data were read through a web reader. A hash protects the saved copy, not the publisher's file.
- The owner has not confirmed the working defaults in `data/methodology.md`, such as the peer list.

**Limits of this review.** One AI reviewer. I read again only the new raw files and relied on the second review's 372 values for the rest. No papers were audited. Four web pages were opened.
