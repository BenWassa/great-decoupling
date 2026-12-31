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

## Second review, December 31, 2026

This answers the R1 rows of the second gate review (sections 1 and 6). It does not grade the pack.

| # | Item | What was done | Where |
| --- | --- | --- | --- |
| 1 | Blocker: the README left out the slope test | Confirmed from the table: 11 of 22 series pass if the gap returns to trend, two under both assumptions. Both tests are now in point 3 and in both evidence lists. E017 gives all 22 results, with the women's result and CPI-U to 2019 | README, E013, E015, E016, E017, E024, C004, U008 |
| 2 | Multiple-testing table covers one test only | Extended by script to the slope test under both assumptions. No gap series survives either | multiple_testing.csv, methods.md, U010 |
| 3 | "3% less to 14% more" can be misread | Now "-3% to +14%" | README point 4 |
| 4 | D015 and U004 say no 2025 CPI-U average exists | Confirmed on the BLS page: the average uses 11 months. Leaving it out is now stated as our choice | D015, U004, methods.md |

A read of every summary sentence against the tables found these too:

| Statement before | Now |
| --- | --- |
| E011: the mean-to-median pay ratio "peaked at 1.54 in 2012" | It was slightly higher in 2014 and 2021 (1.55). "Stayed between 1.52 and 1.55 to 2021" |
| README point 5: the net-output match "needs" PCE prices | The price of net output gives nearly the same small gap (0.06). Reworded |
| E014: the gap grew faster later "at every split year" with consumer prices | True for mean pay. Not for production wages or EPI pay. Limited to mean pay |
| E016: the slowdown after 2012 "is not significant" to 2025 | True in the growth test. The slope test passes in one of two cases. Both stated |
| E018: pay and productivity "still" move together, slopes 0.5 to 0.8 | To 2019 the slopes are 0.3 to 0.6, and before 1973 they were lower for mean pay. Both added |
| E019: UK pay grew faster than output | From 2000 about even, from 2007 slower. Added to the README row |
| U009: best break years "do not change much" | Several move, by up to 30 years. Corrected |
| README point 1 and C001 left raw CPI-U out of two ranges | Added |
