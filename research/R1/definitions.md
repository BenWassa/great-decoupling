# R1 definitions

Follows `data/methodology.md`. "Typical worker" always means the median of a stated distribution, or EPI's production and nonsupervisory construction where named. BLS hourly compensation is a mean.

## Productivity

| ID | Measure | Numerator / denominator | Coverage | Note |
| --- | --- | --- | --- | --- |
| R1-D001 | Nonfarm business (NFB) output per hour (`nfb_gross`) | Real value added / hours of all persons, including self-employed | 1947 to 2025 | Gross of depreciation. Excludes farms, government, nonprofits and households |
| R1-D002 | Business output per hour (`business_gross`) | As above, plus farms. Computed as compensation / unit labor cost | 1947 to 2025 | Used so that all parts share one vintage |
| R1-D003 | Net productivity, total economy (`total_econ_net_epi`) | *Nominal* net domestic product / hours of all persons, deflated by a consumer price index | 1948 to 2025 | EPI construction from BLS and BEA data. Not an official series and **not real net output**. [EPI](https://www.epi.org/productivity-pay-gap/) calls it "effective" productivity: CPI-U to 1966, CPI-U-X1 to 1977, CPI-U-RS to 1999, chained CPI from 2000 (the D016 splice). Real net output is D004 |
| R1-D004 | GDP and NDP per employee hour | BEA real GDP or NDP / BEA hours of full-time and part-time employees | 1948 to 2022 | Own ratio. Output includes the self-employed, hours do not. Hours series ends in 2022 |
| R1-D005 | Total factor productivity | Real value added / combined labor and capital input, private NFB | 1948 to 2025 | Not output per hour. Used only in break tests |

## Pay

| ID | Measure | Who and what | Coverage | Not the same as |
| --- | --- | --- | --- | --- |
| R1-D006 | Mean hourly compensation, NFB (`mean_comp_nfb`) | All persons. Wages, employer benefits and taxes, imputed proprietor labor income | 1947 to 2025 | Median pay, take-home pay |
| R1-D007 | Mean hourly wage, NFB, approximate | D006 x economy-wide wage share of compensation (BEA) | 1947 to 2025 | An official NFB wage series |
| R1-D008 | Production and nonsupervisory wage | Mean, private payroll jobs, about 80% of private employees. Cash wages only | 1964 to 2025 | A median. It excludes higher-paid jobs by definition |
| R1-D009 | Typical-worker compensation (EPI) | D008 raised by a compensation-to-wage ratio, deflated by the same index as D003 | 1948 to 2025 | Observed total compensation of typical workers |
| R1-D010 | Median hourly wage (EPI, from CPS) | Wage and salary workers, all hours. Wages only | 1979 to 2025 | Median compensation |
| R1-D011 | Median usual weekly earnings (BLS, CPS) | Full-time wage and salary workers 16+. Wages only | 1979 to 2025 | An hourly rate, or all workers |
| R1-D012 | Net compensation per worker (SSA) | Everyone with any reported wage in the year. Annual net compensation as SSA defines it | 1991 to 2025, no 2024 median | An hourly rate. Changes in hours move it |
| R1-D013 | Mean compensation per employee hour, total economy | BEA compensation of employees / BEA employee hours | 1948 to 2022 | D006. No self-employed |
| R1-D020 | Median annual earnings, full-time year-round, by sex (Census, `census_ft_men`, `census_ft_women`) | People 15 and over (14 before 1980) who worked 35 hours or more a week and 50 weeks or more. Wages and net self-employment income | 1960 to 2025 | An hourly rate, all workers, or compensation. Not a median for both sexes together: none is printed |

## Price indexes

| ID | Index | What it answers | Coverage and handling |
| --- | --- | --- | --- |
| R1-D014 | BLS consumer deflator (`bls_consumer`) | Buying power, as BLS computes it for real compensation | Implied: nominal / real NFB compensation. Matches CPI-U-RS from 1978 within 0.3% |
| R1-D015 | CPI-U | Buying power, as first published | Overstates inflation before the 1980s method changes relative to current methods. BLS did not collect October 2025. It [prints a 2025 average from the other 11 months](https://www.bls.gov/cpi/additional-resources/2025-federal-government-shutdown-impact-cpi-faq.htm). This pack leaves 2025 out by choice, because its rule drops any year with a missing month, and shows CPI-U to 2024 |
| R1-D016 | Extended chained CPI (`c_cpi_u_ext`) | Buying power, allowing for substitution | Census splice: C-CPI-U from 2000, CPI-U-RS and CPI-U-X1 before. The splice is Census's, not ours |
| R1-D017 | PCE price index | Consumption prices including what employers and government pay for households | BEA, annual |
| R1-D018 | NFB output price (`nfb_output`) | What the labor costs the producer | Same sector as D001 and D006 |
| R1-D019 | NDP implicit price | Price of net output, total economy | BEA nominal / real NDP |

**Gap** means growth of a productivity measure minus growth of a pay measure between the same two years. **Labor share** is an index of compensation over output value in NFB. By identity it equals the inverse of the output-price gap.

## Disallowed comparisons

| ID | Comparison | Why not |
| --- | --- | --- |
| R1-X001 | Nominal pay against real output | Mixes price change into one side only |
| R1-X002 | Total-economy net productivity (D003) against NFB pay (D006) as proof that pay kept up | Different sectors. NFB output per hour grows faster than the whole economy. Rows are in the grid only to show this |
| R1-X003 | CPS median x an ECEC benefit share, called median compensation | The benefit share of the median worker is not observed |
| R1-X004 | Weekly full-time median called an hourly or all-worker figure | Hours and population differ |
| R1-X005 | SSA annual pay called hourly pay | Hours are unknown |
| R1-X006 | Output-price pay called buying power | It is a producer measure |
| R1-X007 | A gap in cumulative percent read as dollars taken from workers | It is a difference of two growth rates |
| R1-X008 | UK and US gap levels ranked against each other | Whole economy against NFB, different deflators |
| R1-X009 | EPI net productivity (D003) against pay deflated by anything but the same spliced CPI | One side carries a different price index |
| R1-X010 | An average of the men's and women's medians called the median worker | A median of the whole cannot be made from two medians |
