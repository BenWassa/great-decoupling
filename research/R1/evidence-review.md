# R1 evidence review

Period, unit and population are stated per finding. Every number is mapped to a processed file and row in [evidence-values.csv](evidence-values.csv), and a unit test compares them. Raw files and source IDs are in [the manifest](data/raw/manifest.csv).

**Status:** *verified* = source read, extract checked twice, calculation reproduced by script. *needs verification* = one check is missing. *not usable* = kept visible, not to be quoted as evidence. No outside reviewer has signed off on any row.

Rates are average log growth, pp a year. "NFB" is US nonfarm business.

## Findings

### Levels and growth

| ID | Statement | Definition, unit, deflator | Sources, table | Sensitivity | Status | Inference limit |
| --- | --- | --- | --- | --- | --- | --- |
| R1-E001 | 1973 to 2025, output per hour +157.8%. Mean hourly compensation +120.2% (output price), +92.6% (PCE), +79.6% (chained CPI), +63.8% (BLS consumer). Gaps 0.30, 0.56, 0.70, 0.87. To 2024 with raw CPI-U: +151.7% and +47.7%, gap 1.05 | D001, D006. All persons, NFB. Index growth | S001 to S004, S011, S015, S016. growth_grid.csv | Deflator alone moves the gap by a factor of about three | verified | Mean pay. Says nothing about typical workers |
| R1-E002 | From every start year 1947 to 2010 to 2025, the mean-pay gap is positive under BLS consumer (0.63 to 1.10), PCE (0.25 to 0.76) and output prices (0.19 to 0.63) | As E001 | growth_grid_summary.csv | To 2019, starts in 2010 give -0.03 (PCE) and -0.06 (output price). At 0.25 or more: 49 of 64 starts with output prices to 2025, 30 of 64 to 2019 | verified | Overlapping windows, not independent tests |
| R1-E003 | 1979 to 2025, productivity +139.6%. Median hourly wage +39.3% (PCE), +30.0% (chained CPI), +21.0% (BLS consumer), +60.7% (output price). Gaps 1.18, 1.33, 1.48, 0.87 | D010. Wage and salary workers. Wages only | S001, S030, S016. growth_grid.csv | To 2024 with CPI-U: +12.7%, gap 1.62 | verified | EPI construction from CPS microdata. Not compensation |
| R1-E004 | 1979 to 2025, real median weekly earnings, full-time: +20.2% (BLS consumer), +38.4% (PCE). Men +2.5%, women +34.7% (CPI-U, as published) | D011. Full-time wage and salary workers 16+ | S028. growth_grid.csv | Men and women figures come from values rounded to whole dollars | verified | Weekly. Who works full-time changed over the period |
| R1-E005 | 1973 to 2025, production and nonsupervisory wage +34.0% (PCE), +25.0% (chained CPI), +14.0% (BLS consumer). Gaps 1.26, 1.39, 1.57 | D008. Wages only | S026. growth_grid.csv | Gap from 2000 (PCE) is 0.92 | verified | A mean for a defined job group. Job classification drifts |
| R1-E006 | EPI typical compensation against net productivity: 1948 to 2025 gap 0.64, 1973 to 2025 gap 0.75 (+31.7% against +94.5%), 1979 to 2025 gap 0.79 | D003, D009 | S031. growth_grid.csv | Using gross NFB productivity instead raises the 1973 gap to 1.29 | verified | EPI construction. Its deflator is not named on the page. See E020 |
| R1-E007 | Employer supplements rose from 7.0% of compensation (1947) to 12.8% (1973), 15.2% (1979) and 18.8% (2007), then fell to 17.3% (2025) | 1 - wages / compensation, total economy, BEA | S023 to S025. annual_series.csv | ECEC, private industry, shows a higher level (27.0% in 1986, 30.0% in September 2026) because it counts paid leave and bonuses as benefits | verified | Average share. The median worker's share is not observed |
| R1-E008 | NFB labor share index (2017=100): 115.3 (1947), 112.4 (1973), 111.6 (2000), 104.9 (2007), 100.0 (2019), 96.0 (2025) | Compensation / output value, all persons | S006. annual_series.csv | Gross of depreciation | verified | Depends on imputed pay of the self-employed |
| R1-E009 | Whole economy, employees: 1973 to 2019 net output per hour +82.0%, mean compensation per hour +78.5% (PCE), gap 0.04. To 2022 gap 0.06. With the NDP price: 0.06 and 0.11 | D004, D013 | S019 to S023. growth_grid.csv | **Sign flips.** PCE: gap positive from only 17 of 63 starts to 2019 and 30 of 63 to 2022. BLS consumer: 0.33 and 0.38 from 1973, positive from almost every start. From 2000 with the NDP price: 0.29 and 0.36 | verified | Output includes the self-employed, pay and hours do not. Falling self-employment pushes this gap down, above all before 1980 |

### What the gap is made of

| ID | Statement | Sources, table | Sensitivity | Status | Inference limit |
| --- | --- | --- | --- | --- | --- |
| R1-E010 | NFB productivity minus median hourly wage, 1979 to 2025, PCE: total 1.18 = depreciation 0.06 + labor share 0.26 + price wedge 0.31 + benefits 0.06 + mean-to-median and mismatch 0.50. From 2000: 1.10 = 0.08 + 0.53 + 0.14 - 0.01 + 0.37 | gap_decomposition_median.csv | With the BLS consumer deflator the price wedge doubles to 0.62 (1979) and is 0.50 (2000). To 2019, the labor share part is 0.20 and 0.49 | needs verification | Approximate by design. Economy-wide benefit and depreciation ratios are applied to NFB |
| R1-E011 | 1991 to 2025: of the 0.52 mean-to-median term, Social Security records account for 0.21. The other 0.31 is mismatch between data systems. The SSA mean-to-median ratio was 1.39 (1991), 1.47 (2000), 1.54 (2012), 1.49 (2025) | S029. Same table | From 2007 the SSA part is -0.05 and the mismatch 0.39 | needs verification | SSA pay is annual, so hours count. SSA changed its edits in 2010 and 2019 |
| R1-E012 | Mean pay, BLS consumer deflator: the price wedge is 64% of the gap from 1947, 65% from 1973 and 45% from 2000 (all to 2025). The rest is the labor share: 0.24, 0.30 and 0.60 pp a year | gap_decomposition_mean.csv | With PCE the price wedge is 40%, 46% and 18% | verified | An identity. It does not say which price index is right |

### Timing

| ID | Statement | Table | Sensitivity | Status | Inference limit |
| --- | --- | --- | --- | --- | --- |
| R1-E013 | Growth of the gap, eight measures that cover 1973, data to 2025 (CPI-U to 2024). Best-supported years: 2001, 1957, 1960, 1960, 1982, 1956, 2005, 2005. None passes the 5% level (p from 0.10 to 0.59). 1973 ranks 17th to 32nd among 48 to 63 candidate years | break_tests_growth.csv | Same with 15% trimming and with data to 2019. BIC prefers no break for seven and one break (1960) for CPI-U. To 2019 it also picks 2005 for production wages (BLS consumer). 1973 lies inside every date set, because the sets are very wide | verified | **Not proof of no break.** The test finds a true 1 pp shift only 26% to 65% of the time for these measures (93% for the EPI one) |
| R1-E014 | Average gap growth up to 1973 and after it: output price 0.10, 0.30. PCE 0.05, 0.56. BLS consumer 0.22, 0.87. CPI-U 0.22, 1.05. EPI net against typical 0.42, 0.75 | break_profiles.csv (every split year is listed) | With consumer prices the later period is higher at every split year checked from 1957 to 2000, so the pattern does not point to 1973. With output prices the 1965 split shows no rise | verified | Splitting at 1973 is a choice. Fixed in advance it has p = 0.04 to 0.56 |
| R1-E015 | Productivity and pay taken separately do slow. Mean pay: best year 1973 (PCE, p 0.046), 1968 (BLS consumer, p 0.021), 1973 (output price, p 0.18). EPI typical pay: 1972 (p 0.004, date set 1965 to 1973). NFB productivity: 1973 (p 0.20). TFP: 1973 (p 0.053) | break_tests_growth.csv | Productivity growth fell from 2.75 to 1.82 at 1973. Mean pay fell from 2.65 to 1.52 (output price), 2.70 to 1.26 (PCE), 2.53 to 0.95 (BLS consumer). Fixing 1973 in advance gives p 0.025 for productivity against 0.20 when the year is searched for | verified | A slowdown in both series is not a break in the gap |
| R1-E016 | Median-wage gap: best break 2012, with the gap growing 1.5 to 1.7 a year before it. To 2019: about -0.1 to -0.2 after 2012 (p 0.013 chained CPI, 0.051 PCE). To 2025: 0.4 after 2012 (p 0.07 and 0.12) | break_tests_growth.csv | The weekly full-time median shows no supported break | verified | Starts in 1979. Cannot say anything about 1973 |
| R1-E017 | Slope of the gap's level: best kink years 2000 (output price), 1978 (PCE), 1970 (BLS consumer), 1968 (CPI-U), 1957 (EPI). Supported for mean pay if deviations from trend fade (p 0.01 to 0.05), not if the gap is a random walk (p 0.06 to 0.29) | break_tests_level_hinge.csv | The date moves by 30 years with the deflator | verified | The data cannot tell these two cases apart well |

### Co-movement, peers and replication

| ID | Statement | Table | Status | Inference limit |
| --- | --- | --- | --- | --- |
| R1-E018 | Annual pay growth on productivity growth, 1973 to 2025: slope 0.80 (95% interval 0.43 to 1.17) BLS consumer, 0.74 (0.38 to 1.10) PCE, 0.82 (0.41 to 1.23) output price. Median hourly wage 1979 to 2025: 0.49 (0.12 to 0.86) PCE. Mean pay 1947 to 1973: 0.10 to 0.18, intervals include zero | comovement.csv | verified | Correlation. Shared hours and prices create part of it. No controls |
| R1-E019 | UK whole economy, 1997 to 2025: output per hour 1.38 a year, mean compensation per hour 1.62 (GDP deflator) and 1.58 (CPI), gap -0.24 and -0.19. US NFB over the same years: gap 0.40 (output price) and 0.98 (BLS consumer) | peer_uk_us.csv | verified | Pay per hour is unit labor cost x productivity, both rounded to 0.1. Sectors differ. From 2007 the UK gap is positive (0.13 and 0.47) |
| R1-E020 | EPI published typical-worker compensation growth of 11.6% for 1979 to 2018 (2021 paper). EPI's current table gives 21.8%. Net productivity moved little (69.6% to 66.2%) | literature_replication.csv | verified | Raising wages by the BEA benefit ratio and deflating by the chained CPI reproduces 21.9%, so a deflator change is the likely reason. EPI's page does not say so |
| R1-E021 | Published claims recomputed on today's data mostly hold. Feldstein 1970 to 2006: 1.9, 1.7 and 1.2 a year published; 2.0, 1.8 and 1.1 now. Sherk 1973 to 2012: 100, 77, 56 and 30 published; 107, 83, 59 and 42 now. BLS 1947 to 1973: 2.8 and 2.6; now 2.8 and 2.6. CRS median wage 2014 to 2024: 12.4; EPI median with CPI-U: 12.7 | literature_replication.csv | verified | Old and new differ by revisions. Sherk's CPI figure appears to use CPI-U, ours CPI-U-RS |
| R1-E022 | Net total-economy productivity (EPI) against NFB mean pay: gap 0.02 from 1973 to 2025 (PCE), negative with output prices | growth_grid.csv | **not usable** | Two different sectors (X002). Listed so that nobody rediscovers it as a finding |

## Contested findings

| ID | Position A | Position B | What our data show | Open |
| --- | --- | --- | --- | --- |
| R1-C001 Which price index | Output prices are right for comparing pay with productivity (Feldstein 2008, Sherk 2013, Lawrence 2015) | Consumer prices are right for what pay buys (EPI, BLS real compensation) | Both can be computed. The choice moves the 1973 gap from 0.30 to 0.87 (E001) | No test settles it. They answer different questions |
| R1-C002 Mean or median | Average compensation is the match for average productivity (Feldstein) | The typical worker matters (Bivens and Mishel; Stansbury and Summers use both) | The mean-to-median term is 0.50, but part is data mismatch (E011) | Needs a median of total compensation from linked data |
| R1-C003 Is the link broken | No. Growth co-moves, 0.7 to 1 for median and mean (Stansbury and Summers 2017) | Levels have separated (EPI) | Both hold here (E001, E018). They are not opposites | Co-movement is not identified as causal by any of these |
| R1-C004 When | 1973 (Stansbury and Summers: Wald test at a fixed 1973, significant at 0.1%) | After 2000 for output-price pay (Lawrence; Bosworth; Fleck et al. for the labor share) | Depends on the deflator. 2000 or 2001 is the best year with output prices, but not significant in growth terms (E013, E017) | Their test asks about a regression relation at a pre-chosen date. Ours asks about gap growth with the date searched for |
| R1-C005 How much is inequality | 59% of the net gap in 1973 to 2014 (Bivens and Mishel) | About half with benefits (Pessoa and Van Reenen, US 1972 to 2010) | Up to 0.50 of 1.18 (42%), less if mismatch is removed (E010, E011) | Bases differ: net against gross |

## Literature reviewed

| Source | Claim and measure | Read |
| --- | --- | --- |
| [Feldstein 2008](https://dash.harvard.edu/bitstream/1/2794832/2/feld_wages.pdf) | NFB, 1970 to 2006: productivity 1.9% a year, mean compensation 1.7% with the output price, 1.2% with CPI | Full text |
| [Stansbury and Summers 2017](https://www.nber.org/system/files/working_papers/w24165/w24165.pdf) | 1 pp more productivity growth goes with 0.7 to 1 pp more median and mean pay growth, 0.4 to 0.7 for production workers, 1973 to 2016 | Main text |
| [Greenspon, Stansbury and Summers 2021](https://www.nber.org/system/files/working_papers/w29548/w29548.pdf) | US 1961 to 2019: PCE-deflated mean pay kept pace with net productivity, CPI-deflated pay fell about 45 points behind. Canada: similar median pay growth, weaker link | Full text |
| [Bivens and Mishel 2015](https://www.epi.org/publication/understanding-the-historic-divergence-between-productivity-and-a-typical-workers-pay-why-it-matters-and-why-its-real/) | 1973 to 2014: net productivity +72%, median compensation +9%. Split of the gap: inequality 59%, prices 30%, labor share 11% | Text and tables |
| [Mishel and Bivens 2021](https://files.epi.org/uploads/215903.pdf) | 1979 to 2018: +69.6% and +11.6% | Text |
| [Fleck, Glaser and Sprague 2011](https://www.bls.gov/opub/mlr/2011/01/art3full.pdf) | NFB 1947 to 2009: 2.2% and 1.7% a year. Before 2000 price differences explain most of the gap, after 2000 the labor share | Text. Chart values unreadable |
| [Brill and others 2017](https://www.bls.gov/opub/btn/volume-6/understanding-the-labor-productivity-and-compensation-gap.htm) | 183 industries, 1987 to 2015: productivity outran CPI-deflated pay in 83%. The output deflator shrinks the gap in 87% of those | Text |
| [Lawrence 2015](https://www.piie.com/blogs/realtime-economic-issues-watch/growing-gap-between-real-wages-and-labor-productivity) | From 1970: gross output 2.0% a year, net 1.8%, product compensation 1.7%. Labor's net share the same in 1970 and 2003 | Full text |
| [Bosworth 2014](https://www.brookings.edu/articles/sources-of-real-wage-stagnation/) | Output-price pay tracked productivity to 2000, then lagged by about 0.5 a year | Full text |
| [Sherk 2013](https://www.heritage.org/jobs-and-labor/report/productivity-and-compensation-growing-together) | 1973 to 2012: +100% against +77% with the same output price. 44% of the wage gap is price index choice, 35% wages against compensation | Text. Advocacy group |
| [Strain 2019](https://www.economicstrategygroup.org/wp-content/uploads/2019/12/Expanding-Economic-Opportunity-for-More-Americans-The-Link-Between-Wages-and-Productivity-Is-Strong.pdf) | The link is strong. Review of the papers above | Text, partly garbled |
| [Pessoa and Van Reenen 2013](https://cep.lse.ac.uk/pubs/download/cp401.pdf) | 1972 to 2010: UK net decoupling about zero, US about 13 points | Summary article only |
| [CRS 2025](https://www.congress.gov/crs_external_products/R/PDF/R48468/R48468.1.pdf) | Median hourly wage +12.4%, 2014 to 2024, CPI-U, ages 25 to 64 | Text |
| [OECD 2017](https://one.oecd.org/document/ECO/WKP(2017)5/en/pdf) | See source-inventory.md, peers | Text and two tables |
