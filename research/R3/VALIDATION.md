# R3 validation

## Run it

From the repository root. Standard library only, no network.

```
python3 research/R3/reproduce.py validate     # used by CI; same as --check
python3 -m unittest discover -s research/R3 -p 'test_*.py' -v
python3 research/R3/reproduce.py build        # rewrite processed tables and charts
```

`validate` fails if any of these is untrue:

- every raw file has a manifest row, and its SHA-256 and row count match
- every raw file has a line in the second-check log and a known source ID
- no FRED series is missing a year or quarter
- every value read a second time equals the first
- the accounting identities hold (income, corporate, payout, investment, tax, union, Census, wealth, S&P, PSZ Table 2, OECD group averages)
- the October 2026 snapshot is unchanged
- every processed table and chart is identical to a fresh rebuild

**What a hash proves here:** that our saved extract has not changed. The extracts were read from web pages, not downloaded as the publishers' files, so the hash says nothing about the publishers' own bytes.

## Output, December 31, 2026

Python 3.13.18. Exit codes 0 and 0.

```
{
  "validation": "passed",
  "raw_files": 110,
  "second_capture_points": 586,
  "largest_national_accounts_residual_usd_bn": 0.004,
  "snapshot_observations": 40,
  "outputs_rebuilt_identically": 38,
  "note": "Hashes cover saved extracts, not publisher files. No causal claim is tested."
}
```

```
test_identities (Checks) ... ok
test_no_dropped_rows (Checks) ... ok
test_second_captures (Checks) ... ok
test_snapshot_kept (Checks) ... ok
test_flat_tail_and_flat_start (Formulas) ... ok
test_imputed_share (Formulas) ... ok
test_mean_over_needs_every_year (Formulas) ... ok
test_minimum_wage_is_day_weighted (Formulas) ... ok
test_quarters_need_all_four (Formulas) ... ok
test_rule_corporate (Formulas) ... ok
test_rule_economy_is_the_fixed_point (Formulas)
Giving proprietors the labor share of the rest must return that same share. ... ok
test_straight_line_detection (Formulas) ... ok
test_closing_statements_on_labor_shares (Golden)
The sentences on 1948-2000, on starts in 1970 and 1980, and on postwar lows. ... ok
test_compensation_share_2025 (Golden) ... ok
test_headlines (Golden) ... ok
test_investment_gross_against_net (Golden) ... ok
test_peer_labor_share (Golden) ... ok
test_pinned_ceo_wealth_and_top_shares (Golden)
CEO ratios were read on two EPI pages. The rest pin the current extracts. A changed value fails ... ok
test_pinned_ceo_years_quoted_in_the_text (Golden)
Every other CEO year quoted in E014, E015 and R3-C003, and a total for each series, so that a changed ... ok
test_pinned_jilpt_labor_shares (Golden)
The 2005, 2019 and 2021 levels behind E024, the six changes it prints, and a total for the whole table. ... ok
test_shares_sum_to_100 (Golden) ... ok
test_stricter_test_reaches_five_percent_for_one_or_two (Golden) ... ok
test_correlation (Statistics) ... ok
test_hac_is_wider_when_errors_persist (Statistics) ... ok
test_kink_scan_finds_a_built_in_kink (Statistics) ... ok
test_p_value (Statistics) ... ok
test_slope_of_a_line (Statistics) ... ok
test_zero_lags_is_white (Statistics) ... ok

----------------------------------------------------------------------
Ran 28 tests in under 1s

OK
```

GitHub Actions also passed on the version before this one, on December 31, 2026 ([run 52917019064](https://github.com/BenWassa/great-decoupling/actions/runs/52917019064)).

**Damage test.** In a copy outside the repository, the 2000 CEO ratio was changed from 379.6 to 397.6 and hashes and outputs were refreshed. Both the check and the tests now fail. One changed digit in gross investment fails the identity check. After the second review the same was done to the 2015 CEO ratio (319.8 to 318.9) and to JILPT's 2021 US share (66.8 to 68.6). The tests fail for both. The check alone does not catch either, because no second copy or identity covers them.

## How the raw data was checked

- **By identity:** income components for 97 years; gross less depreciation equals net investment for 97 years; business plus household equals private net investment for 66 years; corporate and nonfinancial value added; union counts; wealth groups; Census shares; tax rates by type; S&P quarters.
- **By a second source:** BLS percent against BLS index; BEA nonfinancial corporate share against the BLS index (ratio constant to 0.15% for 79 years); Census report against FRED; union rates against BLS; statutory rates against FRED.
- **By a second read:** 586 values, stored in `data/raw/second_captures.csv`.
- **Errors found:** one shifted series (Canada, fixed) and two printing oddities at the publisher. See [measurement-change-log.md](measurement-change-log.md) and `data/raw/verification.csv`.

## Not proven

- That the publishers' numbers are right.
- Any cause.
- Survey standard errors. None were recomputed from microdata.
- Penn World Table values between the years read twice, Japan's and Canada's union rates (read once), and CBO's rounded 2022 and 2023 shares.
- What the papers in the literature tables report. Those numbers were read, not recomputed.
