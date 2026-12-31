# R1 uncertainty, rejected measures and open questions

## Coverage

| ID | Gap | Effect | Handling |
| --- | --- | --- | --- |
| R1-U001 | Before 1979 the only medians are annual, full-time and split by sex (from 1960). No *hourly* or all-worker median exists in the pack before 1979 | Whether hourly median pay separated in 1973 cannot be tested. The Census medians answer differently for men and women (E024) | Both sexes always shown. No combined figure is made |
| R1-U014 | Census medians change method: age limit and coverage around 1980 and 1989, new income questions in 2013, new processing in 2017, new population weights in 2020 | At 2013 women's level is about 1% lower under the new questions, men's about the same. 2020 is high because low-paid jobs were lost | P60-249 (old questions to 2013) and the later tables are tested separately. End year 2019 also shown |
| R1-U015 | The 2023 to 2025 medians come from three reports | The 2024 ratio was 0.809 at first and 0.806 a year later | Only in series marked joined |
| R1-U002 | No observed median of total compensation exists | Benefits of the median worker are unknown | Not estimated |
| R1-U003 | BEA employee hours end in 2022 | E009 cannot reach 2025 | Reported to 2019 and 2022 |
| R1-U004 | October 2025 CPI does not exist | No 2025 CPI-U result | Dropped. BLS real compensation includes BLS's own fill |
| R1-U005 | October 2025 CPS was not collected | 2025 medians rest on fewer months | 2024 end year also in the grid |
| R1-U006 | Peers: only the UK computed | No statement about how unusual the US is | Said plainly |

## Statistical uncertainty

| ID | Issue | Size |
| --- | --- | --- |
| R1-U007 | **Low power of the break tests.** A true shift of 1 pp a year at 1973 is found 26% to 65% of the time for seven of the eight mean and production-worker gap measures, and 14% to 24% for full-time medians. A shift of 0.5 pp is found 7% to 30% of the time in the first group | "No break found" must not be reported as "there was no break" |
| R1-U008 | Trend tests depend on whether the gap wanders or returns to trend | p moves from about 0.03 to 0.06 to 0.29 (E017) |
| R1-U009 | Trimming and end year | Best years do not change much. Median-gap significance does (E016) |
| R1-U010 | 39 series tested several ways | None of the 25 main gap tests survives a correction for multiple testing (multiple_testing.csv). Of the pay series tested alone, EPI typical pay and the median full-time man come closest (Holm 0.056 and 0.059, false discovery rate 3%) |
| R1-U011 | CPS sampling error is not published with the annual series used | Unknown here. A change of a few dollars in one year is noise |
| R1-U012 | Rounding of the EPI median to 0.1% and the chained CPI to 0.1 | Under 0.01 pp a year over 40 years |
| R1-U013 | 2020 to 2022 job mix | Mean and median wages jumped in 2020 because low-paid jobs disappeared. Results are given to 2019 as well |

## Measurement disputes that stay open

- **Deflators.** CPI-U, CPI-U-RS, chained CPI and PCE give 1973 gaps from 0.56 to 1.05 pp a year. The chained series is a Census splice.
- **Price of output.** Quality adjustment of computers and software lowers output prices and widens the price wedge. Whether that is a pay issue is contested.
- **Self-employed.** NFB pay imputes their labor income. The employee-only measure (E009) leaves it out. The two give different answers.
- **Net or gross.** Depreciation rose from 12.5% of GDP (1973) to 16.4% (2025). Its share of the gap is small in our identity (0.06 pp a year). Papers that deflate net output by its own price find a larger role.
- **Mean-to-median mismatch.** In 1991 to 2025, 0.31 of the 0.52 pp a year is not explained by the SSA ratio. Business and household data differ on who and what is counted.

## Rejected or limited measures

| Measure | Decision | Reason |
| --- | --- | --- |
| Net total-economy productivity against NFB pay | Not usable (E022) | Two sectors |
| CPS median x benefit share as median compensation | Rejected | Unobserved |
| TFP against pay | Rejected as a gap | Not output per hour. Kept in break tests |
| ECEC as a long series | Rejected | Two industry bases and missing years |
| BLS ILC real GDP per hour for peers | Rejected | Discontinued in 2012, and no pay series to match |
| Q1-to-Q1 growth from the first draft | Superseded | See the change log |
| Real NDP minus or divided across chained dollars | Avoided | Chained dollars do not add up. The nominal ratio is used |

## Open questions

1. Census Table 12 (P60-289) has the full-time medians from 1960 to 2025 in one vintage. It would replace the joined series. It is .xlsx only.
2. How much of the mean-to-median term survives when both come from the CPS?
3. Does Canada, with a sector definition close to BLS, show the same pattern?
4. When did EPI change its deflator and stop pricing health benefits separately? Its page confirms both, without a date (E020).
