# R3 evidence register

United States unless stated. Data vintage: December 2026. Every number comes from `data/processed/`, which [reproduce.py](reproduce.py) rebuilds from `data/raw/`. Terms are defined in [definitions-methods.md](definitions-methods.md). Disputes are in [competing-measures.md](competing-measures.md).

**How to read this.** These are descriptions of what happened. None shows why. "Points" are percentage points. "Fell under all definitions" means every one tested here.

**Status words.** *Verified*: matched to a second read, a second table or an accounting identity, and recomputed. *Needs verification*: one read only, or a preliminary figure. *Not usable*: listed in [uncertainty.md](uncertainty.md).

## Summary

| ID | Finding | Status | Fits a simple decoupling story? |
| --- | --- | --- | --- |
| E001 | The labor share fell after 2000 under every definition | Verified | Supports |
| E002 | Whether it fell before 2000 depends on the definition and the start year | Verified | Cuts against |
| E003 | Self-employment rules change the early trend, not the later fall | Verified | Mixed |
| E004 | Depreciation takes a larger slice, so since 1948 net shares fell less than gross. Since 2000 the two fell about equally | Verified | Cuts against |
| E005 | 1973 is not the best break year in any series | Verified | Cuts against |
| E006 | Since 2000 the parts that grew were profits, dividends, rent and depreciation; interest shrank | Verified | Mixed |
| E007 | The latest BLS revision lowered recent labor share readings | Verified | Supports |
| E008 | Top 1% pretax share rose from 1979 in every source; the size is disputed | Verified, contested | Supports |
| E009 | After tax, the rise from 1979 to 2019 is 6.5 points or 1.9 points | Verified, contested | Mixed |
| E010 | CBO's top 1% pretax share was higher in 2000 and 2007 than in 2019 | Verified | Cuts against |
| E011 | Census inequality rose within each unbroken stretch, slower over time | Verified | Mixed |
| E012 | Top 1% wealth share: up 6 points since 1989, most of it before 1998 | Verified | Mixed |
| E013 | One revision cut the latest top 1% wealth share by 3.4 points | Verified | Cuts against |
| E014 | CEO pay ratio in 2025: far above 1965 or 1989, below 2000 | Verified, contested | Mixed |
| E015 | CEO pay ratio level ranges from 219 to 325 by source | Needs verification | Mixed |
| E016 | Net payouts to shareholders rose from about 34% to 89% of profits | Verified | Supports |
| E017 | Gross buybacks overstate cash leaving firms, net understates turnover | Verified, 1997-2016 | Mixed |
| E018 | From 1960-1981 to 1983-2025 business investment before depreciation held or rose against GDP; after depreciation it fell | Verified | Depends on the measure |
| E019 | Union membership fell by more than half | Verified | Supports |
| E020 | Large strikes became rare, with a small recent pickup | Verified | Supports |
| E021 | The federal minimum wage is worth about half its 1968 value, or two thirds | Verified | Mixed |
| E022 | Top statutory rates fell far more than the rate the top 1% paid | Verified | Cuts against |
| E023 | Union and labor share levels do not move together reliably; yearly changes do, weakly | Verified | Cuts against |
| E024 | Labor shares also fell in other rich countries; whether the US fell most depends on start year and source | Verified, context | Depends on the measure |

## Labor share

Columns in the tables below are percent of the stated denominator, annual. No deflator is needed: each share divides current dollars by current dollars.

### R3-E001. The labor share fell after 2000 under every definition

| Definition | 1948 | 1979 | 2000 | 2025 | 1948-2000 | 2000-2019 | 2000-2025 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BLS nonfarm business, all workers | 64.7 | 62.7 | 63.1 | 54.6 | -1.6 | -6.6 | -8.5 |
| Employees / gross domestic income | 52.5 | 57.2 | 56.6 | 50.9 | +4.1 | -3.2 | -5.7 |
| Employees / net domestic income | 59.3 | 66.9 | 66.3 | 60.8 | +7.0 | -2.6 | -5.5 |
| Employees / national income | 58.9 | 65.9 | 66.0 | 60.8 | +7.1 | -3.3 | -5.1 |
| Wages only / gross domestic income | 49.3 | 48.5 | 46.7 | 42.1 | -2.6 | -3.2 | -4.6 |
| Self-employed rule A / gross | 63.2 | 62.7 | 62.5 | 55.4 | -0.6 | -3.8 | -7.1 |
| Self-employed rule A / net | 71.3 | 73.3 | 73.2 | 66.2 | +1.9 | -3.1 | -7.0 |
| Rule A / net, without household sector (housing) | 72.7 | 76.4 | 77.6 | 70.6 | +4.9 | -3.3 | -7.0 |
| Corporate, gross value added | 62.4 | 64.2 | 64.5 | 53.7 | +2.1 | -6.9 | -10.8 |
| Corporate, net value added | 67.7 | 72.7 | 74.5 | 63.1 | +6.8 | -6.5 | -11.4 |
| Nonfinancial corporate, gross | 62.5 | 65.0 | 65.3 | 56.0 | +2.8 | -6.5 | -9.3 |
| Nonfinancial corporate, net | 67.8 | 73.7 | 75.4 | 66.2 | +7.5 | -5.9 | -9.2 |

![Labor share under five definitions](exhibits/labor-share-definitions.svg)

- **Statement:** from 2000 to 2025 the share fell by 4.6 to 11.4 points under all 16 definitions that reach 2025. Two that stop earlier also fell (Penn World Table to 2023: -6.9; rule D to 2022: -6.1).
- **Population:** as named. BLS covers nonfarm business only; BEA rows cover the domestic economy or the corporate sector.
- **Source and rows:** BLS-LAB, BEA-NIPA, PWT-11. `labor_share_annual.csv`, `labor_share_changes.csv`.
- **Sensitivity, start year:** every start year from 1947 to 1999 gives a lower 2025 value for 14 of those 16 definitions. The exceptions are employees over net domestic income and over national income: a start in 1947-1951 gives a rise. For the start years 2000 to 2015 all 16 end lower.
- **Sensitivity, test:** the 2000-2025 trend is below zero at the 1% level for all 16 definitions with errors that allow for serial correlation. A stricter test, the average yearly change, reaches the 5% level for one or two of the 16. BLS: p = 0.030, or 0.040 with small-sample (t) tables. Corporate gross: p = 0.048, or 0.059. The others lie between 0.07 and 0.32 either way. With 26 years and strong swings, a random-walk reading is not ruled out for most series.
- **Sensitivity, end year:** all 16 rose from 2014 to 2020 (by 2.0 to 5.3 points) and then dropped. Ending in 2019 gives a fall of 2.6 to 6.9 points.
- **Status:** verified. **Limit:** says nothing about who received the rest, or about the median worker.

### R3-E002. Before 2000, the answer depends on the definition and the start year

- **Statement:** from 1948 to 2000 the share fell by 1.6 points in the BLS all-worker series and rose by 7.5 in the nonfinancial corporate net series. In 13 of 16 definitions the 2000 value is above the 1948 value or within 1 point of it. The exceptions are BLS, wages only and the upper bound.
- **Start years:** of 44 start years from 1947 to 1990, the number with a significant downward trend to 2000 is 25 (BLS), 36 (wages only), 23 to 27 (gross shares with self-employed rules A, B, C), 8 (employees / gross income), and 0 to 9 for net and corporate definitions. Nonfinancial corporate net has 0 falling and 21 rising. (`labor_share_start_year_summary.csv`)
- **Stricter test:** no definition has a significant average yearly fall from 1948 to 2000. The lowest p-value for a fall is 0.50.
- **Where the pre-2000 fall appears, from 1948:** wages without benefits, and all-worker gross measures. From 1948 the employee, corporate and net measures all rose.
- **Other start years:** 1970 and 1980 are high points for several series.

| Change to 2000, points | From 1948 | From 1970 | From 1979 | From 1980 | Start years that fall, of 44 |
| --- | --- | --- | --- | --- | --- |
| BLS nonfarm business, all workers | -1.6 | -1.3 | +0.4 | -0.3 | 21 |
| Wages only / gross income | -2.6 | -4.9 | -1.8 | -2.1 | 40 |
| Employees / gross income | +4.1 | -1.8 | -0.6 | -1.1 | 14 |
| Employees / net income | +7.0 | -0.7 | -0.6 | -1.8 | 12 |
| Employees / national income | +7.1 | -0.5 | +0.0 | -1.1 | 8 |
| Self-employed rule A / gross | -0.6 | -1.7 | -0.2 | -0.1 | 20 |
| Self-employed rule A / net | +1.9 | -0.4 | -0.1 | -0.6 | 4 |
| Corporate, gross | +2.1 | -0.5 | +0.3 | -0.2 | 3 |
| Corporate, net | +6.8 | +2.2 | +1.8 | +0.6 | 0 |
| Nonfinancial corporate, gross | +2.8 | -0.1 | +0.3 | -0.2 | 3 |
| Nonfinancial corporate, net | +7.5 | +2.4 | +1.6 | +0.4 | 0 |

- **Status:** verified. **Limit:** two-sided tests, no correction for looking at many start years. Counts of start years overlap and are not independent evidence.

### R3-E003. Self-employment rules change the early trend, not the later fall

- **Statement:** proprietors' income was 14.3% of gross domestic income in 1948, 6.9% in 1979 and 6.5% in 2025. How much of it counts as labor decides the postwar trend.

| How much of proprietors' income is labor | 1948 | 2000 | 2025 | 1948-2000 | 2000-2025 |
| --- | --- | --- | --- | --- | --- |
| None (lower bound) | 52.5 | 56.6 | 50.9 | +4.1 | -5.7 |
| Two thirds (rule C) | 62.0 | 61.4 | 55.2 | -0.6 | -6.2 |
| Economy-wide share, Gollin (rule B) | 62.0 | 61.4 | 54.7 | -0.7 | -6.7 |
| Corporate share (rule A) | 63.2 | 62.5 | 55.4 | -0.6 | -7.1 |
| All (upper bound) | 66.8 | 63.9 | 57.4 | -2.9 | -6.5 |

- **Fourth rule:** average pay per full-time worker times the number of self-employed (rule D) gives 61.3 in 2000 and 55.2 in 2022. Head counts on this basis are only available for 1998-2022.
- **Reading:** the sign for 1948-2000 flips between the bounds. The fall after 2000 is 5.7 to 7.1 points under every rule.
- **Denominator:** gross domestic income. **Source:** BEA-NIPA; `labor_share_annual.csv`. **Status:** verified.
- **Limit:** no rule observes the true split. A change in how owners take pay is not visible.

### R3-E004. Depreciation takes a larger slice

- **Statement:** consumption of fixed capital rose from 11.4% of gross domestic income (1948) to 14.5% (1979), 14.6% (2000) and 16.4% (2025). In nonfinancial corporations it rose from 7.9% to 15.4% of value added.
- **Effect, 1948-2025:** employee compensation fell 1.6 points of gross income but **rose** 1.5 points of net income. That rise needs a start in 1947 to 1951. From each start year from 1952 to 2015 the net share fell too. The nonfinancial corporate share fell 6.5 points gross and 1.7 points net from 1948.
- **Effect, 2000-2025:** small, and it can go the other way. Employees: -5.7 gross, -5.5 net. Nonfinancial corporate: -9.3 and -9.2. Corporate: -10.8 gross and **-11.4 net**.
- **Source:** BEA-NIPA; `gdi_shares.csv`, `nonfinancial_corporate_shares.csv`. **Status:** verified.
- **Limit:** depreciation is estimated by BEA from assumed service lives, not observed. The same rise is what separates gross from net investment (E018).

### R3-E005. 1973 is not the best break year in any series tested

- **Statement:** a line with one bend was fitted for every bend year from 1957 to 2015. The best year ranges from 1969 (wages only) to 2004 (upper bound). For BLS it is 1999, for corporate series 1992 to 1994, for employees / gross income 1979.
- **1973:** within 5% of the best fit for one of 17 series (employees / gross income). For the others the fit is worse by 7% to 105%.
- **Range of years that fit almost as well:** 5 to 17 years wide. See `labor_share_kink_scan.csv`.
- **Status:** verified. **Limit:** the scan picks the best bend even if there is none. No formal break test with corrected critical values was run.

### R3-E006. What grew as labor's share fell

Percent of gross domestic income. Rows are published components and add to 100.

| Component | 1979 | 2000 | 2025 | 2000-2025 |
| --- | --- | --- | --- | --- |
| Employee compensation | 57.2 | 56.6 | 50.9 | -5.7 |
| Production taxes less subsidies | 6.6 | 6.4 | 6.8 | +0.4 |
| Proprietors' income | 6.9 | 7.3 | 6.5 | -0.8 |
| Corporate income tax | 3.1 | 2.3 | 2.1 | -0.2 |
| Net dividends | 2.0 | 3.7 | 5.7 | +2.0 |
| Undistributed profit | 3.2 | 0.6 | 3.6 | +3.0 |
| Net interest | 5.4 | 5.8 | 3.6 | -2.2 |
| Rental income of persons | 0.6 | 1.8 | 3.7 | +1.9 |
| Business transfers and public enterprises | 0.4 | 0.9 | 0.8 | -0.2 |
| Depreciation | 14.5 | 14.6 | 16.4 | +1.8 |
| **Sum** | **100.0** | **100.0** | **100.0** | **0.0** |

- **Statement:** corporate profit after tax rose from 4.3% to 9.3% (+5.0). Interest fell. Depreciation and rent each took about 1.8 to 1.9.
- **Sensitivity, start year:** 2000 was a low year for profits. From 1979 after-tax profit rose from 5.2% to 9.3% (+4.1).
- **Source:** BEA-NIPA Table 1.10; `share_reconciliation_changes.csv` also has net and nonfinancial corporate versions. The identity holds to within $0.004 billion in all 97 years.
- **Status:** verified. **Limit:** an accounting match. It does not show that profits rose *because* pay fell. Rental income includes the imputed net rent of owner-occupied homes.

### R3-E007. Recent BLS readings were revised down

- **Statement:** the BLS nonfarm business labor share was 52.7% in 2026Q3, the lowest since the series began in 1947 (65.5% in 1947Q1). The December 2026 index implies about 54.2% for 2025, against 54.6% in the September 2026 table.
- **Seasonal adjustment:** yes. **Source:** BLS-LAB, FRED-LAB-IDX; `labor_share_bls_vintages.csv`.
- **Status:** verified. **Limit:** the index is scaled to percent by its constant ratio to the older table. The implied level is ours, not a BLS figure.

## Income concentration

### R3-E008. The top 1% pretax share rose from 1979 in every source

![Top 1 percent income share](exhibits/top1-income-share.svg)

| Top 1% share, before tax | 1962 | 1979 | 2000 | 2007 | 2019 | 2022 | 1979-2019 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| World Inequality Database (Piketty, Saez, Zucman method) | 12.8 | 10.9 | 17.3 | 18.4 | 19.0 | 20.7 | +8.2 |
| Auten and Splinter, 2025 update | 11.2 | 9.4 | 13.4 | 14.5 | 14.3 | 15.5 | +4.9 |
| Auten and Splinter, published 2024 | 11.1 | 9.4 | 13.3 | 14.5 | 13.8 | n/a | +4.4 |
| CBO, before transfers and taxes | n/a | 9.0 | 17.6 | 19.2 | 15.9 | n/a | +6.9 |

- **Units differ:** adults with couples' income split (WID), individuals (Auten and Splinter), households (CBO). Capital gains are in CBO; the other two count profits instead.
- **Agreement:** WID and Auten-Splinter move together (correlation of levels 0.96 over 1960-2022). They differ on size. The gap was 1.5 points in 1979 and 4.7 in 2019.
- **Start year:** The late 1970s and early 1980s are near the low point in every series. To 2019, from 1962 the rise is 6.2 (WID) or 3.1 (Auten-Splinter). From 2000 it is 1.7 or 0.9, and CBO shows a fall of 1.7.
- **Source:** WID, AS-2024, AS-2025, TPC-CBO; `income_concentration.csv`, `income_top1_all_start_years.csv`. **Status:** verified as published; contested. **Limit:** all three rest on imputations for income not on tax returns. Auten-Splinter 2020-2022 are preliminary. WID repeats its last value for later years; those repeats were dropped.

### R3-E009. After tax, the rise is large or small depending on the source

| Top 1% share, after tax and transfers | 1962 | 1979 | 2019 | 2022 | 1979-2019 |
| --- | --- | --- | --- | --- | --- |
| World Inequality Database | 9.5 | 8.6 | 15.1 | 14.4 | +6.5 |
| Auten and Splinter, 2025 update | 8.6 | 7.3 | 9.2 | 10.3 | +1.9 |
| Auten and Splinter, published 2024 | 8.6 | 7.4 | 8.8 | n/a | +1.4 |

- **Statement:** the two research teams differ by 5.9 points in 2019. That is larger than the change either one reports for 2000 to 2019.
- **Flip:** in the published Auten-Splinter series the 2019 share is at or below the value in 1963 to 1966. In WID it is above every year from 1960 to 2009.
- **End year:** to 2022 the rise from 1979 is 5.8 (WID) or 3.0 (Auten-Splinter 2025, preliminary). The two then differ by about 4 points.
- **CBO:** its report states 7% (1979) and 13% (2023) after transfers and taxes: a rise of about 6 points, nearer to WID.
- **Status:** verified as published; contested. The dispute is worked through in [competing-measures.md](competing-measures.md#top-incomes). **Limit:** "after tax" means different things. The two national-income series allocate all government spending; CBO does not.

### R3-E010. CBO's top 1% pretax share has no significant trend from 2000 to 2019

- **Statement:** 17.6% in 2000, 19.2% in 2007 (peak), 15.9% in 2019. CBO's 2026 report gives 16% for 2023 and its previous edition 18% for 2022.
- **Trend, 2000-2019:** +0.3 points per decade, standard error 0.6. From 1979 to 2019: +2.0, standard error 0.3.
- **Unit:** households ranked by income before transfers and taxes, including realized capital gains. **Source:** TPC-CBO (November 2023 edition), CBO-2023, CBO-2022.
- **Status:** verified for 1979-2020; the 2022 and 2023 values come from different editions and are rounded. **Limit:** capital gains make single years jump.

### R3-E011. Census inequality rose within each unbroken stretch

| Household Gini, money income before tax | Start | End | Change per decade |
| --- | --- | --- | --- |
| 1967-1992 | 0.397 | 0.433 | +0.018 |
| 1993-2012 | 0.454 | 0.477 | +0.012 |
| 2013-2025 | 0.482 | 0.490 | +0.008 |

- **Breaks:** 1993 (+0.021 in one year, computer interviews and higher recording limits), 2013 (new income questions: 0.482 against 0.476 under the old ones), 2017 (new processing, no old-basis value read). Joining across them overstates the rise.
- **Recent:** peak 0.494 in 2021. Census says the 2024-2025 change is not statistically significant.
- **Source:** CENSUS-GINI, CENSUS-P60-249; `income_concentration_changes.csv`. **Status:** verified. **Limit:** leaves out taxes, noncash benefits and capital gains.

## Wealth

### R3-E012. The top 1% wealth share rose, mostly before 1998

![Top 1 percent wealth share](exhibits/top1-wealth-share.svg)

- **Statement (Fed accounts, December 2026 vintage):** 22.8% in 1989Q3, about 27.3% on average in 1998, peak 30.7% in 2016Q3, 29.0% in 2026Q3. The bottom half held 3.5%, 0.4% at the low in 2010Q4, and 2.5%.
- **Longer view (WID):** 29.6% in 1950, 21.8% in 1978 (low), 34.8% in 2023. The 1929 value was 48.7%.
- **Survey (SCF, Fed staff):** 30% in 1989, 39% in 2016, 37% in 2019 on the published basis. Adding defined-benefit pensions: 26%, 34%, 33%.
- **Start year:** from 1950 the WID rise is 5 points; from 1978 it is 13.
- **Unit:** percent of household net worth (WID: adults). **Source:** FED-DFA, WID, FED-SCF; `wealth_shares.csv`.
- **Status:** verified. **Limit:** wealth is a stock. It is not the income that labor did not get. Fed values between surveys are modelled. No standard errors for the 2025 survey could be read.

### R3-E013. One revision cut the latest top 1% wealth share by 3.4 points

- **Statement:** the September 2026 release put the top 1% at 32.5% for 2026Q2. The December 2026 release puts the same quarter at 29.1%, a cut of 3.4 points. The current level is below 2016.
- **Source:** FED-DFA; October snapshot in `data/verified-observations.csv` against the current file; `wealth_dfa_vintage_revisions.csv`.
- **Status:** verified. **Limit:** the revision followed the release of the 2025 survey. That this caused it is our inference; no Fed statement was read.

## Executive pay

### R3-E014. In 2025, far above 1965 or 1989, below 2000

![Executive pay ratio](exhibits/ceo-pay-ratio.svg)

| EPI ratio, CEO to typical worker, top 350 firms by sales | 1965 | 1989 | 2000 | 2007 | 2019 | 2021 | 2025 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Realized (options when exercised) | 21 | 60 | 380 | 328 | 312 | 408 | 325 |
| Granted (options when awarded) | 15 | 45 | 393 | 242 | 229 | 273 | 247 |

- **Flip:** from 2000 to 2025 realized fell 14% and granted fell 37%. From 1989 to 2025 both rose more than fivefold. The end year matters: in 2021 the realized ratio (408) was above 2000 (380). The granted ratio has not been above its 2000 value since.
- **Early years are thin:** before 1992 only 1965, 1973, 1978 and 1989 (and a step near 1968) are benchmarks. Years between them lie on straight lines (`ceo_pay_interpolated_runs.csv`). Granted pay before 1992 is a fixed fraction of realized pay. Annual movements then are not data.
- **Source:** EPI-CEO; 2025 is EPI's projection from data through August. **Unit:** ratio of average CEO pay to annual pay of production and nonsupervisory workers in the firms' industries. **Status:** verified as published; contested. **Limit:** the largest firms only. Not the pay of a typical CEO.

### R3-E015. The level depends on the sample

| Source | Year | Ratio | CEO sample | Worker |
| --- | --- | --- | --- | --- |
| EPI realized | 2025 | 325 | Average, top 350 by sales | Average production worker, same industries |
| EPI granted | 2025 | 247 | same | same |
| AFL-CIO | 2025 | 312 | Average, S&P 500 (one outlier excluded) | Median US worker |
| Equilar | 2025 | 219 | **Median** ratio, 500 largest by revenue | Each firm's own median employee |
| Frydman and Saks | 2000 / 2005 | 119 / 109 | **Median** of top three officers, about 100 firms | Average US employee |
| Frydman and Saks | 1936 / 1971 | 54 / 23 | same | same |

- **Statement:** in 2025 sources range from 219 to 325. For 2005, EPI has 320 or 244 and Frydman-Saks 109.
- **Longer view:** in the Frydman-Saks sample the ratio more than halved from 1936 to 1971 before it rose. A start in 1965 begins near the low point.
- **EPI's own comparison:** CEO pay against the top 0.1% of wage earners rose from 2.4 (1965) to 9.1 (2000) and 7.5 (2023).
- **Status:** Frydman-Saks verified. AFL-CIO and Equilar values were read twice from one page each: needs verification against filings. **Limit:** averages and medians are not comparable.

## Payouts and investment

### R3-E016. Net payouts rose relative to profits

![Payouts and investment](exhibits/corporate-payouts.svg)

| Nonfinancial corporations, period average | 1946-1981 | 1983-2000 | 2001-2019 | 2020-2025 |
| --- | --- | --- | --- | --- |
| Net dividends, % of GDP | 1.9 | 2.1 | 2.9 | 4.6 |
| Net equity issuance, % of GDP | +0.3 | -1.0 | -1.7 | -1.2 |
| Net payout, % of GDP | 1.5 | 3.0 | 4.7 | 5.9 |
| Net payout, % of after-tax profit | 34 | 79 | 95 | 84 |
| Capital expenditure, % of GDP | 8.7 | 9.9 | 9.6 | 10.1 |

- **Statement:** net payout (net dividends less net equity issuance) added up to 34% of after-tax profit over 1946-1981 and 89% over 1983-2025.
- **Before and after the 1982 safe harbor (Rule 10b-18):** the periods differ. Net issuance was slightly negative in 1963, 1968, 1979 and 1981, turned strongly negative from 1984, was positive again in 1991-1993, and hit its low in 2007 (-3.7% of GDP). Tax law, mergers and markets changed in the same years. The dates alone cannot separate them.
- **Net dividends:** much of the recent rise is dividends (4.6% of GDP in 2025), not buybacks. Single-year dips in 2005 and 2018 coincide with tax changes for profits brought home from abroad, and should not be read as a cut in payouts.
- **Volatile:** quarterly net issuance at annual rates was +$218 billion and +$243 billion in 2026Q1 and Q2 and -$548 billion in Q3.
- **Source:** BEA-NIPA, FED-Z1; `corporate_payout_periods.csv`. **Unit:** current dollars over current dollars. **Status:** verified.
- **Limit:** shareholders include pension funds and foreigners. Net issuance includes shares retired in mergers.

### R3-E017. Gross and net tell different stories

| Percent of GDP | 2007 | 2016 | 2018 | 2021 | 2024 |
| --- | --- | --- | --- | --- | --- |
| S&P 500 buybacks (gross) | 4.1 | 2.8 | 3.9 | 3.7 | 3.2 |
| Fed, all nonfinancial firms: gross retirements (2017 vintage) | 7.8 | 5.5 | n/a | n/a | n/a |
| Fed, all nonfinancial firms: gross new issuance (2017 vintage) | 2.9 | 2.5 | n/a | n/a | n/a |
| Fed, net issuance (December 2026 vintage) | -3.7 | -2.4 | -3.0 | -0.2 | -1.4 |

- **Statement:** over 1997-2016 firms retired equity worth 4.1% of GDP a year and issued 2.2%. In 2021 S&P 500 buybacks were 3.7% of GDP while net issuance for all nonfinancial firms was -0.2%.
- **Why they differ:** the S&P figure covers 500 firms including banks and leaves out new shares. The Fed gross figure adds shares retired in cash mergers.
- **Source:** SP-BB, FED-EFA, FED-Z1; `corporate_payouts.csv`. **Status:** verified for the years shown. The Fed file does not print its unit; four quarters add to the known net figure in 1997-1999, which fixes it.
- **Limit:** the 2017 vintage differs from the current net series by up to 1.1 points (2007). S&P data has no 2020Q1-2022Q2 quarters here; annual totals fill those years.

### R3-E018. Business investment: the answer depends on gross or net

![Business investment before and after depreciation](exhibits/investment-gross-net.svg)

| Percent of GDP, period average | 1946-1981 | 1960-1981 | 1983-2025 | 1983-2000 | 2001-2019 | 2020-2025 |
| --- | --- | --- | --- | --- | --- | --- |
| Private nonresidential fixed investment, **gross** | 11.16 | 11.85 | 13.06 | 12.95 | 12.97 | 13.64 |
| Same, **net** of depreciation | 3.95 | 4.19 | 3.03 | 3.56 | 2.64 | 2.68 |
| Private business investment, all types and inventories, **gross** | n/a | 13.12 | 13.21 | 13.52 | 12.84 | 13.48 |
| Same, **net** | n/a | 5.26 | 3.24 | 4.02 | 2.64 | 2.80 |
| Nonfinancial corporate capital spending, **gross** | 8.66 | 9.35 | 9.77 | 9.86 | 9.58 | 10.11 |
| Same, **net** | 3.50 | 3.71 | 2.50 | 2.98 | 2.12 | 2.31 |

- **Statement:** from 1960-1981 to 1983-2025 gross investment held or rose against GDP in all three measures, and net investment fell in all three: 4.19% to 3.03%, 5.26% to 3.24% and 3.71% to 2.50%. Depreciation of nonresidential capital rose from 7.66% to 10.03%.
- **Dividing year:** net investment averages less after every dividing year tested (61, 47 and 61 years). The size moves a lot. For nonresidential net it runs from 0.04 points (split after 1963) to 1.2. For business net it runs from 1.2 to 2.1. Gross business investment is also lower after 21 of 47 dividing years, by at most 0.34 points.
- **Start year, to 2025:** nonresidential net ends lower from 50 of 70 start years, business net from 42 of 56 and corporate net from 52 of 70. The others start near a low: for nonresidential net 1958-1959, 1989-1993, 2001-2004 and 2007-2015. Ending in 2019 gives 51 of 64, 40 of 50 and 49 of 64.
- **Test:** the downward trend in nonresidential net is significant at 5% from 40 of 70 start years. The stricter test, the average yearly change, is never significant, gross or net, from any start year.
- **What each covers:** see [R3-D020 to D022](definitions-methods.md#definitions). Business investment is **not** the same as nonresidential: it appears to include rental housing and inventories and leaves out nonprofits. That difference accounts for its larger fall.
- **Source:** BEA-NIPA, FED-Z1; `investment_periods.csv`, `investment_all_start_years.csv`, `investment_split_years.csv`, `investment_start_year_summary.csv`. Unit: current dollars over current dollars, no deflator. **Status:** verified by accounting identity.
- **Limit:** BEA estimates depreciation from assumed service lives. Current-dollar shares do not show the volume of new capital. The corporate net row is Fed spending less BEA depreciation, so it mixes two accounts. None of this shows why net investment fell.

## Institutions

### R3-E019. Union membership fell by more than half

| Percent of wage and salary workers | 1977 | 1983 | 2000 | 2025 |
| --- | --- | --- | --- | --- |
| Members, all | 23.8 | 20.1 | 13.5 | 10.0 |
| Covered by a contract, all | 26.5 | 23.3 | 14.9 | 11.2 |
| Members, private | n/a | 16.5 | 9.0 | 5.9 |
| Members, public | n/a | 36.7 | 37.5 | 32.9 |

- **Before 1973 (different source, not joined):** union-reported membership was 31.9% of nonfarm workers in 1948, peaked at 35.4% in 1945 and near 34.7% in 1954, and was 27.3% in 1970.
- **Timing:** the fall began in the 1950s, decades before the labor share fell in most definitions.
- **Source:** UNIONSTATS, BLS-UNION, CRS-RL32553; `institutions_annual.csv`. **Status:** verified. **Limit:** no survey in 1982; 2025 leaves out October. Before 1983 the survey questions differ.

### R3-E020. Large strikes became rare

- **Statement:** stoppages of 1,000 or more workers averaged 289 a year in the 1970s, 83 in the 1980s, 15 in 2010-2019 and 24 in 2020-2025. The peak was 470 in 1952.
- **Source:** BLS-WSP; `institutions_annual.csv`. **Status:** verified. **Limit:** small stoppages are not counted, and the 1,000 threshold is fixed while the workforce grew.

### R3-E021. The federal minimum wage lost real value

| Year (time-weighted rate) | Nominal | 2025 dollars, CPI-U (11-month average for 2025) | 2025 dollars, PCE |
| --- | --- | --- | --- |
| 1948 | 0.40 | 5.36 | 4.07 |
| 1968 | 1.58 | 14.64 | 11.11 |
| 1979 | 2.90 | 12.86 | 10.47 |
| 1989 | 3.35 | 8.70 | 7.42 |
| 2010 | 7.25 | 10.70 | 10.16 |
| 2025 | 7.25 | 7.25 | 7.25 |

- **Statement:** since the 1968 peak the real value fell 50% by CPI-U and 35% by PCE prices, to 2025. From 1948 to 2025 it rose 35% or 78%. The CPI-U figures use BLS's 2025 average of 11 months, because October 2025 was not collected ([rule](definitions-methods.md#prices)).
- **Source:** DOL-MW, BLS-CPI, BEA-NIPA; `institutions_annual.csv`. **Status:** verified. **Limit:** many states set higher minimums. The federal rate binds for few workers today; that share was not measured here.

### R3-E022. Statutory rates fell far more than rates paid

| Percent | 1979 | 1986 | 2000 | 2019 | 2023 |
| --- | --- | --- | --- | --- | --- |
| Top individual statutory rate | 70 | 50 | 39.6 | 37 | 37 |
| Top corporate statutory rate | 46 | 46 | 35 | 21 | 21 |
| Average federal rate, top 1% (CBO) | 35.1 | 24.6 | 32.2 | 30.0 | 32.4 |
| Average federal rate, middle fifth (CBO) | 19.1 | 18.1 | 17.1 | 13.0 | 13.4 |
| Average federal rate, lowest fifth (CBO) | 9.3 | 11.7 | 7.2 | 0.6 | 0.5 |

- **Statement:** from 1979 to 2023 the top statutory rate fell 33 points. The rate the top 1% paid fell 2.7 points, the middle fifth's 5.7 and the lowest fifth's 8.8.
- **Start year:** 1986 is the low for the top 1%. From there their rate **rose** 7.8 points.
- **Mix:** the corporate tax assigned to the top 1% fell from 11.0 to 6.4 points; individual income tax rose from 22.6 to 23.7.
- **Source:** TPC-RATES, TPC-CBO; raw files `tpc_*`. **Unit:** all federal taxes over income before transfers and taxes, households. **Status:** verified.
- **Limit:** the top bracket began at very different incomes in different years. State taxes are out. CBO assigns the corporate tax by assumption.

### R3-E023. Co-movement is weak or changes sign

| Pair | Years | Correlation of levels | Correlation of yearly changes |
| --- | --- | --- | --- |
| Union share and nonfinancial corporate labor share, gross | 1948-2003 | -0.24 | +0.31 |
| Same, net | 1948-2003 | -0.76 | +0.34 |
| Private union share and nonfinancial corporate labor share, gross | 1980-2025 | +0.74 | +0.21 |
| Union share and WID top 1% | 1948-2003 | -0.24 | -0.22 |
| Top tax rate and WID top 1% | 1948-2022 | -0.57 | -0.27 |

- **Statement:** in levels the union and labor share correlation is negative over 1948-2003 and positive over 1980-2025. In yearly changes it is weakly positive in all three pairs (0.21 to 0.34). Two trending series can correlate strongly by chance.
- **Source:** `institution_correlations.csv`. **Status:** verified arithmetic. **Limit:** this neither supports nor rules out a causal role. It shows that charts of the two lines are not evidence of one. Farber et al., with controls, report a positive link ([R3-C002](competing-measures.md#related-work-on-profits-markups-investment-and-unions)).

## Peers

### R3-E024. Labor shares in other rich countries: start year and source decide the ranking

| Change in labor share, points | US | Canada | France | Germany | UK | Japan |
| --- | --- | --- | --- | --- | --- | --- |
| Penn World Table, 1980-2019 | -3.25 | -0.91 | -7.37 | -3.48 | -0.23 | -3.58 |
| 1990-2019 | -2.34 | -5.16 | -0.07 | 0.50 | 1.70 | 0.95 |
| 1995-2019 | -1.55 | -2.42 | -0.23 | -1.45 | 5.33 | -1.52 |
| 2000-2019 | -4.53 | 0.49 | 0.16 | -0.60 | 0.97 | 0.02 |
| 2000-2022 | -6.10 | -2.57 | 0.31 | -2.44 | 0.19 | 1.36 |
| 2005-2019 | -1.37 | 2.94 | 0.14 | 3.93 | 0.68 | 2.77 |
| OECD 2017, whole economy, late 1990s to 2012-2014 | -4.0 | -5.3 | 0.9 | -1.6 | 0.4 | -6.1 |
| Penn World Table over the OECD's periods | -4.0 | -2.9 | -0.2 | -3.2 | 3.3 | -2.9 |
| Employees only / national income, 2005-2021 (JILPT) | -1.8 | 0.6 | 1.7 | 3.1 | 2.0 | 4.1 |
| Employees only / gross national income, 2005-2021 (JILPT) | -1.1 | 0.7 | -0.4 | 1.8 | 0.9 | 0.3 |

- **Statement:** in the Penn World Table the US had the largest fall to 2019 from 14 of 30 start years: 1987, 1988 and 1997 to 2008. From 1980 to 1985 the fall was larger in France and in Japan. Most of France's fall came before 1990.
- **Second source:** the OECD figures put Japan (-6.1) and Canada (-5.3) ahead of the US (-4.0). Without housing it is Canada -5.9, Japan -5.6 and the US -3.7. Over the same years the two sources agree on the US and differ by 3.2 points on Japan, 2.9 on the UK, 2.4 on Canada and 1.6 on Germany.
- **Third source:** employee pay over national income fell only in the US from 2005 to 2021. Over gross national income it also fell in France. This source leaves out the self-employed and has no value before 2005.
- **End year:** to 2022 the US fall is the largest from 1999 to 2008 and 2011 only, and Canada and Germany also fell from 2000, by about 2.5 points.

| Other measures | US | Canada | France | Germany | UK | Japan |
| --- | --- | --- | --- | --- | --- | --- |
| Top 1% pretax, 1982 (WID) | 11.0 | 7.0 | 7.0 | 9.2 | 6.9 | n/a |
| 2019 | 19.0 | 10.4 | 11.4 | 13.1 | 12.7 | n/a |
| Union membership, 2000 | 13.4 | 30.1 | 10.8 | 22.0 | 29.8 | 21.5 |
| 2019 | 10.3 | 27.8 | 10.1 | 15.1 | 23.6 | 16.7 |

- The top 1% share rose in all five countries with data. Union membership fell in all six.
- **Source:** PWT-11, OECD-WP1373, JILPT-LS, WID, JILPT; `peer_labor_share_start_years.csv`, `peer_labor_share_sources.csv`, `peer_context.csv`. **Status:** verified as published.
- **Limit:** context only. OECD periods differ by country (US from 1998, Canada from 1997 to 2012) and use three-year averages. Self-employment rules, housing and union definitions differ by country. Early values held flat by the producer were dropped. Canada's 2023 jump (62.8 to 65.9) is unexplained, so 2023 is not used.

## Findings that support a decoupling story

- The labor share fell after 2000 under every definition tested. In 13 of the 16 that reach 2025, 2025 is the lowest yearly value since 1947. The exceptions are employees over net and over national income (lowest in 1948), and BLS (lowest in 2023, by 0.1 point) (E001).
- After-tax corporate profit took a larger share of income in 2025 than in 1979 or 2000 (E006).
- Top 1% pretax income shares rose from 1979 to 2019 in all three sources (E008).
- Net payouts of nonfinancial corporations were 34% of after-tax profit in 1946-1981 and 89% in 1983-2025 (E016).
- Union membership, large strikes and the real federal minimum wage all fell from their postwar highs (E019 to E021).

## Findings that cut against a simple decoupling story

- From 1948 to 2000 the employee, corporate and net labor shares rose, by 1.8 to 7.5 points. From 1970 or 1980 most of them fell, by under 2 points. The corporate net share did not fall to 2000 from any of the 44 start years from 1947 to 1990 (E002).
- None of the 17 series tested has its best bend in 1973 (E005).
- Part of the gross fall since 1948 is depreciation. Employee pay was a larger share of **net** income in 2025 (60.8%) than in 1948 (59.3%), but only for starts in 1947 to 1951. From each start year from 1952 to 2015 it fell. Since 2000 depreciation explains little (E001, E004).
- After tax, one of the two research teams finds a rise in the top 1% share of 1.9 points from 1979 to 2019. Its preliminary figure to 2022 is 3.0 (E009).
- CBO's top 1% pretax share was lower in 2019 (15.9%) than in 2000 (17.6%) or 2007 (19.2%). Its rounded later values are 18% for 2022 and 16% for 2023 (E010).
- The Fed's top 1% wealth share is below its 2016 peak after the latest revision (E013).
- Both EPI CEO pay ratios were lower in 2025 than in 2000, by 14% and 37%. In 2021 the realized one was higher (E014).
- The average federal tax rate of the top 1% was 2.7 points lower in 2023 than in 1979 (32.4% against 35.1%), and 7.8 points higher than in 1986. The middle fifth's fell 5.7 points and the lowest fifth's 8.8 from 1979 (E022).

## Findings that depend on the measure

- From 1960-1981 to 1983-2025 gross business investment held or rose against GDP in three measures. One of them, private business investment, is lower after 21 of 47 dividing years. Net of depreciation all three fell, for every dividing year tested but not from every start year (E018).
- Labor shares also fell in the five peers over some periods, in the UK by little. The US had the largest fall from starts in 1997 to 2008 in one source, but not from 1980, and not in the OECD's figures from the late 1990s (E024).
