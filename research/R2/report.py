"""Text exhibits, findings register and charts for R2. Every number comes from the panels in reproduce.py."""
import csv
import fnmatch
import os
from xml.sax.saxutils import escape

import reproduce as R

S = "2025 dollars"
# One rule for every pack: a result that uses the 2025 CPI-U average says so where the number stands (definitions-methods.md, section 3).
CPI25 = "2025 CPI-U is BLS's average of 11 months, because October 2025 was not collected."
STRESS = "CENSUS_decennial_gross_rent_unadj, ACS2019_state_rent_HIdatabook1408, ACS2023_state_rent_HIdatabook1408, ACS_US_annual_text_values, CUUR0000SEHA_JUL, USDA_food_plans_*, CUUR0000SAF11_selected_months, BTS_NTS_3_17_auto_costs, AAA_driving_costs, CXUHEALTHLB0605M, CXUAPPARELLB0605M, CXUTRANSLB0605M, LEU0252881500A, LEU0252881800A, LEU0252882700A, TAX_*, IITPESP, TPC_standard_deduction_joint"


def pct(a, b):
    return R.growth(a, b)


def n0(v):
    return "{:,.0f}".format(v)


def p1(v, sign=False):
    return ("%+.1f" if sign else "%.1f") % v


def row(p, y, key="year", **w):
    w[key] = y
    return R.one(p, **w)


# ---------------------------------------------------------------- findings


def findings():
    out = []

    with open(os.path.join(R.RAW, "manifest.csv"), newline="") as fh:
        ids = {m["file"][:-4]: m["source_id"] for m in csv.DictReader(fh)}

    def sources(files):
        """Source IDs come from the manifest, so a finding cannot cite a source its files do not have."""
        got = set()
        for pat in files.split(", "):
            hit = [i for f, i in ids.items() if fnmatch.fnmatchcase(f, pat)]
            if not hit:
                raise ValueError("no raw file matches " + pat)
            got.update(hit)
        return ", ".join(sorted(got))

    def F(side, title, statement, period, unit, denom, pop, defl, files, rows, calc, sens, limit, status="verified"):
        out.append(dict(id="R2-E%03d" % (len(out) + 1), side=side, title=title, statement=statement, period=period, unit=unit,
                        denominator=denom, population=pop, deflator=defl, sources=sources(files), files=files, rows=rows,
                        calculation=calc, sensitivity=sens, limit=limit, status=status))
    I = lambda y: row("income_panel", y)
    H = lambda y: row("housing_panel", y)
    C = lambda g, y: R.one("ce_shares", group=g, year=y)
    T = lambda y, n, case="base", basis="all": R.one("stress_test", year=y, earners=n, case=case, earnings_basis=basis)
    V = lambda y: row("stress_test_vs_observed", y)
    X = lambda c, a, b: R.one("cost_vs_income", category=c, start=a, end=b)
    U = {r["item"]: r for r in R.table("uncertainty")}
    HH, MQ = "change_vs_household_income_pct", "middle income quintile"
    M = lambda c, a=1979, b=2019: R.one("cost_vs_middle_income", category=c, start=a, end=b)
    Z = lambda y: R.one("income_start_years", start=y)["growth_pct"]
    WH, WB, WA = "change_vs_household_pct", "change_vs_cbo_before_transfers_taxes_pct", "change_vs_cbo_after_transfers_taxes_pct"
    HP, RT = "House price, repeat-transaction (FHFA)", "Rent (CPI)"
    WT = "change_vs_cbo_after_taxes_only_pct"
    CBO = ", CBO_middle_income_1979_2019"
    CBOT = CBO + ", CBO_tax_transfer_rates_1979_2019"

    a, b = I(1984), I(2025)
    u = U["real median household income, 1984 to 2024"]
    qs = U["2013 questionnaire change as a share of the 1984 to 2024 gain"]
    F("against", "Real median household income rose",
      "Real median household income rose %s%% from 1984 to 2025 (%s to %s in %s, Census deflator)." % (p1(pct(a["hh_median_real2025_census"], b["hh_median_real2025_census"])), n0(a["hh_median_real2025_census"]), n0(b["hh_median_real2025_census"]), S),
      "1984-2025", S, "household", "all US households", "Census composite (R-CPI-U-RS to 1999, C-CPI-U after)", "MEHOINUSA672N, MEHOINUSA646N, CENSUS_P60286_A2_median_household", "years 1984 and 2025", "ratio of the two real medians minus one",
      "CPI-U gives %s%% (2025 CPI-U is an 11-month average, October was not collected), PCE gives %s%%. 1984 to 2024 change is %s plus or minus %s (90%%, 2024 dollars). The 2013 questionnaire change alone raised the level by %s plus or minus %s: about 3%% of the level, or about %.0f%% of the gain (range %.0f to %.0f). START YEAR: growth to 2024 is %s%% from 1984, %s%% from 1973 and %s%% from 1979. Every start from 1973 to 1985 gives between %s%% and %s%%. From 1999 it is %s%%." % (p1(pct(a["hh_median_real2025_cpiu"], b["hh_median_real2025_cpiu"])), p1(pct(a["hh_median_real2025_pce"], b["hh_median_real2025_pce"])), n0(u["estimate"]), n0(u["margin_90"]), n0(U["2013 questionnaire change (new minus old, same year)"]["estimate"]), n0(U["2013 questionnaire change (new minus old, same year)"]["margin_90"]), qs["estimate"], qs["estimate"] - qs["margin_90"], qs["estimate"] + qs["margin_90"], p1(Z(1984)), p1(Z(1973)), p1(Z(1979)), p1(min(map(Z, range(1973, 1986)))), p1(max(map(Z, range(1973, 1986)))), p1(Z(1999))),
      "Household size and earners changed. Pre-tax cash income: no taxes, tax credits, or employer health benefits. R2-E034 gives the after-tax figure.")

    u1, u2, u3 = (U["real median household income, %s" % k] for k in ("1973 to 1993", "1999 to 2014", "2019 to 2024"))
    F("supports", "Long flat stretches inside that rise",
      "Real median household income did not change significantly from 1973 to 1993 (%s plus or minus %s) and fell from 1999 to 2014 (%s plus or minus %s), in 2024 dollars." % (n0(u1["estimate"]), n0(u1["margin_90"]), n0(u2["estimate"]), n0(u2["margin_90"])),
      "1973-1993; 1999-2014", "2024 dollars", "household", "all US households", "Census composite", "CENSUS_P60286_A2_median_household",
      "years 1973, 1993, 1999, 2014", "difference; margin is the root sum of squares of the two published 90% margins",
      "End points matter: 2007 to 2016 is a gain of %s plus or minus %s, but the 2013 questionnaire change alone is about 2,150 of that. 2019 to 2024 is %s plus or minus %s, not significant. The 2013 questionnaire change adds to later values, so the 1999 to 2014 fall is if anything understated." % (n0(U["real median household income, 2007 to 2016"]["estimate"]), n0(U["real median household income, 2007 to 2016"]["margin_90"]), n0(u3["estimate"]), n0(u3["margin_90"])),
      "1973, 1993, 1999 and 2014 are business-cycle dependent choices. Independence of samples is assumed.")

    a, m, b = I(1953), I(1973), I(2025)
    rate = lambda x, y, n: 100 * ((y / x) ** (1.0 / n) - 1)
    k = "family_median_real2025_census"
    F("supports", "Family income growth slowed after 1973",
      "Real median family income grew %.2f%% a year from 1953 to 1973 and %.2f%% a year from 1973 to 2025." % (rate(a[k], m[k], 20), rate(m[k], b[k], 52)),
      "1953-2025", "percent per year", "family", "families of two or more related people", "Census composite", "MEFAINUSA672N, MEFAINUSA646N",
      "years 1953, 1973, 2025", "compound annual rate",
      "With PCE: %.2f%% then %.2f%%. Splitting later at 1984: 1984 to 2025 is %.2f%% a year. No break year is claimed; 1973 is only a business-cycle peak." % (rate(a["family_median_real2025_pce"], m["family_median_real2025_pce"], 20), rate(m["family_median_real2025_pce"], b["family_median_real2025_pce"], 52), rate(I(1984)[k], b[k], 41)),
      "Families shrank and gained earners. Excludes people living alone.")

    a, b, c = I(1984), I(2025), I(1979)
    F("against", "Median full-time pay rose in real terms",
      "Median weekly pay of full-time workers rose %s%% from 1984 to 2025 with CPI-U and %s%% with PCE." % (p1(pct(a["weekly_ft_all_real2025_cpiu"], b["weekly_ft_all_real2025_cpiu"])), p1(pct(a["weekly_ft_all_real2025_pce"], b["weekly_ft_all_real2025_pce"]))),
      "1984-2025", S + " per week", "worker", "full-time wage and salary workers", "CPI-U; PCE", "LEU0252881500A, MINNFED_CPIU, DPCERG3A086NBEA", "years 1984 and 2025",
      "nominal ratio over price ratio",
      "From 1979 the CPI-U gain is %s%%. Household income rose faster than one worker's pay under the same deflator (%s%% with CPI-U). " % (p1(pct(c["weekly_ft_all_real2025_cpiu"], b["weekly_ft_all_real2025_cpiu"])), p1(pct(a["hh_median_real2025_cpiu"], b["hh_median_real2025_cpiu"]))) + CPI25,
      "Workforce mix changes with recessions (2020 jumped on job losses). Excludes benefits.")

    p, q = H(1984), H(2025)
    F("supports", "Home prices rose faster than pretax income",
      "Median existing-home price went from %.2f to %.2f times median household income, and new-home price from %.2f to %.2f times, 1984 to 2025. The price of the same homes (FHFA) rose %s%% relative to pretax household income. Over 1979 to 2019 that lead was %s%%. Against middle income it was %s%% after federal taxes only and %s%% once transfers, mostly Medicaid, are also counted: about even." % (p["existing_price_to_hh_income"], q["existing_price_to_hh_income"], p["new_price_to_hh_income"], q["new_price_to_hh_income"], p1(q["fhfa_to_hh_income_1984_100"] - 100), p1(M(HP)[WH]), p1(M(HP)[WT], True), p1(M(HP)[WA], True)),
      "1984-2025; 1979-2019", "ratio of nominal values", "median household income", "homes sold; all households", "none needed (both nominal)", "MSPUS, USSTHPI, HUD_USHMC4Q11_EXH9_existing_prices, NAR_existing_home_median_recent, MEHOINUSA646N" + CBOT, "years 1979, 1984, 2019 and 2025",
      "annual average price over annual median income",
      "THE SIGN CHANGES ONLY WHEN TRANSFERS ARE COUNTED AS INCOME, and by about two points (R2-E034). THE YEARS MATTER: much of the lead is recent. FHFA over household income was %s%% from 1984 to 2019 and %s%% from 2010 to 2019. With family income: existing %.2f to %.2f, FHFA %s%%. New-home ratio peaked at %.2f in 2022 and has eased. No existing-home values for 2012 to 2021 were readable." % (p1(X(HP, 1984, 2019)[HH], True), p1(X(HP, 2010, 2019)[HH], True), p["existing_price_to_family_income"], q["existing_price_to_family_income"], p1(X("House price, repeat-transaction (FHFA)", 1984, 2025)["change_vs_family_income_pct"], True), max(H(2021)["new_price_to_hh_income"], H(2022)["new_price_to_hh_income"])),
      "Buyers are not typical households. New homes changed in size and place. The existing series has a 1989 break (condos added).")

    r0 = H(2000)
    F("mixed", "Monthly payments tell a different story from prices",
      "The payment on a median existing home (20%% down, 30-year fixed at the year's average rate) was %s%% of household income in 1984, %s%% in 2000 and %s%% in 2025." % (p1(p["pay_existing_pct_hh_income"]), p1(r0["pay_existing_pct_hh_income"]), p1(q["pay_existing_pct_hh_income"])),
      "1984-2025", "percent of income", "median household income", "hypothetical buyer at the medians", "none needed (nominal)", "HUD_USHMC4Q11_EXH9_existing_prices, NAR_existing_home_median_recent, HUD_USHMC4Q11_EXH14_pmms30, MORTGAGE30US_weekly_selected_years, MEHOINUSA646N", "years 1984, 2000, 2025",
      "standard amortisation on 80 percent of price, times 12, over income",
      "FLIPS WITH THE START YEAR: lower than 1984, when the rate was %.2f%%, but higher than 2000. Against family income: %s%% in 1972, %s%% in 1981, %s%% in 2025. New homes: %s%% in 1984, %s%% in 2021, %s%% in 2023, %s%% in 2025. Holding the home constant, the 2025 payment-to-income index is %s (1984 = 100, 2000 = %s)." % (p["mortgage_rate_pct"], p1(H(1972)["pay_existing_pct_family_income"]), p1(H(1981)["pay_existing_pct_family_income"]), p1(q["pay_existing_pct_family_income"]), p1(p["pay_new_pct_hh_income"]), p1(H(2021)["pay_new_pct_hh_income"]), p1(H(2023)["pay_new_pct_hh_income"]), p1(q["pay_new_pct_hh_income"]), p1(q["constant_quality_payment_to_hh_income_1984_100"]), p1(r0["constant_quality_payment_to_hh_income_1984_100"])),
      "Principal and interest only: no property tax, insurance, upkeep, fees or refinancing. Says nothing about people already owning.")

    F("supports", "The down payment grew relative to income",
      "Twenty percent down on a median new home was %s%% of a year's median household income in 1984 and %s%% in 2025." % (p1(p["down20_new_pct_hh_income"]), p1(q["down20_new_pct_hh_income"])),
      "1984-2025", "percent of annual income", "median household income", "hypothetical buyer", "none needed (nominal)", "MSPUS, MEHOINUSA646N", "years 1984 and 2025", "0.2 x price / income",
      "Peak %s%% in 2022. Unlike the monthly payment, this does not fall when rates fall." % p1(max(H(y)["down20_new_pct_hh_income"] for y in (2021, 2022, 2023))),
      "Actual down payments vary and are often below 20 percent.")

    s0, s1 = H(1984), H(2015)
    raw = {int(r["year"]): r for r in R.rows("CENSUS_SOC_squarefeet_completed")}
    F("against", "New homes got larger",
      "The median new single-family home grew from %s to %s square feet from 1984 to 2015. Real price per square foot rose %s%%, against %s%% for the real median price." % (n0(float(raw[1984]["median_sqft"])), n0(float(raw[2015]["median_sqft"])), p1(pct(s0["new_price_real2025_pce_per_sqft"], s1["new_price_real2025_pce_per_sqft"])), p1(pct(s0["new_price_real2025_pce_per_sqft"] * float(raw[1984]["median_sqft"]), s1["new_price_real2025_pce_per_sqft"] * float(raw[2015]["median_sqft"])))),
      "1984-2015", S + " per square foot; square feet", "one new home", "new single-family homes", "PCE", "CENSUS_SOC_squarefeet_completed, MSPUS, DPCERG3A086NBEA", "years 1984 and 2015", "real median price over median floor area",
      "From 1973 the size gain is %s%%. The FHFA index, which tracks the same homes, still rose %s%% relative to PCE over 1984 to 2015, so homes of unchanged size also rose in real price." % (p1(pct(float(raw[1973]["median_sqft"]), float(raw[2015]["median_sqft"]))), p1(s1["fhfa_real_pce_1984_100"] - 100)),
      "Ratio of two medians, not a median ratio. Homes completed and homes sold are different sets. Buyers may not be offered smaller homes.")

    r1, r2 = X("Rent (CPI)", 1984, 2025), X("Rent (CPI)", 2000, 2025)
    F("mixed", "Rent for the same unit rose about as fast as income from 1984, and faster from 2000",
      "CPI rent rose %s%% relative to all consumer prices from 1984 to 2025, and %s%% relative to median pretax household income. Against middle income, 1979 to 2019, it was %s%% after federal taxes only (about even) and %s%% once transfers are also counted." % (p1(r1["change_vs_cpi_u_pct"]), p1(r1[HH]), p1(M(RT)[WT], True), p1(M(RT)[WA], True)),
      "1984-2025", "percent change in ratio", "nominal income or price index", "renter-occupied units, urban US", "relative to income, CPI-U", "CUUR0000SEHA_JUL, MINNFED_CPIU, MEHOINUSA646N" + CBOT, "July 1979, 1984, 2019 and 2025; annual income",
      "ratio of ratios",
      "FLIPS WITH THE INCOME MEASURE: %s%% against family income, %s%% against one full-time worker's pay (1984 to 2025). From 1979 to 2019: %s%% household, %s%% CBO before transfers and taxes, %s%% after taxes only, %s%% after transfers and taxes. The taxes-only figure moves with the end year: %s%% to 2017 and %s%% to 2018. From 2000: %s%% against household income. From 2010: %s%%. " % (p1(r1["change_vs_family_income_pct"], True), p1(r1["change_vs_median_full_time_earnings_pct"], True), p1(M(RT)[WH], True), p1(M(RT)[WB], True), p1(M(RT)[WT], True), p1(M(RT)[WA], True), p1(M(RT, 1979, 2017)[WT], True), p1(M(RT, 1979, 2018)[WT], True), p1(r2[HH], True), p1(X("Rent (CPI)", 2010, 2025)[HH], True)) + CPI25,
      "Income is for all households. Renters' own incomes grew differently, which is why the burden data below look worse.")

    j = {int(r["year"]): float(r["pct_renters_over_30"]) for r in R.rows("JCHS_renter_burden")}
    us = {r["year"]: r for r in R.table("regional_rent_income", area="United States")}
    bu = {r["line"]: float(r["renter_units"]) for r in R.rows("ACS2024_B25070_renter_burden") if r["area"] == "United States"}
    comp = 100 * sum(bu["B25070_0" + k] for k in ("07", "08", "09", "10")) / (bu["B25070_001"] - bu["B25070_011"])
    F("supports", "More renters pay over 30 percent of income",
      "The share of renters paying more than 30 percent of income on rent and utilities was %d%% in 1960, %d%% in 1980, %d%% in 2011 and %d%% in 2024." % (j[1960], j[1980], j[2011], j[2024]),
      "1960-2024", "percent of renter households", "renter households", "US renters", "none", "JCHS_renter_burden, ACS2024_B25070_renter_burden, ACS2019_state_rent_HIdatabook1408, ACS2023_state_rent_HIdatabook1408", "years shown",
      "published shares; the 2024 share was rebuilt from ACS table B25070 counts",
      "It has moved between 46%% and 51%% since 2011 (46%% in 2019). Among renters whose ratio could be computed, 2024 is %s%%. The median burden rose from %.1f%% (2019) to %.1f%% (2023)." % (p1(comp), us[2019]["matched_median_renter_burden_pct"], us[2023]["matched_median_renter_burden_pct"]),
      "The renter population changed as homeownership moved. Census and ACS are different surveys. No published margins at hand for the pre-ACS years.",
      "verified, except the 51.8% variant, which needs verification (counts read once)")

    st = lambda ar, y: R.one("regional_rent_income", area=ar, year=y)["rent_to_all_household_income_pct"]
    ca, oh = row("regional_price_income", 2025)["ca_hpi_to_income_1984_100"], row("regional_price_income", 2025)["oh_hpi_to_income_1984_100"]
    ups = sum(1 for r in R.table("regional_rent_income", year=2023) if r["rent_to_all_household_income_pct"] > st(r["area"], 1980) and r["area"] != "United States")
    F("mixed", "Housing costs rose more against income in some states",
      "From 1984 to 2025 same-home prices doubled relative to state median income in California (index %s) and rose about a quarter in Ohio (index %s). Median rent as a share of median household income went from %s%% to %s%% in California and from %s%% to %s%% in Ohio, 1980 to 2023." % (p1(ca), p1(oh), p1(st("California", 1980)), p1(st("California", 2023)), p1(st("Ohio", 1980)), p1(st("Ohio", 2023))),
      "1980-2025", "index, 1984 = 100; percent of income", "state median household income", "all households in the state", "none needed (nominal)", "CASTHPI, OHSTHPI, MEHOINUSCAA646N, MEHOINUSOHA646N, CENSUS_decennial_gross_rent_unadj, CENSUS_S1_state_median_household_income, ACS2023_state_rent_HIdatabook1408, ACS2023_state_income_ACSBR023", "state and year shown",
      "annual average index over income; rent x 12 over income",
      "The rent ratio was higher in 2023 than in 1980 in %d of 51 states and DC. Mississippi: %s%% to %s%%. California's 1984 to 2025 result depends on the end year: 2006 was %s, 2012 was %s. In 2019 Ohio stood at %s, back at its 1984 level after %s in 2005." % (ups, p1(st("Mississippi", 1980)), p1(st("Mississippi", 2023)), p1(row("regional_price_income", 2006)["ca_hpi_to_income_1984_100"]), p1(row("regional_price_income", 2012)["ca_hpi_to_income_1984_100"]), p1(row("regional_price_income", 2019)["oh_hpi_to_income_1984_100"]), p1(row("regional_price_income", 2005)["oh_hpi_to_income_1984_100"])),
      "The rent ratio divides renters' rent by all households' income. Matched renter burden exists here only for 2019 and 2023. State income samples are small.")

    f, ap, v, d = (X(c, 1984, 2025) for c in ("Food at home (CPI)", "Apparel (CPI)", "New vehicles (CPI)", "All durables (CPI)"))
    F("against", "Many goods got cheaper relative to income",
      "Relative to median household income, prices fell %s%% for food at home, %s%% for clothing, %s%% for new vehicles and %s%% for all durables from 1984 to 2025." % tuple(p1(-z[HH]) for z in (f, ap, v, d)),
      "1984-2025", "percent change in ratio", "median household income", "urban consumers", "relative to nominal income", "CUUR0000SAF11_JUL, CPIAPPNS_JUL, CUUR0000SETA01_JUL, CUUR0000SAD_JUL, MEHOINUSA646N" + CBO, "July 1984 and July 2025", "ratio of ratios",
      "Against one worker's pay: food %s%%, clothing %s%%, vehicles %s%%, durables %s%%. Food is roughly unchanged against CPI-U (%s%%; 2025 CPI-U is an 11-month average), so its fall relative to income is income growth, not cheap food. The sign does not change for any income measure or start year tested, including income after transfers and taxes (1979 to 2019: food %s%%, clothing %s%%, vehicles %s%%, durables %s%%)." % tuple([p1(z["change_vs_median_full_time_earnings_pct"], True) for z in (f, ap, v, d)] + [p1(f["change_vs_cpi_u_pct"], True)] + [p1(M(c)[WA], True) for c in ("Food at home (CPI)", "Apparel (CPI)", "New vehicles (CPI)", "All durables (CPI)")]),
      "Clothing, vehicle and durable indexes are quality adjusted: sticker prices fell less or rose.")

    h0, h1 = row("health_panel", 1996), row("health_panel", 2024)
    kf = lambda y: next(100 * float(r["worker_contribution"]) / float(r["total_premium"]) for r in R.rows("KFF_EHBS_family_text_values") if int(r["year"]) == y)
    F("supports", "Family health premiums rose far faster than income",
      "The average employer family premium went from %s%% to %s%% of median household income from 1996 to 2024. The worker's share of it went from %s to %s in %s." % (p1(h0["total_pct_hh_income"]), p1(h1["total_pct_hh_income"]), n0(h0["worker_real2025_pce"]), n0(h1["worker_real2025_pce"]), S),
      "1996-2024", "percent of income; " + S, "median household income", "private-sector employees with family coverage", "PCE", "MEPSIC_family_1996_2006, MEPSIC_RF54, MEHOINUSA646N, LEU0252881500A, DPCERG3A086NBEA, KFF_EHBS_family_text_values" + CBO, "years 1996 and 2024", "premium over income; nominal over PCE",
      "Most of the rise came before 2013 (%s%% of income). From 2010 to 2023 the total premium grew %s%% relative to income. In weeks of median full-time pay the worker share went from %.1f to %.1f. Worker share of the premium: %s%% to %s%%. KFF, the other main survey, shows about the same worker share at both ends: %s%% in 1999 and %s%% in 2026, with %s%% in 2016. The largest MEPS standard error through 2006 is %s%% of the worker contribution. No CBO income figure exists for 1996, so the after-tax version cannot be computed. It would not flip: the premium rose %s%% in real terms from 1996 to 2019, and middle income after transfers and taxes rose %s%% over the longer span from 1979." % (p1(row("health_panel", 2013)["total_pct_hh_income"]), p1(X("Family premium, total (MEPS-IC)", 2010, 2023)[HH], True), h0["worker_contribution_weeks_of_ft_pay"], h1["worker_contribution_weeks_of_ft_pay"], p1(h0["worker_share_pct"]), p1(h1["worker_share_pct"]), p1(kf(1999)), p1(kf(2026)), p1(kf(2016)), p1(max(100 * float(r["ee_family_se"]) / float(r["ee_family"]) for r in R.rows("MEPSIC_family_1996_2006"))), p1(M("Family premium, total (MEPS-IC)", 1996)["real_growth_pce_pct"]), n0(100 * R.cbo_growth()["after"] - 100)),
      "Only households with employer coverage pay it. Coverage content changed. 2007 was not collected. Dividing a premium by CBO income would count it twice, because employer premiums are part of CBO income.")

    F("against", "Employers pay most of that premium, and it is missing from income",
      "The employer-paid part of the average family premium rose from %s to %s in %s from 1996 to 2024. Cash income measures leave it out." % (n0(h0["total_real2025_pce"] - h0["worker_real2025_pce"]), n0(h1["total_real2025_pce"] - h1["worker_real2025_pce"]), S),
      "1996-2024", S, "enrolled employee", "private-sector employees with family coverage", "PCE", "MEPSIC_family_1996_2006, MEPSIC_RF54, DPCERG3A086NBEA", "years 1996 and 2024", "total minus worker contribution, over PCE",
      "The gain of %s equals %s%% of 2025 median household income, for those who have such coverage." % (n0(h1["total_real2025_pce"] - h1["worker_real2025_pce"] - h0["total_real2025_pce"] + h0["worker_real2025_pce"]), p1(100 * (h1["total_real2025_pce"] - h1["worker_real2025_pce"] - h0["total_real2025_pce"] + h0["worker_real2025_pce"]) / I(2025)["hh_median_nominal"])),
      "Counts as compensation, but a higher price for the same care is not a gain in living standards. Not to be added to median income.")

    hus = {int(r["year"]): r for r in R.rows("NCHS_HUS_personal_health_care")}
    pce = R.deflators()[1]
    oop = lambda y: float(hus[y]["oop_bn"]) / float(hus[y]["phc_total_bn"]) * float(hus[y]["phc_per_capita_usd"]) * pce[2025] / pce[y]
    c0, c1 = row("health_panel", 1984), row("health_panel", 2025)
    F("against", "Direct out-of-pocket health spending grew much more slowly",
      "Out-of-pocket payments fell from %s%% of personal health spending in 1960 to %s%% in 2019. Per person they were %s in 1990 and %s in 2019 (%s)." % (hus[1960]["oop_pct"], hus[2019]["oop_pct"], n0(oop(1990)), n0(oop(2019)), S),
      "1960-2019", "percent; %s per person" % S, "personal health care spending; population", "US population", "PCE", "NCHS_HUS_personal_health_care, DPCERG3A086NBEA, CXUHEALTHLB0101M, CXUHLTHINSRLB0101M", "years shown", "out-of-pocket total over total spending, times per-person spending",
      "In the household survey, spending on health other than insurance was %s in 1984 and %s in 2025 per consumer unit (%s). Total household health spending still rose from %s%% to %s%% of the budget, mostly because of premiums." % (n0(c0["ce_noninsurance_health_real2025_pce"]), n0(c1["ce_noninsurance_health_real2025_pce"]), S, p1(c0["ce_health_pct_spending"]), p1(c1["ce_health_pct_spending"])),
      "Excludes premiums. A mean: hides very large bills for a few. The per-person figure is derived from three rounded published numbers.")

    e0, e1, e2 = (row("education_panel", y, "academic_year_start") for y in (1984, 2012, 2023))
    g0, g1 = (row("education_panel", y, "academic_year_start") for y in (2006, 2025))
    F("mixed", "College list prices rose, then fell; net tuition is lower than in 2006",
      "Public four-year list tuition rose from %s%% of median family income in 1984-85 to a peak of %s%% in 2012-13, then fell to %s%% in 2023-24. Average net tuition after grants went from %s in 2006-07 to %s in 2012-13 and %s in 2025-26 (2025 dollars)." % (p1(e0["public4_list_pct_family_income"]), p1(e1["public4_list_pct_family_income"]), p1(e2["public4_list_pct_family_income"]), n0(float(g0["public4_net_tuition_2025usd"])), n0(float(e1["public4_net_tuition_2025usd"])), n0(float(g1["public4_net_tuition_2025usd"]))),
      "1984-2025", "percent of income; 2025 dollars", "median family income; student", "public four-year institutions; net price is in-state, full-time, first-time", "none; CPI-U (College Board)", "NCES_D24_330_10_public4yr, COLLEGEBOARD_CP9_CP10_net_price, MEFAINUSA646N" + CBO, "academic years shown", "list tuition over calendar-year family income",
      "FLIPS WITH THE CONCEPT: list up, net tuition down. The rise in list tuition does not depend on the income measure (1979 to 2019: %s%% against pretax household income, %s%% against middle income after transfers and taxes), but it does depend on the years: from 2010 to 2023 it is %s%% against household income. With housing and food, the net price still rose from %s to %s. Net prices before 2006-07 were not available. Private list tuition: %s%% to %s%% of family income." % (p1(M("Public 4-year list tuition (NCES)")[WH], True), p1(M("Public 4-year list tuition (NCES)")[WA], True), p1(X("Public 4-year list tuition (NCES)", 2010, 2023)[HH], True), n0(float(g0["public4_net_tuition_housing_food_2025usd"])), n0(float(g1["public4_net_tuition_housing_food_2025usd"])), p1(e0["private4_list_pct_family_income"]), p1(e2["private4_list_pct_family_income"])),
      "Averages hide that high-income students pay close to list. Net prices from 2023-24 on are College Board projections. Its 2025 dollars are its own CPI-U adjustment; how it treats October 2025 was not checked.")

    b0, b1 = U["bachelor's cumulative debt 1999-2000"], U["bachelor's cumulative debt 2019-20"]
    cpi = R.deflators()[0]
    F("supports", "Graduates who borrow owe more",
      "Bachelor's graduates who borrowed owed an average of %s in 1999-2000 and %s in 2019-20 in 2025 dollars." % (n0(b0["estimate"] * cpi[2025] / cpi[2000]), n0(b1["estimate"] * cpi[2025] / cpi[2020])),
      "1999-2000 to 2019-20", S, "graduate who borrowed", "bachelor's recipients with loans", "CPI-U", "NCES_D23_331_95_bachelors_debt, MINNFED_CPIU", "both academic years", "nominal average over CPI-U of the spring year",
      "Nominal: %s plus or minus %s to %s plus or minus %s. Since 2011-12 the average has fallen in real terms, and the share who ever borrowed fell from 69.0%% to 61.0%%. " % (n0(b0["estimate"]), n0(b0["margin_90"]), n0(b1["estimate"]), n0(b1["margin_90"])) + CPI25 + " That moves both dollar levels, not the change between them.",
      "Four survey years. Parent loans excluded. A mean, not a median.")

    cc = {(r["segment"], r["year"]): r for r in R.table("childcare_segments") if r["segment"] != "C7"}
    F("supports", "Families that pay for childcare paid more",
      "Working mothers' families that paid for care paid %s a week in 1985 and %s in 2011 (2025 dollars), one unchanged survey." % (n0(cc["C1", 1985]["value_2025usd_cpiu"]), n0(cc["C1", 2011]["value_2025usd_cpiu"])),
      "1985-2011", S + " per week", "family with a payment", "families with employed mothers and children under 15", "CPI-U", "SIPP_childcare_real2011, SIPP_P7036_TableJ, SIPP_P70135_Table6, MEHOINUSA646N, MINNFED_CPIU", "years 1985 and 2011", "printed real value moved to 2025 dollars",
      "Real median household income rose %s%% over the same years with the same price index. Later instruments are kept apart. 2011 to 2013: the redesigned SIPP mean jumped %s%% while the CPS mean moved %s%%, so the jump is mostly the questionnaire. Center fees per hour (NHES): %.2f in 2001 to %.2f in 2019, 2025 dollars. NHES 2023 (%.2f nominal) is not used as a trend point. Across all couples with a child under six, including those paying nothing, spending went from %s (1984) to %s (2024). " % (p1(pct(I(1985)["hh_median_real2025_cpiu"], I(2011)["hh_median_real2025_cpiu"])), p1(pct(cc["C2", 2011]["value_2025usd_cpiu"], cc["C2r", 2013]["value_2025usd_cpiu"])), p1(pct(cc["C3", 2011]["value_2025usd_cpiu"], cc["C3", 2013]["value_2025usd_cpiu"])), cc["C5", 2001]["value_2025usd_cpiu"], cc["C5", 2019]["value_2025usd_cpiu"], cc["C6", 2023]["value_nominal"], n0(cc["C4-0605", 1984]["value_2025usd_cpiu"]), n0(cc["C4-0605", 2024]["value_2025usd_cpiu"])) + CPI25 + " That moves the dollar levels, not the changes.",
      "Only about a third of these families paid (33.7% in 1985, 31.9% in 2011). Higher spending mixes price, hours, type of care and quality.")

    q0, q1 = C(MQ, 1984), C(MQ, 2025)
    er, e2 = ([r[k] for r in R.table("ce_share_errors", item="A narrow")] for k in ("margin90_low", "margin90_high"))
    dn = U["CE share change 2012 to 2022, middle income quintile, A narrow"]
    z0, z1 = C("all consumer units", 1984), C("all consumer units", 2024)
    F("supports", "Fixed commitments take a bigger share of the middle budget",
      "For the middle income quintile, shelter, utilities, healthcare, education and childcare together rose from %s%% to %s%% of spending from 1984 to 2025 (narrow definition)." % (p1(q0["def_A_narrow"]), p1(q1["def_A_narrow"])),
      "1984-2025", "percent of total spending", "average annual expenditures", "consumer units in the middle income quintile", "none needed (shares)", "CXU*LB0104M, BLS_CE_standard_errors_middle_quintile", "years 1984 and 2025", "sum of components over total",
      "Broad definition, adding transport and payroll insurance and pensions: %s%% to %s%% (1984 to 2024). Necessities, adding transport and food instead: %s%% to %s%%. Without pension and Social Security payments in the base: %s%% to %s%%. All units, narrow: %s%% to %s%% (2024). MARGIN: from BLS standard errors, one year's narrow share is known to within %s to %s points (90%%, 2012 to 2022), up to %s if the parts move together. The rise since 1984 is far larger. The rise from 2012 to 2022, %s plus or minus %s, is not significant. Years outside 2012 to 2022 have no error figures we could read; our stand-in from year-to-year wobble is %s for the full change." % (p1(q0["def_B_broad"]), p1(C(MQ, 2024)["def_B_broad"]), p1(q0["def_C_necessities"]), p1(q1["def_C_necessities"]), p1(q0["def_A_share_of_non_pension_spending"]), p1(q1["def_A_share_of_non_pension_spending"]), p1(z0["def_A_narrow"]), p1(z1["def_A_narrow"]), p1(min(er)), p1(max(er)), p1(max(e2)), p1(dn["estimate"]), p1(dn["margin_90"]), p1(U["CE share change, middle income quintile, def_A_narrow"]["margin_90"])),
      "A larger share can be choice as well as pressure. The 2014 change in health insurance questions added to health. The error formula treats the counted items and the rest of the budget as independent.")

    F("against", "Food and clothing shares fell",
      "In the middle quintile's budget, food fell from %s%% to %s%% and clothing from %s%% to %s%% from 1984 to 2025. Transport fell from %s%% to %s%%." % tuple(p1(z) for z in (q0["food"], q1["food"], q0["apparel"], q1["apparel"], q0["transportation"], q1["transportation"])),
      "1984-2025", "percent of total spending", "average annual expenditures", "consumer units in the middle income quintile", "none needed (shares)", "CXUFOODTOTLLB0104M, CXUAPPARELLB0104M, CXUTRANSLB0104M, CXUTOTALEXPLB0104M, BLS_CE_standard_errors_middle_quintile", "years 1984 and 2025", "component over total",
      "In 1972-73 food was 19.3%% and clothing 7.8%% of spending for all units (definitions differ, not joined). Food has edged up since 2007 (%s%%). One year's food share is known to within %s points or less and clothing within %s (90%%, 2012 to 2022, from BLS standard errors)." % (p1(C(MQ, 2007)["food"]), p1(max(r["margin90_low"] for r in R.table("ce_share_errors", item="food"))), p1(max(r["margin90_low"] for r in R.table("ce_share_errors", item="clothing")))),
      "Shares can fall because other costs rise.")

    t85, t24 = T(1985, 1), T(2024, 1)
    v85, v24 = V(1985), V(2024)
    F("mixed", "Matched test, one earner: the basket takes more pay, but taxes fell",
      "For a couple with two preschoolers and one median full-time job, a stated basket (US median rent, low-cost food, one car, health, clothing) cost %s weeks of pay in 1985 and %s in 2024. What was left after federal tax was %s%% of after-tax pay in 1985 and %s%% in 2024." % (p1(t85["basket_weeks_of_median_ft_pay"]), p1(t24["basket_weeks_of_median_ft_pay"]), p1(t85["margin_pct_after_tax"]), p1(t24["margin_pct_after_tax"])),
      "1985, 1990, 2000, 2019, 2024", "weeks of median pay; percent of after-tax pay", "median full-time earnings x 52", "modelled family, not an observed one", "none: each year in its own dollars", STRESS, "years shown", "see definitions-methods.md",
      "FLIPS WITH TAX AND YEAR: before tax the basket went from %s%% to %s%% of pay. Net federal income tax went from %s to %s because of child credits. The margin was %s%% in 1990 and %s%% in 2019. High-cost case (California rent, moderate food, observed transport): negative in all five years. Low-cost case: positive in all five. A man's median pay as the single wage: %s%% to %s%%." % (p1(v85["one_earner_basket_pct_gross"]), p1(v24["one_earner_basket_pct_gross"]), n0(t85["income_tax_net_of_credits"]), n0(t24["income_tax_net_of_credits"]), p1(T(1990, 1)["margin_pct_after_tax"]), p1(T(2019, 1)["margin_pct_after_tax"]), p1(T(1985, 1, basis="man+woman")["margin_pct_after_tax"]), p1(T(2024, 1, basis="man+woman")["margin_pct_after_tax"])),
      "Covers about half of what such families spend. No state tax, no employer premium. Health and clothing are average spending, not fixed content. Mean health spending is inflated by richer families in later years.")

    d85, d24 = T(1985, 2), T(2024, 2)
    F("mixed", "Matched test, two earners: little change in the base case, a fall with high rent and full-price childcare",
      "With two median full-time jobs and average childcare spending, %s%% of after-tax pay was left in 1985 and %s%% in 2024. With high rent and one full-time paid center place it was %s%% and %s%%." % (p1(d85["margin_pct_after_tax"]), p1(d24["margin_pct_after_tax"]), p1(T(1985, 2, "high")["margin_pct_after_tax"]), p1(T(2024, 2, "high")["margin_pct_after_tax"])),
      "1985-2024", "percent of after-tax pay", "two median full-time earnings", "modelled family", "none: each year in its own dollars", STRESS + ", CXUHHPERSRVLB0605M, NHES_center_care_hourly, HOFFERTH_NCCS_childcare_reported, CUUR0000SEEB_JUL", "years shown", "see definitions-methods.md",
      "Low case (no paid care, Mississippi rent): %s%% to %s%%. The 1985 to 2024 change is within what one input choice can move. Base case in the other test years: %s%% in 1990, %s%% in 2000, %s%% in 2019." % (p1(T(1985, 2, "low")["margin_pct_after_tax"]), p1(T(2024, 2, "low")["margin_pct_after_tax"]), p1(T(1990, 2)["margin_pct_after_tax"]), p1(T(2000, 2)["margin_pct_after_tax"]), p1(T(2019, 2)["margin_pct_after_tax"])),
      "The 1985 and 1990 center fees are secondary reports of early surveys. The 2024 fee is the 2019 fee moved with a CPI index.",
      "base and low case verified; high case needs verification (early center fees are secondary reports)")

    F("mixed", "Losing a job: the one-earner budget goes negative in four of five test years",
      "In the base case, three months without the only job puts the one-earner family's year at %s in 1985 and %s in 2024 (own-year dollars). A two-earner family that loses its second job for a year and stops paying for care keeps %s in 1985 and %s in 2024." % (n0(t85["margin_3_months_without_one_job"]), n0(t24["margin_3_months_without_one_job"]), n0(d85["margin_12_months_without_second_job_no_childcare"]), n0(d24["margin_12_months_without_second_job_no_childcare"])),
      "1985-2024", "current dollars per year", "modelled year", "modelled family", "none: each year in its own dollars", STRESS, "years shown", "pay cut by a quarter, or second pay removed; tax recomputed",
      "2019 is the exception, at %s after three months. In the high-cost case the second-job loss gives %s in 1985 and %s in 2024." % (n0(T(2019, 1)["margin_3_months_without_one_job"]), n0(T(1985, 2, "high")["margin_12_months_without_second_job_no_childcare"]), n0(T(2024, 2, "high")["margin_12_months_without_second_job_no_childcare"])),
      "No unemployment benefit, savings, or lost employer insurance. All of these would change the result.")

    F("mixed", "Real families spend about twice the modelled basket",
      "Married couples with a child under six spent %s in 1985 and %s in 2024. The two-earner basket was %s%% and %s%% of that. One median job would not have covered their actual spending in any test year." % (n0(v85["ce_total_spending"]), n0(v24["ce_total_spending"]), p1(v85["basket_pct_of_ce_spending"]), p1(v24["basket_pct_of_ce_spending"])),
      "1985-2024", "current dollars per year", "consumer unit", "married couples, oldest child under six", "none", "CXU*LB0605M, LEU0252881500A, MSPUS, MORTGAGE30US_weekly_selected_years", "years shown", "basket over published average spending; margin with the published budget in place of the basket",
      "With the observed budget, two median jobs leave %s in 1985 and %s in 2024. With an owner budget (new median home, 20%% down) one job leaves %s and %s." % (n0(v85["observed_budget_margin_two_earners"]), n0(v24["observed_budget_margin_two_earners"]), n0(v85["owner_budget_margin_one_earner"]), n0(v24["owner_budget_margin_one_earner"])),
      "These families' average income rose from %s to %s, far faster than the median, because who has young children within marriage changed. Averages, so high spenders count more." % (n0(v85["ce_income_before_taxes"]), n0(v24["ce_income_before_taxes"])))

    k0, k1 = row("household_types", 1984), row("household_types", 2023)
    ty = {(r["measure"], int(r["year"])): float(r["value"]) for r in R.rows("CENSUS_household_composition_text")}
    F("mixed", "More earners, smaller households",
      "Both spouses had earnings in %s%% of married-couple families in 1967, %s%% in 1996 and %s%% in 2020. Average household size fell from %.1f in 1970 to %.1f in 2012." % (ty["both spouses had earnings", 1967], ty["both spouses had earnings", 1996], ty["both spouses had earnings", 2020], ty["average household size", 1970], ty["average household size", 2012]),
      "1967-2020", "percent; persons", "married-couple families; households", "US", "none", "CENSUS_household_composition_text, BLS_WLF2022_T2_women_lfpr", "years shown", "published values",
      "The dual-earner share was lower in 2020 than in 1996, so income growth between those years did not come with a higher share. The years between are not in the pack. Fewer people per household means household income understates gains per person. In the spending survey, after-tax income of two-earner units was %.2f times that of one-earner units in 1984 and %.2f in 2023." % (k0["two_to_one_earner_after_tax_ratio"], k1["two_to_one_earner_after_tax_ratio"]),
      "2020 is a pandemic year. The survey's income methods changed in 2004 and 2013.")

    sh = lambda y: row("resilience_panel", y)
    F("against", "More adults say they can cover a small emergency",
      "The share of adults who would pay a $400 expense with cash or its equivalent rose from %d%% in 2013 to %d%% in 2021 and was %d%% in 2025." % (sh(2013)["shed_400_cash_pct"], sh(2021)["shed_400_cash_pct"], sh(2025)["shed_400_cash_pct"]),
      "2013-2025", "percent of adults", "adults", "US adults, online panel", "none", "SHED_by_year, MINNFED_CPIU", "years shown", "published values",
      "The $400 is not indexed: in 2025 it was worth %s in 2013 dollars, so part of the rise is a smaller test (2025 CPI-U is an 11-month average). Flat since 2022. At least doing okay: %d%% in 2013, %d%% in 2021, %d%% in 2025." % (n0(sh(2025)["value_of_400_in_2013usd"]), sh(2013)["shed_doing_okay_pct"], sh(2021)["shed_doing_okay_pct"], sh(2025)["shed_doing_okay_pct"]),
      "Stated intention, not savings. Starts only in 2013. No margin of error printed for these points.")

    F("mixed", "Debt payments are not unusually high, but missed payments rose in 2025",
      "The median family with debt spent %s%% of income on payments in 1989, %s%% in 1998 and %s%% in 2025. Families 60 or more days late rose from %s%% in 2019 to %s%% in 2025." % (p1(sh(1989)["scf_median_payment_to_income_debtors"]), p1(sh(1998)["scf_median_payment_to_income_debtors"]), p1(sh(2025)["scf_median_payment_to_income_debtors"]), p1(sh(2019)["scf_late_60_days"]), p1(sh(2025)["scf_late_60_days"])),
      "1989-2025", "percent of income; percent of families with debt", "family income; debtor families", "families with debt", "none", "SCF_debt_payment_ratio_1989_1998, SCF_2025_bulletin, TDSP", "years shown", "published values",
      "Aggregate debt service was %s%% of disposable income in 2007 and %s%% in 2025. Families paying over 40%% of income: %s%% in 2019 and %s%% in 2025, the highest of the five surveys from 2013 (%s%% then)." % (p1(sh(2007)["debt_service_pct_dpi"]), p1(sh(2025)["debt_service_pct_dpi"]), p1(sh(2019)["scf_share_over_40"]), p1(sh(2025)["scf_share_over_40"]), p1(sh(2013)["scf_share_over_40"])),
      "2001 to 2010 medians not captured. Families without debt are left out. Standard errors for these rows were not captured.")

    F("supports", "The national saving rate is lower than in the 1970s and 1980s",
      "Personal saving was %s%% of disposable income in 1973, %s%% in 1984, %s%% in 2005 and %s%% in 2025." % (p1(sh(1973)["saving_rate_pct"]), p1(sh(1984)["saving_rate_pct"]), p1(sh(2005)["saving_rate_pct"]), p1(sh(2025)["saving_rate_pct"])),
      "1947-2025", "percent", "disposable personal income", "all persons, aggregate", "none", "A072RC1A156NBEA", "years shown", "published values",
      "2025 is more than double 2005, and 2019 was %s%%. A start in 2005 shows a rise." % p1(sh(2019)["saving_rate_pct"]),
      "An aggregate dominated by high-income households. It cannot show what typical households save.")

    cb = {r["quintile"]: r for r in R.rows("CBO_WP_inflation_by_quintile")}
    F("against", "Middle households did not face much higher inflation",
      "Prices of the middle quintile's own basket rose %s%% a year from 1984 to 2022, against %s%% for all households and %s%% for the bottom quintile." % (cb["middle"]["annualized_pct_1984_2022"], cb["all"]["annualized_pct_1984_2022"], cb["bottom"]["annualized_pct_1984_2022"]),
      "1984-2022", "percent per year", "own spending basket", "US households by income quintile", "group-specific price index", "CBO_WP_inflation_by_quintile", "rows middle, all, bottom", "published values",
      "Cumulated over 38 years: %s%% for the middle, %s%% for all, %s%% for the bottom." % (cb["middle"]["cumulative_pct_1984_2022"], cb["all"]["cumulative_pct_1984_2022"], cb["bottom"]["cumulative_pct_1984_2022"]),
      "Working paper. Uses the same item prices for everyone, so different prices paid within an item are missed.")

    at = {(r["measure"], r["population"].split()[0]): r for r in R.rows("ATUS_childcare_leisure")}
    kid, wo, me, le = at["primary childcare", "adults"], at["primary childcare", "women"], at["primary childcare", "men"], at["leisure and sports", "population"]
    F("mixed", "Parents spend more time with young children, not less",
      "Adults living with a child under six spent %s hours a day on primary childcare in 2003, %s in 2024 and %s in 2025." % (kid["2003"], kid["2024"], kid["2025"]),
      "2003-2025", "hours per day", "adult", "adults in households with a child under six", "none", "ATUS_childcare_leisure, PEW2013_ch5_time_use", "2003, 2024 and 2025 columns", "published values",
      "The end year matters: 2025 gives about half the gain that 2024 gives. Women %s to %s, men %s to %s (2003 to 2025). Leisure, age 15 and over: %s to %s hours. Fathers 2.5 to 7.3 hours a week, 1965 to 2011, from a different survey chain." % (wo["2003"], wo["2025"], me["2003"], me["2025"], le["2003"], le["2025"]),
      "Averages over all days. More childcare time can be a gain or a load; the data do not say. Annual values between these years were not captured.")

    pe = {y: row("peers_real_house_prices", y) for y in (1970, 1985, 2000, 2025)}
    F("context", "Peers: the US rise in real house prices is not unusual",
      "Real house prices, 1985 to 2025 (1985 = 100): US %s, Canada %s, UK %s, France %s, Germany %s, Japan %s." % tuple(n0(pe[2025][c + "_1985_100"]) for c in ("USA", "CAN", "GBR", "FRA", "DEU", "JPN")),
      "1970-2026", "index, first quarter", "none", "national house price indexes", "each country's CPI", "BIS_real_house_price_*_Q1", "first quarters of 1985 and 2025", "rebased",
      "Base 2000: US %s, Canada %s, UK %s, France %s, Germany %s, Japan %s. The order is the same from either base, but the US is much closer to the UK and France from 2000." % tuple(n0(pe[2025][c + "_2000_100"]) for c in ("USA", "CAN", "GBR", "FRA", "DEU", "JPN")),
      "National index methods differ. Real prices, not prices relative to income: the OECD price-to-income tables could not be read.")

    F("not usable", "Spending-to-income ratios from the Consumer Expenditure Survey",
      "The middle quintile's spending went from %s%% of after-tax income in 1984 to %s%% in 2023. This must not be read as better finances." % (p1(q0["spending_to_income_after_tax_pct"]), p1(C(MQ, 2023)["spending_to_income_after_tax_pct"])),
      "1984-2023", "percent", "after-tax income", "consumer units in the middle income quintile", "none", "CXUTOTALEXPLB0104M, CXUINCAFTTXLB0104M", "years 1984 and 2023", "spending over income",
      "Income has been imputed since 2004 and taxes estimated by model since 2013, each with a visible jump. After-tax income is not published after 2023.",
      "Two method breaks inside the series.", "not usable")

    F("not usable", "Childcare after 2019 from the household education survey",
      "Average hourly center fees went from 8.22 in 2019 to 21.32 in 2023 (nominal). The publisher warns against comparing the two.",
      "2019-2023", "dollars per hour", "child with paid center care", "families paying for care", "none", "NHES_center_care_hourly", "rows 2019 and 2023", "published values",
      "The CPI for tuition and childcare rose %s%% over the same years." % p1(pct(R.ann("CUUR0000SEEB_JUL")[2019], R.ann("CUUR0000SEEB_JUL")[2023])),
      "Frame, mode and wording changed.", "not usable")

    g, lv = R.cbo_growth(), {r["group"]: r for r in R.rows("CBO_income_by_quintile_2023")}["middle"]
    hr = pct(R.household_nominal_1979() / pce[1979], R.ann("MEHOINUSA646N")[2019] / pce[2019])
    PT, NH = "Public 4-year list tuition (NCES)", "New-home median price"
    MT, MC = "means-tested transfer rate", "Medicaid and CHIP transfer rate"
    tr = {(r["group"], r["measure"], r["year"]): r["value"] for r in R.rows("CBO_tax_transfer_rates_1979_2019")}
    F("mixed", "Middle income grew faster after taxes and transfers, so home prices and rent come out about even or behind it",
      "From 1979 to 2019 average income of the middle three quintiles grew %s%% before transfers and taxes, %s%% after federal taxes only and %s%% after transfers and taxes (CBO; the middle figure is ours, from CBO's printed tax rates). Same-home prices against those three: %s%%, %s%% and %s%%. Rent: %s%%, %s%% and %s%%. Against the last one, public list tuition (%s%%) and new-home prices (%s%%) still rose faster." % (n0(g["before_printed_pct"]), p1(100 * g["taxes_only"] - 100), n0(100 * g["after"] - 100), p1(M(HP)[WB], True), p1(M(HP)[WT], True), p1(M(HP)[WA], True), p1(M(RT)[WB], True), p1(M(RT)[WT], True), p1(M(RT)[WA], True), p1(M(PT)[WA], True), p1(M(NH)[WA], True)),
      "1979-2019", "percent change in ratio", "average income of households in the 21st to 80th percentiles, ranked after adjusting for household size", "all US households", "PCE",
      "CBO_middle_income_1979_20*, CBO_tax_transfer_rates_1979_20*, CBO_income_by_quintile_2023, USSTHPI, MSPUS, CUUR0000SEHA_JUL, NCES_D24_330_10_public4yr, DPCERG3A086NBEA, CENSUS_P60286_A2_median_household, MEFAINUSA646N, MEFAINUSA672N, MEHOINUSA672N, MEHOINUSA646N", "years 1979, 2017, 2018 and 2019",
      "cost growth over PCE growth, over CBO real growth; after taxes only is before-income growth x (1 - 13.9%) / (1 - 19.3%), the printed average federal tax rates for 2019 and 1979; 1979 household median is Census's real value moved to 1979 dollars with the Census deflator implied by family income",
      "WHAT MOVES THE SIGN: lower tax rates close most of the home price gap but do not reverse it. Counting transfers does. Means-tested transfers went from %s%% to %s%% of income before transfers and taxes in the second fifth and from %s%% to %s%% in the middle fifth. In 2019 Medicaid and CHIP alone were %s%% and %s%%, so most of the 2019 transfers in these two groups are Medicaid. CBO prints no such split for the three fifths together. END YEAR: earlier CBO editions agree for home prices: taxes only %s%% to 2017 and %s%% to 2018, after transfers and taxes %s%% and %s%%. For rent, taxes only gives %s%% and %s%%, after transfers and taxes %s%% and %s%%. ROUNDING of CBO's printed inputs moves the 2019 home price result between %s%% and %s%% (taxes only) and between %s%% and %s%% (after transfers and taxes), and the rent result between %s%% and %s%% (taxes only). In the same PCE prices the Census household median rose %s%%, close to CBO's before figure. NOT TESTABLE AFTER 2019: the 2020 to 2023 editions show middle-group growth only as charts and spreadsheets. To match same-home prices by 2025, middle income after transfers and taxes would have had to rise %s%% from 1979; for rent, %s%%." % (tr["second quintile", MT, "1979"], tr["second quintile", MT, "2019"], tr["middle quintile", MT, "1979"], tr["middle quintile", MT, "2019"], tr["second quintile", MC, "2019"], tr["middle quintile", MC, "2019"], p1(M(HP, 1979, 2017)[WT], True), p1(M(HP, 1979, 2018)[WT], True), p1(M(HP, 1979, 2017)[WA], True), p1(M(HP, 1979, 2018)[WA], True), p1(M(RT, 1979, 2017)[WT], True), p1(M(RT, 1979, 2018)[WT], True), p1(M(RT, 1979, 2017)[WA], True), p1(M(RT, 1979, 2018)[WA], True), p1(M(HP)["taxes_only_rounding_low_pct"], True), p1(M(HP)["taxes_only_rounding_high_pct"], True), p1(M(HP)["after_rounding_low_pct"], True), p1(M(HP)["after_rounding_high_pct"], True), p1(M(RT)["taxes_only_rounding_low_pct"], True), p1(M(RT)["taxes_only_rounding_high_pct"], True), p1(hr), p1(M(HP, 1979, 2025)["real_growth_pce_pct"]), p1(M(RT, 1979, 2025)["real_growth_pce_pct"])),
      "An average of a wide band, not a median. Dollars are not adjusted for household size; only the ranking is. All three figures include employer health premiums and Medicare. The last one adds Medicaid at its cost to government, which cannot pay for a house or rent. The sign for home prices, and most of the gap for rent, depend on counting it. State and local taxes are left out. The taxes-only figure is for the group as a whole. In 2023 the middle quintile averaged about %s,000 before and %s,000 after (2023 dollars, a different edition, not joined)." % (lv["before_transfers_and_taxes_kusd"], lv["after_transfers_and_taxes_kusd"]))
    return out


FIELDS = ("statement", "period", "unit", "denominator", "population", "deflator", "sources", "files", "rows", "calculation", "sensitivity", "status", "limit")
SIDES = (("against", "Findings that cut against a simple decoupling story"), ("supports", "Findings that support it"),
         ("mixed", "Findings that go both ways or depend on the measure"), ("context", "Peer context"), ("not usable", "Checked and not usable as trends"))


def findings_md():
    fs = findings()
    o = ["# R2 findings register", "", "Generated by `reproduce.py --write`. Numbers are computed from `data/raw`; a few published values in the sensitivity notes are quoted as printed. Descriptive only: no finding here states a cause.",
         "\"Decoupling story\" means only the claim that living costs outran typical household income and left households less secure.", "",
         "Status values: **verified** means the inputs passed a second check (`data/raw/verification.csv`) and the arithmetic is tested. **needs verification** marks a part that rests on a single or secondary reading. **not usable** means the series exists but should not be read as a trend.", ""]
    for side, head in SIDES:
        o += ["## " + head, ""]
        o += ["- [%s](#%s) %s" % (f["id"], f["id"].lower(), f["title"]) for f in fs if f["side"] == side] + [""]
    o += ["## Register", ""]
    for f in fs:
        o += ['<a id="%s"></a>' % f["id"].lower(), "### %s %s" % (f["id"], f["title"]), "", f["statement"], "", "| Field | Value |", "|---|---|"]
        o += ["| %s | %s |" % (k.capitalize() if k != "limit" else "Inference limit", f[k].replace("|", "/")) for k in FIELDS[1:]] + [""]
    return "\n".join(o).rstrip() + "\n"


# ---------------------------------------------------------------- exhibits


def md(head, rs):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join("" if c is None else str(c) for c in r) + " |" for r in rs] + [""]


def g(v, d=1):
    return "" if v is None else ("{:,.%df}" % d).format(v)


def exhibits():
    o = ["# R2 exhibits", "", "Generated by `reproduce.py --write`. Selected years only; full annual series are in `data/processed`. Blank means the source value is missing, never zero.", ""]
    o += ["## 1. Income", "", "Real values in 2025 dollars. " + CPI25 + " The Census column has a questionnaire change in 2013 and a processing change in 2017.", ""]
    o += md(["Year", "Household median, nominal", "Real, Census", "Real, CPI-U", "Real, PCE", "Family median, nominal", "Family, real, Census", "Full-time weekly pay, nominal", "Weekly pay, real, CPI-U", "Weekly pay, real, PCE"],
            [[r["year"], g(r["hh_median_nominal"], 0), g(r["hh_median_real2025_census"], 0), g(r["hh_median_real2025_cpiu"], 0), g(r["hh_median_real2025_pce"], 0), g(float(r["family_median_nominal"]), 0), g(r["family_median_real2025_census"], 0), g(r["weekly_ft_all"], 0), g(r["weekly_ft_all_real2025_cpiu"], 0), g(r["weekly_ft_all_real2025_pce"], 0)]
             for r in R.table("income_panel") if r["year"] in (1947, 1953, 1963, 1973, 1984, 1993, 1999, 2007, 2014, 2019, 2023, 2024, 2025)])
    o += ["## 2. Home prices and payments relative to income", "", "![Price and payment relative to income](exhibits/price_vs_payment.svg)", "", "Payment: principal and interest on 80 percent of the median price, 30-year fixed, that year's average rate.", ""]
    o += md(["Year", "Rate %", "New price / household income", "Existing price / household income", "New payment, % of household income", "Existing payment, % of household income", "Existing payment, % of family income", "20% down on new home, % of income", "Same-home price / income, 1984 = 100", "Same-home payment / income, 1984 = 100"],
            [[r["year"], g(r["mortgage_rate_pct"], 2), g(r["new_price_to_hh_income"], 2), g(r["existing_price_to_hh_income"], 2), g(r["pay_new_pct_hh_income"]), g(r["pay_existing_pct_hh_income"]), g(r["pay_existing_pct_family_income"]), g(r["down20_new_pct_hh_income"]), g(r["fhfa_to_hh_income_1984_100"]), g(r["constant_quality_payment_to_hh_income_1984_100"])]
             for r in R.table("housing_panel") if r["year"] in (1972, 1981, 1984, 1990, 2000, 2006, 2012, 2019, 2021, 2023, 2024, 2025)])
    o += ["## 3. Cost categories relative to several incomes and deflators", "", "![Cost categories relative to income](exhibits/costs_vs_income.svg)", "", "Percent change in the ratio of the cost to each yardstick. Positive means the cost rose faster. " + CPI25 + " Indexes, prices and spending are different concepts: see the Kind column.", ""]
    for a in (1984, 2000):
        o += ["### From %d to the latest common year" % a, ""]
        rs = []
        for c in dict.fromkeys(r["category"] for r in R.table("cost_vs_income")):
            m = [r for r in R.table("cost_vs_income", category=c, start=a)]
            if m:
                r = max(m, key=lambda z: z["end"])
                rs.append([c, r["kind"], r["end"]] + [p1(r["change_vs_%s_pct" % k], True) for k in ("household_income", "family_income", "median_full_time_earnings", "cpi_u", "pce")])
        o += md(["Category", "Kind", "End", "vs household income", "vs family income", "vs full-time pay", "vs CPI-U", "vs PCE"], rs)
    o += ["### Against middle income after transfers and taxes, 1979 to 2019", "", "The latest end year for which CBO prints middle-income growth. After taxes only uses CBO's printed average federal tax rates (19.3 percent in 1979, 13.9 percent in 2019) and leaves transfers out. Results to 2017 and 2018, with rounding ranges, are in `cost_vs_middle_income.csv`. The 1979 household median in current dollars is derived (definitions, section 3). Last column: does the sign change between pretax household income and CBO's after figure?", ""]
    o += md(["Category", "Real growth, PCE", "vs household income", "vs family income", "vs full-time pay", "vs CBO before", "vs CBO after taxes only", "vs CBO after transfers and taxes", "Flips?"],
            [[r["category"]] + [p1(r[k], True) for k in ("real_growth_pce_pct", "change_vs_household_pct", "change_vs_family_pct", "change_vs_full_time_pay_pct", "change_vs_cbo_before_transfers_taxes_pct", "change_vs_cbo_after_taxes_only_pct", "change_vs_cbo_after_transfers_taxes_pct")] + [r["sign_differs_household_vs_cbo_after"]]
             for r in R.table("cost_vs_middle_income", start=1979, end=2019)])
    o += ["The family premium has no 1979 value and CBO no 1996 value, so no row is shown. Real premium growth from 1996 to 2019 is %s%% (total) and %s%% (worker share)." % tuple(p1(R.one("cost_vs_middle_income", category="Family premium, " + k, start=1996, end=2019)["real_growth_pce_pct"]) for k in ("total (MEPS-IC)", "worker share (MEPS-IC)")), ""]
    o += ["## 4. Budget shares, two populations and three groupings", "", "![Budget shares, middle quintile](exhibits/budget_shares.svg)", "",
          "A narrow: shelter, utilities, healthcare, education, childcare and other personal services. B broad: A plus transport, personal insurance and pensions. C necessities: A plus transport and food.", ""]
    for grp in ("all consumer units", "middle income quintile"):
        o += ["### " + grp.capitalize(), ""] + md(["Year", "Food", "Housing", "Clothing", "Transport", "Healthcare", "Education", "Insurance and pensions", "A narrow", "B broad", "C necessities"],
            [[r["year"]] + [g(r[k]) for k in ("food", "housing", "apparel", "transportation", "healthcare", "education", "insurance_pensions", "def_A_narrow", "def_B_broad", "def_C_necessities")]
             for r in R.table("ce_shares", group=grp) if r["year"] in (1984, 1990, 2000, 2007, 2013, 2014, 2019, 2023, 2024, 2025)])
    o += ["## 5. Childcare, one table per instrument, nothing joined", "", CPI25, ""]
    seg = R.table("childcare_segments")
    for s in dict.fromkeys(r["segment"] for r in seg):
        rs = [r for r in seg if r["segment"] == s and (not s.startswith("C4") or r["year"] in (1984, 1990, 2000, 2010, 2019, 2024))]
        o += ["### Segment %s: %s" % (s, rs[0]["instrument_and_population"] if s != "C7" else {"C7": "National Database of Childcare Prices 2022, center prices by age"}[s]), ""]
        o += md(["Year", "Nominal", "2025 dollars (CPI-U)", "Unit", "Note"], [[r["year"], g(r["value_nominal"], 2), g(r["value_2025usd_cpiu"], 2), r["unit"], "; ".join(x for x in ((r["instrument_and_population"].split(", ")[-1] if s == "C7" else ""), r["basis_note"], r["break_note"]) if x)] for r in rs])
    o += ["## 6. Rent and prices by state", "", "Rent x 12 over median income of all households. Matched burden is the ACS median for renters only.", ""]
    st = {}
    for r in R.table("regional_rent_income"):
        st.setdefault(r["area"], {})[r["year"]] = r
    o += md(["Area", "1970", "1980", "1990", "2000", "2019", "2023", "Matched burden 2019", "Matched burden 2023"],
            [[a] + [g(st[a][y]["rent_to_all_household_income_pct"]) for y in (1970, 1980, 1990, 2000, 2019, 2023)] + [g(st[a][y]["matched_median_renter_burden_pct"]) for y in (2019, 2023)]
             for a in ("United States", "California", "New York", "Texas", "Ohio", "Mississippi", "West Virginia")])
    o += md(["Year", "California same-home price / income", "Ohio same-home price / income", "California price level (US = 100)", "Ohio price level (US = 100)"],
            [[r["year"], g(r["ca_hpi_to_income_1984_100"]), g(r["oh_hpi_to_income_1984_100"]), g(r["ca_rpp"]), g(r["oh_rpp"])] for r in R.table("regional_price_income") if r["year"] in (1984, 1990, 2000, 2006, 2012, 2019, 2024, 2025)])
    o += ["## 7. Matched historical stress test", "", "![Stress test](exhibits/stress_test.svg)", "", "Couple with two preschoolers. Pay is the median full-time weekly wage x 52, per earner. Current dollars of each year. Inputs and flags: `definitions-methods.md`.", ""]
    for n in (1, 2):
        o += ["### %s" % ("One earner" if n == 1 else "Two earners"), ""] + md(["Year", "Case", "Gross pay", "Federal tax", "After tax", "Rent", "Food", "Transport", "Health", "Clothing", "Childcare", "Left over", "Left over, % of after-tax", "Basket in weeks of pay", "Left over after 3 months without one job"] + (["Second job lost for a year"] if n == 2 else []),
            [[r["year"], r["case"], g(r["gross_earnings"], 0), g(r["income_tax_net_of_credits"] + r["payroll_tax"], 0), g(r["after_tax"], 0)] + [g(r[k], 0) for k in ("rent", "food", "transport", "health", "clothing", "childcare", "margin")] +
             [g(r["margin_pct_after_tax"]), g(r["basket_weeks_of_median_ft_pay"]), g(r["margin_3_months_without_one_job"], 0)] + ([g(r["margin_12_months_without_second_job_no_childcare"], 0)] if n == 2 else [])
             for r in R.table("stress_test", earners=n, earnings_basis="all")])
    o += ["### Alternative budgets, dollars left over", "", "Observed budget is the published average spending of married couples whose oldest child is under six.", ""]
    o += md(["Year", "Basket, % of observed spending", "One earner: basket", "One earner: observed budget", "One earner: owner budget", "One earner: middle-quintile health and clothing", "Two earners: basket", "Two earners: observed budget", "Two earners: owner budget"],
            [[r["year"], g(r["basket_pct_of_ce_spending"]), g(R.one("stress_test", year=r["year"], case="base", earners=1, earnings_basis="all")["margin"], 0), g(r["observed_budget_margin_one_earner_no_childcare"], 0), g(r["owner_budget_margin_one_earner"], 0), g(r["margin_one_earner_middle_quintile_health_clothing"], 0),
              g(R.one("stress_test", year=r["year"], case="base", earners=2, earnings_basis="all")["margin"], 0), g(r["observed_budget_margin_two_earners"], 0), g(r["owner_budget_margin_two_earners"], 0)] for r in R.table("stress_test_vs_observed")])
    o += ["## 8. Household composition and earners", "", "Median family income by type, 2001 dollars, one consistent Census table that ends in 2001.", ""]
    hs = {int(r["year"]): r for r in R.rows("CENSUS_HS25_family_income")}
    o += md(["Year", "All families", "Married couples", "Wife in paid labor force", "Female householder, no husband present"],
            [[y] + [g(float(hs[y]["real2001_" + k]), 0) for k in ("all_families", "married_couple", "wife_in_paid_lf", "female_householder_nsp")] for y in (1949, 1959, 1969, 1979, 1989, 2001)])
    o += ["Consumer units of two or more people, by number of earners, 2025 dollars (PCE). Income methods changed in 2004 and 2013.", ""]
    o += md(["Year", "One earner, after-tax income", "Two earners, after-tax income", "Two to one ratio", "One earner, housing share %", "Two earners, housing share %"],
            [[r["year"], g(r["one_earner_after_tax_real2025_pce"], 0), g(r["two_earner_after_tax_real2025_pce"], 0), g(r["two_to_one_earner_after_tax_ratio"], 2), g(r["one_earner_housing_pct_spending"]), g(r["two_earner_housing_pct_spending"])] for r in R.table("household_types") if r["year"] in (1984, 1990, 2000, 2007, 2013, 2019, 2023, 2025)])
    o += ["## 9. Resilience", ""] + md(["Year", "Saving rate %", "Debt service, % of disposable income", "Can pay $400 with cash %", "Median debt payment, % of income", "60+ days late %"],
            [[r["year"], g(r["saving_rate_pct"]), g(r["debt_service_pct_dpi"]), g(r["shed_400_cash_pct"], 0), g(r["scf_median_payment_to_income_debtors"]), g(r["scf_late_60_days"])] for r in R.table("resilience_panel") if r["year"] in (1973, 1984, 1989, 1998, 2005, 2007, 2013, 2019, 2021, 2022, 2025)])
    o += ["## 10. Uncertainty on key changes (90 percent)", ""] + md(["Item", "Estimate", "Margin", "Unit", "Note"],
            [[r["item"], g(r["estimate"], 0 if abs(r["estimate"]) > 100 else 2), g(r["margin_90"], 0 if abs(r["estimate"]) > 100 else 2), r["unit"], r["note"]] for r in R.table("uncertainty") if not r["item"].startswith(("SIPP", "MEPS"))])
    o += ["## 11. Peers: real house prices", "", "First quarter, deflated by each country's CPI. Context only.", ""]
    cs = ("USA", "CAN", "GBR", "FRA", "DEU", "JPN")
    o += md(["Year", "Base"] + list(cs), [[y, b] + [g(R.one("peers_real_house_prices", year=y)["%s_%d_100" % (c, b)], 0) for c in cs] for b in (1985, 2000) for y in (1970, 1985, 2000, 2010, 2019, 2025)])
    return "\n".join(o).rstrip() + "\n"


# ---------------------------------------------------------------- charts (static SVG)

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, SEC, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"


def text(x, y, s, size=12, fill=SEC, anchor="start", weight="400"):
    return '<text x="%.1f" y="%.1f" font-size="%d" fill="%s" text-anchor="%s" font-weight="%s">%s</text>' % (x, y, size, fill, anchor, weight, escape(s))


def frame(w, h, title, sub, body, note):
    return "\n".join(['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-label="%s" font-family="system-ui, -apple-system, Segoe UI, sans-serif">' % (w, h, escape(title, {'"': "&quot;"})),
                      '<rect width="%d" height="%d" fill="#ffffff"/>' % (w, h), text(24, 32, title, 17, INK, weight="600"), text(24, 52, sub)] + body + [text(24, h - 14, note, 11), "</svg>"]) + "\n"


def lines(series, x0, x1, y0, y1, step, box, fmt="%g", ticks=()):
    """series: list of (label, colour, {year: value}, label offset). Gaps in years break the line."""
    L, Tp, W, H_ = box
    sx = lambda x: L + (x - x0) / (x1 - x0) * W
    sy = lambda v: Tp + (y1 - v) / (y1 - y0) * H_
    o = []
    v = y0
    while v <= y1 + 1e-9:
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (L, L + W, sy(v), sy(v), AXIS if v == y0 else GRID))
        o.append(text(L - 8, sy(v) + 4, fmt % v, 11, anchor="end"))
        v += step
    o += [text(sx(t), Tp + H_ + 18, str(t), 11, anchor="middle") for t in ticks]
    for label, col, d, dy in series:
        ys = sorted(d)
        run = [ys[0]]
        for a, b in zip(ys, ys[1:] + [None]):
            if b == a + 1:
                run.append(b)
                continue
            if len(run) > 1:
                o.append('<polyline fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round" points="%s"/>' % (col, " ".join("%.1f,%.1f" % (sx(y), sy(d[y])) for y in run)))
            if b is not None:
                run = [b]
        e = ys[-1]
        o.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s" stroke="#ffffff" stroke-width="2"/>' % (sx(e), sy(d[e]), col))
        o.append(text(sx(e) + 10, sy(d[e]) + 4 + dy, label, 12, INK))
    return o


def legend(items, x, y):
    o = []
    for lab, col in items:
        o += ['<rect x="%.1f" y="%.1f" width="12" height="12" rx="2" fill="%s"/>' % (x, y - 10, col), text(x + 18, y, lab, 12)]
        x += 36 + 6.6 * len(lab)
    return o


def charts():
    h = {r["year"]: r for r in R.table("housing_panel")}
    col = lambda k: {y: r[k] for y, r in h.items() if y >= 1984 and r[k] is not None}
    L1 = [("Same home", BLUE, col("fhfa_to_hh_income_1984_100"), 0), ]
    L2 = [("Same home", BLUE, col("constant_quality_payment_to_hh_income_1984_100"), 0)]
    idx = lambda k: {y: 100 * v / h[1984][k] for y, v in col(k).items()}
    L1.append(("New home", ORANGE, idx("new_price_to_hh_income"), 0))
    L2.append(("New home", ORANGE, idx("pay_new_pct_hh_income"), 6))
    L2[0] = L2[0][:3] + (-6,)
    tk = (1984, 1995, 2005, 2015, 2025)
    b = [text(64, 84, "Price relative to income", 13, INK, weight="600"), text(484, 84, "Monthly payment relative to income", 13, INK, weight="600")]
    b += lines(L1, 1984, 2025, 25, 175, 25, (64, 100, 280, 250), ticks=tk) + lines(L2, 1984, 2025, 25, 175, 25, (484, 100, 280, 250), ticks=tk)
    b += legend([("Same home (FHFA index)", BLUE), ("Median new home", ORANGE)], 64, 396)
    c1 = frame(860, 430, "Home prices outran pretax income; payments did not, measured from 1984", "Ratio to median household income, 1984 = 100. Payment assumes 20% down, 30-year fixed rate.", b,
               "Start year matters: mortgage rates averaged 13.88% in 1984. Sources: Census, FHFA, Freddie Mac. File: data/processed/housing_panel.csv")

    m = {r["year"]: r for r in R.table("ce_shares", group="middle income quintile")}
    s = lambda k: {y: r[k] for y, r in m.items() if r[k] is not None}
    b = lines([("Housing", BLUE, s("housing"), 0), ("Transport", ORANGE, s("transportation"), 0), ("Food", AQUA, s("food"), 0), ("Healthcare", YELLOW, s("healthcare"), 0)], 1984, 2025, 0, 40, 10, (56, 84, 620, 300), "%g%%", tk)
    b += legend([("Housing", BLUE), ("Transport", ORANGE), ("Food", AQUA), ("Healthcare", YELLOW)], 56, 430)
    c2 = frame(800, 466, "Housing and healthcare took more of the middle budget, food and transport less", "Share of total spending, middle income quintile", b,
               "Healthcare questions changed in 2014. Source: BLS Consumer Expenditure Surveys. File: data/processed/ce_shares.csv")

    names = [("Public 4-year list tuition (NCES)", "Public college list tuition"), ("House price, repeat-transaction (FHFA)", "House price, same home"), ("Medical care (CPI)", "Medical care prices"), ("Rent (CPI)", "Rent, same unit"),
             ("Food at home (CPI)", "Food at home"), ("New vehicles (CPI)", "New vehicles*"), ("Apparel (CPI)", "Clothing*"), ("All durables (CPI)", "All durables*")]
    vals = [(lab, R.one("cost_vs_income", category=c, start=1984, end=2023)) for c, lab in names]
    vals.sort(key=lambda z: -z[1]["change_vs_household_income_pct"])
    L, W, lo, hi = 210, 540, -80.0, 140.0
    sx = lambda v: L + (v - lo) / (hi - lo) * W
    b = legend([("vs median household income", BLUE), ("vs one median full-time wage", ORANGE)], L, 80)
    for t in (-50, 0, 50, 100):
        b += ['<line x1="%.1f" x2="%.1f" y1="92" y2="452" stroke="%s"/>' % (sx(t), sx(t), AXIS if t == 0 else GRID), text(sx(t), 470, "%+d%%" % t if t else "0", 11, anchor="middle")]
    for i, (lab, r) in enumerate(vals):
        y = 98 + i * 45
        b.append(text(L - 12, y + 20, lab, 12, INK, "end"))
        for j, (k, c) in enumerate((("change_vs_household_income_pct", BLUE), ("change_vs_median_full_time_earnings_pct", ORANGE))):
            v = r[k]
            b.append('<rect x="%.1f" y="%d" width="%.1f" height="14" rx="3" fill="%s"/>' % (min(sx(0), sx(v)), y + j * 16, abs(sx(v) - sx(0)), c))
            b.append(text(sx(v) + (6 if v > 0 else -6), y + 11 + j * 16, p1(v, True), 11, anchor="start" if v > 0 else "end"))
    c3 = frame(800, 516, "Costs that outran pretax income, and costs that fell behind it, 1984 to 2023", "Percent change in the ratio of each cost to nominal pretax income", b,
               "* Quality-adjusted index: sticker prices fell less. List tuition is before grants. File: data/processed/cost_vs_income.csv")

    b = []
    yrs = R.TEST_YEARS
    for pi, (n, t) in enumerate(((1, "One earner"), (2, "Two earners"))):
        L, W = 64 + pi * 390, 320
        sy = lambda v: 110 + (70 - v) / 100.0 * 270
        b.append(text(L, 88, t, 13, INK, weight="600"))
        for v in (-30, 0, 30, 60):
            b += ['<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (L, L + W, sy(v), sy(v), AXIS if v == 0 else GRID), text(L - 8, sy(v) + 4, "%d%%" % v, 11, anchor="end")]
        for i, y in enumerate(yrs):
            x = L + 34 + i * 63
            lo_, ba, hi_ = (R.one("stress_test", year=y, earners=n, case=c, earnings_basis="all")["margin_pct_after_tax"] for c in ("low", "base", "high"))
            b += ['<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="2"/>' % (x, x, sy(lo_), sy(hi_), BLUE), '<circle cx="%.1f" cy="%.1f" r="6" fill="%s" stroke="#ffffff" stroke-width="2"/>' % (x, sy(ba), BLUE),
                  text(x + 10, sy(ba) + 4, "%.0f%%" % ba, 12, INK), text(x, 398, str(y), 11, anchor="middle")]
    c4 = frame(800, 456, "What a stated basket leaves over, in years with matched prices and pay", "Share of after-tax pay left. Dot: base case. Line: low-cost to high-cost case. Couple with two preschoolers, median pay.", b,
               "Modelled, not observed. The basket is about half of what such families spend. File: data/processed/stress_test.csv")
    return {"price_vs_payment.svg": c1, "budget_shares.svg": c2, "costs_vs_income.svg": c3, "stress_test.svg": c4}
