# R2 definitions and methods

## 1. Units that are not interchangeable

| Unit | Meaning | Used for |
|---|---|---|
| Worker | One person, full-time wage and salary | Weekly pay |
| Family | Two or more related people living together | Family income from 1947 |
| Household | Everyone in one housing unit, including people living alone | Household income from 1967 (margins) and 1984 (nominal) |
| Consumer unit | People who pool major spending. Close to a household, not the same | Budget shares, spending |
| Renter unit | Occupied rental home | Rent and rent burden |
| Adult | Survey respondent | The $400 question, time use |
| Enrolled employee | Worker who takes the employer plan | Premiums |
| Student who borrowed | Bachelor's graduate with loans | Debt |

## 2. "Middle", shown side by side

No single definition is chosen.

| Label | Definition | Size adjusted? | Where |
|---|---|---|---|
| M1 | Median household | No | income_panel, housing_panel |
| M2 | Median family | No | same |
| M3 | Median full-time worker | Not applicable | income_panel, stress test |
| M4 | Middle income quintile of consumer units | No | ce_shares |
| M5 | Married couple, oldest child under six | Fixed type, but its members changed | stress test comparison |
| M6 | Units of two or more people with one or two earners | No | household_types |
| M7 | CBO's middle three quintiles, average income before transfers and taxes, after federal taxes only, and after transfers and taxes | Ranking only | cost_vs_middle_income |

M7 is wider than cash income. Before transfers and taxes it counts wages, employer health premiums and payroll taxes, business and capital income, Social Security and Medicare. After, it adds means-tested transfers such as Medicaid and food benefits and takes off federal taxes. So it must not be the base for a health premium, which is already inside it. It is an average, and prints end points only (1979 to 2017, 2018 and 2019).

Size-adjusted (equivalized) median income is not in the pack: the Census tables are spreadsheets we could not read. Average household size fell from 3.1 to 2.6 between 1970 and 2012, so unadjusted household medians understate growth per person.

## 3. Prices and deflators

- Nominal and real are separate columns. Real base is 2025 unless the column name says otherwise.
- Three deflators are shown for income: the Census composite (R-CPI-U-RS to 1999, chained CPI after), CPI-U, and PCE. From 1984 to 2025 they give +41.3, +25.9 and +48.9 percent for median household income. The choice of deflator moves the answer by more than 20 points.
- **2025 CPI-U, one rule for the project.** BLS did not collect October 2025. Its official 2025 average uses [the other 11 months](https://www.bls.gov/cpi/additional-resources/2025-federal-government-shutdown-impact-cpi-faq.htm). A result that uses that average says so beside the number. A pack may leave 2025 out, if it says that this is a choice. **Here it is used and flagged:** the saved value (321.9) is the mean of the 11 published months. It touches every CPI-U figure in 2025 dollars or ending in 2025. The Census deflator and PCE index are used as their agencies publish them. How each treats that month was not checked.
- Cost against income uses nominal over nominal. No deflator is needed.
- Cost against CBO income: cost growth over PCE growth, over CBO's real growth, same start and end year only. "After taxes only" is CBO's before-income growth times (1 - tax rate) at the end over (1 - tax rate) at the start, from the printed average federal tax rates. CBO defines that rate as all federal taxes over income before transfers and taxes, for the group as a whole. Its rounding range moves every printed input to the edge of its rounding. The 1979 household median in current dollars is derived: Census's real value times the Census deflator implied by median family income. The same rule is within 0.1 percent of the published value in every year from 1984 to 2012.
- CPI components are the July value of each year. House price indexes, new-home prices, homeownership and debt service are averages of four quarters, only when all four exist.
- Mortgage rates are annual averages: the published annual value to 2011, the mean of the weekly survey after.

## 4. Budget groupings

"Fixed" and "variable" are judgements, so two alternatives and a control are shown. All use the same survey tables and the same total.

| Label | Contents | Reason |
|---|---|---|
| A narrow | Shelter, utilities, healthcare, education, personal services (mostly childcare) | Hard to cut within a year |
| B broad | A plus transport, personal insurance and pensions | Adds the car and payroll deductions |
| C necessities | A plus transport and food | Adds needs, leaves out payroll deductions |
| A without pensions in the base | A over total less pensions and Social Security | Tests whether payroll deductions drive the result |

## 5. Housing payment

Level payment on 80 percent of the median price, 30 years, fixed, at that year's average rate. Principal and interest only. This is a yardstick for a new buyer at the medians, not what owners pay.

## 6. Stress test

**Family:** a married couple with two preschool children. **Pay:** median weekly full-time pay x 52, for one or two workers. A second version uses the median man's and median woman's pay. **Years:** 1985, 1990, 2000, 2019, 2024, chosen because same-year or near-year sources exist for every item.

| Item | Base | Low | High | Source and flag |
|---|---|---|---|---|
| Rent and utilities | US median gross rent | Mississippi | California | Census 1990, 2000; ACS 2019. **1985: 1990 value moved with rent CPI.** 2024 US value is published; **2024 states: 2023 value moved with the US change** |
| Food at home | USDA low-cost plan | same | USDA moderate plan | December 1990 plan x 52/12, February 2000, March 2019. **1985 and 2024: nearest plan moved with food-at-home CPI** (2024 from April 2025) |
| Transport | One car, 15,000 miles | same | Observed spending of this family type | BTS table 3-17 to 2000, AAA for 2019 and 2024. Method changed in 2004 and 2017 |
| Health | Observed mean spending of this family type | same | same | Consumer Expenditure Survey, includes the worker's premium |
| Clothing | Observed mean spending of this family type | same | same | same |
| Childcare, two earners only | Observed mean spending of this family type, including zeros | None paid | One child, center, 45 hours x 50 weeks | 1985 and 1990 fees are secondary reports; 2000 is the 2001 fee deflated; 2019 as published; **2024 is the 2019 fee moved with the tuition and childcare CPI** |

**Taxes:** federal income tax from that year's law (standard deduction, exemptions, earned income credit, child credit, dependent care credit, 1985 two-earner deduction) and the employee payroll tax. State tax, itemizing, tax-exempt premiums and flexible spending accounts are left out.

**Income loss:** three months without one job (pay cut by a quarter of that job, costs unchanged, tax recomputed), and a year without the second job with no paid care. No unemployment benefit, savings or lost insurance.

**What it is not.** Health, clothing and childcare are average spending, so their content changes and later values reflect richer families. List prices are used for rent, food plan and center care. The employer's part of the premium is not counted, either as income or as cost. The older five scenarios in this folder were hypothetical inputs and have been replaced.

**Comparison with reality:** `stress_test_vs_observed.csv` sets the basket beside published average spending of the same family type and reruns the margin with that spending, with an owner's payment, and with middle-quintile health and clothing.

## 7. Uncertainty

- Published margins or standard errors are used where printed (income, premiums to 2006, childcare, student debt, state income). Standard errors are multiplied by 1.645 for 90 percent.
- Change margins are the root sum of squares, which assumes independent samples.
- Budget shares, 2012 to 2022: BLS prints standard errors for dollar means. We turn them into share margins with share = N / (N + R), taking the counted items N and the rest R as independent. Sums of items are shown twice: parts independent, and parts moving together.
- Budget shares, other years: no error figures we could read. As a stand-in we measure year-to-year wobble from second differences of each share. It is labelled as ours, and it will understate slow method drift.
