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
