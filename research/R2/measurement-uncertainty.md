# R2 measurement changes, uncertainty and refused calculations

## 1. Breaks and method changes

| Source | Change | Size where known | What we do |
|---|---|---|---|
| Census household income (S01, S21, S36) | New income questions, 2013 | +2,150 plus or minus 1,524 (2024 dollars), about 3 percent | Use the series, report the jump next to every growth figure |
| Same | New processing, 2017 | -290 plus or minus 958, not significant | Same |
| Same | 2024 re-weighted with new population controls | 2024 moved about 0.7 percent between the 2025 and 2026 reports | Use one vintage for nominal and real. Margins come from the earlier report |
| Census real income | Deflator changes at 2000 | Not measured | Show CPI-U and PCE beside it |
| Expenditure survey (S08) | Income imputed from 2004; taxes modelled from 2013; no after-tax income after 2023 | Middle-quintile spending over income moves by several points in each year | Ratio marked not usable (R2-E032) |
| Same | New health insurance questions, 2014 | Health share of the middle quintile +0.9 points in one year | Reported as a caution on R2-E019 |
| Same | 2024 total corrected by BLS | 78,535 to 78,527 | Logged; the older value stays |
| SIPP childcare (S12, S13) | Redesigned survey from 2013 | Mean payment +33.5 percent in two years, against +5.3 percent in the CPS | Series ends at 2011. Later values are separate segments |
| NHES childcare (S44) | 2023 frame, mode and wording | Center fee 2.6 times 2019 | Not usable as a trend (R2-E033) |
| Existing-home median (S34) | Condos added from 1989 | 1990: 96,400 against 97,300 in the older definition | Kept, flagged |
| Freddie Mac rates (S06) | Quotes replaced by applications, November 2022 | Not published in our sources | Kept, flagged |
| Car costs (S52) | 1985, 2004, 2017 method changes | Not measured | Stress test only, high case uses observed spending instead |
| USDA food plans (S53) | Plan contents revised; child ages shift by a year | Moving the 2000 plan back to 1990 lands within 1 percent of the printed plan | Kept |
| Debt service ratio (S30) | Current vintage starts 2005 | Not measured | Not joined to older vintages |
| Census rents, then ACS (S37, S39) | Different surveys | Not measured | Shown side by side with a warning |
| Time use (S19) | Collection paused in 2020; earlier diaries differ | Not measured | 2003, 2024, 2025 only |
| $400 question (S16) | Amount never indexed | Worth 290 in 2025 in 2013 dollars | Reported with the finding |

## 2. Readings that compete

| Question | One reading | The other | Where it stands |
|---|---|---|---|
| Is housing less affordable? | Prices up 48 percent against income since 1984 | Payments down 20 percent against income since 1984, up 23 percent since 2000 | Both true. Depends on the rate and start year (R2-E005, R2-E006) |
| Is rent worse? | About half of renters pay over 30 percent, against a third in 1980 | Rent for the same unit rose about as fast as household income | Renters' incomes and mix changed. Not resolved with these data (R2-E009, R2-E010) |
| Did workers' share of premiums rise? | MEPS-IC: 25.7 to 29.4 percent, 1996 to 2024 | KFF: 26.6 to 26.4 percent, 1999 to 2026 | Different firms and weights. Not resolved (R2-E013) |
| Did college get more expensive? | List price doubled against family income | Net tuition is below 2006-07 | Different concepts (R2-E016) |
| Can one job still support a family? | The basket takes 3.6 more weeks of pay than in 1985 | After federal tax the margin is about the same | The tax code moved the result, not prices alone (R2-E021) |
| Are fixed costs squeezing budgets? | Narrow commitments up 9 points of spending | People with more income may choose more housing and care | Shares alone cannot tell need from choice (R2-E019) |
| Do middle households face higher inflation? | Their commitments rose | Their own basket rose 0.05 points a year faster than average | Small (R2-E029) |

## 3. Calculations we refuse

- Median rent over all-household income reported as renters' burden. We show that ratio only to compare states over time, next to the matched figure.
- Total premium added to household health spending. The employer's part is not a cash cost to the family.
- Average spending subtracted from median income and called savings.
- SIPP, NHES, price database and expenditure survey childcare values in one line.
- List tuition called what families pay.
- The share who would not pay $400 in cash called the share who cannot pay.
- Any statement that one series caused another.

## 4. Known gaps

See the major-sources table in [evidence-pack.md](evidence-pack.md). Largest: standard errors for the expenditure survey, size-adjusted income, existing-home prices for 2012 to 2021, matched renter burden by state before 2019, owner cost burden history, and debt payment medians for 2001 to 2010.

## 5. Change log

| Date | Change |
|---|---|
| 2026-10-24 | First pack: 51 single observations and five hypothetical scenarios (commit b226075) |
| 2026-12-31 | Rebuilt as full annual panels. `data/observations.csv` and `data/scenarios.csv` removed; both are recoverable at b226075. The old new-home ratio used first-quarter prices (3.49 to 4.84); the annual average is 3.57 to 4.75. Source numbers S20, S50 retired or re-used as listed in the inventory. The note that owner decisions were pending is removed: the project methodology now records them |
