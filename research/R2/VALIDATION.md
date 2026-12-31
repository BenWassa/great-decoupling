# R2 validation

Run on 2026-12-31 from the repository root with Python 3, no network. Output below is copied from the run.

    $ python3 research/R2/reproduce.py --check
    OK: 149 raw files match their hashes and row counts; 24 outputs rebuilt identically
    exit code 0

    $ python3 -m unittest discover -s research/R2 -p 'test_*.py' -v
    test_bracket_tax (test_reproduce.Formulas.test_bracket_tax) ... ok
    test_federal_tax_by_hand_1985 (test_reproduce.Formulas.test_federal_tax_by_hand_1985) ... ok
    test_federal_tax_by_hand_2019 (test_reproduce.Formulas.test_federal_tax_by_hand_2019) ... ok
    test_growth_and_margin (test_reproduce.Formulas.test_growth_and_margin) ... ok
    test_payment_known_value (test_reproduce.Formulas.test_payment_known_value) ... ok
    test_payment_repays_the_loan (test_reproduce.Formulas.test_payment_repays_the_loan) ... ok
    test_food_plan_backcast (test_reproduce.Golden.test_food_plan_backcast) ... ok
    test_goods_fell_relative_to_every_income_measure (test_reproduce.Golden.test_goods_fell_relative_to_every_income_measure) ... ok
    test_housing (test_reproduce.Golden.test_housing) ... ok
    test_income (test_reproduce.Golden.test_income) ... ok
    test_middle_income_after_transfers_and_taxes (test_reproduce.Golden.test_middle_income_after_transfers_and_taxes) ... ok
    test_share_margins (test_reproduce.Golden.test_share_margins) ... ok
    test_shares (test_reproduce.Golden.test_shares) ... ok
    test_stress_claims_hold_in_every_year (test_reproduce.Golden.test_stress_claims_hold_in_every_year) ... ok
    test_2025_cpi_is_flagged_wherever_it_is_used (test_reproduce.Inputs.test_2025_cpi_is_flagged_wherever_it_is_used) ... ok
    test_cbo_printed_dollars_and_percents_agree (test_reproduce.Inputs.test_cbo_printed_dollars_and_percents_agree) ... ok
    test_cbo_tax_rates_sit_between_the_before_and_after_growth (test_reproduce.Inputs.test_cbo_tax_rates_sit_between_the_before_and_after_growth) ... ok
    test_childcare_instruments_are_not_joined (test_reproduce.Inputs.test_childcare_instruments_are_not_joined) ... ok
    test_derived_1979_household_median_rule (test_reproduce.Inputs.test_derived_1979_household_median_rule) ... ok
    test_expenditure_parts_sum_to_totals (test_reproduce.Inputs.test_expenditure_parts_sum_to_totals) ... ok
    test_no_interpolation (test_reproduce.Inputs.test_no_interpolation) ... ok
    test_published_errors_match_their_own_rse_and_the_saved_means (test_reproduce.Inputs.test_published_errors_match_their_own_rse_and_the_saved_means) ... ok
    test_raw_files_match_manifest_and_have_second_check (test_reproduce.Inputs.test_raw_files_match_manifest_and_have_second_check) ... ok
    test_two_income_publications_agree (test_reproduce.Inputs.test_two_income_publications_agree) ... ok
    test_bold_numbers_in_evidence_pack_exist_in_the_register (test_reproduce.Text.test_bold_numbers_in_evidence_pack_exist_in_the_register) ... ok
    test_check_mode_passes (test_reproduce.Text.test_check_mode_passes) ... ok
    test_no_em_dashes (test_reproduce.Text.test_no_em_dashes) ... ok
    test_register_is_complete (test_reproduce.Text.test_register_is_complete) ... ok
    Ran 28 tests in under a second
    OK

## What the checks cover

| Check | Result |
|---|---|
| Every raw file matches its hash and row count, and has a second-check row | Pass |
| Panels, register, exhibits and charts rebuild byte for byte | Pass |
| 14 spending groups sum to the published total within 4 dollars, 5 housing parts within 3 dollars, every year 1984 to 2024 | Pass |
| Printed BLS standard error over mean gives the printed relative error, 132 rows; CBO dollars give CBO's printed percents | Pass |
| Derived 1979 household median: same rule within 0.1 percent of the published value, 1984 to 2012 | Pass |
| Two Census publications give the same real income series up to one constant, 1984 to 2023 | Pass |
| Mortgage payment repays the loan to zero; tax worked by hand for 1985 and 2019 | Pass |
| Blank years stay blank; no childcare segment crosses a break | Pass |
| Numbers in bold in the evidence pack appear in the register | Pass |
| Charts looked at after drawing (rasterised locally from the SVG) | Done, one label overlap fixed |

## Second check of the raw data

Each file has a row in `data/raw/verification.csv`: a separate second fetch with values compared, an accounting identity, or an independent publication.

Problems found and fixed:

| File | Problem | Fix |
|---|---|---|
| ATUS_childcare_leisure | 2003 leisure and housework came from an 18-and-over table, 2024 from 15-and-over | Replaced with 15-and-over values |
| ACS_US_annual_text_values | Margin on owner share saved as 0.2, printed as 0.1 | Corrected |
| CXUHOUSINGLB0705M | An older stored page ended in 2023 | 2024 and 2025 added |
| NDCP prices | We had backed out a 2022 value with the wrong price index | Value removed |

Differences explained, not changed: 2024 household income re-weighted by Census; 1999 family income later revised; 2024 total spending corrected by BLS by 8 dollars, and middle-quintile values for 2020 and 2022 by 5 to 11 dollars; a secondary table's 2025 mortgage average disagrees with Freddie Mac's own weekly values.

## Not checked, or weakly checked

- Both fetches of a page go through the same reader and often the same stored copy, so a fault in the page text would repeat. Identities and cross-publication checks cover income, spending, tuition and driving costs only.
- Second checks sample points in most long series. They do not re-read every value.
- The 2024 renter burden counts were read once. They agree with Harvard's published share to within a point.
- CBO's average tax rates were read twice in all three editions. Its transfer and Medicaid rates were read from two formats for 2019 and once each for 2017 and 2018.
- CBO's 59, 53 and 49 percent are rounded, printed without dollars or margins. They were read from two formats (2019), twice (2018) and in two places of one report (2017).
- The 1985 and 1990 center fees rest on secondary reports.
- Hashes prove our extracts have not changed. They do not prove the publisher's file.
