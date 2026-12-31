# R1 response to the independent review of December 31, 2026

This answers the R1 table in the gate review of December 31, 2026 (section 4). Each point was checked against its source first. This file does not grade the pack.

| # | Item | What was done | Where |
| --- | --- | --- | --- |
| 1 | Blocker: a median back to 1960 can be read | Confirmed and added. A search also found the same medians in later Census slide tables, to 2021 (CPI-U-RS) and to 2022 (chained CPI), and first-published values for 2023 to 2025. They are separate series. Same grid, break scan and date sets run, for men and women apart, with consumer, PCE and output prices. The 1973 finding now differs by sex | E013, E014, E017, E023, E024, U001, U014, U015, README points 3 and 4, D020, fig3 |
| 2 | Blocker: EPI's deflator is named | Confirmed on EPI's page and in its data library. A rebuild from BEA data gives +73.5% for 1973 to 2019 against EPI's +74.0%, and +82.0% at the price of net output. D003 corrected. E006 now says there is no price wedge. E022 rebuilt with matching prices, the mixed versions withdrawn | D003, D009, X009, E006, E020, E022, C001, M006, epi_deflator_check.csv |
| 3 | CPI-U left out of README point 1 | Added in the same sentence: 48% to 2024 | README |
| 4 | E020 wording | Known and unknown parts stated. The spliced CPI explains about 6 of the 10 points | README, E020 |
| 5 | 2025 SSA median has one source | Stated. Tried again: the readable copy still ends in 2023 and SSA's single-year page does not allow automated reading. The 2023 ratio (1.48) is now shown beside it | README, E011 |
| 6 | Net-output match needs PCE and employee hours | Both conditions now in the sentence | README point 5 |
| 7 | README status | Updated | README |

## Where our numbers differ from the review

| Review | Here | Why |
| --- | --- | --- |
| Men, gap break in 1973: p = 0.05, first of 42 years | p = 0.055, first of 40 | Trimming rule and random draws. It sits on the line, so it is not called significant |
| Men's pay alone: p = 0.001 | p = 0.0045 | Same reasons. Same conclusion |
| "Wages only" | Wages and net self-employment income | Census definition of earnings (P60-282, page 8) |
| "Ends in 2013" | To 2021 and 2022 in single tables, 2025 joined | With the later years the men's result weakens (p 0.10 to 0.31), but 1973 stays the best year |

The review was right on every point of substance. None was rejected.
