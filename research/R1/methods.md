# R1 methods

All steps are in [scripts/r1_analysis.py](scripts/r1_analysis.py). Standard library only.

## Data handling

- **Capture.** The research shell has no route to data sites. Each page was read with a web reader and its values were transcribed to CSV. Hashes therefore protect our extract, not the publisher's file. Every extract has a second check in [verification.csv](data/raw/verification.csv).
- **Annual values.** Mean of four quarters or twelve months. A year with a missing period is dropped. BLS fills October 2025 itself inside its real compensation series.
- **2025 CPI-U, one rule for the project.** BLS did not collect October 2025. Its official 2025 average uses [the other 11 months](https://www.bls.gov/cpi/additional-resources/2025-federal-government-shutdown-impact-cpi-faq.htm). A result that uses that average says so beside the number. A pack may leave 2025 out, if it says that this is a choice. **Here 2025 is left out, by choice,** because of the missing-period rule above. CPI-U results end in 2024.
- **No splices of ours.** The chained CPI and CPI-U-RS splices were made by Census and BLS.
- **Census medians by sex.** Three tables are used, never spliced. P60-249 (2013 dollars) and the 2021-dollar table are used as printed. The 2022-dollar table is turned back into each year's own dollars with the Census index, so that PCE and output prices can be applied. The error from this step is below 0.2% of the level over any span (source_checks.csv). Series ending in `_joined` add 2023, 2024 and 2025 from three later reports, each in its own year's dollars as first published. They are kept apart from the single-table series.
- **EPI median.** Published as cumulative real change since 1979. It is multiplied by the chained CPI to recover a nominal index, then deflated by each price index. EPI says it uses an extended chained CPI-U. That it equals the Census splice is our assumption.

## Growth grid

For 56 definitions, every start year from 1947 (or the first year available) to 2010, and end years 2019, 2024 and 2025. Where BEA hours are used the ends are 2019 and 2022. Census medians end in 2013, 2019, 2021 or 2022 within one table, and in 2024 and 2025 when joined:

- cumulative growth = 100 x (X_end / X_start - 1)
- annual rate = 100 x ln(X_end / X_start) / years
- gap = productivity rate - pay rate

Start years overlap, so a count such as "64 of 64 starts" shows stability. It is not 64 independent tests.

## Decomposition

An exact log identity per year (tested to nine decimals):

```
NFB productivity - real median hourly wage
  = depreciation                 change in ln(GDP / NDP), nominal, whole economy
  + labor share net of that      change in ln(productivity x output price / compensation), less depreciation
  + price wedge                  change in ln(consumer price / output price)
  + benefits                     change in ln(compensation / wages), whole economy
  + mean to median and mismatch  change in ln(mean NFB wage / median CPS wage)
```

This has the form of the Bivens and Mishel (2015) and Stansbury and Summers (2017) splits. It is **approximate** in meaning, because three terms borrow economy-wide ratios for the NFB sector and the last one mixes inequality with differences between two data systems: business records against a household survey, all persons against employees, NFB against all sectors, top-coding, and hours reports. For 1991 on, the SSA mean-to-median ratio splits that term into a measured part and an unexplained part.

## Break tests

**Question 1: did the growth rate of the gap shift?** Annual changes in the log gap, one mean shift, every candidate year after 10% trimming at each end (15% as a check).

- Test statistic: largest F over all candidates (sup-F).
- p-value: 1,999 bootstrap samples under no break, with an AR(1) fitted to the series. A block bootstrap (blocks of five years) is a second version.
- `p_1973_if_prechosen`: what the p-value would be if 1973 had been fixed in advance. It is shown to make the cost of searching visible.
- Break-year sets: (a) years whose fit is within a likelihood-ratio cutoff of 7.35 (Hansen 2000), widened for autocorrelation; (b) the middle 95% of refitted dates in a bootstrap. Neither is meaningful when the break itself is not significant.
- Number of breaks: BIC over 0 to 3 breaks, and a bootstrap test of a second break given the first.
- Power: how often the test would detect a true shift of 0.5 or 1.0 pp at 1973.

**Question 2: did the slope of the gap's level change?** One kink in the trend of the log gap, same scan. The gap is very persistent (AR(1) of 0.8 to 0.98 around trend), so p-values are given under two nulls: a trend with AR(1) errors, and a random walk. The random-walk version is the safer one.

A break year *k* means the old regime ends in *k*. Seeds are fixed. The same tests run on productivity and pay separately, to show which side moved. Mean pay is also tested from 1960, to match the Census years.

**Many tests.** Each test (10% trimming, longest sample) is run on 25 gap series and 14 pay or productivity series. Of the 25, 22 reach back to 1973. [multiple_testing.csv](data/processed/multiple_testing.csv) covers the growth test and the slope test under both nulls, and gives Holm's correction and the Benjamini-Hochberg false discovery rate inside each group. It does not also correct for running two tests, so it is lenient on that point. If the smallest of 25 p-values is 0.05, Holm turns it into 1.00. With 25 tests and no true breaks, about one result at or below 0.05 is expected. The series overlap heavily, so Holm is cautious here. Even counting only the two sexes, 0.055 becomes 0.11.

## Co-movement

Annual growth of real pay on growth of productivity, with Newey-West errors, for one-year and overlapping three-year changes. No controls. Descriptive only. Pay and productivity share the same hours and, in one case, the same deflator, so measurement error alone creates some correlation. Stansbury and Summers control for unemployment. We do not.

## Reproduction

`--build` writes the outputs. `--check` rebuilds in memory and compares. `--offline --out DIR` does the same and writes a copy (used by the repository workflow). `--rehash` is only for a logged capture fix.
