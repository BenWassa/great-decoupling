# R1 methods

All steps are in [scripts/r1_analysis.py](scripts/r1_analysis.py). Standard library only.

## Data handling

- **Capture.** The research shell has no route to data sites. Each page was read with a web reader and its values were transcribed to CSV. Hashes therefore protect our extract, not the publisher's file. Every extract has a second check in [verification.csv](data/raw/verification.csv).
- **Annual values.** Mean of four quarters or twelve months. A year with a missing period is dropped. CPI-U has no 2025 value for that reason. BLS fills October 2025 itself inside its real compensation series.
- **No splices of ours.** The chained CPI and CPI-U-RS splices were made by Census and BLS.
- **EPI median.** Published as cumulative real change since 1979. It is multiplied by the chained CPI to recover a nominal index, then deflated by each price index. EPI says it uses an extended chained CPI-U. That it equals the Census splice is our assumption.

## Growth grid

For 41 definitions, every start year from 1947 (or the first year available) to 2010, and end years 2019, 2024 and 2025 (2019 and 2022 where BEA hours are used):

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

A break year *k* means the old regime ends in *k*. Seeds are fixed. The same tests run on productivity and pay separately, to show which side moved.

## Co-movement

Annual growth of real pay on growth of productivity, with Newey-West errors, for one-year and overlapping three-year changes. No controls. Descriptive only. Pay and productivity share the same hours and, in one case, the same deflator, so measurement error alone creates some correlation. Stansbury and Summers control for unemployment. We do not.

## Reproduction

`--build` writes the outputs. `--check` rebuilds in memory and compares. `--offline --out DIR` does the same and writes a copy (used by the repository workflow). `--rehash` is only for a logged capture fix.
