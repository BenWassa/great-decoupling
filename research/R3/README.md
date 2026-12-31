# R3: distribution and surplus

How did economic returns and bargaining institutions change over time? United States first, from the earliest year each source allows. This pack describes. It does not say why, and it does not treat "surplus capture" as shown.

**Status:** two gate reviews on December 31, 2026 asked for changes. They are made and listed in [review-response.md](review-response.md). A third review the same day passed the pack ([#11](https://github.com/BenWassa/great-decoupling/issues/11)). All three reviewers were AI agents. Data vintage December 2026.

## Start here

1. [evidence.md](evidence.md): 24 findings with numbers, sensitivity and limits, then what supports and what cuts against a decoupling story
2. [competing-measures.md](competing-measures.md): the disputes, with both sides' numbers
3. [definitions-methods.md](definitions-methods.md): formulas, the accounting identity, tests, comparisons not allowed
4. [uncertainty.md](uncertainty.md): gaps, size of uncertainty, rejected measures
5. [measurement-change-log.md](measurement-change-log.md): breaks, revisions, and errors we fixed
6. [institutions.md](institutions.md): dated chronology
7. [source-inventory.csv](source-inventory.csv): 68 sources, each marked reviewed, contested, unreachable or out of scope
8. [VALIDATION.md](VALIDATION.md): how to run the checks, and their output

## The short version

- Labor's share of income fell after 2000 under all 18 definitions. The trend is significant in every one that reaches 2025, but a stricter test (average yearly change) reaches the 5% level for only one or two of those 16: BLS, and corporate gross on the edge (p = 0.048, or 0.059 with small-sample tables). Before 2000 it depends on the definition and the start year. From 1948 to 2000 employee, corporate and net shares rose, by 1.8 to 7.5 points. From 1970 or 1980 most of them fell, by under 2 points. The corporate net share fell from none of the 44 start years from 1947 to 1990.
- Top 1% income shares rose from 1979 to 2019. The after-tax rise is 6.5 points or 1.9 points, depending on the source. To 2022, with preliminary figures in one source, it is 5.8 or 3.0. The dispute is not settled.
- Net payouts to shareholders were 34% of after-tax profits in 1946-1981 and 89% in 1983-2025 (nonfinancial corporations).
- Business investment depends on gross or net. From 1960-1981 to 1983-2025 gross nonresidential investment rose from 11.85% to 13.06% of GDP. Net of depreciation it fell from 4.19% to 3.03%. The net fall holds for each of the 61 dividing years tested, but only from 50 of 70 start years.
- The Fed's top 1% wealth share for mid-2026 was revised down by 3.4 points in December 2026. It is now below its 2016 peak, and above 1989.
- 1973 is not the best-fitting break year in any of the 17 labor share series tested. This compares how well each year fits. It is not a statistical test for a break.
- The US was not the only rich country where labor's share fell over some period. To 2019 its fall was the largest of six from starts in 1997 to 2008 in one source, but not from 1980, and not in OECD figures from the late 1990s.

## Data

| Topic | Series | Range | Processed file |
| --- | --- | --- | --- |
| Labor share | 18 definitions | 1929-2025 (BLS from 1947, Penn World Table 1950-2023, rule D 1998-2022) | `labor_share_*.csv` |
| Income components, adding to 100% | 11 of GDI, 10 of net, 8 of nonfinancial corporate | 1929-2025 | `gdi_shares.csv`, `ndi_shares.csv`, `nonfinancial_corporate_shares.csv` |
| Income concentration | WID, Auten-Splinter (two editions), CBO, Census | 1913-2025, by source | `income_*.csv` |
| Wealth | Fed accounts (two vintages), SCF, WID, SZZ | 1913-2025, by source | `wealth_*.csv` |
| CEO pay | EPI realized and granted, Frydman-Saks | 1936-2025, by source | `ceo_pay_*.csv` |
| Payouts | BEA, Fed, S&P 500 | 1946-2025 | `corporate_payout*.csv` |
| Investment, gross and net | BEA nonresidential, BEA business, nonfinancial corporate | 1929-2025, 1960-2025, 1946-2025 | `investment_*.csv` |
| Institutions | Unions, strikes, minimum wage, top tax rates | 1930-2026, by source | `institutions_annual.csv` |
| Peers | Canada, France, Germany, Japan, UK. Labor share from three sources | Penn World Table from every start year since 1980; others selected years | `peer_*.csv` |

Raw extracts are in `data/raw/` with a manifest and a second-check log. `data/verified-observations.csv` is the October 2026 snapshot, kept unchanged.

## What the October 2026 review asked for

| Complaint | Fixed in |
| --- | --- |
| Only 40 anchor values | 110 raw files. Annual or quarterly series behind every trend finding |
| No continuous series | `labor_share_annual.csv` and the files above. Every year from 1929 for national accounts |
| No self-employment reconciliation | Four rules plus two bounds: E003, and R3-D004 in [definitions-methods.md](definitions-methods.md) |
| No gross and net denominators | Gross and net for the economy, corporations and nonfinancial corporations: E001, E004. Shares proven to add to 100: E006 |
| Top-income dispute not worked through | Eight-item breakdown with both sides' numbers: [R3-C001](competing-measures.md#top-incomes), E008, E009 |

## Rights

US government data is public. EPI, S&P, unionstats, WID, Penn World Table and authors' tables are short factual extracts with citation. **S&P buyback tables and possibly others need a rights check before the site republishes them.**
