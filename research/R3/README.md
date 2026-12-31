# R3: distribution and surplus

How did economic returns and bargaining institutions change over time? United States first, from the earliest year each source allows. This pack describes. It does not say why, and it does not treat "surplus capture" as shown.

**Status:** evidence complete for this pass, waiting for independent review ([#11](https://github.com/BenWassa/great-decoupling/issues/11)). Data vintage December 2026.

## Start here

1. [evidence.md](evidence.md): 24 findings with numbers, sensitivity and limits, then what supports and what cuts against a decoupling story
2. [competing-measures.md](competing-measures.md): the disputes, with both sides' numbers
3. [definitions-methods.md](definitions-methods.md): formulas, the accounting identity, tests, comparisons not allowed
4. [uncertainty.md](uncertainty.md): gaps, size of uncertainty, rejected measures
5. [measurement-change-log.md](measurement-change-log.md): breaks, revisions, and errors we fixed
6. [institutions.md](institutions.md): dated chronology
7. [source-inventory.csv](source-inventory.csv): 56 sources, each marked reviewed, contested, unreachable or out of scope
8. [VALIDATION.md](VALIDATION.md): how to run the checks, and their output

## The short version

- Labor's share of income fell after 2000 under all 18 definitions. Before 2000 it fell, held or rose depending on the definition.
- Top 1% income shares rose after 1979. The after-tax rise is 6.5 points or 1.9 points, and that fight is not settled.
- Payouts to shareholders take far more of profits than before the 1980s. Investment did not fall relative to GDP.
- The Fed's top 1% wealth share was revised down by 3.4 points in December 2026 and now sits below 2016.
- 1973 is not the best break year in any labor share series.

## Data

| Topic | Series | Range | Processed file |
| --- | --- | --- | --- |
| Labor share | 18 definitions | 1929-2025 (BLS from 1947, Penn World Table 1950-2023, rule D 1998-2022) | `labor_share_*.csv` |
| Income components, adding to 100% | 11 of GDI, 10 of net, 8 of nonfinancial corporate | 1929-2025 | `gdi_shares.csv`, `ndi_shares.csv`, `nonfinancial_corporate_shares.csv` |
| Income concentration | WID, Auten-Splinter (two editions), CBO, Census | 1913-2025, by source | `income_*.csv` |
| Wealth | Fed accounts (two vintages), SCF, WID, SZZ | 1913-2025, by source | `wealth_*.csv` |
| CEO pay | EPI realized and granted, Frydman-Saks | 1936-2025, by source | `ceo_pay_*.csv` |
| Payouts and investment | BEA, Fed, S&P 500 | 1946-2025 | `corporate_payout*.csv` |
| Institutions | Unions, strikes, minimum wage, top tax rates | 1930-2026, by source | `institutions_annual.csv` |
| Peers | Canada, France, Germany, Japan, UK | Selected years | `peer_context.csv` |

Raw extracts are in `data/raw/` with a manifest and a second-check log. `data/verified-observations.csv` is the October 2026 snapshot, kept unchanged.

## What the last review asked for

| Complaint | Fixed in |
| --- | --- |
| Only 40 anchor values | 101 raw files. Annual or quarterly series behind every trend finding |
| No continuous series | `labor_share_annual.csv` and the files above. Every year from 1929 for national accounts |
| No self-employment reconciliation | Four rules plus two bounds: E003, and R3-D004 in [definitions-methods.md](definitions-methods.md) |
| No gross and net denominators | Gross and net for the economy, corporations and nonfinancial corporations: E001, E004. Shares proven to add to 100: E006 |
| Top-income dispute not worked through | Eight-item breakdown with both sides' numbers: [R3-C001](competing-measures.md#top-incomes), E008, E009 |

## Rights

US government data is public. EPI, S&P, unionstats, WID, Penn World Table and authors' tables are short factual extracts with citation. **S&P buyback tables and possibly others need a rights check before the site republishes them.**
