# R2 response to the gate review

Answers the R2 part of the independent gate review of December 31, 2026 (`research/reviews/2026-12-31-gate-review.md`, commit reviewed 2ba74ff). The pack is not graded here.

| # | Item | What was done | Where |
|---|---|---|---|
| 1 | Blocker: "3 percent of the gain" | Confirmed wrong. Now: about 3% of the level, about 9% of the gain from 1984 to 2024, range 3 to 16. The share is computed and tested | Evidence pack, contested points; R2-E001; `uncertainty.csv`; measurement log, section 1 |
| 2 | Blocker: CBO middle-income growth | Confirmed readable: 43% before and 59% after transfers and taxes, 1979 to 2019. Added, with the 2017 and 2018 editions as an end-year check and 2023 levels from the September 2026 report. All costs with data for matching years are set against five income measures. **Two results flip: rent (+7.0% to -4.7%) and same-home prices (+10.2% to -1.8%).** List tuition, new-home prices and medical prices still rose faster. Goods and monthly payments still fell | R2-E034; R2-E001, E005, E009, E012, E013, E016; `cost_vs_middle_income.csv`; exhibits section 3; definitions M7 |
| 3 | Standard errors for the spending survey | 11 BLS PDFs (2012 to 2022) read, 12 items each. One year's narrow share is known to within 0.7 to 1.2 points. The rise since 1984 is far above that; the rise from 2012 to 2022 (1.4, margin 1.5) is not. Our stand-in stays only for years without printed errors | R2-E019, E020; `ce_share_errors.csv`; definitions section 7 |
| 4 | "About the same share is left" | All five years printed (9.0, 1.8, 9.1, 15.7, 10.4%). Reading changed to "no steady direction" | Evidence pack, short answer and flips table; measurement log, section 2 |
| 5 | No start-year test on R2-E001 | Every start year from 1967 to 2023, growth to 2024 with margins. 38.6% from 1984, 34.7% from 1973 or 1979, 16.3% from 1999 | R2-E001; `income_start_years.csv`; evidence pack |
| 6 | $400 line | Peak of 68% in 2021 and 63% in every year since 2022 added | Evidence pack, short answer and first list |
| 7 | Childcare without dates | Dated 1985 to 2011, and limited to the third of working mothers' families who paid | Evidence pack, short answer; R2-E018 |
| 8 | Judgement words | "Better off", "squeeze", "soared", and "jumped" for late payments replaced | Evidence pack; titles of R2-E011, E016, E027 |
| 9 | 2022 BLS correction | Logged. The new PDFs show a second one, for 2020 (utilities and total, 11 dollars). Neither moves a share by as much as 0.03 points | Measurement log, section 1; `verification.csv` |

## Where the evidence differs from the review

- **Item 2, home prices.** The review expected the home price result to be too large to change. It is not, over the years CBO covers. Same-home prices rose 56.1% in PCE prices from 1979 to 2019, and middle income after transfers and taxes rose 59%. The 2017 and 2018 editions agree. The review's 48% lead runs from 1984 to 2025, and most of it came after 2019, where no CBO figure for the middle exists. The review was right that rent could change sign.
- **Item 2, premiums.** We agree the result is too large to flip, but give no ratio: CBO has no printed 1996 value, and its income already contains employer premiums.
- **Item 5, "1984 is a low start".** Partly. Growth from 1984 is above growth from 1973 or 1979, but below growth from 1981, 1982 or 1983.

## Still open

Annual CBO income for the middle, and anything after 2019, is in spreadsheets we could not read. Whether home prices and rent outran after-tax income by 2025 is not known from this pack.

## Second gate review, December 31, 2026

Answers the R2 rows of the second gate review (sections 1 and 6, commit reviewed 468cf88). Not a grade.

| # | Item | What was done | Where |
|---|---|---|---|
| 1 | Blocker: the home price result does not flip on taxes | Confirmed. CBO prints average federal tax rates for the middle three fifths of 19.3% (1979) and 13.9% (2019). Added by script as a sixth income measure: income after taxes only grew 52.4%. Same-home prices are then +2.4% (range +2.1% to +2.7% from rounding), and -1.8% only once transfers are counted. All text now says "about even", and names transfers, mostly Medicaid, as what moves the sign | Evidence pack (short answer, both lists, flips table, "Which income"); R2-E005, E009, E034; `cost_vs_middle_income.csv`; exhibits section 3; definitions M7 and section 3 |
| 2 | How far "mostly Medicaid" is supported | CBO prints it for single fifths only: 11 of 14 percent in the second, 4 of 4 in the middle, 2019. No figure for the three fifths together, so no "without Medicaid" growth is given | R2-E034; measurement log, section 3 |
| 3 | End years, not asked for | The 2017 and 2018 CBO editions print the same rates. Home prices stay ahead on taxes alone in both (+2.9%, +3.3%). Rent on taxes alone changes sign: +2.5%, +1.1%, then -0.6% to 2019 | R2-E009, E034 |
| 4 | 2025 CPI-U without a flag | Read on the BLS page: 11 months, October not collected. One rule written down. Every register row that uses it now says so, and a test checks this | Definitions section 3; R2-E001, E004, E009, E012, E017, E018, E026; evidence pack |

A read of every summary sentence against the tables found these too:

| Statement before | Now |
|---|---|
| E016: list tuition rose to 11.9% of family income in 2017-18, then fell | The peak was 13.0% in 2012-13. Net tuition peaked then too (4,450). From 2010 to 2023 list tuition fell 15.4% against household income |
| Evidence pack: Ohio home prices "flat until 2019" | They rose to 129.6 by 2005 and fell back to 100.6 |
| E031: "the ranking changes with the base" | The order of the six countries is the same from 1985 and from 2000. Only the distances change |
| E025: the dual-earner share "peaked in the 1990s" | The pack holds three years only. Now "lower in 2020 than in 1996" |
| E009 title: rent rose "about as fast as income" | True from 1984 (+5.8%), not from 2000 (+13.7%). Title changed |
| E013: KFF worker share is "flat" | Same at both ends, but 28.9% in 2016. Reworded |
| E022 title: little change "unless childcare is full-price" | That case also has high rent. Reworded, all five years printed |
| Evidence pack: one earner has "little left" in all five years | 1.8% to 15.7%. Range printed |
| Short answer: premiums and list prices outran income | True from 1996 and 1984. Not of list prices since 2010. Dates added |
| E005: new-home ratio peaked "in 2021 to 2022" | 2022 |
| E010: "flat to slightly down since 2011" | It was 46% in 2019 and 49% in 2024. Range printed |
| E026: 2013 was "just after a deep recession" | Removed: not in our data |
| E015: health's budget share rose "because of" premiums | "Mostly because of": other health spending also rose |

Nothing was rejected.
