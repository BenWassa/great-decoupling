# R1 source inventory

One row per source family. Series-level detail (table ID, address, units, vintage, retrieval time, hash) is in [data/raw/manifest.csv](data/raw/manifest.csv). US federal data are in the public domain. EPI, OECD and ONS material is quoted as facts with attribution; ONS data are under the Open Government Licence. Reuse terms for EPI and OECD tables have not been confirmed.

## Data used

| IDs | Source | Used for | Main limit |
| --- | --- | --- | --- |
| S001 to S009 | BLS Productivity and Costs, through FRED, vintage December 8, 2026 | Productivity, mean compensation, output price, labor share | Revised every quarter. Proprietors' pay imputed |
| S010 | BLS total factor productivity, through FRED | Break test on TFP | Annual only |
| S011, S012 | BLS CPI-U | Deflator | October 2025 missing |
| S013 | BLS CPI-U-RS, 1978 to 2019 file | Check on the BLS deflator | Newer file is .xlsx, unreadable here |
| S014, S015 | BEA PCE price index | Deflator | Revised yearly |
| S016 | Census P60-289 inflation table | Extended chained CPI | One decimal. Census splice |
| S017 to S025 | BEA national accounts, through FRED | Net output, employee hours, wages and supplements | Hours series stopped in 2022 |
| S026 | BLS CES earnings, production and nonsupervisory | Cash wage of a job group | Mean. Job definitions drift |
| S027 | BLS ECEC | Benefit share check | March values 1986 to 2003, then one 2026 quarter |
| S028 | BLS CPS weekly medians, through FRED | Official median | Full-time, weekly |
| S029 | SSA wage statistics | Mean-to-median ratio | Annual pay. No 2024 median |
| S030 to S033 | Economic Policy Institute | Median hourly wage, typical compensation, net productivity | Research construction. Advocacy organization. Method changes not always dated |
| S034, S035 | UK ONS | UK context | Whole economy |
| S036 | OECD ECO/WKP(2017)5 | Peer context | 1995 to 2014 only |
| S037 | BLS release of December 8, 2026, Table 2 | Check on FRED values | One decimal |

The methods references are the BLS handbook ([major sector productivity](https://www.bls.gov/opub/hom/msp/calculation.htm)), the [CPI-U-RS page](https://www.bls.gov/cpi/research-series/r-cpi-u-rs-home.htm) and the BLS [notice on October 2025](https://www.bls.gov/productivity/notices/2026/productivity-program-treatment-of-missing-october-2025-source-data.htm). Papers are listed in [evidence-review.md](evidence-review.md#literature-reviewed).

## Major sources in the field

| Source | State | Reason or what was tried |
| --- | --- | --- |
| BLS Productivity and Costs, CPI, CES, CPS, ECEC, TFP | Reviewed | |
| BEA national accounts | Reviewed | |
| SSA wage statistics | Reviewed | |
| EPI productivity and pay series, BP 406, 2021 paper | Reviewed | |
| Feldstein, Stansbury and Summers, Greenspon et al., Lawrence, Bosworth, Sherk, Strain, Fleck et al., Brill et al., CRS, OECD 2017 | Reviewed | |
| Pessoa and Van Reenen 2013 | Partly reviewed | Summary article only. The full discussion paper was not opened |
| Census median earnings of full-time, year-round workers by sex, 1960 on (P60-289 Table 12, historical Table P-36) | **Unreachable** | .xlsx only. Tried: report PDFs P60-289, P60-276, P60-273, Figure 5 of P60-286, Labor Department Women's Bureau page. Values are drawn, not printed. Would give a median back to 1960 |
| BLS total economy productivity and hours file | **Unreachable** | .xlsx only. EPI's net series is built from it |
| BLS CPI-U-RS 2020 to 2025, ECEC history after 2003 (private industry) | **Unreachable** | .xlsx only. The text file for ECEC was cut before the private-industry table |
| FRED business-sector output per hour and price (OPHPBS, IPDBS) | Not used | Readable copy was the September vintage. Replaced by an identity on December series |
| OECD Data Explorer (productivity, compensation per hour) | **Unreachable** | Data interface returned a server error in four forms, also in the browser. Compendium pages 2024 and 2026 give no readable tables |
| Statistics Canada table 36-10-0206-01 | **Unreachable** | Page loads without data. This is the closest match to the BLS concept and the first thing to add |
| Germany, France, Japan: national hourly compensation and productivity | Not searched beyond OECD | See peers below |
| EPI mean hourly wage from CPS (same survey as the median) | **Unreachable** | Interactive chart only. Would remove much of the mismatch in E010 |
| Employment Cost Index | Out of scope | Fixed job mix. Answers a different question |
| CBO, Census household income, Piketty-Saez-Zucman | Out of scope | Household or tax-unit income, not hourly pay |
| CPS microdata | Out of scope for this phase | Needs downloads and statistical packages |

## Peer countries

Only the United Kingdom could be computed (E019). For the others the pack repeats OECD figures and draws no conclusion. The OECD paper does not print productivity growth by country, so no gap can be formed. From OECD ECO/WKP(2017)5, Tables A1.1 and 1:

| Country | Real median compensation, % a year (value-added price / CPI) | Period | Labor share change, pp | Period |
| --- | --- | --- | --- | --- |
| Canada | 0.2 / 0.4 | 1997 to 2013 | -5.3 | 1997 to 2012 |
| France | 1.0 / 0.8 | 1995 to 2012 | +0.9 | 1995 to 2013 |
| Germany | 0.5 / -0.3 | 1995 to 2013 | -1.6 | 1995 to 2014 |
| Japan | 0.3 / -0.6 | 1995 to 2013 | -6.1 | 1995 to 2014 |
| United Kingdom | 1.1 / 1.3 | 1995 to 2013 | +0.4 | 1997 to 2014 |
| United States | 0.2 / 0.0 | 1998 to 2013 | -4.0 | 1998 to 2014 |

Periods differ by country, so the rows are not a ranking.
