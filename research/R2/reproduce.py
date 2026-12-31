#!/usr/bin/env python3
"""R2 household costs and viability: rebuild everything offline.

  python3 research/R2/reproduce.py            print exhibits
  python3 research/R2/reproduce.py --write    rebuild data/processed, exhibits.md, findings.md, exhibits/*.svg
  python3 research/R2/reproduce.py --check    fail if any hash, row count or committed output differs

Python standard library only. No network. Inputs are data/raw/*.csv, described in data/raw/manifest.csv.
"""
import csv
import hashlib
import io
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "data", "raw")
PROC = os.path.join(HERE, "data", "processed")

# ---------------------------------------------------------------- loading


def rows(name):
    with open(os.path.join(RAW, name + ".csv"), newline="") as f:
        return list(csv.DictReader(f))


def ann(name, col="value"):
    """Annual series as {year: value}. Blank cells stay missing."""
    return {int(r["year"]): float(r[col]) for r in rows(name) if r[col] not in ("", "NA")}


def qavg(name):
    """Annual average of a quarterly file, only for years with all four quarters."""
    out = {}
    for r in rows(name):
        q = [r[k] for k in ("q1", "q2", "q3", "q4")]
        if all(q):
            out[int(r["year"])] = sum(map(float, q)) / 4
    return out


def ce(item, group="0101"):
    return ann("CXU%sLB%sM" % (item, group))


# ---------------------------------------------------------------- formulas


def payment(principal, rate_pct, years=30):
    """Level monthly payment on a fully amortising loan."""
    r = rate_pct / 1200.0
    n = years * 12
    if r == 0:
        return principal / n
    return principal * r / (1 - (1 + r) ** -n)


def growth(a, b):
    return 100.0 * (b / a - 1)


def diff_moe(m1, m2):
    """90% margin for a difference of two independent estimates."""
    return (m1 ** 2 + m2 ** 2) ** 0.5


def bracket_tax(taxable, brackets):
    tax = 0.0
    for i, (lo, pct) in enumerate(brackets):
        hi = brackets[i + 1][0] if i + 1 < len(brackets) else float("inf")
        if taxable > lo:
            tax += (min(taxable, hi) - lo) * pct / 100.0
    return tax


def tax_params():
    p = {}
    for r in rows("TAX_parameters_mfj") + rows("TAX_credits"):
        y = p.setdefault(int(r["year"]), {})
        if r["item"] == "brackets":
            y["brackets"] = [tuple(float(x) for x in b.split(":")) for b in r["value"].split(";")]
        else:
            y[r["item"]] = float(r["value"])
    ex, sd = ann("IITPESP"), ann("TPC_standard_deduction_joint")
    for y in p:
        p[y].setdefault("exemption_each", ex[y] if y <= 2017 else 0.0)  # suspended from 2018
        if "standard_deduction" not in p[y]:
            # In 1985 the zero bracket amount is built into the rate table, so nothing more is subtracted.
            p[y]["standard_deduction"] = 0.0 if "zero_bracket" in p[y] else sd[y]
    return p


def federal_tax(year, e1, e2, paid_care, params):
    """Federal income tax plus employee payroll tax. Married filing jointly, two children under 13, wages only,
    standard deduction. Returns (income_tax_after_credits, payroll_tax). Income tax can be negative (refundable)."""
    p = params[year]
    gross = e1 + e2
    base = p.get("oasdi_base", float("inf"))
    fica = sum(min(e, base) for e in (e1, e2)) * p["fica_employee_pct"] / 100
    agi = gross
    if e2 and "two_earner_deduction_pct" in p:
        agi -= min(p["two_earner_deduction_max"], min(e1, e2) * p["two_earner_deduction_pct"] / 100)
    taxable = max(0.0, agi - p["standard_deduction"] - 4 * p["exemption_each"])
    tax = bracket_tax(taxable, p["brackets"])
    if e2 and paid_care:
        tax -= min(tax, min(paid_care, p["dep_care_max_expenses_two"]) * p["dep_care_min_rate_pct"] / 100)
    ctc = 2 * p.get("ctc_per_child", 0.0)
    used = min(tax, ctc)
    tax -= used
    if "actc_max_per_child" in p:
        tax -= min(ctc - used, 2 * p["actc_max_per_child"], max(0.0, 0.15 * (gross - 2500)))
    if "eitc_phaseout_pct" in p and gross < p["eitc_end"]:
        tax -= (p["eitc_end"] - gross) * p["eitc_phaseout_pct"] / 100
    return tax, fica


# ---------------------------------------------------------------- panels


def deflators():
    """CPI-U annual average and the PCE price index. The Census composite is only used through Census's own real series."""
    return ann("MINNFED_CPIU"), ann("DPCERG3A086NBEA")


def mortgage_rates():
    out = {int(r["year"]): float(r["rate_pct"]) for r in rows("HUD_USHMC4Q11_EXH14_pmms30")}
    wk = {}
    for r in rows("MORTGAGE30US_weekly_selected_years"):
        wk.setdefault(int(r["year"]), []).append(float(r["rate_pct"]))
    for y, v in wk.items():
        out.setdefault(y, sum(v) / len(v))
    return out


def safe(f):
    """Missing input gives a missing output, never a filled one."""
    try:
        return f()
    except KeyError:
        return None


def income_panel():
    cpi, pce = deflators()
    hh, hhr = ann("MEHOINUSA646N"), ann("MEHOINUSA672N")
    fam, famr = ann("MEFAINUSA646N"), ann("MEFAINUSA672N")
    hs = {int(r["year"]): r for r in rows("CENSUS_HS25_family_income")}
    allw, men, wom = ann("LEU0252881500A"), ann("LEU0252881800A"), ann("LEU0252882700A")
    lf = ann("BLS_WLF2022_T2_women_lfpr")
    p60 = {}
    for r in rows("CENSUS_P60286_A2_median_household"):
        if r["series_note"] == "" or int(r["year"]) not in p60:
            p60[int(r["year"])] = r
    out = [["year", "hh_median_nominal", "hh_median_real2025_census", "hh_median_real2025_cpiu", "hh_median_real2025_pce",
            "hh_median_real2024_p60_286", "hh_moe90_real2024", "family_median_nominal", "family_median_real2025_census",
            "family_median_real2025_pce", "married_couple_nominal", "wife_in_labor_force_nominal",
            "wife_in_lf_real2001_cpiurs", "weekly_ft_all", "weekly_ft_men", "weekly_ft_women",
            "weekly_ft_all_real2025_cpiu", "weekly_ft_all_real2025_pce", "women_lfpr"]]

    def real(d, y, i):
        return d[y] * i[2025] / i[y] if y in d else None
    for y in range(1947, 2026):
        h, q = hs.get(y, {}), p60.get(y, {})
        out.append([y, hh.get(y), hhr.get(y), real(hh, y, cpi), real(hh, y, pce), q.get("median_income_2024usd"),
                    q.get("moe90_usd"), fam.get(y) or h.get("nominal_all_families"), famr.get(y), real(fam, y, pce),
                    h.get("nominal_married_couple"), h.get("nominal_wife_in_paid_lf"), h.get("real2001_wife_in_paid_lf"),
                    allw.get(y), men.get(y), wom.get(y), real(allw, y, cpi), real(allw, y, pce), lf.get(y)])
    return out


def housing_panel():
    _, pce = deflators()
    new, hpi, own = qavg("MSPUS"), qavg("USSTHPI"), qavg("RHORUSQ156N")
    ex = ann("HUD_USHMC4Q11_EXH9_existing_prices", "median_usd")
    ex.update({int(r["year"]): float(r["us_median_usd"]) for r in rows("NAR_existing_home_median_recent")})
    rate, hh, fam = mortgage_rates(), ann("MEHOINUSA646N"), ann("MEFAINUSA646N")
    sq = ann("CENSUS_SOC_squarefeet_completed", "median_sqft")
    rent, allc = ann("CUUR0000SEHA_JUL"), ann("CPIAUCNS_JUL")
    out = [["year", "new_price", "existing_price", "fhfa_index_1980q1_100", "mortgage_rate_pct", "pay_new_20down_month",
            "pay_existing_20down_month", "new_price_to_hh_income", "new_price_to_family_income",
            "existing_price_to_hh_income", "existing_price_to_family_income", "pay_new_pct_hh_income",
            "pay_new_pct_family_income", "pay_existing_pct_hh_income", "pay_existing_pct_family_income",
            "down20_new_pct_hh_income", "fhfa_real_pce_1984_100", "fhfa_to_hh_income_1984_100",
            "constant_quality_payment_to_hh_income_1984_100", "new_price_real2025_pce_per_sqft",
            "rent_cpi_relative_to_all_items_1984_100", "homeownership_rate_pct"]]

    def cq(y):
        return payment(hpi[y], rate[y]) / hh[y]
    for y in range(1963, 2026):
        pn = safe(lambda: payment(0.8 * new[y], rate[y]))
        pe = safe(lambda: payment(0.8 * ex[y], rate[y]))
        out.append([y, new.get(y), ex.get(y), hpi.get(y), rate.get(y), pn, pe,
                    safe(lambda: new[y] / hh[y]), safe(lambda: new[y] / fam[y]),
                    safe(lambda: ex[y] / hh[y]), safe(lambda: ex[y] / fam[y]),
                    safe(lambda: 1200 * pn / hh[y]) if pn else None, safe(lambda: 1200 * pn / fam[y]) if pn else None,
                    safe(lambda: 1200 * pe / hh[y]) if pe else None, safe(lambda: 1200 * pe / fam[y]) if pe else None,
                    safe(lambda: 20 * new[y] / hh[y]),
                    safe(lambda: 100 * (hpi[y] / pce[y]) / (hpi[1984] / pce[1984])),
                    safe(lambda: 100 * (hpi[y] / hh[y]) / (hpi[1984] / hh[1984])),
                    safe(lambda: 100 * cq(y) / cq(1984)),
                    safe(lambda: new[y] * pce[2025] / pce[y] / sq[y]),
                    safe(lambda: 100 * (rent[y] / allc[y]) / (rent[1984] / allc[1984])), own.get(y)])
    return out


def meps():
    tot, ee = {}, {}
    for f in ("MEPSIC_family_1996_2006", "MEPSIC_RF54"):
        for r in rows(f):
            tot[int(r["year"])], ee[int(r["year"])] = float(r["prem_family"]), float(r["ee_family"])
    return tot, ee


def tuition(kind, col):
    """Academic year 1984-85 is keyed as 1984."""
    return {int(r["academic_year"][:4]): float(r[col]) for r in rows("NCES_D24_330_10_%s4yr" % kind)}


CATS = [
    # label, loader, kind, concept
    ("House price, repeat-transaction (FHFA)", lambda: qavg("USSTHPI"), "price index", "same homes"),
    ("New-home median price", lambda: qavg("MSPUS"), "price", "changing homes"),
    ("Rent (CPI)", lambda: ann("CUUR0000SEHA_JUL"), "price index", "same units"),
    ("Medical care (CPI)", lambda: ann("CPIMEDNS_JUL"), "price index", "out-of-pocket weighted prices"),
    ("Family premium, total (MEPS-IC)", lambda: meps()[0], "cost", "employer plus worker"),
    ("Family premium, worker share (MEPS-IC)", lambda: meps()[1], "cost", "payroll deduction"),
    ("Public 4-year list tuition (NCES)", lambda: tuition("public", "tuition_fees_current"), "price", "before aid"),
    ("Private 4-year list tuition (NCES)", lambda: tuition("private", "tuition_fees_current"), "price", "before aid"),
    ("Tuition, school fees and childcare (CPI)", lambda: ann("CUUR0000SEEB_JUL"), "price index", "mixed"),
    ("Childcare outlay, couples with child under 6 (CE)", lambda: ce("HHPERSRV", "0605"), "spending", "mean incl. non-payers"),
    ("Food at home (CPI)", lambda: ann("CUUR0000SAF11_JUL"), "price index", "same basket"),
    ("Apparel (CPI)", lambda: ann("CPIAPPNS_JUL"), "price index", "quality adjusted"),
    ("New vehicles (CPI)", lambda: ann("CUUR0000SETA01_JUL"), "price index", "quality adjusted"),
    ("All durables (CPI)", lambda: ann("CUUR0000SAD_JUL"), "price index", "quality adjusted"),
]


def cost_vs_income():
    cpi, pce = deflators()
    base = {"household_income": ann("MEHOINUSA646N"), "family_income": ann("MEFAINUSA646N"),
            "median_full_time_earnings": ann("LEU0252881500A"), "cpi_u": cpi, "pce": pce}
    out = [["category", "kind", "concept", "start", "end", "nominal_growth_pct"] + ["change_vs_%s_pct" % k for k in base]]
    for label, load, kind, concept in CATS:
        s = load()
        for a in (1984, 1996, 2000, 2010):
            for b in (2019, 2023, 2025):
                if a in s and b in s:
                    out.append([label, kind, concept, a, b, growth(s[a], s[b])] +
                               [100 * ((s[b] / s[a]) / (d[b] / d[a]) - 1) for d in base.values()])
    return out


def household_nominal_1979():
    """Median household income, 1979, current dollars, derived. Our nominal series starts in 1984. Census prints the real
    1979 value, and the family series gives the same year's Census deflator, so nominal = real x family nominal / family real.
    The same rule lands within 0.1 percent of the published nominal value in every year from 1984 to 2012 (tested)."""
    return household_nominal_from_real(1979)


def household_nominal_from_real(y):
    p60 = {int(r["year"]): float(r["median_income_2024usd"]) for r in rows("CENSUS_P60286_A2_median_household") if r["series_note"] == ""}
    famn, famr, hhr = ann("MEFAINUSA646N"), ann("MEFAINUSA672N"), ann("MEHOINUSA672N")
    to2025 = statistics.mean(hhr[z] / p60[z] for z in range(1984, 2013))
    return p60[y] * to2025 * famn[y] / famr[y]


CBO_ENDS = (2017, 2018, 2019)  # one CBO edition each, never joined


def cbo_growth(end=2019):
    """Real growth factors from 1979, middle three quintiles, PCE prices, from the CBO edition for that end year.
    Before: printed dollars. After: printed percent, with the half point its rounding allows.
    After taxes only: before x (1 - average federal tax rate). CBO's rate is all federal taxes over income before transfers
    and taxes, so this leaves out means-tested transfers. Its range takes every printed input at the edge of its rounding."""
    v = {(r["group"], r["measure"].split()[0], r["year"]): float(r["value"]) for r in rows("CBO_middle_income_1979_%d" % end)}
    g = "middle three quintiles"
    after = v[g, "after", "1979-%d" % end]
    t = {r["year"]: float(r["value"]) for r in rows("CBO_tax_transfer_rates_1979_%d" % end)
         if r["group"] == g and r["measure"] == "average federal tax rate"}
    b0, b1, t0, t1 = v[g, "before", "1979"], v[g, "before", str(end)], t["1979"], t[str(end)]

    def taxes_only(s):
        """s = -1, 0 or 1: dollars moved by up to 50 and rates by up to 0.05 so that growth is lowest, central or highest."""
        return (b1 + 50 * s) / (b0 - 50 * s) * (100 - t1 + 0.05 * s) / (100 - t0 - 0.05 * s)
    return {"before": b1 / b0, "before_printed_pct": v[g, "before", "1979-%d" % end],
            "taxes_only": taxes_only(0), "taxes_only_low": taxes_only(-1), "taxes_only_high": taxes_only(1),
            "after": 1 + after / 100, "after_low": 1 + (after - 0.5) / 100, "after_high": 1 + (after + 0.5) / 100}


def cost_vs_middle_income():
    """Costs against six income measures over the windows CBO's printed middle-income growth covers: 1979 to 2017, 2018 and 2019.
    Later end years and the premium (first year 1996) have no matching CBO figure: those cells stay blank and the row shows
    only the real income growth that would have been needed to keep up."""
    _, pce = deflators()
    hh = dict(ann("MEHOINUSA646N"))
    hh[1979] = household_nominal_1979()
    base = {"household": hh, "family": ann("MEFAINUSA646N"), "full_time_pay": ann("LEU0252881500A")}
    rate, hpi, new = mortgage_rates(), qavg("USSTHPI"), qavg("MSPUS")
    series = [(c[0], c[1]()) for c in CATS if c[0] != "Childcare outlay, couples with child under 6 (CE)"]
    ys = [y for y in rate if y in hpi]
    series += [("Payment, same home (FHFA)", {y: payment(hpi[y], rate[y]) for y in ys}),
               ("Payment, median new home", {y: payment(0.8 * new[y], rate[y]) for y in ys})]
    out = [["category", "start", "end", "nominal_growth_pct", "real_growth_pce_pct"] + ["change_vs_%s_pct" % k for k in base] +
           ["change_vs_cbo_before_transfers_taxes_pct", "change_vs_cbo_after_taxes_only_pct", "taxes_only_rounding_low_pct",
            "taxes_only_rounding_high_pct", "change_vs_cbo_after_transfers_taxes_pct", "after_rounding_low_pct",
            "after_rounding_high_pct", "sign_differs_household_vs_cbo_after"]]
    for a, b in [(1979, e) for e in CBO_ENDS] + [(1979, 2025), (1996, 2019)]:
        g = cbo_growth(b) if a == 1979 and b in CBO_ENDS else None
        for label, s in series:
            if a not in s or b not in s or (a == 1996 and "premium" not in label):
                continue
            k, p = s[b] / s[a], pce[b] / pce[a]

            def vs(f):
                return 100 * (k / p / g[f] - 1) if g else None
            own = [100 * (k / (d[b] / d[a]) - 1) for d in base.values()]
            out.append([label, a, b, 100 * (k - 1), 100 * (k / p - 1)] + own +
                       [vs("before"), vs("taxes_only"), vs("taxes_only_high"), vs("taxes_only_low"), vs("after"), vs("after_high"), vs("after_low"),
                        None if vs("after") is None else ("yes" if vs("after") * own[0] < 0 else "no")])
    return out


def income_start_years():
    """Real median household income to 2024 from every start year Census prints. Unrevised 2013 and 2017 rows are used as starts."""
    p = {int(r["year"]): (float(r["median_income_2024usd"]), float(r["moe90_usd"])) for r in rows("CENSUS_P60286_A2_median_household") if r["series_note"] == ""}
    x1, m1 = p[2024]
    out = [["start", "end", "growth_pct", "margin90_pct_points", "annual_rate_pct"]]
    for y in sorted(p):
        if y < 2024:
            x0, m0 = p[y]
            out.append([y, 2024, growth(x0, x1), 100 * diff_moe(m1 / x0, m0 * x1 / x0 ** 2), 100 * ((x1 / x0) ** (1.0 / (2024 - y)) - 1)])
    return out


NARROW = ["SHELTER", "UTILS", "HEALTH", "EDUCATN", "HHPERSRV"]


def ce_share_errors():
    """90 percent margins on middle-quintile shares from BLS published standard errors, 2012 to 2022.
    BLS prints errors for dollar means, not for shares or sums. Share = N / (N + R), with N and the rest R taken as independent.
    'low' adds the parts of N as independent, 'high' as moving together."""
    d = {}
    for r in rows("BLS_CE_standard_errors_middle_quintile"):
        d.setdefault(int(r["year"]), {})[r["item"]] = (float(r["mean_usd"]), float(r["se_usd"]))
    out = [["year", "item", "share_pct", "margin90_low", "margin90_high"]]
    for y in sorted(d):
        t, st = d[y]["TOTALEXP"]
        for lab, ks in (("food", ["FOODTOTL"]), ("housing", ["HOUSING"]), ("clothing", ["APPAREL"]), ("transport", ["TRANS"]), ("healthcare", ["HEALTH"]), ("A narrow", NARROW)):
            p = sum(d[y][k][0] for k in ks) / t
            m = []
            for vn in (sum(d[y][k][1] ** 2 for k in ks), sum(d[y][k][1] for k in ks) ** 2):
                m.append(164.5 * ((1 - p) ** 2 * vn + p * p * max(st ** 2 - vn, 0.0)) ** 0.5 / t)
            out.append([y, lab, 100 * p] + m)
    return out


MAJOR = "FOODTOTL ALCBEVG HOUSING APPAREL TRANS HEALTH ENTRTAIN PERSCARE READING EDUCATN TOBACCO MISC CASHCONT INSPENSN".split()
MID = "FOODTOTL HOUSING SHELTER UTILS APPAREL TRANS HEALTH EDUCATN ENTRTAIN HHPERSRV INSPENSN PENSIONS".split()


def ce_shares():
    """Shares of total average annual expenditures. Three groupings, all from the same survey tables:
    A narrow commitments = shelter + utilities + healthcare + education + personal services (childcare)
    B broad commitments  = A + transportation + personal insurance and pensions (includes Social Security)
    C necessities        = A + transportation + food (no payroll deductions)."""
    out = [["group", "year", "total_expenditures", "income_after_taxes", "food", "housing", "shelter", "utilities", "apparel",
            "transportation", "healthcare", "education", "entertainment", "personal_services", "insurance_pensions",
            "def_A_narrow", "def_B_broad", "def_C_necessities", "def_A_share_of_non_pension_spending",
            "spending_to_income_after_tax_pct", "food_at_home", "health_insurance"]]
    narrow = NARROW
    for g, code in (("all consumer units", "0101"), ("middle income quintile", "0104")):
        d = {k: ce(k, code) for k in ["TOTALEXP", "INCAFTTX"] + MID}
        fah, hi = (ce("FOODHOME"), ce("HLTHINSR")) if code == "0101" else ({}, {})
        for y in range(1984, 2026):
            t = d["TOTALEXP"][y]
            v = {k: d[k].get(y) for k in MID}

            def share(ks, denom=t):
                return None if any(v[k] is None for k in ks) else 100 * sum(v[k] for k in ks) / denom
            inc = d["INCAFTTX"].get(y)
            out.append([g, y, t, inc] +
                       [share([k]) for k in ("FOODTOTL", "HOUSING", "SHELTER", "UTILS", "APPAREL", "TRANS", "HEALTH", "EDUCATN", "ENTRTAIN", "HHPERSRV", "INSPENSN")] +
                       [share(narrow), share(narrow + ["TRANS", "INSPENSN"]), share(narrow + ["TRANS", "FOODTOTL"]),
                        None if v["PENSIONS"] is None else share(narrow, t - v["PENSIONS"]),
                        100 * t / inc if inc else None,
                        100 * fah[y] / t if y in fah else None, 100 * hi[y] / t if y in hi else None])
    return out


def ce_identity():
    """Largest dollar gap between the published components and the published totals, 1984-2024."""
    d = {k: ce(k) for k in MAJOR + ["TOTALEXP", "SHELTER", "HHOPER", "UTILS", "HKPGSUPP", "HHFURNSH"]}
    yrs = range(1984, 2025)
    a = max(abs(sum(d[k][y] for k in MAJOR) - d["TOTALEXP"][y]) for y in yrs)
    b = max(abs(sum(d[k][y] for k in ("SHELTER", "UTILS", "HHOPER", "HKPGSUPP", "HHFURNSH")) - d["HOUSING"][y]) for y in yrs)
    return a, b


def childcare_panel():
    """Each instrument is its own segment. Nothing is joined."""
    cpi, _ = deflators()
    out = [["segment", "instrument_and_population", "year", "value_nominal", "unit", "value_2025usd_cpiu", "basis_note", "break_note"]]
    for r in rows("SIPP_childcare_real2011"):
        y, v = int(r["year"]), float(r["avg_weekly_payment_const2011usd"])
        out.append(["C1", "SIPP before redesign: mean weekly payment, families with employed mothers that paid", y,
                    v * cpi[y] / cpi[2011], "USD per week", v * cpi[2025] / cpi[2011],
                    "printed in 2011 USD; nominal value derived", "series ends; SIPP redesigned" if y == 2011 else ""])
    for r in rows("SIPP_P7036_TableJ"):
        y, v = int(r["period"][-7:-3]), float(r["weekly_current_usd"])
        out.append(["C1b", "SIPP P70-36 Table J, same population, printed in current dollars", y, v, "USD per week",
                    v * cpi[2025] / cpi[y], "printed nominal; SE " + r["weekly_current_se"], ""])
    for r in rows("CENSUS_WP_sipp_redesign"):
        y, v = int(r["year"]), float(r["mean_weekly_2013usd"])
        sipp = r["survey"].startswith("SIPP")
        out.append([("C2" if y == 2011 else "C2r") if sipp else "C3", r["survey"] + ": mean weekly payment", y, v * cpi[y] / cpi[2013], "USD per week",
                    v * cpi[2025] / cpi[2013], "printed in 2013 USD", "questionnaire changed between the 2011 and 2013 SIPP rows" if sipp else ""])
    for code, lab in (("0605", "CE personal services, married couple, oldest child under 6 (mean, includes families paying nothing)"),
                      ("0706", "CE personal services, two or more people, two earners (mean, includes zero)"),
                      ("0104", "CE personal services, middle income quintile (mean, includes zero)")):
        for y, v in sorted(ce("HHPERSRV", code).items()):
            out.append(["C4-" + code, lab, y, v, "USD per year", v * cpi[2025] / cpi[y], "printed nominal", ""])
    mid = (cpi[2016] + cpi[2017]) / 2  # NHES 2001 and 2016 are printed in 2016-17 dollars
    for r in rows("NHES_center_care_hourly"):
        y, v = int(r["year"]), float(r["center"])
        nom = v * cpi[y] / mid if r["dollar_basis"].startswith("constant") else v
        out.append(["C5" if y < 2023 else "C6", "NHES: mean hourly center fee per child, payers only", y, nom, "USD per hour",
                    nom * cpi[2025] / cpi[y], "printed as " + r["dollar_basis"], "2023 is 2.6 times 2019; treated as a break" if y == 2023 else ""])
    for r in rows("NDCP_CENSUS_WP2025_11_prices"):
        v = float(r["center_2023usd"])
        out.append(["C7", "NDCP 2022 price survey, center, " + r["age_group"], 2022, None, "USD per year",
                    v * cpi[2025] / cpi[2023], "2022 prices printed in 2023 USD (source used a childcare CPI); market price, not spending", ""])
    return out


def health_panel():
    _, pce = deflators()
    hh, wk = ann("MEHOINUSA646N"), ann("LEU0252881500A")
    tot, ee = meps()
    ded = ann("MEPSIC_RF54", "deductible_family")
    ho, hi, te = ce("HEALTH"), ce("HLTHINSR"), ce("TOTALEXP")
    out = [["year", "family_premium_total", "worker_contribution", "worker_share_pct", "family_deductible", "total_real2025_pce",
            "worker_real2025_pce", "total_pct_hh_income", "worker_pct_hh_income", "worker_contribution_weeks_of_ft_pay",
            "ce_health_all_cu", "ce_health_pct_spending", "ce_noninsurance_health_real2025_pce"]]
    for y in range(1984, 2026):
        t, w = tot.get(y), ee.get(y)
        k = pce[2025] / pce[y]
        out.append([y, t, w, 100 * w / t if t else None, ded.get(y), t * k if t else None, w * k if w else None,
                    100 * t / hh[y] if t else None, 100 * w / hh[y] if w else None, w / wk[y] if w else None,
                    ho[y], 100 * ho[y] / te[y], (ho[y] - hi[y]) * k])
    return out


def education_panel():
    fam = ann("MEFAINUSA646N")
    pub, prv = tuition("public", "tuition_fees_current"), tuition("private", "tuition_fees_current")
    pubc, prvc = tuition("public", "tuition_fees_const2023_24"), tuition("private", "tuition_fees_const2023_24")
    ptc = tuition("public", "total_charges_current")
    cb = {int(r["academic_year"][:4]): r for r in rows("COLLEGEBOARD_CP9_CP10_net_price")}
    out = [["academic_year_start", "public4_list_tuition_nominal", "private4_list_tuition_nominal", "public4_list_const2023_24",
            "private4_list_const2023_24", "public4_list_pct_family_income", "private4_list_pct_family_income",
            "public4_tuition_room_board_pct_family_income", "public4_net_tuition_2025usd", "public4_net_tuition_housing_food_2025usd",
            "private4_net_tuition_2025usd", "private4_net_tuition_housing_food_2025usd"]]
    for y in sorted(set(pub) | set(cb)):
        c = cb.get(y, {})
        out.append([y, pub.get(y), prv.get(y), pubc.get(y), prvc.get(y), safe(lambda: 100 * pub[y] / fam[y]),
                    safe(lambda: 100 * prv[y] / fam[y]), safe(lambda: 100 * ptc[y] / fam[y]),
                    c.get("pub4_net_tf"), c.get("pub4_net_tfhf"), c.get("priv4_net_tf"), c.get("priv4_net_tfhf")])
    return out


def regional_panel():
    """State median gross rent times 12 over state median household income (all households). Census-year income is for the
    prior calendar year. The matched ACS median burden of renters is beside it, because the first ratio mixes renters
    with all households."""
    rent = {r["area"]: r for r in rows("CENSUS_decennial_gross_rent_unadj")}
    inc = {r["area"]: r for r in rows("CENSUS_S1_state_median_household_income")}
    acs = [(2019, {r["area"]: r for r in rows("ACS2019_state_rent_HIdatabook1408")}, {r["area"]: r for r in rows("ACS2019_state_income_ACSBR2003")}, "median_household_income_2019usd"),
           (2023, {r["area"]: r for r in rows("ACS2023_state_rent_HIdatabook1408")}, {r["area"]: r for r in rows("ACS2023_state_income_ACSBR023")}, "median_household_income_2023usd")]
    out = [["area", "year", "median_gross_rent_month", "median_household_income", "income_moe90", "rent_to_all_household_income_pct",
            "matched_median_renter_burden_pct"]]
    for a in inc:
        for y, col in ((1970, "y1969_cur"), (1980, "y1979_cur"), (1990, "y1989_cur"), (2000, "y1999")):
            m, i = float(rent[a][str(y)]), float(inc[a][col])
            out.append([a, y, m, i, None, 1200 * m / i, None])
        for y, r, i, c in acs:
            m, v = float(r[a]["median_gross_rent_usd"]), float(i[a][c])
            out.append([a, y, m, v, float(i[a]["moe90"]), 1200 * m / v, float(r[a]["median_rent_pct_income"])])
    return out


def regional_price_income():
    """California and Ohio: repeat-transaction index over state median household income, 1984 = 100."""
    out = [["year", "ca_income", "oh_income", "ca_hpi", "oh_hpi", "ca_hpi_to_income_1984_100", "oh_hpi_to_income_1984_100", "ca_rpp", "oh_rpp"]]
    ci, oi, ch, oh = ann("MEHOINUSCAA646N"), ann("MEHOINUSOHA646N"), qavg("CASTHPI"), qavg("OHSTHPI")
    cr, orr = ann("CARPPALL"), ann("OHRPPALL")
    for y in range(1984, 2026):
        out.append([y, ci[y], oi[y], ch[y], oh[y], 100 * ch[y] / ci[y] / (ch[1984] / ci[1984]),
                    100 * oh[y] / oi[y] / (oh[1984] / oi[1984]), cr.get(y), orr.get(y)])
    return out


# ---------------------------------------------------------------- matched stress test

TEST_YEARS = (1985, 1990, 2000, 2019, 2024)
CARE_HOURS = 45 * 50  # one child, full-time, for the high childcare case


def model_inputs():
    """Same basket, same-year sources. Flag 'D' marks a value moved a short distance with the matching CPI component."""
    fah = {r["month"]: float(r["value"]) for r in rows("CUUR0000SAF11_selected_months")}
    dec90 = [r for r in rows("USDA_food_plans_statab1996_760") if r["month"] == "1990-12" and r["children"] == "1-2 and 3-5"][0]
    fp = {r["month"]: r for r in rows("USDA_food_plans_family4") if r["children"] in ("2 and 3-5", "2-3 and 4-5")}
    food = {}
    for plan, wcol, mcol in (("low", "lowcost_weekly", "lowcost_monthly"), ("mod", "moderate_weekly", "moderate_monthly")):
        d = float(dec90[wcol]) * 52 / 12
        food[plan] = {1985: (d * fah["1985-06"] / fah["1990-12"], "D"), 1990: (d, ""), 2000: (float(fp["2000-02"][mcol]), ""),
                      2019: (float(fp["2019-03"][mcol]), ""), 2024: (float(fp["2025-04"][mcol]) * fah["2024-07"] / fah["2025-04"], "D")}
    dec = {r["area"]: r for r in rows("CENSUS_decennial_gross_rent_unadj")}
    r19 = {r["area"]: float(r["median_gross_rent_usd"]) for r in rows("ACS2019_state_rent_HIdatabook1408")}
    r23 = {r["area"]: float(r["median_gross_rent_usd"]) for r in rows("ACS2023_state_rent_HIdatabook1408")}
    us24 = [float(r["value"]) for r in rows("ACS_US_annual_text_values") if r["year"] == "2024" and r["measure"] == "median gross rent"][0]
    rc = ann("CUUR0000SEHA_JUL")

    def rent(area):
        d = {1985: (float(dec[area]["1990"]) * rc[1985] / rc[1990], "D"), 1990: (float(dec[area]["1990"]), ""),
             2000: (float(dec[area]["2000"]), ""), 2019: (r19[area], "")}
        d[2024] = (us24, "") if area == "United States" else (r23[area] * us24 / r23["United States"], "D")
        return d
    bts, aaa = ann("BTS_NTS_3_17_auto_costs", "total_per_15000mi_usd"), ann("AAA_driving_costs", "total_annual_usd")
    cpi, seeb = ann("MINNFED_CPIU"), ann("CUUR0000SEEB_JUL")
    nh = {int(r["year"]): float(r["center"]) for r in rows("NHES_center_care_hourly")}
    old = {int(r["year"]): float(r["value_usd"]) for r in rows("HOFFERTH_NCCS_childcare_reported")
           if r["measure"].startswith(("center average hourly", "center hourly fee urban"))}
    center = {1985: old[1985], 1990: old[1990],
              2000: nh[2001] * cpi[2000] / ((cpi[2016] + cpi[2017]) / 2), 2019: nh[2019], 2024: nh[2019] * seeb[2024] / seeb[2019]}
    return {"food": food, "rent": {"base": rent("United States"), "low": rent("Mississippi"), "high": rent("California")},
            "car": {y: bts.get(y, aaa.get(y)) for y in TEST_YEARS}, "center": {y: v * CARE_HOURS for y, v in center.items()},
            "health": ce("HEALTH", "0605"), "apparel": ce("APPAREL", "0605"), "care_mean": ce("HHPERSRV", "0605"),
            "trans_obs": ce("TRANS", "0605"), "total_obs": ce("TOTALEXP", "0605"), "income_obs": ce("INCBEFTX", "0605"),
            "housing_obs": ce("HOUSING", "0605"), "food_obs": ce("FOODTOTL", "0605"),
            "wk": ann("LEU0252881500A"), "men": ann("LEU0252881800A"), "women": ann("LEU0252882700A")}


def basket(x, y, case, two_earners):
    """Annual cost of the stated basket. Childcare is bought only when both adults work."""
    food = x["food"]["mod" if case == "high" else "low"][y][0] * 12
    care = {"base": x["care_mean"][y], "low": 0.0, "high": x["center"][y]}[case] if two_earners else 0.0
    return {"rent": x["rent"][case][y][0] * 12, "food": food, "transport": x["trans_obs"][y] if case == "high" else x["car"][y],
            "health": x["health"][y], "clothing": x["apparel"][y], "childcare": care}


def stress_rows():
    x, params = model_inputs(), tax_params()
    out = [["year", "case", "earners", "earnings_basis", "gross_earnings", "income_tax_net_of_credits", "payroll_tax", "after_tax",
            "rent", "food", "transport", "health", "clothing", "childcare", "basket_total", "margin", "margin_pct_after_tax",
            "basket_weeks_of_median_ft_pay", "margin_3_months_without_one_job", "margin_12_months_without_second_job_no_childcare"]]
    for y in TEST_YEARS:
        for case in ("low", "base", "high"):
            for basis, a, b2 in (("all", x["wk"][y] * 52, x["wk"][y] * 52), ("man+woman", x["men"][y] * 52, x["women"][y] * 52)):
                if basis != "all" and case != "base":
                    continue
                for n in (1, 2):
                    e2 = b2 if n == 2 else 0.0
                    b = basket(x, y, case, n == 2)
                    tot = sum(b.values())
                    inc, fica = federal_tax(y, a, e2, b["childcare"], params)
                    net = a + e2 - inc - fica
                    l1, l2 = (a, e2 * 0.75) if n == 2 else (a * 0.75, 0.0)
                    i3, f3 = federal_tax(y, l1, l2, b["childcare"], params)
                    m12 = None
                    if n == 2:
                        i12, f12 = federal_tax(y, a, 0.0, 0.0, params)
                        m12 = a - i12 - f12 - (tot - b["childcare"])
                    out.append([y, case, n, basis, a + e2, inc, fica, net] + list(b.values()) +
                               [tot, net - tot, 100 * (net - tot) / net, tot / x["wk"][y], l1 + l2 - i3 - f3 - tot, m12])
    return out


def stress_validation():
    """Compare the basket with what the same kind of family actually spent (CE, married couple, oldest child under 6),
    and rerun the margin with two alternative budgets: that observed spending, and owning instead of renting."""
    x, params = model_inputs(), tax_params()
    new, rate = qavg("MSPUS"), mortgage_rates()
    out = [["year", "basket_two_earner", "ce_total_spending", "basket_pct_of_ce_spending", "ce_housing", "basket_rent", "ce_food_all",
            "basket_food_at_home", "ce_transport", "basket_one_car", "ce_income_before_taxes", "two_median_earners_gross",
            "ce_spending_pct_ce_income", "observed_budget_margin_two_earners", "observed_budget_margin_one_earner_no_childcare",
            "owner_payment_new_home_annual", "owner_budget_margin_two_earners", "owner_budget_margin_one_earner",
            "margin_two_earners_middle_quintile_health_clothing", "margin_one_earner_middle_quintile_health_clothing",
            "one_earner_basket_pct_gross", "two_earner_basket_pct_gross"]]
    mh, ma = ce("HEALTH", "0104"), ce("APPAREL", "0104")
    for y in TEST_YEARS:
        b = basket(x, y, "base", True)
        t, e = sum(b.values()), x["wk"][y] * 52
        i2, f2 = federal_tax(y, e, e, b["childcare"], params)
        i1, f1 = federal_tax(y, e, 0.0, 0.0, params)
        n2, n1 = 2 * e - i2 - f2, e - i1 - f1
        # CE spending includes Social Security and pension contributions; payroll tax is already out of after-tax pay,
        # so the modelled payroll tax is added back once to avoid counting it twice.
        obs = x["total_obs"][y]
        own = 12 * payment(0.8 * new[y], rate[y])
        out.append([y, t, obs, 100 * t / obs, x["housing_obs"][y], b["rent"], x["food_obs"][y], b["food"], x["trans_obs"][y],
                    b["transport"], x["income_obs"][y], 2 * e, 100 * obs / x["income_obs"][y], n2 + f2 - obs,
                    n1 + f1 - (obs - x["care_mean"][y]), own, n2 - (t - b["rent"] + own), n1 - (t - b["childcare"] - b["rent"] + own),
                    n2 - (t - b["health"] - b["clothing"] + mh[y] + ma[y]),
                    n1 - (t - b["childcare"] - b["health"] - b["clothing"] + mh[y] + ma[y]),
                    100 * (t - b["childcare"]) / e, 100 * t / (2 * e)])
    return out


# ---------------------------------------------------------------- resilience, types, peers, uncertainty


def resilience_panel():
    cpi, _ = deflators()
    sav, tds, mds = ann("A072RC1A156NBEA"), qavg("TDSP"), qavg("MDSP")
    cash, ok = ann("SHED_by_year", "cash_400_pct"), ann("SHED_by_year", "doing_okay_pct")
    pir = {int(r["year"]): float(r["median_debtors_all"]) for r in rows("SCF_debt_payment_ratio_1989_1998")}
    s25 = {r["measure"]: r for r in rows("SCF_2025_bulletin")}
    te, ia, loans = ce("TOTALEXP", "0104"), ce("INCAFTTX", "0104"), ann("SLOAS_Q4")

    def g(k, y):
        return float(s25[k][str(y)]) if str(y) in s25[k] else None
    out = [["year", "saving_rate_pct", "debt_service_pct_dpi", "mortgage_service_pct_dpi", "shed_400_cash_pct", "value_of_400_in_2013usd",
            "shed_doing_okay_pct", "scf_median_payment_to_income_debtors", "scf_share_over_40", "scf_late_60_days",
            "ce_spending_pct_after_tax_income_middle_quintile", "student_loans_outstanding_q4_musd"]]
    for y in range(1947, 2026):
        out.append([y, sav[y], tds.get(y), mds.get(y), cash.get(y), 400 * cpi[2013] / cpi[y] if y >= 2013 else None, ok.get(y),
                    pir.get(y) or g("median_payment_to_income_debtors", y), g("share_pir_over_40", y), g("late_60_days", y),
                    100 * te[y] / ia[y] if y in ia else None, loans.get(y)])
    return out


def household_types():
    """CE units of two or more people with one earner and with two earners."""
    _, pce = deflators()
    i1, s1, a1 = ce("INCBEFTX", "0705"), ce("TOTALEXP", "0705"), ce("INCAFTTX", "0705")
    s2, a2, h1, h2 = ce("TOTALEXP", "0706"), ce("INCAFTTX", "0706"), ce("HOUSING", "0705"), ce("HOUSING", "0706")
    size = ann("CXU980010LB0101M")
    out = [["year", "one_earner_income_before_tax", "one_earner_spending", "one_earner_after_tax", "two_earner_spending", "two_earner_after_tax",
            "one_earner_spending_pct_after_tax", "two_earner_spending_pct_after_tax", "two_to_one_earner_after_tax_ratio",
            "one_earner_after_tax_real2025_pce", "two_earner_after_tax_real2025_pce", "one_earner_housing_pct_spending", "two_earner_housing_pct_spending",
            "people_per_consumer_unit_all"]]
    for y in range(1984, 2026):
        k = pce[2025] / pce[y]
        out.append([y, i1[y], s1[y], a1.get(y), s2[y], a2.get(y), safe(lambda: 100 * s1[y] / a1[y]), safe(lambda: 100 * s2[y] / a2[y]),
                    safe(lambda: a2[y] / a1[y]), safe(lambda: a1[y] * k), safe(lambda: a2[y] * k),
                    safe(lambda: 100 * h1[y] / s1[y]), 100 * h2[y] / s2[y], size.get(y)])
    return out


def peers_panel():
    cs = ("USA", "CAN", "FRA", "DEU", "JPN", "GBR")
    d = {c: ann("BIS_real_house_price_%s_Q1" % c) for c in cs}
    out = [["year"] + [c + "_1985_100" for c in cs] + [c + "_2000_100" for c in cs]]
    for y in range(1970, 2027):
        out.append([y] + [100 * d[c][y] / d[c][1985] for c in cs] + [100 * d[c][y] / d[c][2000] for c in cs])
    return out


def uncertainty_panel():
    p = {(int(r["year"]), r["series_note"] != ""): (float(r["median_income_2024usd"]), float(r["moe90_usd"])) for r in rows("CENSUS_P60286_A2_median_household")}
    out = [["item", "estimate", "margin_90", "unit", "note"]]

    def chg(a, b, lab, ra=False, rb=False):
        (x, m), (z, n) = p[(a, ra)], p[(b, rb)]
        d, e = z - x, diff_moe(m, n)
        out.append([lab, d, e, "2024 USD", ("" if abs(d) > e else "not ") + "significant at 90%"])
    chg(1984, 2024, "real median household income, 1984 to 2024")
    chg(1973, 1993, "real median household income, 1973 to 1993")
    chg(1999, 2014, "real median household income, 1999 to 2014")
    chg(2007, 2016, "real median household income, 2007 to 2016")
    chg(2019, 2024, "real median household income, 2019 to 2024")
    chg(2013, 2013, "2013 questionnaire change (new minus old, same year)", False, True)
    chg(2017, 2017, "2017 processing change (new minus old, same year)", False, True)
    gain, q = out[1][1], [r for r in out if r[0].startswith("2013 quest")][0]
    out.append(["2013 questionnaire change as a share of the 1984 to 2024 gain", 100 * q[1] / gain, 100 * q[2] / gain, "percent", "gain taken as fixed; the 2013 jump need not have stayed the same size later"])
    for r in rows("NHES_center_care_hourly"):
        out.append(["NHES center fee " + r["year"], float(r["center"]), 1.645 * float(r["center_se"]), r["dollar_basis"], "1.645 x published SE"])
    for r in rows("SIPP_P7036_TableJ"):
        out.append(["SIPP weekly payment " + r["period"], float(r["weekly_current_usd"]), 1.645 * float(r["weekly_current_se"]), "USD per week, nominal", "1.645 x published SE"])
    for r in rows("MEPSIC_family_1996_2006"):
        out.append(["MEPS-IC worker family contribution " + r["year"], float(r["ee_family"]), 1.645 * float(r["ee_family_se"]), "USD per year", "1.645 x published SE"])
    for r in rows("NCES_D23_331_95_bachelors_debt"):
        out.append(["bachelor's cumulative debt " + r["academic_year"], float(r["avg_cumulative_current_usd"]), 1.645 * float(r["avg_se"]), "USD, current, borrowers only", "1.645 x published SE"])
    sh = ce_shares()
    for g in ("all consumer units", "middle income quintile"):
        for col in ("housing", "food", "healthcare", "transportation", "def_A_narrow", "def_B_broad"):
            k = sh[0].index(col)
            s = [r[k] for r in sh[1:] if r[0] == g and r[k] is not None]
            d2 = [s[i + 1] - 2 * s[i] + s[i - 1] for i in range(1, len(s) - 1)]
            sd = statistics.pstdev(d2) / 6 ** 0.5
            out.append(["CE share change, %s, %s" % (g, col), s[-1] - s[0], 1.645 * sd * 2 ** 0.5, "percentage points, first to last year",
                        "margin from year-to-year wobble (second differences), not a published SE"])
    er = {(r[0], r[1]): r for r in ce_share_errors()[1:]}
    for lab in ("food", "housing", "clothing", "transport", "healthcare", "A narrow"):
        a, b = er[2012, lab], er[2022, lab]
        out.append(["CE share change 2012 to 2022, middle income quintile, " + lab, b[2] - a[2], diff_moe(a[3], b[3]), "percentage points",
                    "from published BLS standard errors; %.2f if the parts move together" % diff_moe(a[4], b[4])])
    return out


# ---------------------------------------------------------------- output


def fmt(v):
    if v is None or v == "":
        return ""
    if isinstance(v, float):
        s = "%.4f" % v
        return s.rstrip("0").rstrip(".")
    return str(v)


def to_csv(table):
    s = io.StringIO()
    csv.writer(s, lineterminator="\n").writerows([[fmt(c) for c in r] for r in table])
    return s.getvalue()


PANELS = {
    "income_panel": income_panel, "housing_panel": housing_panel, "cost_vs_income": cost_vs_income, "ce_shares": ce_shares,
    "cost_vs_middle_income": cost_vs_middle_income, "income_start_years": income_start_years, "ce_share_errors": ce_share_errors,
    "childcare_segments": childcare_panel, "health_panel": health_panel, "education_panel": education_panel,
    "regional_rent_income": regional_panel, "regional_price_income": regional_price_income, "stress_test": stress_rows,
    "stress_test_vs_observed": stress_validation, "resilience_panel": resilience_panel, "household_types": household_types,
    "peers_real_house_prices": peers_panel, "uncertainty": uncertainty_panel,
}
_cache = {}


def panel(p):
    if p not in _cache:
        _cache[p] = PANELS[p]()
    return _cache[p]


def table(p, **where):
    """Rows of a processed panel as dicts, filtered."""
    t = panel(p)
    out = [dict(zip(t[0], r)) for r in t[1:]]
    return [r for r in out if all(r[k] == v for k, v in where.items())]


def one(p, **where):
    r = table(p, **where)
    if len(r) != 1:
        raise ValueError("%s %s matched %d rows" % (p, where, len(r)))
    return r[0]


def check_raw():
    errs = []
    with open(os.path.join(RAW, "manifest.csv"), newline="") as f:
        man = list(csv.DictReader(f))
    listed = {m["file"] for m in man}
    present = {f for f in os.listdir(RAW) if f.endswith(".csv")} - {"manifest.csv", "verification.csv"}
    errs += ["manifest and folder disagree on " + f for f in sorted(present ^ listed)]
    for m in man:
        if m["file"] not in present:
            continue
        with open(os.path.join(RAW, m["file"]), "rb") as f:
            b = f.read()
        if hashlib.sha256(b).hexdigest() != m["sha256"]:
            errs.append("hash differs: " + m["file"])
        if len(list(csv.reader(b.decode().splitlines()))) - 1 != int(m["data_rows"]):
            errs.append("row count differs: " + m["file"])
    with open(os.path.join(RAW, "verification.csv"), newline="") as f:
        ver = {v["file"] for v in csv.DictReader(f)}
    errs += ["no second check logged for " + f for f in sorted(present - ver)]
    return errs, len(man)


def outputs():
    import report  # same folder: text exhibits, findings register and charts
    o = {os.path.join("data", "processed", k + ".csv"): to_csv(panel(k)) for k in PANELS}
    o["exhibits.md"] = report.exhibits()
    o["findings.md"] = report.findings_md()
    for name, svg in report.charts().items():
        o[os.path.join("exhibits", name)] = svg
    return o


def main(argv):
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    sys.modules.setdefault("reproduce", sys.modules[__name__])
    errs, n = check_raw()
    out = outputs()
    if "--write" in argv:
        for p, s in out.items():
            os.makedirs(os.path.dirname(os.path.join(HERE, p)), exist_ok=True)
            with open(os.path.join(HERE, p), "w") as f:
                f.write(s)
        print("wrote %d files" % len(out))
    elif "--check" in argv:
        for p, s in out.items():
            try:
                with open(os.path.join(HERE, p)) as f:
                    if f.read() != s:
                        errs.append("output differs: " + p)
            except FileNotFoundError:
                errs.append("missing output " + p)
        extra = set(os.listdir(PROC)) - {os.path.basename(p) for p in out if "processed" in p}
        errs += ["unexpected processed file " + f for f in sorted(extra)]
        if not errs:
            print("OK: %d raw files match their hashes and row counts; %d outputs rebuilt identically" % (n, len(out)))
    else:
        print(out["exhibits.md"])
    if errs:
        print("\n".join("FAIL " + e for e in errs), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
