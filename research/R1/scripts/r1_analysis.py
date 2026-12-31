#!/usr/bin/env python3
"""R1 evidence pack: rebuild and check everything offline (Python standard library only).

  python3 r1_analysis.py --build            rebuild data/processed and exhibits from data/raw
  python3 r1_analysis.py --check            fail if hashes, row counts, checks or outputs differ
  python3 r1_analysis.py --offline --out D  same as --check, and also writes a fresh copy to D
  python3 r1_analysis.py --rehash           rewrite manifest hashes after a logged capture fix

All results are descriptive. A fitted break year is a statistical summary, not a cause.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import math
import random
import sys
import tempfile
from operator import mul
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
RAW = HERE / "data/raw"
PROC = HERE / "data/processed"
EXH = HERE / "exhibits"
OLD = EXH / "superseded-2026-10-24"
SEED = 20261231
REPS = 1999
ENDS = (2019, 2024, 2025)
LAST_START = 2010


# ---------------------------------------------------------------- input/output
def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def csv_text(fields, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(fields)
    for r in rows:
        w.writerow([fmt(r.get(k, "")) for k in fields])
    return buf.getvalue()


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, float):
        s = "%.4f" % v
        return "0.0000" if s == "-0.0000" else s
    return str(v)


def num(text):
    """Missing ('.' or empty) stays missing. Anything else must be finite."""
    if text in (".", ""):
        return None
    v = float(text)
    if not math.isfinite(v):
        raise ValueError("not finite: " + text)
    return v


def column(name, col=None):
    rows = read_csv(RAW / name)
    key = list(rows[0])[0]
    col = col or list(rows[0])[1]
    return {r[key]: num(r[col]) for r in rows}


def annual_mean(series, per_year):
    """Mean over a year only if every quarter or month is present (no interpolation)."""
    groups = {}
    for k, v in series.items():
        groups.setdefault(int(k[:4]), []).append(v)
    return {y: sum(v) / per_year for y, v in groups.items()
            if len(v) == per_year and all(x is not None for x in v)}


def by_year(series):
    return {int(k): v for k, v in series.items() if v is not None}


# ---------------------------------------------------------------- series
def load():
    q = {s: annual_mean(column("fred_%s.csv" % s), 4) for s in
         ("OPHNFB", "COMPNFB", "COMPRNFB", "IPDNBS", "HCOMPBS", "RCPHBS", "ULCBS", "ULCNFB",
          "PRS85006173")}
    a = {s: by_year(column("fred_%s.csv" % s)) for s in
         ("GDPA", "GDPCA", "A362RC1A027NBEA", "A362RX1A020NBEA", "B4701C0A222NBEA",
          "A033RC1A027NBEA", "A034RC1A027NBEA", "A038RC1A027NBEA", "DPCERG3A086NBEA", "MFPNFBS")}
    epi = "epi_productivity_pay_quarterly.csv"
    ccpi = by_year(column("census_p60-289_ccpiu_annual.csv"))
    med = by_year(column("epi_real_hourly_wage_percentiles.csv", "p50_cum_pct"))
    share = {y: a["A034RC1A027NBEA"][y] / a["A033RC1A027NBEA"][y] for y in a["A033RC1A027NBEA"]}
    cps = "fred_cps_median_weekly.csv"
    prod = {
        "nfb_gross": q["OPHNFB"],
        "business_gross": {y: 100 * q["HCOMPBS"][y] / q["ULCBS"][y] for y in q["HCOMPBS"]},
        "total_econ_net_epi": annual_mean(column(epi, "net_productivity_1948q1_100"), 4),
        "gdp_per_employee_hour": {y: 1000 * a["GDPCA"][y] / h
                                  for y, h in a["B4701C0A222NBEA"].items()},
        "ndp_per_employee_hour": {y: 1000 * a["A362RX1A020NBEA"][y] / h
                                  for y, h in a["B4701C0A222NBEA"].items()},
        "tfp_private_nfb": a["MFPNFBS"],
    }
    nominal = {
        "mean_comp_nfb": q["COMPNFB"],
        "mean_wage_nfb_approx": {y: v * share[y] for y, v in q["COMPNFB"].items()},
        "prod_nonsup_wage": annual_mean(column("fred_AHETPI.csv"), 12),
        "median_hourly_wage_epi": {y: (1 + v / 100) * ccpi[y] for y, v in med.items()},
        "median_weekly_ft_cps": by_year(column(cps, "all_nominal_LEU0252881500A")),
        "mean_comp_all_employees": {y: 1e6 * a["A033RC1A027NBEA"][y] / h / 1000
                                    for y, h in a["B4701C0A222NBEA"].items()},
        "ssa_mean_annual": by_year(column("ssa_net_compensation.csv", "average_net_compensation")),
        "ssa_median_annual": by_year(column("ssa_net_compensation.csv", "median_net_compensation")),
    }
    defl = {
        "bls_consumer": {y: 100 * q["COMPNFB"][y] / q["COMPRNFB"][y] for y in q["COMPNFB"]},
        "cpi_u": annual_mean(column("fred_CPIAUCSL.csv"), 12),
        "c_cpi_u_ext": ccpi,
        "pce": a["DPCERG3A086NBEA"],
        "nfb_output": q["IPDNBS"],
        "ndp_implicit": {y: 100 * a["A362RC1A027NBEA"][y] / v
                         for y, v in a["A362RX1A020NBEA"].items()},
    }
    real_only = {
        "typical_comp_epi": annual_mean(column(epi, "typical_worker_compensation_1948q1_100"), 4),
        "median_weekly_men_cps": by_year(column(cps, "men_real_LEU0252881900A")),
        "median_weekly_women_cps": by_year(column(cps, "women_real_LEU0252882800A")),
        "mean_comp_business": q["RCPHBS"],
    }
    # Census medians of full-time, year-round workers. Two tables are used as printed. The third
    # is turned back into each year's own dollars with the Census index it was built on, so that
    # other price indexes can be applied. Own-year figures for 2023 to 2025 come from later reports.
    own = "census_ftyr_own_year_dollars_2022_2025.csv"
    for sex in ("men", "women"):
        c = sex + "_median_"
        real_only["census_ft_%s_2013usd" % sex] = by_year(column("census_p60-249_tableA4_ftyr.csv", c + "2013usd"))
        real_only["census_ft_%s_2021usd" % sex] = by_year(column("census_slides_2022_ftyr_2021usd.csv", c + "2021usd"))
        x = by_year(column("census_slides_2023_ftyr_2022usd.csv", c + "2022usd"))
        nominal["census_ft_" + sex] = {y: v * ccpi[y] / ccpi[2022] for y, v in x.items()}
        late = by_year(column(own, sex + "_median"))
        nominal["census_ft_%s_joined" % sex] = {**nominal["census_ft_" + sex], **late}
    return {"q": q, "a": a, "prod": prod, "nominal": nominal, "defl": defl,
            "real_only": real_only, "wage_share": share}


def real(d, pay, deflator):
    if deflator == "as_published":
        return d["real_only"][pay]
    n, p = d["nominal"][pay], d["defl"][deflator]
    return {y: 100 * n[y] / p[y] for y in n if y in p}


# ---------------------------------------------------------------- growth grid
def growth(x, s, e):
    return 100 * (x[e] / x[s] - 1)


def log_rate(x, s, e):
    """Average log growth, percent per year."""
    return 100 * math.log(x[e] / x[s]) / (e - s)


NFB_DEFL = ("bls_consumer", "cpi_u", "c_cpi_u_ext", "pce", "nfb_output")
GRID = [("nfb_gross", p, k) for p in ("mean_comp_nfb", "mean_wage_nfb_approx", "prod_nonsup_wage",
                                     "median_hourly_wage_epi", "median_weekly_ft_cps")
        for k in NFB_DEFL]
GRID += [("nfb_gross", "typical_comp_epi", "as_published"),
         ("nfb_gross", "median_weekly_men_cps", "as_published"),
         ("nfb_gross", "median_weekly_women_cps", "as_published"),
         ("business_gross", "mean_comp_business", "as_published"),
         ("total_econ_net_epi", "typical_comp_epi", "as_published"),
         # EPI deflates its productivity by a spliced CPI, so only that index matches it
         ("total_econ_net_epi", "mean_comp_nfb", "c_cpi_u_ext"),
         ("total_econ_net_epi", "median_hourly_wage_epi", "c_cpi_u_ext"),
         ("gdp_per_employee_hour", "mean_comp_all_employees", "pce"),
         ("ndp_per_employee_hour", "mean_comp_all_employees", "bls_consumer"),
         ("ndp_per_employee_hour", "mean_comp_all_employees", "pce"),
         ("ndp_per_employee_hour", "mean_comp_all_employees", "ndp_implicit"),
         ("nfb_gross", "ssa_median_annual", "pce"),
         ("nfb_gross", "ssa_mean_annual", "pce")]
GRID += [("nfb_gross", "census_ft_%s%s" % (sex, tail), k) for sex in ("men", "women")
         for tail, ks in (("_2013usd", ("as_published",)), ("_2021usd", ("as_published",)),
                          ("", ("c_cpi_u_ext", "pce", "nfb_output")),
                          ("_joined", ("bls_consumer", "c_cpi_u_ext", "pce", "nfb_output")))
         for k in ks]


def end_years(prod, pay):
    if "employee_hour" in prod:     # NIPA employee hours stop in 2022
        return (2019, 2022)
    if pay.startswith("census_ft"):
        return {"2013usd": (2013,), "2021usd": (2013, 2019, 2021),
                "joined": (2024, 2025)}.get(pay.split("_")[-1], (2013, 2019, 2022))
    return ENDS


def grid_rows(d):
    out = []
    for prod, pay, k in GRID:
        P, W = d["prod"][prod], real(d, pay, k)
        for e in end_years(prod, pay):
            for s in range(1947, LAST_START + 1):
                if not all(y in x for y in (s, e) for x in (P, W)):
                    continue
                gp, gw = growth(P, s, e), growth(W, s, e)
                lp, lw = log_rate(P, s, e), log_rate(W, s, e)
                out.append({"productivity": prod, "pay": pay, "deflator": k, "start": s, "end": e,
                            "productivity_growth_pct": gp, "pay_growth_pct": gw,
                            "gap_cumulative_pp": gp - gw, "productivity_log_pct_pa": lp,
                            "pay_log_pct_pa": lw, "gap_log_pp_pa": lp - lw})
    return out


GRID_F = ("productivity", "pay", "deflator", "start", "end", "productivity_growth_pct",
          "pay_growth_pct", "gap_cumulative_pp", "productivity_log_pct_pa", "pay_log_pct_pa",
          "gap_log_pp_pa")


def grid_summary(rows):
    out = []
    keys = []
    for r in rows:
        k = (r["productivity"], r["pay"], r["deflator"], r["end"])
        if k not in keys:
            keys.append(k)
    for k in keys:
        rs = [r for r in rows if (r["productivity"], r["pay"], r["deflator"], r["end"]) == k]
        g = [(r["gap_log_pp_pa"], r["start"]) for r in rs]
        at = {r["start"]: r["gap_log_pp_pa"] for r in rs}
        lo, hi = min(g), max(g)
        out.append({"productivity": k[0], "pay": k[1], "deflator": k[2], "end": k[3],
                    "first_start": g[0][1], "n_starts": len(g),
                    "n_gap_positive": sum(x > 0 for x, _ in g),
                    "n_gap_over_0_25": sum(x > 0.25 for x, _ in g),
                    "min_gap": lo[0], "min_gap_start": lo[1],
                    "max_gap": hi[0], "max_gap_start": hi[1],
                    "gap_from_1947": at.get(1947), "gap_from_1973": at.get(1973),
                    "gap_from_1979": at.get(1979), "gap_from_2000": at.get(2000)})
    return out


SUM_F = ("productivity", "pay", "deflator", "end", "first_start", "n_starts", "n_gap_positive",
         "n_gap_over_0_25", "min_gap", "min_gap_start", "max_gap", "max_gap_start",
         "gap_from_1947", "gap_from_1973", "gap_from_1979", "gap_from_2000")


# ---------------------------------------------------------------- decomposition
def decompose(d, s, e, k):
    """Exact log identity, percentage points per year, start s to end e, consumer deflator k.

    gross productivity - median real hourly wage
      = depreciation + net labour share + price wedge + benefits + mean-to-median (residual)
    """
    q, a = d["q"], d["a"]
    n = e - s

    def g(f):
        return 100 * (math.log(f(e)) - math.log(f(s))) / n
    med = d["nominal"]["median_hourly_wage_epi"]
    D = d["defl"][k]
    total = g(lambda y: q["OPHNFB"][y]) - g(lambda y: med[y] / D[y])
    dep = g(lambda y: a["GDPA"][y] / a["A362RC1A027NBEA"][y])
    gross_ls = g(lambda y: q["OPHNFB"][y] * q["IPDNBS"][y] / q["COMPNFB"][y])
    price = g(lambda y: D[y] / q["IPDNBS"][y])
    ben = g(lambda y: 1 / d["wage_share"][y])
    mm = g(lambda y: q["COMPNFB"][y] * d["wage_share"][y] / med[y])
    row = {"start": s, "end": e, "deflator": k, "total_gap": total, "depreciation": dep,
           "labour_share_net_of_depreciation": gross_ls - dep, "price_wedge": price,
           "benefits": ben, "mean_to_median_and_mismatch": mm}
    sm, sd = d["nominal"]["ssa_mean_annual"], d["nominal"]["ssa_median_annual"]
    if all(y in sd for y in (s, e)):
        ineq = g(lambda y: sm[y] / sd[y])
        row["of_which_ssa_mean_median"] = ineq
        row["of_which_unexplained_mismatch"] = mm - ineq
    return row


DEC_F = ("start", "end", "deflator", "total_gap", "depreciation",
         "labour_share_net_of_depreciation", "price_wedge", "benefits",
         "mean_to_median_and_mismatch", "of_which_ssa_mean_median",
         "of_which_unexplained_mismatch")


def decomposition_rows(d):
    return [decompose(d, s, e, k) for k in ("bls_consumer", "pce", "c_cpi_u_ext")
            for e in ENDS for s in range(1979, LAST_START + 1)]


def mean_decomposition_rows(d):
    """Mean compensation only: gross gap = labour share + price wedge, all starts from 1947."""
    q = d["q"]
    out = []
    for k in ("bls_consumer", "pce"):
        D = d["defl"][k]
        for e in ENDS:
            for s in range(1947, LAST_START + 1):
                W = real(d, "mean_comp_nfb", k)
                X = {y: 100 * q["COMPNFB"][y] / q["IPDNBS"][y] for y in (s, e)}
                tot = log_rate(q["OPHNFB"], s, e) - log_rate(W, s, e)
                ls = log_rate(q["OPHNFB"], s, e) - log_rate(X, s, e)
                pw = log_rate(D, s, e) - log_rate(q["IPDNBS"], s, e)
                out.append({"start": s, "end": e, "deflator": k, "total_gap": tot,
                            "labour_share": ls, "price_wedge": pw,
                            "price_wedge_share_pct": 100 * pw / tot if abs(tot) > 0.1 else None})
    return out


MDEC_F = ("start", "end", "deflator", "total_gap", "labour_share", "price_wedge",
          "price_wedge_share_pct")


# ---------------------------------------------------------------- break tests
def dot(a, b):
    return sum(map(mul, a, b))


def demean(x):
    m = sum(x) / len(x)
    return [v - m for v in x]


def ar1(u):
    den = dot(u[:-1], u[:-1])
    r = dot(u[1:], u[:-1]) / den if den > 0 else 0.0
    return max(-0.95, min(0.99, r))


def ar1_draw(rho, inno, n, rng, burn=50):
    u, out = 0.0, []
    for i in range(n + burn):
        u = rho * u + inno[int(rng.random() * len(inno))]
        if i >= burn:
            out.append(u)
    return out


def trims(n, frac):
    return max(7, int(math.ceil(frac * n)))


def mean_shift_profile(x, h):
    """F statistic for one mean shift after observation i (1-based count of left segment)."""
    n = len(x)
    tot = sum(x)
    ss0 = dot(x, x) - tot * tot / n
    out, left = [], 0.0
    for i in range(1, n):
        left += x[i - 1]
        if h <= i <= n - h:
            gain = left * left / i + (tot - left) ** 2 / (n - i) - tot * tot / n
            ss1 = max(ss0 - gain, 1e-300)
            out.append((i, gain / (ss1 / (n - 2)), ss1))
    return out


def seg_ssr(x):
    c1, c2 = [0.0], [0.0]
    for v in x:
        c1.append(c1[-1] + v)
        c2.append(c2[-1] + v * v)
    return lambda i, j: c2[j] - c2[i] - (c1[j] - c1[i]) ** 2 / (j - i)


def best_mean_breaks(x, h, m):
    """Global least-squares partition with m breaks and segments of at least h."""
    f, n = seg_ssr(x), len(x)
    best = {(0, j): (f(0, j), ()) for j in range(h, n + 1)}
    for b in range(1, m + 1):
        for j in range((b + 1) * h, n + 1):
            best[(b, j)] = min((best[(b - 1, i)][0] + f(i, j), best[(b - 1, i)][1] + (i,))
                               for i in range(b * h, j - h + 1))
    return best[(m, n)]


def seq_second_f(x, h, i0):
    """Largest F from adding a second mean shift to a series already split after i0."""
    f, n = seg_ssr(x), len(x)
    ss1 = f(0, i0) + f(i0, n)
    best = 0.0
    for lo, hi in ((0, i0), (i0, n)):
        for i in range(lo + h, hi - h + 1):
            ss2 = ss1 - f(lo, hi) + f(lo, i) + f(i, hi)
            best = max(best, (ss1 - ss2) / (max(ss2, 1e-300) / (n - 3)))
    return best


def test_growth_break(years, x, frac, rng, reps=REPS):
    """Mean shift in annual growth. years[i] is the year of growth obs i. Break year k means the
    old regime ends in year k (k+1 is the first year of the new regime)."""
    n = len(x)
    h = trims(n, frac)
    prof = mean_shift_profile(x, h)
    k_of = lambda i: years[i - 1]
    i1, supf, ss1 = max(prof, key=lambda t: t[1])
    u0 = demean(x)
    rho = ar1(u0)
    inno = demean([b - rho * a for a, b in zip(u0, u0[1:])])
    fixed = {k_of(i): f for i, f, _ in prof}.get(1973)
    pos73 = next((j for j, t in enumerate(prof) if k_of(t[0]) == 1973), None)
    hit = hit73 = hitb = 0
    crit = []
    for _ in range(reps):
        p = mean_shift_profile(ar1_draw(rho, inno, n, rng), h)
        m = max(t[1] for t in p)
        crit.append(m)
        hit += m >= supf
        if pos73 is not None:
            hit73 += p[pos73][1] >= fixed
        bl = []
        while len(bl) < n:
            st = int(rng.random() * n)
            bl += [u0[(st + j) % n] for j in range(5)]
        hitb += max(t[1] for t in mean_shift_profile(bl[:n], h)) >= supf
    crit.sort()
    # one-break fit: residual autocorrelation, date sets, second break
    mL, mR = sum(x[:i1]) / i1, sum(x[i1:]) / (n - i1)
    fit = [mL] * i1 + [mR] * (n - i1)
    u1 = [a - b for a, b in zip(x, fit)]
    r1 = ar1(u1)
    inno1 = demean([b - r1 * a for a, b in zip(u1, u1[1:])])
    infl = max(1.0, (1 + r1) / (1 - r1))
    lr_set = [k_of(i) for i, _, ss in prof if n * (ss - ss1) / ss1 <= 7.35 * infl]
    f2 = seq_second_f(x, h, i1)
    dates, hit2 = [], 0
    for _ in range(reps):
        y = [a + b for a, b in zip(fit, ar1_draw(r1, inno1, n, rng))]
        p = mean_shift_profile(y, h)
        ib = max(p, key=lambda t: t[1])[0]
        dates.append(k_of(ib))
        hit2 += seq_second_f(y, h, ib) >= f2
    dates.sort()
    bic = {}
    for m in range(0, 4):
        if (m + 1) * h <= n:
            ss, cut = best_mean_breaks(x, h, m)
            bic[m] = (n * math.log(ss / n) + (2 * m + 1) * math.log(n), tuple(k_of(i) for i in cut))
    m_best = min(bic, key=lambda m: bic[m][0])
    rank = None
    if fixed is not None:
        rank = 1 + sum(f > fixed for _, f, _ in prof)
    res = {"n": n, "trim_obs": h, "first_candidate": k_of(prof[0][0]),
           "last_candidate": k_of(prof[-1][0]), "best_year": k_of(i1), "sup_f": supf,
           "crit_5pct": crit[int(0.95 * reps)], "p_ar1_bootstrap": (1 + hit) / (reps + 1),
           "p_block_bootstrap": (1 + hitb) / (reps + 1), "rho_null": rho,
           "mean_before": mL, "mean_after": mR,
           "date_set_lr_first": lr_set[0], "date_set_lr_last": lr_set[-1],
           "date_set_lr_count": len(lr_set), "date_boot_2_5": dates[int(0.025 * reps)],
           "date_boot_97_5": dates[int(0.975 * reps)],
           "f_1973": fixed, "rank_1973": rank, "n_candidates": len(prof),
           "in_lr_set_1973": "" if fixed is None else ("yes" if 1973 in lr_set else "no"),
           "p_1973_if_prechosen": None if fixed is None else (1 + hit73) / (reps + 1),
           "p_second_break": (1 + hit2) / (reps + 1), "bic_best_n_breaks": m_best,
           "bic_dates": " ".join(map(str, bic[m_best][1])),
           "bic_0": bic[0][0], "bic_1": bic[1][0],
           "bic_2": bic.get(2, (None,))[0], "bic_3": bic.get(3, (None,))[0]}
    return res, [(k_of(i), f) for i, f, _ in prof]


def hinge_basis(n, h):
    """Hinge regressors with constant and trend partialled out."""
    t = demean([float(i) for i in range(n)])
    tt = dot(t, t)
    out = []
    for c in range(h, n - h):
        v = demean([max(0.0, i - c) for i in range(n)])
        b = dot(v, t) / tt
        v = [a - b * z for a, z in zip(v, t)]
        s = math.sqrt(dot(v, v))
        out.append((c, [a / s for a in v]))
    return t, tt, out


def power_at(years, x, frac, crit, shift, rng, reps=499):
    """Share of simulated series, with a true shift of the given size (pp per year) after 1973
    (or mid-sample if 1973 is not in the sample), where the date-searching test passes 5%."""
    n = len(x)
    h = trims(n, frac)
    cut = years.index(1973) + 1 if 1973 in years[h - 1:n - h] else n // 2
    u = demean(x)
    rho = ar1(u)
    inno = demean([b - rho * a for a, b in zip(u, u[1:])])
    hit = 0
    for _ in range(reps):
        z = ar1_draw(rho, inno, n, rng)
        z = [v + (shift if i >= cut else 0.0) for i, v in enumerate(z)]
        hit += max(t[1] for t in mean_shift_profile(z, h)) >= crit
    return hit / reps


def test_hinge(years, y, frac, rng, reps=REPS):
    """Continuous change of slope in the log level. Break year k is the kink year."""
    n = len(y)
    h = trims(n, frac)
    t, tt, basis = hinge_basis(n, h)

    def resid(z):
        z = demean(z)
        b = dot(z, t) / tt
        return [a - b * c for a, c in zip(z, t)]

    def prof(r):
        ss0 = dot(r, r)
        out = []
        for c, v in basis:
            g = dot(v, r) ** 2
            out.append((c, g / (max(ss0 - g, 1e-300) / (n - 3))))
        return out
    r0 = resid(y)
    p = prof(r0)
    c1, supf = max(p, key=lambda z: z[1])
    rho = ar1(r0)
    inno = demean([b - rho * a for a, b in zip(r0, r0[1:])])
    hit, unit = 0, 0
    du = demean([b - a for a, b in zip(y, y[1:])])
    for _ in range(reps):
        hit += max(z[1] for z in prof(resid(ar1_draw(rho, inno, n, rng)))) >= supf
        w, walk = 0.0, [0.0]
        for _ in range(n - 1):
            w += du[int(rng.random() * (n - 1))]
            walk.append(w)
        unit += max(z[1] for z in prof(resid(walk))) >= supf
    return {"best_year": years[c1], "sup_f": supf, "rho_null": rho,
            "p_ar1_bootstrap": (1 + hit) / (reps + 1),
            "p_random_walk_null": (1 + unit) / (reps + 1),
            "f_1973": dict((years[c], f) for c, f in p).get(1973)}


def break_series(d):
    """name, kind, level (log, percent). kind: gap or component."""
    P = d["prod"]
    L = lambda x: {y: 100 * math.log(v) for y, v in x.items()}

    def gap(prod, pay, k):
        p, w = L(P[prod]), L(real(d, pay, k))
        return {y: p[y] - w[y] for y in p if y in w}
    return [
        ("gap: NFB productivity - mean comp, output price", gap("nfb_gross", "mean_comp_nfb", "nfb_output")),
        ("gap: NFB productivity - mean comp, PCE", gap("nfb_gross", "mean_comp_nfb", "pce")),
        ("gap: NFB productivity - mean comp, BLS consumer", gap("nfb_gross", "mean_comp_nfb", "bls_consumer")),
        ("gap: NFB productivity - mean comp, CPI-U", gap("nfb_gross", "mean_comp_nfb", "cpi_u")),
        ("gap: business productivity - mean comp, BLS consumer", gap("business_gross", "mean_comp_business", "as_published")),
        ("gap: net productivity - typical comp (EPI)", gap("total_econ_net_epi", "typical_comp_epi", "as_published")),
        ("gap: NFB productivity - prod/nonsup wage, BLS consumer", gap("nfb_gross", "prod_nonsup_wage", "bls_consumer")),
        ("gap: NFB productivity - prod/nonsup wage, PCE", gap("nfb_gross", "prod_nonsup_wage", "pce")),
        ("gap: NFB productivity - median hourly wage, C-CPI-U", gap("nfb_gross", "median_hourly_wage_epi", "c_cpi_u_ext")),
        ("gap: NFB productivity - median hourly wage, PCE", gap("nfb_gross", "median_hourly_wage_epi", "pce")),
        ("gap: NFB productivity - median weekly FT, BLS consumer", gap("nfb_gross", "median_weekly_ft_cps", "bls_consumer")),
        ("component: NFB productivity", L(P["nfb_gross"])),
        ("component: total factor productivity", L(P["tfp_private_nfb"])),
        ("component: mean comp, output price", L(real(d, "mean_comp_nfb", "nfb_output"))),
        ("component: mean comp, PCE", L(real(d, "mean_comp_nfb", "pce"))),
        ("component: mean comp, BLS consumer", L(real(d, "mean_comp_nfb", "bls_consumer"))),
        ("component: typical comp (EPI)", L(real(d, "typical_comp_epi", "as_published"))),
        ("component: prod/nonsup wage, PCE", L(real(d, "prod_nonsup_wage", "pce"))),
    ] + census_break_series(d, gap, L)


def census_break_series(d, gap, L):
    """Median full-time, year-round pay by sex, and mean pay and productivity over the same years."""
    out = []
    for sex in ("men", "women"):
        c = "census_ft_" + sex
        lab = "median FT %s" % sex
        for tail, k, txt in (("_2013usd", "as_published", "CPI-U-RS (P60-249)"),
                             ("_2021usd", "as_published", "CPI-U-RS (2021 table)"),
                             ("", "c_cpi_u_ext", "C-CPI-U"), ("", "pce", "PCE"),
                             ("", "nfb_output", "output price"),
                             ("_joined", "c_cpi_u_ext", "C-CPI-U, joined")):
            out.append(("gap: NFB productivity - %s, %s" % (lab, txt), gap("nfb_gross", c + tail, k)))
        for tail, k, txt in (("_2013usd", "as_published", "CPI-U-RS (P60-249)"),
                             ("", "c_cpi_u_ext", "C-CPI-U"), ("", "pce", "PCE")):
            out.append(("component: %s, %s" % (lab, txt), L(real(d, c + tail, k))))
    late = lambda x: {y: v for y, v in x.items() if y >= 1960}
    for k, txt in (("bls_consumer", "BLS consumer"), ("pce", "PCE")):
        out.append(("gap from 1960: NFB productivity - mean comp, " + txt,
                    late(gap("nfb_gross", "mean_comp_nfb", k))))
    out.append(("component from 1960: NFB productivity", late(L(d["prod"]["nfb_gross"]))))
    return out


MUL_TESTS = (  # test, null, p-value column, taken from
    ("growth shift", "AR(1) growth", "p_ar1_bootstrap", "growth"),
    ("slope change", "gap returns to trend", "p_ar1_bootstrap", "slope"),
    ("slope change", "gap wanders", "p_random_walk_null", "slope"))


def multiple_testing(gr, hi):
    """Holm and Benjamini-Hochberg adjustment for both break tests, over the main version of every
    series (10% trim, longest sample). Tests are strongly related, so Holm is cautious here."""
    out = []
    for test, null, col, src in MUL_TESTS:
        table = [r for r in gr if r["trim"] == "10%"] if src == "growth" else hi
        for fam in ("gap", "component"):
            rs, seen = [], set()
            for r in table:         # the longest sample comes first for every series
                if r["series"].startswith(fam) and r["series"] not in seen:
                    seen.add(r["series"])
                    rs.append(r)
            rs.sort(key=lambda r: r[col])
            n, worst, q = len(rs), 0.0, [0.0] * len(rs)
            low = 1.0
            for i in range(n - 1, -1, -1):
                low = min(low, rs[i][col] * n / (i + 1))
                q[i] = low
            for i, r in enumerate(rs):
                worst = max(worst, min(1.0, r[col] * (n - i)))
                out.append({"test": test, "null": null, "family": fam, "n_tests": n,
                            "series": r["series"], "sample": r["sample"], "best_year": r["best_year"],
                            "p_value": r[col], "p_holm": worst, "q_benjamini_hochberg": q[i]})
    return out


MUL_F = ("test", "null", "family", "n_tests", "series", "sample", "best_year", "p_value", "p_holm",
         "q_benjamini_hochberg")


BRK_F = ("series", "sample", "trim", "n", "trim_obs", "first_candidate", "last_candidate",
         "best_year", "sup_f", "crit_5pct", "p_ar1_bootstrap", "p_block_bootstrap", "rho_null",
         "mean_before", "mean_after", "date_set_lr_first", "date_set_lr_last",
         "date_set_lr_count", "date_boot_2_5", "date_boot_97_5", "f_1973", "rank_1973",
         "n_candidates", "in_lr_set_1973", "p_1973_if_prechosen", "p_second_break",
         "bic_best_n_breaks", "bic_dates", "bic_0", "bic_1", "bic_2", "bic_3", "power_shift_0_5pp",
         "power_shift_1pp")
HIN_F = ("series", "sample", "best_year", "sup_f", "rho_null", "p_ar1_bootstrap",
         "p_random_walk_null", "f_1973")
PRO_F = ("series", "candidate_year", "f_stat", "crit_5pct", "mean_growth_to_year",
         "mean_growth_after_year")


def break_tables(d, reps=REPS):
    gr, hi, pr = [], [], []
    for j, (name, lev) in enumerate(break_series(d)):
        for e, frac in ((2025, 0.10), (2019, 0.10), (2025, 0.15)):
            ys = [y for y in sorted(lev) if y <= e]
            if e == 2019 and (max(lev) <= e or "joined" in name):
                continue            # same sample as another row
            if ys != list(range(ys[0], ys[-1] + 1)):
                raise ValueError("gap in years: " + name)
            x = [lev[b] - lev[a] for a, b in zip(ys, ys[1:])]
            rng = random.Random("%d-%d-%d-%s" % (SEED, j, e, frac))
            r, p = test_growth_break(ys[1:], x, frac, rng, reps)
            tag = "%d-%d" % (ys[0], ys[-1])
            if frac == 0.10:
                for sh, c in ((0.5, "power_shift_0_5pp"), (1.0, "power_shift_1pp")):
                    r[c] = power_at(ys[1:], x, frac, r["crit_5pct"], sh, rng)
            r.update(series=name, sample=tag, trim="%d%%" % round(100 * frac))
            gr.append(r)
            if frac == 0.10 and e == 2025:
                pr += [{"series": name, "candidate_year": k, "f_stat": f,
                        "crit_5pct": r["crit_5pct"],
                        "mean_growth_to_year": (lev[k] - lev[ys[0]]) / (k - ys[0]),
                        "mean_growth_after_year": (lev[ys[-1]] - lev[k]) / (ys[-1] - k)}
                       for k, f in p]
            if frac == 0.10:
                hr = test_hinge(ys, [lev[y] for y in ys], frac, rng, reps)
                hr.update(series=name, sample=tag)
                hi.append(hr)
    return gr, hi, pr


# ---------------------------------------------------------------- co-movement
def ols_nw(x, y, lags):
    """y = a + b x. Newey-West standard error of b."""
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    dx = [v - mx for v in x]
    sxx = dot(dx, dx)
    b = dot(dx, y) / sxx
    a = my - b * mx
    e = [w - a - b * v for v, w in zip(x, y)]
    s = [u * v for u, v in zip(dx, e)]
    v = dot(s, s)
    for l in range(1, lags + 1):
        v += 2 * (1 - l / (lags + 1)) * dot(s[l:], s[:-l])
    se = math.sqrt(max(v, 0)) / sxx * math.sqrt(n / (n - 2))
    syy = dot(demean(y), demean(y))
    return a, b, se, 1 - dot(e, e) / syy


def comovement_rows(d):
    L = lambda x: {y: 100 * math.log(v) for y, v in x.items()}
    P = L(d["prod"]["nfb_gross"])
    N = L(d["prod"]["total_econ_net_epi"])
    specs = [("nfb_gross", P, p, k) for p, k in (
        ("mean_comp_nfb", "bls_consumer"), ("mean_comp_nfb", "pce"), ("mean_comp_nfb", "nfb_output"),
        ("prod_nonsup_wage", "bls_consumer"), ("prod_nonsup_wage", "pce"),
        ("median_hourly_wage_epi", "c_cpi_u_ext"), ("median_hourly_wage_epi", "pce"),
        ("median_weekly_ft_cps", "bls_consumer"))]
    specs.append(("total_econ_net_epi", N, "typical_comp_epi", "as_published"))
    out = []
    for pn, pr, pay, k in specs:
        w = L(real(d, pay, k))
        for lo, hi in ((1947, 2025), (1947, 1973), (1973, 2025), (1973, 2019)):
            ys = [y for y in range(lo, hi + 1) if y in pr and y in w]
            if len(ys) < 20:
                continue
            dx = [pr[y] - pr[y - 1] for y in ys[1:]]
            dy = [w[y] - w[y - 1] for y in ys[1:]]
            for span, lag in ((1, 2), (3, 5)):
                x = [sum(dx[i:i + span]) / span for i in range(len(dx) - span + 1)]
                y = [sum(dy[i:i + span]) / span for i in range(len(dy) - span + 1)]
                a, b, se, r2 = ols_nw(x, y, lag)
                out.append({"productivity": pn, "pay": pay, "deflator": k,
                            "sample": "%d-%d" % (ys[0], ys[-1]), "growth_window_years": span,
                            "n": len(x), "intercept": a, "slope": b, "nw_se": se,
                            "ci95_low": b - 1.96 * se, "ci95_high": b + 1.96 * se, "r2": r2})
    return out


COM_F = ("productivity", "pay", "deflator", "sample", "growth_window_years", "n", "intercept",
         "slope", "nw_se", "ci95_low", "ci95_high", "r2")


# ---------------------------------------------------------------- other tables
def annual_table(d):
    cols = {}
    for k, v in d["prod"].items():
        cols["prod_" + k] = v
    for k, v in d["nominal"].items():
        cols["nominal_" + k] = v
    for k, v in d["defl"].items():
        cols["price_" + k] = v
    for k, v in d["real_only"].items():
        cols["real_" + k] = v
    cols["labour_share_nfb_index"] = d["q"]["PRS85006173"]
    cols["wages_share_of_compensation"] = d["wage_share"]
    cols["ndp_over_gdp_nominal"] = {y: d["a"]["A362RC1A027NBEA"][y] / v
                                    for y, v in d["a"]["GDPA"].items()}
    f = ("year",) + tuple(cols)
    return f, [dict([("year", y)] + [(k, v.get(y)) for k, v in cols.items()])
               for y in range(1947, 2026)]


def peer_rows(d):
    uk = read_csv(RAW / "ons_uk_productivity_ulc_cpi.csv")
    P = {int(r["year"]): num(r["output_per_hour_LZVB"]) for r in uk}
    C = {int(r["year"]): num(r["output_per_hour_LZVB"]) * num(r["unit_labour_cost_LNNL"]) / 100
         for r in uk}
    cpi = {int(r["year"]): num(r["cpi_D7BT"]) for r in uk}
    gd = annual_mean(column("ons_L8GG.csv"), 4)
    q = d["q"]
    out = []
    for s in (1997, 2000, 2007):
        for e in (2007, 2019, 2025):
            if s >= e:
                continue
            for c, prod, comp, k, D in (
                    ("United Kingdom", P, C, "GDP deflator", gd),
                    ("United Kingdom", P, C, "CPI", cpi),
                    ("United States (NFB)", q["OPHNFB"], q["COMPNFB"], "output price", q["IPDNBS"]),
                    ("United States (NFB)", q["OPHNFB"], q["COMPNFB"], "BLS consumer",
                     d["defl"]["bls_consumer"])):
                W = {y: comp[y] / D[y] for y in (s, e)}
                out.append({"country": c, "start": s, "end": e, "deflator": k,
                            "productivity_log_pct_pa": log_rate(prod, s, e),
                            "mean_comp_per_hour_log_pct_pa": log_rate(W, s, e),
                            "gap_log_pp_pa": log_rate(prod, s, e) - log_rate(W, s, e)})
    return out


PEER_F = ("country", "start", "end", "deflator", "productivity_log_pct_pa",
          "mean_comp_per_hour_log_pct_pa", "gap_log_pp_pa")


def reconcile_old():
    """Compare the 2026-10-24 Q1 anchors with the current full series."""
    out = []
    for r in read_csv(OLD / "observations-q1.csv"):
        for s in ("OPHNFB", "COMPNFB", "COMPRNFB", "IPDNBS"):
            now = column("fred_%s.csv" % s)[r["period"]]
            old = float(r[s + "_index_2017_100"])
            out.append({"series": s, "period": r["period"], "old_2026_10_24": old, "current": now,
                        "difference_pct": 100 * (now / old - 1),
                        "status": "reconciles" if abs(now - old) < 5e-7 else "superseded (revised)"})
    for r in read_csv(OLD / "price-checkpoints-q1.csv"):
        for s in ("PCEPI", "CPIAUCSL"):
            ser = column("fred_%s.csv" % s)
            now = sum(ser["%s-%s-01" % (r["period"][:4], m)] for m in ("01", "02", "03")) / 3
            old = float(r[s + "_Q1_mean"])
            out.append({"series": s, "period": r["period"], "old_2026_10_24": old, "current": now,
                        "difference_pct": 100 * (now / old - 1),
                        "status": "reconciles" if abs(now - old) < 6e-6 else "superseded (revised)"})
    return out


REC_F = ("series", "period", "old_2026_10_24", "current", "difference_pct", "status")


LIT = [  # source, claim label, series, start, end, published value, unit
    ("BLS TED 2011-02-24", "NFB productivity", ("prod", "nfb_gross"), 1947, 1973, 2.8, "pct_pa"),
    ("BLS TED 2011-02-24", "Real comp, BLS consumer", ("mean_comp_nfb", "bls_consumer"), 1947, 1973, 2.6, "pct_pa"),
    ("BLS TED 2011-02-24", "NFB productivity", ("prod", "nfb_gross"), 1973, 1979, 1.1, "pct_pa"),
    ("BLS TED 2011-02-24", "Real comp, BLS consumer", ("mean_comp_nfb", "bls_consumer"), 1973, 1979, 0.9, "pct_pa"),
    ("BLS TED 2011-02-24", "NFB productivity", ("prod", "nfb_gross"), 2000, 2009, 2.5, "pct_pa"),
    ("BLS TED 2011-02-24", "Real comp, BLS consumer", ("mean_comp_nfb", "bls_consumer"), 2000, 2009, 1.1, "pct_pa"),
    ("Fleck, Glaser, Sprague 2011", "NFB productivity", ("prod", "nfb_gross"), 1947, 2009, 2.2, "pct_pa"),
    ("Fleck, Glaser, Sprague 2011", "Real comp, BLS consumer", ("mean_comp_nfb", "bls_consumer"), 1947, 2009, 1.7, "pct_pa"),
    ("Feldstein 2008", "NFB productivity", ("prod", "nfb_gross"), 1970, 2006, 1.9, "pct_pa"),
    ("Feldstein 2008", "Mean comp, output price", ("mean_comp_nfb", "nfb_output"), 1970, 2006, 1.7, "pct_pa"),
    ("Feldstein 2008", "Mean comp, consumer price", ("mean_comp_nfb", "bls_consumer"), 1970, 2006, 1.2, "pct_pa"),
    ("Sherk 2013", "NFB productivity", ("prod", "nfb_gross"), 1973, 2012, 100, "pct_total"),
    ("Sherk 2013", "Mean comp, output price", ("mean_comp_nfb", "nfb_output"), 1973, 2012, 77, "pct_total"),
    ("Sherk 2013", "Mean comp, PCE", ("mean_comp_nfb", "pce"), 1973, 2012, 56, "pct_total"),
    ("Sherk 2013", "Mean comp, CPI", ("mean_comp_nfb", "bls_consumer"), 1973, 2012, 30, "pct_total"),
    ("Sherk 2013", "Prod/nonsup wage, CPI", ("prod_nonsup_wage", "cpi_u"), 1973, 2012, -7, "pct_total"),
    ("CRS R48468 (2025)", "Median hourly wage (ages 25-64), CPI-U", ("median_hourly_wage_epi", "cpi_u"), 2014, 2024, 12.4, "pct_total"),
    ("Bivens and Mishel 2015", "Net productivity", ("prod", "total_econ_net_epi"), 1973, 2014, 72.2, "pct_total"),
    ("Mishel and Bivens 2021", "Net productivity", ("prod", "total_econ_net_epi"), 1948, 1979, 108.1, "pct_total"),
    ("Mishel and Bivens 2021", "Typical compensation", ("typical_comp_epi", "as_published"), 1948, 1979, 93.2, "pct_total"),
    ("Mishel and Bivens 2021", "Net productivity", ("prod", "total_econ_net_epi"), 1979, 2018, 69.6, "pct_total"),
    ("Mishel and Bivens 2021", "Typical compensation", ("typical_comp_epi", "as_published"), 1979, 2018, 11.6, "pct_total"),
]


def literature_rows(d):
    """Re-compute published growth claims with today's data."""
    out = []
    for src, lab, (p, k), s, e, val, unit in LIT:
        x = d["prod"][k] if p == "prod" else real(d, p, k)
        now = growth(x, s, e) if unit == "pct_total" else 100 * ((x[e] / x[s]) ** (1 / (e - s)) - 1)
        out.append({"source": src, "measure": lab, "start": s, "end": e, "unit": unit,
                    "published": float(val), "recomputed_current_data": now,
                    "difference": now - val})
    return out


def epi_deflator_rows(d):
    """Can EPI's two lines be rebuilt from the deflator its page names? Total growth, percent."""
    a, W = d["a"], d["nominal"]["prod_nonsup_wage"]
    h, sh = a["B4701C0A222NBEA"], d["wage_share"]
    ndp = {y: a["A362RC1A027NBEA"][y] / h[y] for y in h}
    comp = {y: v / sh[y] for y, v in W.items()}
    over = lambda x, k: {y: v / d["defl"][k][y] for y, v in x.items() if y in d["defl"][k]}
    lines = [("net productivity", "EPI table", d["prod"]["total_econ_net_epi"]),
             ("net productivity", "nominal NDP per employee hour / spliced CPI", over(ndp, "c_cpi_u_ext")),
             ("net productivity", "nominal NDP per employee hour / NDP price", over(ndp, "ndp_implicit")),
             ("typical compensation", "EPI table", d["real_only"]["typical_comp_epi"]),
             ("typical compensation", "wage x BEA benefit ratio / spliced CPI", over(comp, "c_cpi_u_ext")),
             ("typical compensation", "wage x BEA benefit ratio / BLS consumer", over(comp, "bls_consumer"))]
    return [{"line": l, "version": v, "start": s, "end": e, "growth_pct": growth(x, s, e),
             "log_pct_pa": log_rate(x, s, e)}
            for l, v, x in lines for s, e in ((1948, 1973), (1973, 2019), (1979, 2018), (1979, 2022))
            if s in x and e in x]


EPI_F = ("line", "version", "start", "end", "growth_pct", "log_pct_pa")
LIT_F = ("source", "measure", "start", "end", "unit", "published", "recomputed_current_data",
         "difference")


def old_growth(rows):
    """Recompute the frozen Q1 growth figures (arithmetic check on the superseded exhibit)."""
    obs = {r["period"][:4]: r for r in rows}
    e = obs["2025"]
    out = {}
    for y, b in obs.items():
        if y == "2025":
            continue
        v = lambda r, s: float(r[s + "_index_2017_100"])
        out[y] = (100 * (v(e, "OPHNFB") / v(b, "OPHNFB") - 1),
                  100 * (v(e, "COMPRNFB") / v(b, "COMPRNFB") - 1),
                  100 * (v(e, "COMPNFB") / v(e, "IPDNBS") / (v(b, "COMPNFB") / v(b, "IPDNBS")) - 1))
    return out


# ---------------------------------------------------------------- automated source checks
def source_checks(d):
    """(check, points, largest absolute difference, tolerance, unit)"""
    c = lambda s: column("fred_%s.csv" % s)
    O, C, R, I, U, S = (c(s) for s in ("OPHNFB", "COMPNFB", "COMPRNFB", "IPDNBS", "ULCNFB",
                                       "PRS85006173"))
    out = []

    def add(name, diffs, tol, unit):
        diffs = list(diffs)
        out.append({"check": name, "points": len(diffs),
                    "max_abs_difference": max(abs(x) for x in diffs), "tolerance": tol,
                    "unit": unit})
    add("NFB unit labor cost = compensation / productivity (quarterly)",
        (100 * C[k] / O[k] - U[k] for k in O), 0.03, "index points")
    add("NFB labor share = unit labor cost / output price (quarterly)",
        (100 * U[k] / I[k] - S[k] for k in O), 0.012, "index points")
    B, RB = c("HCOMPBS"), c("RCPHBS")
    imp, impb = {k: C[k] / R[k] for k in C}, {k: B[k] / RB[k] for k in B}
    add("Implied BLS consumer deflator: business sector vs nonfarm (quarterly)",
        (100 * (impb[k] / imp[k] / (impb["2017-01-01"] / imp["2017-01-01"]) - 1) for k in imp),
        0.05, "percent")
    a = d["a"]
    add("Compensation = wages + supplements (annual, BEA)",
        (a["A033RC1A027NBEA"][y] - a["A034RC1A027NBEA"][y] - a["A038RC1A027NBEA"][y]
         for y in a["A033RC1A027NBEA"]), 0.0025, "billion dollars")
    pm = annual_mean(c("PCEPI"), 12)
    add("PCE price index: annual table vs mean of 12 months", (pm[y] - a["DPCERG3A086NBEA"][y]
        for y in pm), 0.0011, "index points")
    cu, ca = d["defl"]["cpi_u"], by_year(column("bls_cpiu_annual_1947_2020.csv"))
    add("CPI-U: mean of 12 SA months vs BLS published NSA annual average",
        (cu[y] - ca[y] for y in ca), 0.12, "index points")
    rs = by_year(column("bls_rcpiurs_annual_1978_2019.csv"))
    bd = d["defl"]["bls_consumer"]
    add("BLS implied consumer deflator vs published CPI-U-RS, 1978-2019, rebased to 2017",
        (100 * (bd[y] / bd[2017] / (rs[y] / rs[2017]) - 1) for y in rs), 0.35, "percent")
    cps = read_csv(RAW / "fred_cps_median_weekly.csv")
    add("CPS real weekly median = nominal / CPI-U annual, within dollar rounding (1979-2020)",
        (100 * float(r["all_nominal_LEU0252881500A"]) / ca[int(r["year"])]
         - float(r["all_real_LEU0252881600A"]) for r in cps if int(r["year"]) in ca), 1.0,
        "1982-84 dollars")
    h1, h2 = a["B4701C0A222NBEA"], by_year(c("B4702C0A222NBEA"))
    add("NIPA employee hours: all vs domestic industries", (100 * (h2[y] / h1[y] - 1) for y in h1),
        1.6, "percent")
    ec = read_csv(RAW / "bls_ecec_private.csv")
    add("ECEC total = wages + benefits", (float(r["total"]) - float(r["wages_salaries"])
        - float(r["benefits"]) for r in ec), 0.0151, "dollars")
    E = d["prod"]["total_econ_net_epi"]
    bl = by_year(column("epi_net_productivity_blog_1979_2024.csv"))
    add("EPI net productivity: chart page vs older EPI table, cumulative from 1979",
        (100 * (E[y] / E[1979]) - 100 - bl[y] for y in bl), 3.0, "percentage points (vintages differ)")
    m = d["prod"]["ndp_per_employee_hour"]
    add("EPI net productivity vs own real NDP per employee hour, 1948-2022, annual log rate",
        [log_rate(E, 1948, 2022) - log_rate(m, 1948, 2022)], 0.25,
        "pp per year (hours concepts differ)")
    T = {}
    for f, u in (("census_p60-249_tableA4_ftyr.csv", "2013usd"), ("census_slides_2021_ftyr_2020usd.csv", "2020usd"),
                 ("census_slides_2022_ftyr_2021usd.csv", "2021usd"), ("census_slides_2023_ftyr_2022usd.csv", "2022usd")):
        T[u] = [by_year(column(f, c)) for c in ("men_median_" + u, "women_median_" + u, "ratio")]
        add("Census full-time medians, %s: printed ratio = women / men" % u,
            (w / T[u][0][y] - T[u][2][y] for y, w in T[u][1].items()), 0.0007, "ratio")
    add("Census 2020-dollar table vs 2021-dollar table, both sexes, 1960-2019, rebased to 1973",
        (100 * (T["2021usd"][i][y] / v / (T["2021usd"][i][1973] / T["2020usd"][i][1973]) - 1)
         for i in (0, 1) for y, v in T["2020usd"][i].items() if y < 2020), 0.005, "percent")
    add("Census P60-249 vs 2021-dollar table, both sexes, 1960-2012, rebased to 1973",
        (100 * (T["2021usd"][i][y] / v / (T["2021usd"][i][1973] / T["2013usd"][i][1973]) - 1)
         for i in (0, 1) for y, v in T["2013usd"][i].items() if y < 2013), 0.11, "percent")
    f = lambda i, y: T["2022usd"][i][y] / T["2021usd"][i][y]
    add("Census 2022-dollar vs 2021-dollar table: men and women imply the same price factor, 1960-2021",
        (100 * (f(0, y) / f(1, y) - 1) for y in T["2021usd"][0]), 0.035, "percent")
    add("Census own-year dollars two ways: 2022-dollar table x Census index vs P60-249 x CPI-U-RS, 1978-2012",
        (100 * (T["2022usd"][i][y] * d["defl"]["c_cpi_u_ext"][y] / d["defl"]["c_cpi_u_ext"][2022]
                / (T["2013usd"][i][y] * rs[y] / rs[2013]) - 1)
         for i in (0, 1) for y in range(1978, 2013)), 0.4, "percent (nearly constant offset)")
    rel = {"OPHNFB": "labor_productivity", "COMPNFB": "hourly_compensation",
           "COMPRNFB": "real_hourly_compensation", "IPDNBS": "output_price_deflator",
           "ULCNFB": "unit_labor_costs"}
    t2 = read_csv(RAW / "bls_prod2_t02_2026-12-08.csv")
    fred = {s: c(s) for s in rel}
    add("FRED quarters vs BLS release Table 2, 2024 Q1 to 2026 Q3 (printed to 0.1)",
        (fred[s][r["period"]] - float(r[v]) for r in t2 if "annual" not in r["period"]
         for s, v in rel.items()), 0.0501, "index points")
    add("Mean of quarters vs BLS printed annual level, 2024 and 2025",
        (d["q"][s][int(r["period"][:4])] - float(r[v]) for r in t2 if "annual" in r["period"]
         for s, v in rel.items()), 0.25, "index points (BLS annual hours are not a quarter mean)")
    return out


CHK_F = ("check", "points", "max_abs_difference", "tolerance", "unit")


# ---------------------------------------------------------------- charts
INK, MUTE, GRIDC = "#191919", "#666666", "#e4e4e4"
COL = ("#257de0", "#f47230", "#00b894", "#6a4ce2")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def text(x, y, s, size=12, fill=MUTE, anchor="start", weight="400"):
    return ('<text x="%.1f" y="%.1f" font-size="%d" fill="%s" text-anchor="%s" font-weight="%s">'
            '%s</text>' % (x, y, size, fill, anchor, weight, esc(s)))


def svg(w, h, title, desc, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" '
            'aria-label="%s" font-family="system-ui, sans-serif">\n<title>%s</title>\n<desc>%s'
            '</desc>\n<rect width="%d" height="%d" fill="#ffffff"/>\n%s\n</svg>\n'
            % (w, h, esc(title), esc(title), esc(desc), w, h, "\n".join(body)))


def path(pts, col, tip):
    dd = "M" + " L".join("%.1f %.1f" % p for p in pts)
    return ('<path d="%s" fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round">'
            '<title>%s</title></path>' % (dd, col, esc(tip)))


def spread(ys, gap):
    """Push label positions apart, keep order."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    out = list(ys)
    for a, b in zip(order, order[1:]):
        out[b] = max(out[b], out[a] + gap)
    return out


def line_chart(title, sub, series, yt, yf, xt, log=False, zero=False, note=""):
    W, H, L, R, T, B = 860, 470, 56, 236, 74, 54
    xs = [x for _, s in series for x in s]
    x0, x1 = min(xs), max(xs)
    tr = math.log if log else (lambda v: v)
    lo, hi = tr(yt[0]), tr(yt[-1])
    X = lambda x: L + (x - x0) / (x1 - x0) * (W - L - R)
    Y = lambda v: H - B - (tr(v) - lo) / (hi - lo) * (H - T - B)
    b = [text(16, 28, title, 16, INK, weight="600"), text(16, 48, sub)]
    for v in yt:
        b.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>'
                 % (L, W - R, Y(v), Y(v), INK if zero and v == 0 else GRIDC))
        b.append(text(L - 8, Y(v) + 4, yf(v), 11, anchor="end"))
    for x in xt:
        b.append(text(X(x), H - B + 18, str(x), 11, anchor="middle"))
    ends = [Y(s[max(s)]) for _, s in series]
    for i, ((n, s), ly) in enumerate(zip(series, spread(ends, 32))):
        b.append(path([(X(x), Y(s[x])) for x in sorted(s)], COL[i], n))
        xe = X(max(s))
        b.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s" stroke="#fff" stroke-width="2"/>'
                 % (xe, ends[i], COL[i]))
        b.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s"/>'
                 % (xe + 6, W - R + 16, ends[i], ly, GRIDC))
        b.append('<rect x="%d" y="%.1f" width="10" height="10" rx="2" fill="%s"/>'
                 % (W - R + 18, ly - 5, COL[i]))
        parts = n.split("|")
        b.append(text(W - R + 34, ly + 4, parts[0], 12, INK))
        if len(parts) > 1:
            b.append(text(W - R + 34, ly + 18, parts[1], 11))
    b.append(text(16, H - 12, note, 11))
    return svg(W, H, title, sub + ". " + note, b)


def charts(d, grid, profiles, breaks):
    q = d["q"]
    idx = lambda x: {y: 100 * v / x[1947] for y, v in x.items()}
    c1 = [("Output per hour|nonfarm business", idx(q["OPHNFB"])),
          ("Mean compensation|output prices", idx(real(d, "mean_comp_nfb", "nfb_output"))),
          ("Mean compensation|PCE prices", idx(real(d, "mean_comp_nfb", "pce"))),
          ("Mean compensation|BLS consumer prices", idx(real(d, "mean_comp_nfb", "bls_consumer")))]
    a = line_chart("Same pay, three price indexes: US output and mean compensation per hour",
                   "Index, 1947 = 100, log scale. Annual averages, 1947 to 2025",
                   c1, (100, 150, 200, 300, 400, 550), lambda v: "%d" % v,
                   (1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020), log=True,
                   note="Mean pay including benefits, not typical pay. Sources R1-S001 to S004, S015.")
    pick = lambda p, w, k: {r["start"]: r["gap_log_pp_pa"] for r in grid
                            if (r["productivity"], r["pay"], r["deflator"], r["end"]) == (p, w, k, 2025)}
    c2 = [("Production/nonsup. comp. (EPI)|vs net productivity", pick("total_econ_net_epi", "typical_comp_epi", "as_published")),
          ("Mean comp., output prices|vs gross NFB productivity", pick("nfb_gross", "mean_comp_nfb", "nfb_output")),
          ("Mean comp., PCE|vs gross NFB productivity", pick("nfb_gross", "mean_comp_nfb", "pce")),
          ("Mean comp., BLS consumer|vs gross NFB productivity", pick("nfb_gross", "mean_comp_nfb", "bls_consumer"))]
    b = line_chart("The gap depends on the definition and the start year",
                   "Productivity growth minus pay growth, log points x 100 per year, from each start year to 2025",
                   c2, (0, 0.5, 1.0, 1.5), lambda v: "%.1f" % v,
                   (1950, 1960, 1970, 1980, 1990, 2000, 2010), zero=True,
                   note="Every start year from 1947 (or 1948) to 2010. Source: data/processed/growth_grid.csv.")
    names = [("gap: NFB productivity - mean comp, output price", "Mean comp., output prices"),
             ("gap: NFB productivity - mean comp, PCE", "Mean comp., PCE prices"),
             ("gap: NFB productivity - mean comp, BLS consumer", "Mean comp., BLS consumer prices"),
             ("gap: net productivity - typical comp (EPI)", "Prod./nonsup. comp. (EPI) vs net productivity"),
             ("gap: NFB productivity - median FT men, C-CPI-U", "Median full-time man, chained CPI (to 2022)"),
             ("gap: NFB productivity - median FT women, C-CPI-U", "Median full-time woman, chained CPI (to 2022)")]
    body = [text(16, 28, "How strongly each year is supported as a break in the gap's growth rate", 16, INK, weight="600"),
            text(16, 48, "F statistic for a mean shift after each candidate year, 10% trimming, data to 2025 unless noted")]
    W, H, pw, ph = 860, 784, 370, 170
    for i, (key, lab) in enumerate(names):
        ox, oy = 52 + (i % 2) * 416, 104 + (i // 2) * 224
        pts = [(r["candidate_year"], r["f_stat"]) for r in profiles if r["series"] == key]
        cr = next(r["crit_5pct"] for r in profiles if r["series"] == key)
        best = max(pts, key=lambda t: t[1])
        X = lambda x: ox + (x - 1950) / 70 * pw
        Y = lambda v: oy + ph - v / 28 * ph
        body.append(text(ox - 36, oy - 12, lab, 13, INK, weight="600"))
        for v in (0, 10, 20):
            body.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (ox, ox + pw, Y(v), Y(v), GRIDC))
            body.append(text(ox - 8, Y(v) + 4, "%d" % v, 11, anchor="end"))
        body.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s" stroke-dasharray="4 4"/>' % (ox, ox + pw, Y(cr), Y(cr), MUTE))
        body.append(text(ox + pw, Y(cr) - 5, "5% bootstrap cutoff", 11, anchor="end"))
        body.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s"/>' % (X(1973), X(1973), oy, oy + ph, "#b0b0b0"))
        body.append(text(X(1973) - 4, oy + 10, "1973", 11, anchor="end"))
        body.append(path([(X(x), Y(v)) for x, v in pts], COL[0], lab))
        body.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="%s" stroke="#fff" stroke-width="2"/>' % (X(best[0]), Y(best[1]), COL[0]))
        body.append(text(X(best[0]) + (8 if best[0] < 2005 else -8), Y(best[1]) - 7, "best: %d" % best[0], 12, INK, anchor="start" if best[0] < 2005 else "end"))
        for x in (1960, 1980, 2000, 2020):
            body.append(text(X(x), oy + ph + 17, str(x), 11, anchor="middle"))
    body.append(text(16, H - 12, "A peak below the dashed line is not a statistically supported break. Source: data/processed/break_profiles.csv.", 11))
    c = svg(W, H, "Break-year support by definition", "Six panels of F statistics by candidate year", body)
    return {"fig1-mean-pay-three-deflators.svg": a, "fig2-gap-by-start-year.svg": b,
            "fig3-break-profiles.svg": c}


# ---------------------------------------------------------------- build and check
def build_all():
    d = load()
    grid = grid_rows(d)
    gr, hi, pr = break_tables(d)
    af, ar = annual_table(d)
    out = {
        "data/processed/annual_series.csv": csv_text(af, ar),
        "data/processed/growth_grid.csv": csv_text(GRID_F, grid),
        "data/processed/growth_grid_summary.csv": csv_text(SUM_F, grid_summary(grid)),
        "data/processed/gap_decomposition_median.csv": csv_text(DEC_F, decomposition_rows(d)),
        "data/processed/gap_decomposition_mean.csv": csv_text(MDEC_F, mean_decomposition_rows(d)),
        "data/processed/break_tests_growth.csv": csv_text(BRK_F, gr),
        "data/processed/break_tests_level_hinge.csv": csv_text(HIN_F, hi),
        "data/processed/break_profiles.csv": csv_text(PRO_F, pr),
        "data/processed/multiple_testing.csv": csv_text(MUL_F, multiple_testing(gr, hi)),
        "data/processed/epi_deflator_check.csv": csv_text(EPI_F, epi_deflator_rows(d)),
        "data/processed/comovement.csv": csv_text(COM_F, comovement_rows(d)),
        "data/processed/peer_uk_us.csv": csv_text(PEER_F, peer_rows(d)),
        "data/processed/old_anchor_reconciliation.csv": csv_text(REC_F, reconcile_old()),
        "data/processed/literature_replication.csv": csv_text(LIT_F, literature_rows(d)),
        "data/processed/source_checks.csv": csv_text(CHK_F, source_checks(d)),
    }
    for k, v in charts(d, grid, pr, gr).items():
        out["exhibits/" + k] = v
    return d, out


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_problems():
    bad = []
    rows = read_csv(RAW / "manifest.csv")
    listed = {r["file"] for r in rows}
    there = {p.name for p in RAW.glob("*.csv")} - {"manifest.csv", "verification.csv"}
    for f in sorted(listed ^ there):
        bad.append("manifest and folder disagree: " + f)
    for r in rows:
        p = RAW / r["file"]
        if p.exists():
            if sha(p) != r["sha256"]:
                bad.append("hash differs: " + r["file"])
            if len(read_csv(p)) != int(r["rows"]):
                bad.append("row count differs: " + r["file"])
    checked = {f for r in read_csv(RAW / "verification.csv") for f in r["file"].split("; ")}
    for f in sorted(listed - checked):
        bad.append("no verification row: " + f)
    return bad


def check(out_dir=None):
    bad = manifest_problems()
    d, out = build_all()
    for r in source_checks(d):
        if not r["max_abs_difference"] <= r["tolerance"]:
            bad.append("source check failed: %s (%.4f)" % (r["check"], r["max_abs_difference"]))
    for name, content in out.items():
        p = HERE / name
        if not p.exists() or p.read_text(encoding="utf-8") != content:
            bad.append("output differs from committed file: " + name)
        if out_dir:
            t = Path(out_dir) / name
            t.parent.mkdir(parents=True, exist_ok=True)
            t.write_text(content, encoding="utf-8")
    for b in bad:
        print("FAIL: " + b)
    n = len(read_csv(RAW / "manifest.csv"))
    print("%s: %d raw files hashed and counted, %d source checks, %d outputs compared, %d problems"
          % ("PASS" if not bad else "FAIL", n, len(source_checks(d)), len(out), len(bad)))
    return not bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    m = ap.add_mutually_exclusive_group(required=True)
    for f in ("--build", "--check", "--offline", "--rehash"):
        m.add_argument(f, action="store_true")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    if a.rehash:
        rows = read_csv(RAW / "manifest.csv")
        for r in rows:
            r["sha256"], r["rows"] = sha(RAW / r["file"]), len(read_csv(RAW / r["file"]))
        (RAW / "manifest.csv").write_text(csv_text(list(rows[0]), rows), encoding="utf-8")
        return 0
    if a.build:
        PROC.mkdir(parents=True, exist_ok=True)
        for name, content in build_all()[1].items():
            (HERE / name).write_text(content, encoding="utf-8")
        print("built")
        return 0
    return 0 if check(a.out) else 1


if __name__ == "__main__":
    sys.exit(main())
