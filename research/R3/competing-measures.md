# R3 contested findings

Both sides are kept. Nothing here picks a winner. Numbers from papers are the authors' own and are marked *reported*. Numbers with an ID come from [evidence.md](evidence.md).

| ID | Dispute | State |
| --- | --- | --- |
| [R3-C001](#top-incomes) | How much did the top 1% share rise? | Open. Direction agreed, size not |
| [R3-C002](#why-the-labor-share-moved) | Why did the labor share fall? | Open. At least eight explanations |
| [R3-C003](#executive-pay) | How far has CEO pay pulled away? | Open. Depends on valuation and sample |
| [R3-C004](#payouts) | Do buybacks drain firms? | Open. Gross and net disagree |
| [R3-C005](#wealth) | How concentrated is wealth? | Open. Depends on source and vintage |

## Top incomes

**R3-C001.** Piketty, Saez and Zucman (PSZ) against Auten and Splinter (AS). Both start from the same tax returns and spread the whole of national income over people. About 58% of national income is on tax returns (PSZ 2026, reported). The fight is over the rest.

### What each side finds

| Top 1% share | 1979 | 2019 | Rise |
| --- | --- | --- | --- |
| PSZ, before tax | 10.9 | 19.0 | +8.2 |
| AS 2024, before tax | 9.4 | 13.8 | +4.4 |
| AS 2025 update, before tax | 9.4 | 14.3 | +4.9 |
| PSZ, after tax | 8.6 | 15.1 | +6.5 |
| AS 2024, after tax | 7.4 | 8.8 | +1.4 |
| AS 2025 update, after tax | 7.3 | 9.2 | +1.9 |

Full series: `income_concentration.csv`. Rise from every start year: `income_top1_all_start_years.csv`.

### Where the gap comes from

PSZ (August 2026) list eight choices and what each adds to AS's 2019 share. AS (September 2026) reply with their own estimate of each. `income_top1_dispute_2019.csv`.

| Income that must be assigned | % of national income | To top 1%, AS | To top 1%, PSZ | PSZ: adds to 2019 share | PSZ: adds to 1979-2019 rise | AS reply |
| --- | --- | --- | --- | --- | --- | --- |
| Partnership excess depreciation | 2.2 | 11% | 65% | +1.2 | +1.1 | +0.16 |
| S corporation untaxed income | 1.7 | 28% | 56% | +0.5 | +0.5 | -0.11 |
| Underreported income | 4.6 | 11% | 28% | +0.8 | +0.2 | 0.0 |
| Pension fund income | 6.7 | 6% | 10% | +0.3 | +0.3 | 0.0 to +0.1 |
| Corporate retained earnings | 3.1 | 28% | 33% | +0.2 | +0.4 | -0.05 to 0.0 |
| Consumption taxes | 6.6 | 7% | 19% | +0.8 | +0.5 | 0.0 |
| Government services (after tax) | 15.7 | 6% | 15% | +1.5 | +0.8 | -0.40 to +0.15 |
| Government deficit (after tax) | -3.6 | 18% | 15% | +0.1 | +0.2 | 0.0 |
| **All eight (PSZ printed total)** | 37.1 | 9% | 23% | **+5.2** | **+3.8** | **-0.4 to +0.3** |
| **Whole after-tax gap** | | | | **6.3** | **5.2** | |

We checked PSZ's arithmetic: size times the difference in shares gives each printed gap to within rounding.

### The arguments

- **Business depreciation.** PSZ: it belongs to partners in line with their partnership income, two thirds of it at the top. AS: tax data linked to the ultimate owners shows an effect one eighth that size.
- **Hidden income.** PSZ: spread it in line with reported business income, because audits rarely reach partnerships. AS: random audits find most of it lower down. PSZ agree this moves the level more than the trend.
- **Consumption taxes.** PSZ: they should not lower measured pretax inequality. AS: PSZ add them back by income but take them off by spending, which does not match.
- **Government services.** PSZ: in proportion to income after tax. AS: partly an equal amount per person. This is the largest single item and has no market price to settle it.

### What can and cannot be said

- Both sides show a rise from 1979 to 2019 before and after tax.
- Three quarters of the gap in the after-tax rise comes from the eight choices. The rest (1.4 points) is not explained in the exchange.
- The September 2026 reply has not been peer reviewed. The AS 2020-2022 values are preliminary.
- CBO, which ranks households and counts capital gains, reports a rise of about 7 points before and 6 after (1979 to 2023, rounded). It is not a referee: it leaves out most of the disputed income.
- **What would settle more of it:** linked partnership ownership data released for others to use, and audits of partnerships.

## Why the labor share moved

**R3-C002.** Explanations in the named literature. All results are *reported* by the authors. They overlap, use different periods and cannot be added up.

| Explanation | Study | Measure and period | Reported result | How our data bears on it |
| --- | --- | --- | --- | --- |
| Self-employment imputation; import exposure | Elsby, Hobijn, Sahin 2013 | BLS headline and payroll share, 1948-2012 | About a third of the headline fall comes from how the self-employed are treated. Import exposure could account for 3.3 of the 3.9 point fall in the payroll share. Unions "not a major cause" | E003 agrees that rules change the early trend. Not tested: imports |
| Cheaper investment goods | Karabarbounis, Neiman 2014 | Corporate share, many countries, since the early 1980s | About half of the global fall, with an elasticity of 1.25 | E024: levels in five peers were flat after 2000 |
| Superstar firms | Autor, Dorn, Katz, Patterson, Van Reenen 2020 | US Economic Census since 1982, plus other countries | The fall is mostly a shift of sales to firms with low labor shares, not a fall inside firms | Not testable with aggregates |
| Intellectual property counted as investment | Koh, Santaeulalia-Llopis, Zheng 2020 | US accounts, 90 years | The fall is entirely explained by this accounting change | E004: depreciation did rise. Net shares still fell after 2000 |
| Owners taking pay as profit | Smith, Yagan, Zidar, Zwick 2022 | Corporate sector, 1978-2017 | Undoing the shift to pass-throughs removes one third of the fall | Our corporate shares do not adjust for this |
| Definition of the corporate sector; housing | Gutierrez, Piton 2020 | Non-housing shares, major economies | Fell in the US, mainly manufacturing. Stable in other major economies once measured alike | E024 is consistent |
| Housing | Rognlie 2015 | Net capital share, seven economies, since 1948 | The long-run rise is all housing. Outside housing it fell to the 1970s, then recovered | E001: without the household sector the US net labor share still fell 7.0 points after 2000. Data runs ten years past the paper |
| Worker power | Stansbury, Summers 2020 | US industries and states, 1980s on | Lower worker power goes with lower pay and higher profit shares. Better fit than rising market power | E019 and E023: unions fell; co-movement is weak |

- **Sources:** addresses and depth of reading (abstract, summary or full paper) are in [source-inventory.csv](source-inventory.csv) under LIT-.
- **Direct conflicts:** Elsby et al. discount unions; Stansbury and Summers put worker power first. Karabarbounis and Neiman describe a global fall; Gutierrez and Piton find it is a US one after harmonizing.
- **Timing matters:** most of these papers end before 2018. The largest corporate declines in our data are measured to 2025.

## Executive pay

**R3-C003.**

| Choice | Effect on the ratio |
| --- | --- |
| Options valued when exercised or when granted | 2025: 325 or 247. 2000 to 2025: -14% or -37% |
| Average or median across firms | EPI average 325; Equilar median 219 |
| Worker compared with | Production workers in the same industries (EPI), median US worker (AFL-CIO), own firm's median employee (SEC rule) |
| Which firms | Top 350 by sales, S&P 500, or about 100 of the largest |
| Start year | 1965 is near the low point. In the Frydman-Saks series 1936 was more than twice as high as 1971 |

- Realized pay follows the stock market by design: 407.8 in 2021, 265.9 in 2023.
- Frydman and Saks say the 1936-2005 record challenges the common explanations: firm size, managers' power and incentives.
- EPI is a think tank that argues for workers, and AFL-CIO is a union federation. EPI's tables are the only annual source from 1965 that we could read.

## Payouts

**R3-C004.**

- **Gross:** S&P 500 firms spent $943 billion on buybacks in 2024, 3.2% of GDP.
- **Net:** all nonfinancial corporations retired 1.4% of GDP more stock than they issued that year.
- **Both are right about different things.** Gross counts money paid to sellers. Net takes off new shares sold to investors or given to staff. Neither says what the money would have been used for.
- **Fed gross data** (1997-2016): retirements 4.1% of GDP, new issues 2.2%. Retirements include cash mergers.
- **1982 rule:** SEC Rule 10b-18 is a voluntary safe harbor adopted in 1982 and amended in 2003. Net retirement jumped in 1984, but it was positive again in 1991-1993. A before and after comparison cannot isolate the rule (E016).
- **Investment** as a share of GDP was no lower after 1983 (E018).

## Wealth

**R3-C005.**

| Top 1% share | 1989 | 2016 | Rise |
| --- | --- | --- | --- |
| Fed accounts, December 2026 vintage (annual average; 1990 for first year) | 22.8 | 30.6 | +7.8 |
| Fed accounts, as published in 2020 | 23.9 | 31.7 | +7.8 |
| Survey, published basis | 30 | 39 | +9 |
| Survey, with pensions added | 26 | 34 | +8 |
| WID | 28.9 | 35.5 | +6.7 |
| Series labelled SZZ by Fed staff (Smith, Zidar, Zwick), to 2014 | 24.5 | 28.8 | +4.3 |

- Sources agree on a rise of about 4 to 9 points and disagree on the level by up to 10.
- Since 2016 the Fed series has fallen by about 2 points, WID by about 1 (to 2023).
