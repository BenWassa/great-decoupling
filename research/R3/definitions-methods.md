# R3 definitions and methods

Scope and shared rules are in [data/methodology.md](../../data/methodology.md). The owner's five decisions of December 31, 2026 apply: United States first with peers as context, longest comparable range, no assumed break year.

## Definitions

| ID | Term | Formula or rule | Unit and population | Span | Do not confuse with |
| --- | --- | --- | --- | --- | --- |
| R3-D001 | BLS labor share | (employee compensation + self-employed hours x employee hourly pay) / nonfarm business output | Percent, nonfarm business, seasonally adjusted | 1947Q1-2026Q2; index to 2026Q3 | The index (2017 = 100), which is not a percent |
| R3-D002 | Employee share, gross | compensation / gross domestic income (GDI) | Percent, domestic economy | 1929-2025 | A share for all workers. The self-employed are missing |
| R3-D003 | Employee share, net | compensation / (GDI - depreciation) | Percent, domestic economy | 1929-2025 | Share of national income, which adds net foreign income |
| R3-D004 | Rules A, B, C, D for the self-employed | see below | Percent | 1929-2025; D 1998-2022 | Observed labor income |
| R3-D005 | Corporate and nonfinancial corporate shares | sector compensation / sector gross or net value added | Percent | 1929-2025 | The whole economy. No self-employed inside, by law |
| R3-D006 | Share without household sector | (compensation - household employees + rule A income) / (net domestic income - net value added of households) | Percent | 1929-2025 | A pure "no housing" share. Rental firms stay in |
| R3-D007 | Depreciation | BEA consumption of fixed capital | Billions, current cost | 1929-2025 | Tax depreciation |
| R3-D008 | Top 1% share, WID | Top 1% of adults, couples split equally, share of national income | Percent | 1913-2022 | A share of tax-return income |
| R3-D009 | Top 1% share, Auten-Splinter | Top 1% of individuals, ranked by size-adjusted income, share of national income | Percent | 1960-2022 | WID: people and assignments differ |
| R3-D010 | Top 1% share, CBO before | Top 1% of households, income before means-tested transfers and federal taxes, with capital gains and social insurance benefits | Percent | 1979-2020 full; 2022, 2023 rounded | Pretax national income |
| R3-D011 | Top 1% less federal tax | D010 x (1 - top 1% rate) / (1 - average rate) | Percent | 1979-2020 | CBO's own after-tax share, which also adds transfers |
| R3-D012 | Census Gini | Household money income before tax | 0 to 1 | 1967-2025, three segments | After-tax or wealth inequality |
| R3-D013 | Wealth share, Fed | Household net worth by wealth group | Percent, quarterly | 1989Q3-2026Q3 | Share of assets; an income share |
| R3-D014 | CEO ratio, realized or granted | CEO pay with options at exercise, or at award / worker pay | Ratio | 1965-2025 | The SEC ratio, which uses each firm's own median employee |
| R3-D015 | Net equity issuance | New shares sold less shares retired by buybacks and cash mergers | Dollars, nonfinancial corporations | 1946-2025 | Buybacks |
| R3-D016 | Net payout | Net dividends - net equity issuance | Dollars, share of GDP or profit | 1946-2025 | Cash received by households |
| R3-D017 | Union membership, coverage | Members, or members plus others under a contract / wage and salary workers | Percent | 1973-2025, no 1982 | Nonfarm density in CRS, a different source |
| R3-D018 | Average federal tax rate | All federal taxes / income before transfers and taxes | Percent, households | 1979-2023 | The statutory rate on the last dollar |
| R3-D019 | Real minimum wage | Day-weighted yearly rate x index in 2025 / index in year | 2025 dollars, CPI-U or PCE | 1939-2025 | State minimums |
| R3-D020 | Nonresidential fixed investment, gross and net | Structures, equipment and intellectual property bought by businesses and nonprofits; net = less BEA depreciation of the same assets | Billions, share of GDP | 1929-2025 | Residential investment; inventories |
| R3-D021 | Private business investment, gross and net | BEA's "domestic business" line: all private investment except that of households and nonprofit institutions. Read here as including rental housing and inventories, from two facts: with the households line it adds to total private investment, and BEA says businesses also buy housing and hold inventories. FRED prints no note on this | Billions, share of GDP | 1960-2025 | Nonresidential investment (D020), which leaves out housing and inventories and includes nonprofits |
| R3-D022 | Nonfinancial corporate investment, gross and net | Fed capital expenditures; net = less BEA depreciation of nonfinancial corporations | Billions, share of GDP | 1946-2025 | A published net figure. This one mixes two accounts |

## Labor share formulas

Let C = employee compensation, P = proprietors' income, Y = gross domestic income, D = depreciation, T = production taxes less subsidies.

- **Gross:** (C + a x P) / Y. **Net:** (C + a x P) / (Y - D). The choice is *a*, the part of proprietors' income that is pay for work.
- **Rule A:** a = corporate compensation / (corporate net value added - corporate production taxes). Assumes proprietors split income like corporations.
- **Rule B (Gollin 2002):** a = C / (Y - T - P). Assumes proprietors split income like the rest of the economy.
- **Rule C:** a = 2/3, fixed.
- **Rule D:** adds self-employed people x average compensation per full-time equivalent. No proprietors' income is used. Needs head counts on one industry basis: 1998-2022.
- **Bounds:** a = 0 and a = 1.

**Housing.** Homeowners are treated as renting to themselves. That rent is in GDI but has almost no labor in it. The household sector was 3.3% of net domestic income in 1948 and 6.3% in 2025. Rule A without it is R3-D006.

## The accounting identity

For every year from 1929 to 2025:

GDI = compensation + (production taxes - subsidies) + proprietors' income + corporate income tax + net dividends + undistributed profit + net interest + rental income + business transfers + government enterprise surplus + depreciation

- Dividing by GDI gives shares that add to 100. Dropping depreciation from both sides gives net shares that add to 100. The same is done for nonfinancial corporations.
- `--check` fails if any residual is above $0.0045 billion. The largest is $0.004 billion.
- 1929-1958: BEA does not publish the government enterprise surplus. It is set to zero and the residual stays inside rounding.

## Prices

**2025 CPI-U, one rule for the project.** BLS did not collect October 2025. Its official 2025 average uses [the other 11 months](https://www.bls.gov/cpi/additional-resources/2025-federal-government-shutdown-impact-cpi-faq.htm). A result that uses that average says so beside the number. A pack may leave 2025 out, if it says that this is a choice. **Here it is used and flagged:** it touches the CPI-U column of the real minimum wage (E021), where 2025 is the base year. The saved value (321.9) matches the mean of the 11 published months.

## Statistics

- **Windows:** end values, and three-year averages at each end to soften single years (`labor_share_changes.csv`).
- **All start years:** 1947 to ten years before the end (`labor_share_all_start_years.csv`).
- **Trend test 1:** least squares on a time trend, Newey-West standard errors, short and long lags.
- **Trend test 2:** mean of yearly changes with Newey-West errors. The p-value is given with normal and with small-sample (Student's t) tables, because 25 changes are few. This stays valid if the series is a random walk. It is far less likely to call a trend significant.
- **Bend scan:** one continuous bend tried at each year. Reported as fit, not as a test.
- **Dividing years (investment):** average before against average after each possible year, leaving ten years at each end.
- **Correlations:** levels and yearly changes, side by side.
- **CEO series:** runs of equal yearly steps are flagged as interpolation by the publisher.
- No interpolation, smoothing or joining by us.

## Comparisons not allowed

| ID | Do not | Because |
| --- | --- | --- |
| R3-X001 | Read a BLS index value as a percent | 2017 = 100 |
| R3-X002 | Call 100 minus the labor share "profit" | It holds depreciation, taxes, rent and interest |
| R3-X003 | Join CBO, WID, Auten-Splinter, IRS or Census shares | Different people and different income |
| R3-X004 | Join pre-1973 union density to the household survey | Union records against a survey; different denominators |
| R3-X005 | Compare Census values across 1993, 2013 or 2017 | Method changes |
| R3-X006 | Compare Fed wealth shares from two release dates | Revisions reach 3.4 points |
| R3-X007 | Use net equity issuance as buybacks | It nets new shares and adds mergers |
| R3-X008 | Add S&P 500 dividends to national-accounts dividends | They overlap |
| R3-X009 | Set a CEO average against a CEO median | Different statistics |
| R3-X010 | Read the statutory rate as the rate paid | Brackets, deductions, other taxes |
| R3-X011 | Read top income groups as top wealth groups | Different people |
| R3-X012 | Turn a labor share into the pay of a typical worker | A share says nothing about how pay is spread |
| R3-X013 | Say "investment" without gross or net | They move in opposite directions (E018) |
