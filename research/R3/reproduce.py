#!/usr/bin/env python3
"""R3: rebuild every processed table and chart from the saved raw extracts.

Standard library only. No network.

    python3 research/R3/reproduce.py build      write data/processed and exhibits
    python3 research/R3/reproduce.py --check    fail if hashes, identities, second
                                                captures or committed outputs differ
    python3 research/R3/reproduce.py validate   same as --check (name used by CI)
    python3 research/R3/reproduce.py manifest   refresh sha256 values in manifest.csv

Hashes cover our saved extracts, not the publishers' own files.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "data" / "raw"
OUT = HERE / "data" / "processed"
EXH = HERE / "exhibits"
LAST = 2025  # last full year in the national accounts vintage used


class AuditError(ValueError):
    """A check failed."""


# ---------------------------------------------------------------- reading

def rows(name):
    with (RAW / f"{name}.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def num(text):
    if text is None or text.strip() in ("", "<0.005"):
        return None
    return float(text)


def annual(name, column="value", scale=1.0):
    return {int(r["year"]): num(r[column]) * scale for r in rows(name)
            if num(r[column]) is not None}


def fred(series, scale=1.0):
    return annual(f"fred_{series}", scale=scale)


def quarterly(name):
    return {r["date"]: float(r["value"]) for r in rows(name)}


def q_to_annual(q):
    """Simple mean of four quarters. Years with fewer than four are dropped."""
    out = {}
    for y in sorted({int(d[:4]) for d in q}):
        v = [q.get(f"{y}-{m}-01") for m in ("01", "04", "07", "10")]
        if None not in v:
            out[y] = sum(v) / 4
    return out


# ---------------------------------------------------------------- statistics

def ols_hac(x, y, lags=None):
    """OLS slope with a Newey-West (Bartlett) standard error.

    Returns slope, se, lags, n. Default lag rule floor(4*(n/100)^(2/9)).
    A small-sample factor n/(n-2) is applied.
    """
    n = len(x)
    if lags is None:
        lags = int(4 * (n / 100) ** (2 / 9))
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx
    inter = my - slope * mx
    u = [(a - mx) * (b - inter - slope * a) for a, b in zip(x, y)]
    s = sum(v * v for v in u)
    for lag in range(1, lags + 1):
        w = 1 - lag / (lags + 1)
        s += 2 * w * sum(u[i] * u[i - lag] for i in range(lag, n))
    s *= n / (n - 2)
    return slope, math.sqrt(max(s, 0.0)) / sxx, lags, n


def mean_hac(v, lags=None):
    """Mean of a series with a Newey-West standard error (used on yearly changes)."""
    n = len(v)
    if lags is None:
        lags = int(4 * (n / 100) ** (2 / 9))
    m = sum(v) / n
    e = [a - m for a in v]
    s = sum(a * a for a in e)
    for lag in range(1, lags + 1):
        s += 2 * (1 - lag / (lags + 1)) * sum(e[i] * e[i - lag] for i in range(lag, n))
    s *= n / (n - 1)
    return m, math.sqrt(max(s, 0.0)) / n


def p_two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2))


def p_two_sided_t(t, df, steps=4000):
    """Two-sided p from Student's t. Simpson's rule on the density from 0 to |t|."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    h = abs(t) / steps
    f = [c * (1 + (i * h) ** 2 / df) ** (-(df + 1) / 2) for i in range(steps + 1)]
    area = h / 3 * (f[0] + f[-1] + 4 * sum(f[1:-1:2]) + 2 * sum(f[2:-1:2]))
    return max(0.0, 1 - 2 * area)


def lag1_autocorr(x, y):
    slope, _, _, n = ols_hac(x, y, 0)
    mx, my = sum(x) / n, sum(y) / n
    e = [b - my - slope * (a - mx) for a, b in zip(x, y)]
    return sum(e[i] * e[i - 1] for i in range(1, n)) / sum(v * v for v in e)


def solve(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        for r in range(n):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [c - f * d for c, d in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


def kink_scan(series, first=10, last=10):
    """Continuous two-slope trend for every candidate kink year.

    Returns list of (year, ssr, slope before, slope after), slopes per decade.
    """
    ys = sorted(series)
    base = ys[0]
    out = []
    for k in ys[first:len(ys) - last]:
        design = [[1.0, y - base, max(0, y - k)] for y in ys]
        v = [series[y] for y in ys]
        xtx = [[sum(r[i] * r[j] for r in design) for j in range(3)] for i in range(3)]
        xty = [sum(r[i] * b for r, b in zip(design, v)) for i in range(3)]
        c = solve(xtx, xty)
        ssr = sum((b - sum(p * q for p, q in zip(c, r))) ** 2 for r, b in zip(design, v))
        out.append((k, ssr, 10 * c[1], 10 * (c[1] + c[2])))
    return out


def corr(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    return (sum((x - ma) * (y - mb) for x, y in zip(a, b))
            / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)))


# ---------------------------------------------------------------- formulas

def imputed_share(comp, proprietors, denominator, labor_fraction):
    """(employee compensation + fraction of proprietors' income) / denominator, percent."""
    return 100 * (comp + labor_fraction * proprietors) / denominator


def rule_corporate(comp_corp, nva_corp, tax_corp):
    """Rule A. Labor fraction of proprietors' income = corporate labor share of
    net value added at factor cost (net value added less production taxes)."""
    return comp_corp / (nva_corp - tax_corp)


def rule_economy(comp, gdi, tax_net, proprietors):
    """Rule B (Gollin 2002, second adjustment, at factor cost, gross).
    Labor fraction = comp / (GDI - net production taxes - proprietors' income)."""
    return comp / (gdi - tax_net - proprietors)


def pct(a, b):
    return 100 * a / b


# ---------------------------------------------------------------- national accounts

NIPA = {
    "gdp": "GDPA", "gdi": "GDIA", "comp": "GDICOMPA", "wages": "A4102C1A027NBEA",
    "supp": "A038RC1A027NBEA", "tax": "GDITAXESA", "sub": "GDISUBSA",
    "nos_private": "W260RC1A027NBEA", "cfc": "GDICONSPA", "stat": "A030RC1A027NBEA",
    "interest": "W272RC1A027NBEA", "transfers": "B029RC1A027NBEA",
    "proprietors": "A041RC1A027NBEA", "rental": "A048RC1A027NBEA",
    "corp_profit": "A445RC1A027NBEA", "corp_tax": "A054RC1A027NBEA",
    "dividends": "A449RC1A027NBEA", "undistributed": "W274RC1A027NBEA",
    "ni": "A032RC1A027NBEA",
    "c_gva": "A451RC1A027NBEA", "c_cfc": "A438RC1A027NBEA", "c_comp": "A442RC1A027NBEA",
    "c_ptax": "W321RC1A027NBEA", "c_int": "A453RC1A027NBEA", "c_btr": "W323RC1A027NBEA",
    "n_gva": "A455RC1A027NBEA", "n_cfc": "B456RC1A027NBEA", "n_comp": "A460RC1A027NBEA",
    "n_ptax": "W325RC1A027NBEA", "n_int": "B471RC1A027NBEA", "n_btr": "W327RC1A027NBEA",
    "n_profit": "A463RC1A027NBEA", "n_tax": "B465RC1A027NBEA",
    "n_div": "B467RC1A027NBEA", "n_undist": "W332RC1A027NBEA",
    "hh_nva": "W504RC1A027NBEA", "hh_comp": "W151RC1A027NBEA",
}


def load_nipa():
    d = {k: fred(s) for k, s in NIPA.items()}
    d["gov_surplus"] = fred("A108RC1A027NBEA")   # 1959 on
    d["nos_total"] = fred("GDINOSA")             # 1959 on
    return d


def nipa_identities(d):
    """Residual of each published accounting identity, billions of dollars."""
    out = []
    for y in range(1929, LAST + 1):
        g = d["gov_surplus"].get(y, 0.0)
        out.append((y, {
            "gdi": d["gdi"][y] - (d["comp"][y] + d["tax"][y] - d["sub"][y]
                                  + d["nos_private"][y] + g + d["cfc"][y]),
            "gdp": d["gdp"][y] - d["gdi"][y] - d["stat"][y],
            "compensation": d["comp"][y] - d["wages"][y] - d["supp"][y],
            "private_surplus": d["nos_private"][y] - (
                d["interest"][y] + d["transfers"][y] + d["proprietors"][y]
                + d["rental"][y] + d["corp_profit"][y]),
            "corporate_profit": d["corp_profit"][y] - (
                d["corp_tax"][y] + d["dividends"][y] + d["undistributed"][y]),
            "corporate": d["c_gva"][y] - (
                d["c_cfc"][y] + d["c_comp"][y] + d["c_ptax"][y] + d["c_int"][y]
                + d["c_btr"][y] + d["corp_profit"][y]),
            "nonfinancial": d["n_gva"][y] - (
                d["n_cfc"][y] + d["n_comp"][y] + d["n_ptax"][y] + d["n_int"][y]
                + d["n_btr"][y] + d["n_profit"][y]),
            "nonfinancial_profit": d["n_profit"][y] - (
                d["n_tax"][y] + d["n_div"][y] + d["n_undist"][y]),
        }))
    return out


LABOR_DEFS = {
    # key: (label, numerator, denominator)
    "bls_nfb_all": ("BLS nonfarm business, all workers", "employee compensation + proprietors' labor at employee hourly pay (BLS)", "nonfarm business current-dollar output"),
    "comp_gdi": ("Employees / GDI", "compensation of employees", "gross domestic income"),
    "comp_ndi": ("Employees / net domestic income", "compensation of employees", "GDI less consumption of fixed capital"),
    "comp_ni": ("Employees / national income", "compensation of employees (domestic)", "national income"),
    "wages_gdi": ("Wages only / GDI", "wages and salaries", "gross domestic income"),
    "ruleA_gdi": ("Rule A / GDI", "employees + proprietors' income x corporate net labor share", "gross domestic income"),
    "ruleA_ndi": ("Rule A / NDI", "employees + proprietors' income x corporate net labor share", "net domestic income"),
    "ruleB_gdi": ("Rule B / GDI", "employees + proprietors' income x economy-wide labor share excluding it", "gross domestic income"),
    "ruleB_ndi": ("Rule B / NDI", "employees + proprietors' income x economy-wide labor share excluding it", "net domestic income"),
    "ruleC_gdi": ("Rule C / GDI", "employees + two thirds of proprietors' income", "gross domestic income"),
    "allprop_gdi": ("Upper bound / GDI", "employees + all proprietors' income", "gross domestic income"),
    "ruleD_gdi": ("Rule D / GDI", "employees + self-employed persons x average compensation per full-time equivalent", "gross domestic income"),
    "ruleA_ndi_xh": ("Rule A / NDI excluding household sector", "as rule A, less household-sector employees", "NDI less net value added of households (mostly housing)"),
    "corp_gva": ("Corporate gross", "corporate compensation", "corporate gross value added"),
    "corp_nva": ("Corporate net", "corporate compensation", "corporate net value added"),
    "nfc_gva": ("Nonfinancial corporate gross", "nonfinancial corporate compensation", "nonfinancial corporate gross value added"),
    "nfc_nva": ("Nonfinancial corporate net", "nonfinancial corporate compensation", "nonfinancial corporate net value added"),
    "pwt_gdp": ("Penn World Table 11.0", "labor compensation incl. PWT self-employed adjustment", "GDP"),
}


def labor_shares(d):
    s = {k: {} for k in LABOR_DEFS}
    s["bls_nfb_all"] = q_to_annual(quarterly("bls_ted_nfb_labor_share_pct"))
    s["pwt_gdp"] = fred("LABSHPUSA156NRUG", 100)
    se = fred("A4501C0A173NBEA")
    fte = fred("A4302C0A173NBEA")
    for y in range(1929, LAST + 1):
        c, gdi, pi = d["comp"][y], d["gdi"][y], d["proprietors"][y]
        ndi = gdi - d["cfc"][y]
        tax = d["tax"][y] - d["sub"][y]
        a = rule_corporate(d["c_comp"][y], d["c_gva"][y] - d["c_cfc"][y], d["c_ptax"][y])
        b = rule_economy(c, gdi, tax, pi)
        s["comp_gdi"][y] = pct(c, gdi)
        s["comp_ndi"][y] = pct(c, ndi)
        s["comp_ni"][y] = pct(c, d["ni"][y])
        s["wages_gdi"][y] = pct(d["wages"][y], gdi)
        s["ruleA_gdi"][y] = imputed_share(c, pi, gdi, a)
        s["ruleA_ndi"][y] = imputed_share(c, pi, ndi, a)
        s["ruleB_gdi"][y] = imputed_share(c, pi, gdi, b)
        s["ruleB_ndi"][y] = imputed_share(c, pi, ndi, b)
        s["ruleC_gdi"][y] = imputed_share(c, pi, gdi, 2 / 3)
        s["allprop_gdi"][y] = imputed_share(c, pi, gdi, 1.0)
        if y in se and y in fte:
            s["ruleD_gdi"][y] = pct(c + se[y] * c / fte[y], gdi)
        s["ruleA_ndi_xh"][y] = pct(c - d["hh_comp"][y] + a * pi, ndi - d["hh_nva"][y])
        s["corp_gva"][y] = pct(d["c_comp"][y], d["c_gva"][y])
        s["corp_nva"][y] = pct(d["c_comp"][y], d["c_gva"][y] - d["c_cfc"][y])
        s["nfc_gva"][y] = pct(d["n_comp"][y], d["n_gva"][y])
        s["nfc_nva"][y] = pct(d["n_comp"][y], d["n_gva"][y] - d["n_cfc"][y])
    return s


GDI_PARTS = [
    ("compensation", lambda d, y: d["comp"][y]),
    ("production_taxes_less_subsidies", lambda d, y: d["tax"][y] - d["sub"][y]),
    ("proprietors_income", lambda d, y: d["proprietors"][y]),
    ("corporate_income_tax", lambda d, y: d["corp_tax"][y]),
    ("net_dividends", lambda d, y: d["dividends"][y]),
    ("undistributed_profit", lambda d, y: d["undistributed"][y]),
    ("net_interest", lambda d, y: d["interest"][y]),
    ("rental_income_of_persons", lambda d, y: d["rental"][y]),
    ("business_transfers", lambda d, y: d["transfers"][y]),
    ("government_enterprise_surplus", lambda d, y: d["gov_surplus"].get(y, 0.0)),
    ("consumption_of_fixed_capital", lambda d, y: d["cfc"][y]),
]
NFC_PARTS = [
    ("compensation", "n_comp"), ("production_taxes_less_subsidies", "n_ptax"),
    ("corporate_income_tax", "n_tax"), ("net_dividends", "n_div"),
    ("undistributed_profit", "n_undist"), ("net_interest", "n_int"),
    ("business_transfers", "n_btr"), ("consumption_of_fixed_capital", "n_cfc"),
]


# ---------------------------------------------------------------- output tables

def r(v, n=3):
    return "" if v is None else f"{v:.{n}f}"


def table(header, body):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(body)
    return buf.getvalue()


def avg3(series, year, side):
    """Mean of three years starting (side=+1) or ending (side=-1) at year."""
    v = [series.get(year + side * i) for i in range(3)]
    return None if None in v else sum(v) / 3


WINDOWS = [(1948, 1973), (1948, 1979), (1948, 2000), (1973, 2000), (1979, 2000), (1970, 2000),
           (2000, 2012), (2000, 2019), (2000, 2025), (1948, 2025), (1973, 2025), (1979, 2025)]


def t_labor_changes(s):
    body = []
    for k, ser in s.items():
        for a, b in WINDOWS:
            if a in ser and b in ser:
                p, q = avg3(ser, a, 1), avg3(ser, b, -1)
                body.append([k, a, b, r(ser[a]), r(ser[b]), r(ser[b] - ser[a]),
                             r(q - p if p is not None and q is not None else None)])
    return table(["definition", "start", "end", "start_share", "end_share",
                  "change_pp", "change_pp_3yr_means"], body)


def t_labor_starts(s):
    """Every start year: change and trend to 2000 and to the last year."""
    body = []
    for k, ser in s.items():
        for end in (2000, max(y for y in ser if y <= LAST)):
            for a in range(1947, end - 9):
                ys = [y for y in range(a, end + 1)]
                if any(y not in ser for y in ys):
                    continue
                v = [ser[y] for y in ys]
                b, se, _, n = ols_hac(ys, v)
                body.append([k, a, end, n, r(ser[end] - ser[a]), r(10 * b), r(10 * se),
                             r(p_two_sided(b / se), 4)])
    return table(["definition", "start", "end", "n_years", "change_pp",
                  "trend_pp_per_decade", "hac_se", "p_value"], body)


def t_start_summary(s):
    """Counts over every start year: how often each definition shows a fall."""
    body = []
    for k, ser in s.items():
        last = max(y for y in ser if y <= LAST)
        for end, lo, hi in ((2000, 1947, 1990), (last, 1947, 1999), (last, 2000, last - 10)):
            neg = down = up = n = 0
            chg = []
            for a in range(lo, hi + 1):
                ys = list(range(a, end + 1))
                if any(y not in ser for y in ys):
                    continue
                v = [ser[y] for y in ys]
                b, se, _, _ = ols_hac(ys, v)
                n += 1
                chg.append((v[-1] - v[0], a))
                neg += v[-1] < v[0]
                sig = p_two_sided(b / se) < 0.05
                down += b < 0 and sig
                up += b > 0 and sig
            if n:
                body.append([k, lo, hi, end, n, neg, down, up, r(min(chg)[0]), min(chg)[1],
                             r(max(chg)[0]), max(chg)[1]])
    return table(["definition", "start_from", "start_to", "end", "start_years_tested", "end_below_start",
                  "trend_down_p05", "trend_up_p05", "largest_fall_pp", "largest_fall_start",
                  "smallest_fall_or_largest_rise_pp", "its_start"], body)


def t_labor_trends(s):
    """Trend tests for fixed periods with three kinds of inference."""
    body = []
    for k, ser in s.items():
        for a, b in ((1948, 2000), (1948, 1979), (1970, 2000), (2000, LAST), (1948, LAST)):
            ys = [y for y in range(a, b + 1) if y in ser]
            if len(ys) != b - a + 1:
                continue
            v = [ser[y] for y in ys]
            b1, se1, l1, n = ols_hac(ys, v)
            _, se2, l2, _ = ols_hac(ys, v, max(3, n // 5))
            m, se3 = mean_hac([v[i] - v[i - 1] for i in range(1, n)])
            body.append([k, a, b, n, r(10 * b1), l1, r(10 * se1), r(p_two_sided(b1 / se1), 4),
                         l2, r(10 * se2), r(p_two_sided(b1 / se2), 4),
                         r(10 * m), r(10 * se3), r(p_two_sided(m / se3), 4),
                         r(p_two_sided_t(m / se3, n - 2), 4),
                         r(lag1_autocorr(ys, v), 2)])
    return table(["definition", "start", "end", "n", "ols_pp_per_decade",
                  "nw_lags_short", "nw_se_short", "p_short",
                  "nw_lags_long", "nw_se_long", "p_long",
                  "mean_change_pp_per_decade", "mean_change_se", "p_mean_change", "p_mean_change_small_sample",
                  "residual_lag1_autocorr"], body)


def t_bls_vintages():
    """BLS percent level (September 2026 vintage) beside the index (December 2026)."""
    lv, ix = (q_to_annual(quarterly(n)) for n in ("bls_ted_nfb_labor_share_pct", "fred_PRS85006173"))
    k = sum(lv[y] / ix[y] for y in range(1947, 2021)) / 74
    return table(["year", "level_pct_sep2026_vintage", "index_2017_100_dec2026_vintage",
                  "level_implied_by_dec2026_index", "difference_pp"],
                 [[y, r(lv[y]), r(ix[y]), r(k * ix[y]), r(k * ix[y] - lv[y])] for y in sorted(lv)])


def t_kinks(s):
    body = []
    for k, ser in s.items():
        ser = {y: v for y, v in ser.items() if 1947 <= y <= LAST}
        if len(ser) < 60:
            continue
        sc = kink_scan(ser)
        best = min(sc, key=lambda z: z[1])
        close = [z[0] for z in sc if z[1] <= 1.05 * best[1]]
        at73 = next(z for z in sc if z[0] == 1973)
        body.append([k, min(ser), max(ser), sc[0][0], sc[-1][0], best[0], r(best[2]), r(best[3]),
                     min(close), max(close), r(at73[1] / best[1], 2), r(at73[2]), r(at73[3])])
    return table(["definition", "from", "to", "first_candidate", "last_candidate", "best_kink_year",
                  "slope_before_pp_decade", "slope_after_pp_decade",
                  "within_5pct_ssr_min_year", "within_5pct_ssr_max_year",
                  "ssr_1973_over_best", "slope_before_1973", "slope_after_1973"], body)


def t_shares(parts, denom, getter, years):
    body = []
    for y in years:
        dn = denom(y)
        v = [100 * getter(p, y) / dn for p in parts]
        body.append([y] + [r(x) for x in v] + [r(sum(v))])
    return table(["year"] + [p[0] for p in parts] + ["sum"], body)


def t_reconciliation_changes(d):
    """How each part of GDI, NDI and nonfinancial corporate value added moved."""
    body = []

    def block(name, parts, get, den, windows):
        for a, b in windows:
            tot = 0.0
            for p in parts:
                x = 100 * get(p, b) / den(b) - 100 * get(p, a) / den(a)
                tot += x
                body.append([name, a, b, p[0], r(100 * get(p, a) / den(a)),
                             r(100 * get(p, b) / den(b)), r(x)])
            body.append([name, a, b, "sum_of_changes", "", "", r(tot)])

    w = [(1948, 1979), (1948, 2000), (1979, 2000), (2000, 2019), (2000, LAST), (1979, LAST), (1948, LAST)]
    g = lambda p, y: p[1](d, y)
    n = lambda p, y: d[p[1]][y]
    block("gdi", GDI_PARTS, g, lambda y: d["gdi"][y], w)
    block("ndi", [p for p in GDI_PARTS if p[0] != "consumption_of_fixed_capital"], g,
          lambda y: d["gdi"][y] - d["cfc"][y], w)
    block("nonfinancial_corporate_gross", NFC_PARTS, n, lambda y: d["n_gva"][y], w)
    block("nonfinancial_corporate_net",
          [p for p in NFC_PARTS if p[0] != "consumption_of_fixed_capital"], n,
          lambda y: d["n_gva"][y] - d["n_cfc"][y], w)
    return table(["denominator", "start", "end", "component", "start_share", "end_share", "change_pp"], body)


# ---------------------------------------------------------------- incomes

def drop_flat_tail(ser):
    """WID carries its last estimate forward. Keep the first year of a flat tail only."""
    ys = sorted(ser)
    while len(ys) > 1 and ser[ys[-1]] == ser[ys[-2]]:
        ys.pop()
    return {y: ser[y] for y in ys}


def load_income():
    cbo = annual("tpc_cbo_income_share_before", "top1")
    rt = annual("tpc_cbo_avg_tax_rate_total", "top1")
    ra = annual("tpc_cbo_avg_tax_rate_total", "all")
    return {
        "census_gini": fred("GINIALLRH"),
        "census_gini_pre2013_method": annual("census_p60_249_a2", "gini"),
        "census_top5": annual("census_p60_249_a2", "top5"),
        "census_top20": annual("census_p60_249_a2", "highest"),
        "cbo_top1_before": cbo,
        "cbo_top1_less_fed_tax": {y: cbo[y] * (100 - rt[y]) / (100 - ra[y]) for y in cbo},
        "wid_top1_pretax": drop_flat_tail(annual("wid_owid_us_top1_pretax")),
        "wid_top1_posttax": drop_flat_tail(annual("wid_owid_us_top1_posttax")),
        "wid_top10_pretax": drop_flat_tail(annual("wid_owid_us_top10_pretax")),
        "as24_top1_fiscal": annual("auten_splinter_2024_a1", "fiscal_incl_cg"),
        "as24_top1_pretax": annual("auten_splinter_2024_a1", "pretax"),
        "as24_top1_aftertax": annual("auten_splinter_2024_a1", "aftertax"),
        "as25_top1_pretax": annual("auten_splinter_2025_update_a1", "top1_pretax", 100),
        "as25_top1_aftertax": annual("auten_splinter_2025_update_a1", "top1_aftertax", 100),
        "as25_gini_pretax": annual("auten_splinter_2025_update_a1", "gini_pretax"),
        "as25_gini_aftertax": annual("auten_splinter_2025_update_a1", "gini_aftertax"),
    }


def t_wide(series, years, digits=3):
    keys = list(series)
    return table(["year"] + keys, [[y] + [r(series[k].get(y), digits) for k in keys] for y in years])


def t_income_changes(inc):
    body = []
    for k, ser in inc.items():
        for a, b in ((1962, 1979), (1962, 2019), (1979, 1989), (1979, 2000), (1989, 2019), (2000, 2019),
                     (1979, 2019), (1979, 2022), (1967, 1992), (1993, 2012), (2013, 2025)):
            if a in ser and b in ser:
                ys = [y for y in range(a, b + 1) if y in ser]
                sl, se, _, n = ols_hac(ys, [ser[y] for y in ys])
                body.append([k, a, b, r(ser[a]), r(ser[b]), r(ser[b] - ser[a]),
                             r(10 * sl, 4), r(10 * se, 4), n])
    return table(["series", "start", "end", "start_value", "end_value", "change",
                  "trend_per_decade", "hac_se", "n"], body)


def t_income_starts(inc):
    """Rise to 2019 in top 1% shares from every start year, both research camps."""
    keys = ["wid_top1_pretax", "as25_top1_pretax", "as24_top1_pretax", "cbo_top1_before",
            "wid_top1_posttax", "as25_top1_aftertax", "as24_top1_aftertax", "cbo_top1_less_fed_tax"]
    body = []
    for y in range(1960, 2015):
        body.append([y] + [r(inc[k][2019] - inc[k][y] if y in inc[k] else None, 2) for k in keys])
    return table(["start_year"] + [k + "_change_to_2019_pp" for k in keys], body)


def dispute(inc):
    """Published component estimates from both sides, 2019, percentage points."""
    it = {(x["item"], x["source"], x["year"]): float(x["value"]) for x in rows("top1_dispute_published")}
    names = ["Partnership excess depreciation", "S-corporation excess depreciation", "Underreported income",
             "Pension retirement income", "Corporate retained earnings", "Consumption taxes",
             "Government consumption (aftertax)", "Government deficit (aftertax)"]
    t2 = rows("psz2026_table2")
    item = [x for x in t2 if "combined" not in x["item"] and x["item"] not in ("Residual", "Total gap")]
    total = {(x["panel"], x["item"]): x for x in t2}
    body, sums = [], [0.0, 0.0, 0.0]
    for n, x in zip(names, item, strict=True):
        p = it[(f"{n} PSZ estimate", "PSZ2026", "2019")]
        one = it.get((f"{n} AS estimate", "AS2026", "2019"))
        lo = one if one is not None else it[(f"{n} AS low", "AS2026", "2019")]
        hi = one if one is not None else it[(f"{n} AS high", "AS2026", "2019")]
        sums = [sums[0] + p, sums[1] + lo, sums[2] + hi]
        body.append([n, x["pct_national_income"], x["as_top1_share_of_item"], x["psz_top1_share_of_item"],
                     r(p, 2), x["trend_gap_1979_2019_pp"], r(lo, 2), r(hi, 2)])
    e = total[("posttax", "Eight items combined")]
    body.append(["Eight components, PSZ printed total; reply summed", e["pct_national_income"],
                 e["as_top1_share_of_item"], e["psz_top1_share_of_item"], e["gap_2019_pp"],
                 e["trend_gap_1979_2019_pp"], r(sums[1], 2), r(sums[2], 2)])
    for panel in ("pretax", "posttax"):
        g = total[(panel, "Total gap")]
        body.append([f"Total gap in {panel} share, PSZ less AS 2024 (PSZ 2026)", "", "", "", g["gap_2019_pp"],
                     g["trend_gap_1979_2019_pp"], "", ""])
    for label, a, b in (
            ("Series gap pretax (WID less AS 2024)", "wid_top1_pretax", "as24_top1_pretax"),
            ("Series gap pretax (WID less AS 2025 update)", "wid_top1_pretax", "as25_top1_pretax"),
            ("Series gap aftertax (WID less AS 2024)", "wid_top1_posttax", "as24_top1_aftertax"),
            ("Series gap aftertax (WID less AS 2025 update)", "wid_top1_posttax", "as25_top1_aftertax")):
        body.append([label, "", "", "", r(inc[a][2019] - inc[b][2019], 2),
                     r(inc[a][2019] - inc[b][2019] - inc[a][1979] + inc[b][1979], 2), "", ""])
    return table(["component_2019", "size_pct_national_income", "as_top1_share_of_item_pct",
                  "psz_top1_share_of_item_pct", "psz_effect_on_as_top1_pp",
                  "psz_effect_on_1979_2019_rise_pp", "as_reply_low_pp", "as_reply_high_pp"], body)


# ---------------------------------------------------------------- wealth

def load_wealth():
    dfa = {k: q_to_annual(quarterly(f"fred_{s}")) for k, s in (
        ("dfa_top01", "WFRBSTP1300"), ("dfa_top1", "WFRBST01134"), ("dfa_next9", "WFRBSN09161"),
        ("dfa_next40", "WFRBSN40188"), ("dfa_bottom50", "WFRBSB50215"))}
    dfa["wid_top1"] = drop_flat_tail(annual("wid_owid_us_wealth_top1"))
    dfa["scf_bulletin_top1"] = annual("fed_scf_top1_wealth", "bulletin_top1", 100)
    dfa["scf_augmented_top1"] = annual("fed_scf_top1_wealth", "augmented_top1", 100)
    dfa["dfa_top1_vintage_2020"] = annual("fed_wealth_top1_compare_2020", "dfa_2020_vintage", 100)
    dfa["szz_top1"] = annual("fed_wealth_top1_compare_2020", "szz", 100)
    return dfa


def t_dfa_vintages():
    """October 2026 snapshot in the earlier pack versus the current vintage."""
    now = {"top1_net_worth_share": quarterly("fred_WFRBST01134"),
           "bottom50_net_worth_share": quarterly("fred_WFRBSB50215")}
    body = []
    with (HERE / "data" / "verified-observations.csv").open(encoding="utf-8", newline="") as h:
        for o in csv.DictReader(h):
            if o["source_id"] == "FED-DFA":
                y, q = o["period"].split("Q")
                v = now[o["measure_id"]][f"{y}-{(int(q) - 1) * 3 + 1:02d}-01"]
                body.append([o["measure_id"], o["period"], o["vintage"], o["value"], "2026-12-18", r(v, 1),
                             r(v - float(o["value"]), 1)])
    return table(["measure", "period", "old_vintage", "old_value", "new_vintage", "new_value", "revision_pp"], body)


# ---------------------------------------------------------------- executive pay

def load_ceo():
    return {
        "epi_realized": annual("epi_ceo_fig_a", "realized"),
        "epi_granted": annual("epi_ceo_fig_a", "granted"),
        "epi_ceo_to_top01_wage": annual("epi_ceo_top01_fig_e", "ceo_to_top01_wage"),
        "frydman_saks_top3": annual("frydman_saks_fig1", "ratio_to_avg_earnings"),
    }


def straight_line_runs(ser, tol=0.11, minimum=3):
    """Stretches of years whose steps are equal within rounding: a sign of interpolation."""
    ys = sorted(ser)
    out, i = [], 0
    while i < len(ys) - 1:
        step = ser[ys[i + 1]] - ser[ys[i]]
        j = i + 1
        while j + 1 < len(ys) and abs((ser[ys[j + 1]] - ser[ys[j]]) - step) <= tol:
            j += 1
        if j - i >= minimum:
            out.append((ys[i], ys[j], (ser[ys[j]] - ser[ys[i]]) / (j - i)))
        i = j
    return out


def t_ceo_changes(c):
    body = []
    for k, ser in c.items():
        for a, b in ((1965, 1978), (1965, 2005), (1978, 2005), (1965, 2025), (1978, 2025), (1989, 2005), (2000, 2005),
                     (2000, 2023), (2000, 2025), (2007, 2025), (2019, 2025)):
            if a in ser and b in ser:
                body.append([k, a, b, r(ser[a], 2), r(ser[b], 2), r(ser[b] / ser[a], 2),
                             r(100 * (ser[b] / ser[a] - 1), 1)])
    for k in ("epi_realized", "epi_granted", "epi_ceo_to_top01_wage", "frydman_saks_top3"):
        peak = max(c[k], key=c[k].get)
        last = max(c[k])
        body.append([k + "_peak", peak, last, r(c[k][peak], 2), r(c[k][last], 2), r(c[k][last] / c[k][peak], 2),
                     r(100 * (c[k][last] / c[k][peak] - 1), 1)])
    return table(["series", "start", "end", "start_ratio", "end_ratio", "multiple", "percent_change"], body)


def t_ceo_runs(c):
    body = []
    for k in ("epi_realized", "epi_granted", "epi_ceo_to_top01_wage", "frydman_saks_top3"):
        for a, b, st in straight_line_runs({y: v for y, v in c[k].items() if y <= 1995},
                                           0.11 if k != "epi_ceo_to_top01_wage" else 0.011):
            body.append([k, a, b, b - a, r(st, 3)])
    return table(["series", "from", "to", "equal_steps", "step"], body)


# ---------------------------------------------------------------- payouts

def load_payouts(d):
    net = annual("fred_NCBCEBA027N", scale=0.001)
    capex = annual("fred_BOGZ1FA105050005A", scale=0.001)
    sp_b, sp_d = annual("spdji_buybacks_annual", "buybacks"), annual("spdji_buybacks_annual", "dividends")
    q = {}
    for x in rows("spdji_buybacks_quarterly"):
        q.setdefault(int(x["quarter_end"][:4]), []).append((float(x["buybacks"]), float(x["dividends"])))
    for y, v in q.items():
        if len(v) == 4 and y not in sp_b:
            sp_b[y], sp_d[y] = sum(a for a, _ in v), sum(b for _, b in v)
    fed = {}
    for x in rows("feds2017_gross_equity"):
        fed.setdefault(int(x["quarter"][:4]), []).append(
            (float(x["gross_issuance_pct_gdp"]), float(x["gross_retirements_pct_gdp"])))
    fed = {y: [sum(c) for c in zip(*v)] for y, v in fed.items() if len(v) == 4}
    out = []
    for y in range(1946, LAST + 1):
        gdp, div, iss = d["gdp"][y], d["n_div"][y], net[y]
        after = d["n_profit"][y] - d["n_tax"][y]
        out.append({
            "year": y, "nfc_net_dividends_bn": div, "nfc_net_equity_issuance_bn": iss,
            "nfc_net_payout_bn": div - iss, "nfc_after_tax_profit_bn": after, "nfc_capex_bn": capex[y],
            "dividends_pct_gdp": pct(div, gdp), "net_issuance_pct_gdp": pct(iss, gdp),
            "net_payout_pct_gdp": pct(div - iss, gdp), "capex_pct_gdp": pct(capex[y], gdp),
            "after_tax_profit_pct_gdp": pct(after, gdp),
            "dividends_pct_profit": pct(div, after), "net_payout_pct_profit": pct(div - iss, after),
            "capex_pct_nfc_gva": pct(capex[y], d["n_gva"][y]),
            "nfc_tax_pct_pretax_profit": pct(d["n_tax"][y], d["n_profit"][y]),
            "sp500_buybacks_bn": sp_b.get(y), "sp500_dividends_bn": sp_d.get(y),
            "sp500_gross_payout_pct_gdp": pct(sp_b[y] + sp_d[y], gdp) if y in sp_b else None,
            "sp500_buybacks_pct_gdp": pct(sp_b[y], gdp) if y in sp_b else None,
            "fed2017_gross_issuance_pct_gdp": fed[y][0] if y in fed else None,
            "fed2017_gross_retirements_pct_gdp": fed[y][1] if y in fed else None,
        })
    return out


def t_payouts(p):
    keys = list(p[0])
    return table(keys, [[x["year"]] + [r(x[k], 2) for k in keys[1:]] for x in p])


def t_payout_periods(p):
    keys = ["dividends_pct_gdp", "net_issuance_pct_gdp", "net_payout_pct_gdp", "after_tax_profit_pct_gdp",
            "capex_pct_gdp", "capex_pct_nfc_gva", "dividends_pct_profit", "net_payout_pct_profit",
            "nfc_tax_pct_pretax_profit"]
    body = []
    for a, b in ((1946, 1981), (1960, 1981), (1970, 1981), (1983, 2000), (1983, LAST), (2001, 2019), (2020, LAST),
                 (2007, LAST)):
        sel = [x for x in p if a <= x["year"] <= b]
        out = []
        for k in keys:
            if k.endswith("pct_profit") and k != "nfc_tax_pct_pretax_profit":
                n = "nfc_net_dividends_bn" if k.startswith("dividends") else "nfc_net_payout_bn"
                out.append(100 * sum(x[n] for x in sel) / sum(x["nfc_after_tax_profit_bn"] for x in sel))
            else:
                out.append(sum(x[k] for x in sel) / len(sel))
        body.append([a, b, len(sel)] + [r(v, 2) for v in out])
    return table(["from", "to", "n_years"] + keys, body)


# ---------------------------------------------------------------- investment, gross and net

INVEST = {  # key: (label, gross series, net series). Net = gross less BEA depreciation.
    "nonres": ("Private nonresidential fixed investment (BEA)", "PNFIA", "A593RC1A027NBEA"),
    "business": ("Private domestic business investment, with inventories and rental housing (BEA)",
                 "W987RC1A027NBEA", "W790RC1A027NBEA"),
}
PERIODS = ((1946, 1981), (1960, 1981), (1970, 1981), (1983, 2000), (1983, LAST), (2001, 2019), (2020, LAST),
           (2007, LAST))


def load_investment(d):
    """Percent of GDP. The third pair mixes two accounts: Fed capital expenditures less BEA depreciation."""
    out = {}
    for k, (_, g, n) in INVEST.items():
        g, n = fred(g), fred(n)
        ys = [y for y in g if y <= LAST]
        out[f"{k}_gross"] = {y: pct(g[y], d["gdp"][y]) for y in ys}
        out[f"{k}_depreciation"] = {y: pct(g[y] - n[y], d["gdp"][y]) for y in ys}
        out[f"{k}_net"] = {y: pct(n[y], d["gdp"][y]) for y in ys}
    capex = annual("fred_BOGZ1FA105050005A", scale=0.001)
    ys = range(1946, LAST + 1)
    out["nfc_gross"] = {y: pct(capex[y], d["gdp"][y]) for y in ys}
    out["nfc_depreciation"] = {y: pct(d["n_cfc"][y], d["gdp"][y]) for y in ys}
    out["nfc_net"] = {y: pct(capex[y] - d["n_cfc"][y], d["gdp"][y]) for y in ys}
    return out


def mean_over(ser, a, b):
    v = [ser.get(y) for y in range(a, b + 1)]
    return None if None in v else sum(v) / len(v)


def t_investment_periods(inv):
    return table(["from", "to"] + [k + "_pct_gdp" for k in inv],
                 [[a, b] + [r(mean_over(s, a, b), 2) for s in inv.values()] for a, b in PERIODS])


def investment_starts(inv):
    """Every start year from 1946 (or the first year) to ten years before the end."""
    out = []
    for k, s in inv.items():
        if k.endswith("depreciation"):
            continue
        for end in (2019, LAST):
            for a in range(max(1946, min(s)), end - 9):
                ys = list(range(a, end + 1))
                b, se, _, _ = ols_hac(ys, [s[y] for y in ys])
                m, se2 = mean_hac([s[y] - s[y - 1] for y in ys[1:]])
                out.append((k, a, end, avg3(s, end, -1) - avg3(s, a, 1), 10 * b, 10 * se, p_two_sided(b / se),
                            p_two_sided(m / se2)))
    return out


def t_investment_starts(inv):
    return table(["measure", "start", "end", "change_pp_gdp_3yr_means", "trend_pp_per_decade", "hac_se", "p_value",
                  "p_mean_change"],
                 [[*x[:3], r(x[3]), r(x[4]), r(x[5]), r(x[6], 4), r(x[7], 4)] for x in investment_starts(inv)])


def t_investment_splits(inv):
    """Average before and after every possible dividing year. No year is assumed."""
    body = []
    for k, s in inv.items():
        first = max(1946, min(s))
        for cut in range(first + 9, LAST - 9):
            a, b = mean_over(s, first, cut), mean_over(s, cut + 1, LAST)
            body.append([k, first, cut, LAST, r(a), r(b), r(b - a)])
    return table(["measure", "from", "last_year_before_split", "to", "mean_before", "mean_after", "difference_pp_gdp"], body)


def t_investment_summary(inv):
    """How many start years and dividing years give a fall."""
    st = investment_starts(inv)
    body = []
    for k, s in inv.items():
        if k.endswith("depreciation"):
            continue
        first = max(1946, min(s))
        dif = [(mean_over(s, c + 1, LAST) - mean_over(s, first, c), c) for c in range(first + 9, LAST - 9)]
        for end in (2019, LAST):
            x = [z for z in st if z[0] == k and z[2] == end]
            fell = [z[1] for z in x if z[3] < 0]
            body.append([k, end, x[0][1], x[-1][1], len(x), len(fell),
                         sum(z[4] < 0 and z[6] < 0.05 for z in x), sum(z[4] > 0 and z[6] < 0.05 for z in x),
                         sum(z[7] < 0.05 for z in x),
                         *([len(dif), sum(z[0] < 0 for z in dif), r(min(dif)[0]), r(max(dif)[0])]
                           if end == LAST else [""] * 4)])
    return table(["measure", "end", "start_from", "start_to", "start_years_tested", "end_below_start",
                  "trend_down_p05", "trend_up_p05", "mean_change_either_way_p05", "splits_tested", "splits_lower_after",
                  "lowest_split_difference_pp", "highest_split_difference_pp"], body)


# ---------------------------------------------------------------- institutions

def yearly_wage(steps, year):
    """Day-weighted statutory rate in force during a calendar year."""
    start, end = dt.date(year, 1, 1), dt.date(year + 1, 1, 1)
    total, day = 0.0, start
    while day < end:
        nxt = min([s for s, _ in steps if s > day] + [end])
        nxt = min(nxt, end)
        live = [v for s, v in steps if s <= day]
        if not live:
            return None
        total += live[-1] * (nxt - day).days
        day = nxt
    return total / (end - start).days


def load_institutions():
    steps = [(dt.date.fromisoformat(x["effective_date"]), num(x["rate_1938_act"]))
             for x in rows("dol_minimum_wage") if num(x["rate_1938_act"]) is not None]
    cpi, pce = annual("minneapolisfed_cpi_u"), fred("DPCERG3A086NBEA")
    ind = annual("tpc_individual_top_rate")
    corp = {}
    for x in rows("tpc_corporate_top_rate"):
        for y in range(int(x["start_year"]), int(x["end_year"]) + 1):
            corp[y] = float(x["top_rate"])
    u = {k: annual(f"unionstats_{k}", c) for k, c in
         (("all", "pct_members"), ("private", "pct_members"), ("public", "pct_members"))}
    cov = {**annual("epi_unionstats_all_1973_2019", "pct_covered"), **annual("unionstats_all", "pct_covered")}
    early = annual("epi_unionstats_all_1973_2019", "pct_members")
    crs = annual("crs_rl32553_a1", "pct_nonag")
    crse = annual("crs_rl32553_a1", "pct_employed")
    st, wk, idle = (annual("bls_work_stoppages", c) for c in ("stoppages", "workers_k", "days_idle_k"))
    out = {k: {} for k in ("union_nonag_crs", "union_employed_crs", "union_cps_all", "union_cps_private",
                           "union_cps_public", "coverage_cps_all", "stoppages", "stoppage_workers_k",
                           "stoppage_days_idle_k", "min_wage_nominal", "min_wage_real_cpi", "min_wage_real_pce",
                           "top_individual_rate", "top_corporate_rate")}
    for y in range(1930, 2027):
        out["union_nonag_crs"][y] = crs.get(y)
        out["union_employed_crs"][y] = crse.get(y)
        out["union_cps_all"][y] = u["all"].get(y, early.get(y))
        out["union_cps_private"][y] = u["private"].get(y)
        out["union_cps_public"][y] = u["public"].get(y)
        out["coverage_cps_all"][y] = cov.get(y)
        out["stoppages"][y], out["stoppage_workers_k"][y] = st.get(y), wk.get(y)
        out["stoppage_days_idle_k"][y] = idle.get(y)
        w = yearly_wage(steps, y) if y >= 1939 else None
        out["min_wage_nominal"][y] = w
        ok = w is not None and y in cpi and LAST in cpi
        out["min_wage_real_cpi"][y] = w * cpi[LAST] / cpi[y] if ok else None
        out["min_wage_real_pce"][y] = w * pce[LAST] / pce[y] if w is not None and y in pce else None
        out["top_individual_rate"][y], out["top_corporate_rate"][y] = ind.get(y), corp.get(y)
    return {k: {y: v for y, v in s.items() if v is not None} for k, s in out.items()}


def t_correlations(s, inst, inc):
    """Levels against yearly changes. Shown to mark the limit of co-movement evidence."""
    pairs = [("nfc_gva", s["nfc_gva"], "union_nonag_crs", inst["union_nonag_crs"]),
             ("nfc_nva", s["nfc_nva"], "union_nonag_crs", inst["union_nonag_crs"]),
             ("nfc_gva", s["nfc_gva"], "union_cps_private", inst["union_cps_private"]),
             ("comp_gdi", s["comp_gdi"], "union_nonag_crs", inst["union_nonag_crs"]),
             ("wid_top1_pretax", inc["wid_top1_pretax"], "union_nonag_crs", inst["union_nonag_crs"]),
             ("as25_top1_pretax", inc["as25_top1_pretax"], "union_nonag_crs", inst["union_nonag_crs"]),
             ("wid_top1_pretax", inc["wid_top1_pretax"], "top_individual_rate", inst["top_individual_rate"]),
             ("as24_top1_pretax", inc["as24_top1_pretax"], "top_individual_rate", inst["top_individual_rate"])]
    body = []
    for na, a, nb, b in pairs:
        ys = sorted(set(a) & set(b) & set(range(1948, LAST + 1)))
        dy = [y for y in ys if y - 1 in ys]
        body.append([na, nb, ys[0], ys[-1], len(ys), r(corr([a[y] for y in ys], [b[y] for y in ys]), 2),
                     len(dy), r(corr([a[y] - a[y - 1] for y in dy], [b[y] - b[y - 1] for y in dy]), 2)])
    return table(["series_a", "series_b", "from", "to", "n_levels", "corr_levels", "n_changes", "corr_changes"], body)


# ---------------------------------------------------------------- peers

PEERS = {"USA": ("USA", "us"), "CAN": ("CAA", "can"), "FRA": ("FRA", "fra"), "DEU": ("DEA", "deu"),
         "GBR": ("GBA", "gbr"), "JPN": ("JPA", "jpn")}


def usable_start(ser):
    """First year after any opening stretch of identical values (held-flat extrapolation)."""
    ys = sorted(ser)
    i = 0
    while i + 1 < len(ys) and ser[ys[i + 1]] == ser[ys[0]]:
        i += 1
    return ys[i] if i else ys[0]


def t_peers():
    body = []
    dens = {"USA": annual("jilpt_union_density", "usa"), "DEU": annual("jilpt_union_density", "germany"),
            "GBR": annual("jilpt_union_density", "uk"), "FRA": annual("jilpt_union_density", "france"),
            "CAN": annual("jilpt_union_density_databook2026", "canada"),
            "JPN": annual("jilpt_union_density_databook2026", "japan")}
    for c, (pwt, wid) in PEERS.items():
        ls = fred(f"LABSHP{pwt}156NRUG", 100)
        st = usable_start(ls)
        top = annual(f"wid_owid_{wid}_top1_pretax")
        for name, ser, ys in (("pwt_labor_share", {y: v for y, v in ls.items() if y >= st}, (1980, 2000, 2019, 2022)),
                              ("wid_top1_pretax", top, (1982, 2000, 2019, 2021)),
                              ("union_density", dens.get(c, {}), (2000, 2019, 2024))):
            for y in ys:
                body.append([c, name, y, r(ser.get(y), 2), st if name == "pwt_labor_share" else ""])
    return table(["country", "measure", "year", "value", "first_usable_year"], body)


def pwt_shares():
    out = {}
    for c, (pwt, _) in PEERS.items():
        ls = fred(f"LABSHP{pwt}156NRUG", 100)
        out[c] = {y: v for y, v in ls.items() if y >= usable_start(ls)}
    return out


def t_peer_starts():
    """Penn World Table change from every start year since 1980, the first year usable for all six."""
    s, body = pwt_shares(), []
    for end in (2019, 2022):
        for a in range(1980, end - 9):
            c = {k: v[end] - v[a] for k, v in s.items()}
            body.append([end, a] + [r(c[k], 2) for k in PEERS] + [1 + sum(v < c["USA"] for v in c.values())])
    return table(["end", "start"] + [k.lower() + "_change_pp" for k in PEERS] + ["us_rank_1_is_largest_fall"], body)


OECD_NAMES = {"USA": "United States", "CAN": "Canada", "FRA": "France", "DEU": "Germany", "GBR": "United Kingdom",
              "JPN": "Japan"}


def t_peer_sources():
    """The same six countries in three published sources. Definitions differ, so levels are not compared."""
    oecd = {x["country"]: x for x in rows("oecd2017_labour_share_table1")}
    s, body = pwt_shares(), []
    jil = {(x["measure"], x["country"], x["year"]): float(x["value"])
           for x in rows("jilpt_labour_share") if x["edition"] == "2026"}
    for c, name in OECD_NAMES.items():
        x = oecd[name]
        a, b = (int(v) for v in x["period"].split("-"))
        for k in ("total_economy", "excl_housing", "excl_primary", "excl_nonmarket"):
            body.append(["OECD 2017", k, c, a, b, "3-year means", r(float(x[k]), 1)])
        body.append(["Penn World Table", "whole economy, same period as OECD", c, a, b, "3-year means",
                     r(avg3(s[c], b, -1) - avg3(s[c], a, 1), 1)])
        for m in ("comp_gni", "comp_ni_factor_cost"):
            for b in (2019, 2021):
                body.append(["JILPT 2026", m + " (employees only)", c, 2005, b, "single years",
                             r(jil[(m, c, str(b))] - jil[(m, c, "2005")], 1)])
        for b in (2019, 2021):
            body.append(["Penn World Table", "whole economy, same years as JILPT", c, 2005, b, "single years",
                         r(s[c][b] - s[c][2005], 1)])
    return table(["source", "measure", "country", "start", "end", "basis", "change_pp"], body)


# ---------------------------------------------------------------- charts (static SVG)

INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def panel(series, x0, x1, y0, y1, step, left, top, w, h, unit, title):
    """One line panel. series = [(label, {year: value}, slot)]. Gaps are left as gaps."""
    px = lambda x: left + (x - x0) / (x1 - x0) * w
    py = lambda v: top + h - (v - y0) / (y1 - y0) * h
    o = [f'<text x="{left}" y="{top - 14}" fill="{INK}" font-size="13" font-weight="600">{esc(title)}</text>']
    v = y0
    while v <= y1 + 1e-9:
        o.append(f'<line x1="{left}" x2="{left + w}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke="{MUTED if v == 0 and y0 < 0 else GRID}" stroke-width="1"/>')
        o.append(f'<text x="{left - 6}" y="{py(v) + 4:.1f}" fill="{MUTED}" font-size="11" text-anchor="end">{v:g}{unit}</text>')
        v += step
    for x in range(x0 - x0 % 10 + (10 if x0 % 10 else 0), x1 + 1, 10):
        o.append(f'<text x="{px(x):.1f}" y="{top + h + 16}" fill="{MUTED}" font-size="11" text-anchor="middle">{x}</text>')
    ends = []
    for label, ser, slot in series:
        ys = [y for y in sorted(ser) if x0 <= y <= x1]
        run, prev = [], None
        for y in ys + [None]:
            if y is None or (prev is not None and y != prev + 1):
                if len(run) > 1:
                    o.append(f'<polyline fill="none" stroke="{SLOTS[slot]}" stroke-width="2" stroke-linejoin="round" points="{" ".join(run)}"><title>{esc(label)}</title></polyline>')
                run = []
            if y is not None:
                run.append(f"{px(y):.1f},{py(ser[y]):.1f}")
                prev = y
        ends.append([py(ser[ys[-1]]), px(ys[-1]), ser[ys[-1]], slot])
    ends.sort()
    for i in range(1, len(ends)):
        ends[i].append(max(ends[i][0], (ends[i - 1][4] if len(ends[i - 1]) > 4 else ends[i - 1][0]) + 13))
    for e in ends:
        yy = e[4] if len(e) > 4 else e[0]
        o.append(f'<circle cx="{e[1]:.1f}" cy="{e[0]:.1f}" r="3.5" fill="{SLOTS[e[3]]}" stroke="#ffffff" stroke-width="1.5"/>')
        o.append(f'<text x="{e[1] + 8:.1f}" y="{yy + 4:.1f}" fill="{INK}" font-size="11">{e[2]:.1f}</text>')
    ly = top + h + 36
    for i, (label, _, slot) in enumerate(series):
        o.append(f'<line x1="{left}" x2="{left + 18}" y1="{ly + 17 * i - 4}" y2="{ly + 17 * i - 4}" stroke="{SLOTS[slot]}" stroke-width="3"/>')
        o.append(f'<text x="{left + 25}" y="{ly + 17 * i}" fill="{INK}" font-size="12">{esc(label)}</text>')
    return "\n".join(o)


def svg(w, h, body, title, note):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'font-family="system-ui, -apple-system, Segoe UI, sans-serif" role="img">\n<title>{esc(title)}</title>\n'
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>\n'
            f'<text x="24" y="26" fill="{INK}" font-size="16" font-weight="600">{esc(title)}</text>\n{body}\n'
            f'<text x="24" y="{h - 12}" fill="{MUTED}" font-size="11">{esc(note)}</text>\n</svg>\n')


def charts(s, inc, wealth, ceo, pay, inv):
    f = {}
    f["labor-share-definitions.svg"] = svg(860, 512, panel([
        ("Nonfinancial corporate, net value added", s["nfc_nva"], 0),
        ("Nonfinancial corporate, gross value added", s["nfc_gva"], 1),
        ("BLS nonfarm business, all workers", s["bls_nfb_all"], 2),
        ("Employees plus rule A share of proprietors' income, net domestic income", s["ruleA_ndi"], 3),
        ("Employees only, gross domestic income", s["comp_gdi"], 4)],
        1947, 2025, 48, 80, 4, 60, 70, 740, 300, "%", "Percent of the stated denominator, annual"),
        "Labor share of income under five definitions, United States, 1947 to 2025",
        "Sources: BLS; BEA via FRED (vintage 2026-09-30). The axis does not start at zero. File: labor_share_annual.csv")
    f["top1-income-share.svg"] = svg(900, 440,
        panel([("World Inequality Database (Piketty, Saez, Zucman)", inc["wid_top1_pretax"], 0),
               ("Auten and Splinter, 2025 update", inc["as25_top1_pretax"], 1),
               ("CBO, before transfers and taxes", inc["cbo_top1_before"], 2)],
              1960, 2022, 0, 24, 4, 56, 74, 350, 260, "%", "Before tax") + "\n" +
        panel([("World Inequality Database, post-tax", inc["wid_top1_posttax"], 0),
               ("Auten and Splinter, 2025 update, after tax", inc["as25_top1_aftertax"], 1)],
              1960, 2022, 0, 24, 4, 496, 74, 350, 260, "%", "After tax and transfers"),
        "Top 1 percent income share: three published measures, 1960 to 2022",
        "Units differ: adults (WID), individuals (Auten and Splinter), households (CBO). Isolated early Auten and Splinter years are not drawn. File: income_concentration.csv")
    f["top1-wealth-share.svg"] = svg(860, 440, panel([
        ("Fed Distributional Financial Accounts, December 2026 vintage", wealth["dfa_top1"], 0),
        ("Fed Distributional Financial Accounts, as published in 2020", wealth["dfa_top1_vintage_2020"], 1),
        ("World Inequality Database (research series)", wealth["wid_top1"], 2)],
        1950, 2025, 0, 40, 10, 60, 70, 740, 270, "%", "Percent of household net worth, annual average"),
        "Top 1 percent share of wealth: vintages and sources, 1950 to 2025",
        "Three separate series, not joined. File: wealth_shares.csv")
    f["ceo-pay-ratio.svg"] = svg(860, 440, panel([
        ("EPI, realized pay, top 350 firms by sales", ceo["epi_realized"], 0),
        ("EPI, granted pay, top 350 firms by sales", ceo["epi_granted"], 1),
        ("Frydman and Saks, median of top 3 executives, about 100 firms", ceo["frydman_saks_top3"], 2)],
        1936, 2025, 0, 450, 50, 60, 70, 740, 270, "", "Ratio to average worker pay (denominators differ)"),
        "Executive pay relative to worker pay, 1936 to 2025",
        "EPI values between 1965 and 1992 rest on six benchmark years; the rest lie on straight lines. File: ceo_pay_ratios.csv")
    pp = {x["year"]: x for x in pay}
    f["corporate-payouts.svg"] = svg(860, 440, panel([
        ("Capital expenditures", {y: pp[y]["capex_pct_gdp"] for y in pp}, 0),
        ("Net dividends", {y: pp[y]["dividends_pct_gdp"] for y in pp}, 1),
        ("Net equity issuance (negative = shares retired on net)", {y: pp[y]["net_issuance_pct_gdp"] for y in pp}, 2)],
        1946, 2025, -6, 14, 2, 60, 70, 740, 270, "%", "Percent of GDP, nonfinancial corporations"),
        "Net payouts and investment of nonfinancial corporations, 1946 to 2025",
        "Sources: BEA and Federal Reserve Z.1 via FRED. File: corporate_payouts.csv")
    f["investment-gross-net.svg"] = svg(860, 440, panel([
        ("Gross private nonresidential fixed investment", inv["nonres_gross"], 0),
        ("Depreciation of that capital", inv["nonres_depreciation"], 1),
        ("Net private nonresidential fixed investment (gross less depreciation)", inv["nonres_net"], 2)],
        1946, 2025, 0, 16, 2, 60, 70, 740, 270, "%", "Percent of GDP"),
        "Business investment before and after depreciation, United States, 1946 to 2025",
        "Source: BEA via FRED (vintage 2026-09-30). File: investment_annual.csv")
    return f


# ---------------------------------------------------------------- build and check

def build():
    d = load_nipa()
    s = labor_shares(d)
    inc, wl, ceo = load_income(), load_wealth(), load_ceo()
    pay, inst, inv = load_payouts(d), load_institutions(), load_investment(d)
    yrs = range(1929, LAST + 1)
    ndi_parts = [p for p in GDI_PARTS if p[0] != "consumption_of_fixed_capital"]
    nfc = lambda p, y: d[p[1]][y]
    f = {
        "labor_share_annual.csv": t_wide(s, yrs),
        "labor_share_changes.csv": t_labor_changes(s),
        "labor_share_all_start_years.csv": t_labor_starts(s),
        "labor_share_start_year_summary.csv": t_start_summary(s),
        "labor_share_trend_tests.csv": t_labor_trends(s),
        "labor_share_bls_vintages.csv": t_bls_vintages(),
        "labor_share_kink_scan.csv": t_kinks(s),
        "gdi_shares.csv": t_shares(GDI_PARTS, lambda y: d["gdi"][y], lambda p, y: p[1](d, y), yrs),
        "ndi_shares.csv": t_shares(ndi_parts, lambda y: d["gdi"][y] - d["cfc"][y], lambda p, y: p[1](d, y), yrs),
        "nonfinancial_corporate_shares.csv": t_shares(NFC_PARTS, lambda y: d["n_gva"][y], nfc, yrs),
        "share_reconciliation_changes.csv": t_reconciliation_changes(d),
        "income_concentration.csv": t_wide(inc, range(1913, 2026)),
        "income_concentration_changes.csv": t_income_changes(inc),
        "income_top1_all_start_years.csv": t_income_starts(inc),
        "income_top1_dispute_2019.csv": dispute(inc),
        "wealth_shares.csv": t_wide(wl, range(1913, 2026), 2),
        "wealth_dfa_vintage_revisions.csv": t_dfa_vintages(),
        "ceo_pay_ratios.csv": t_wide(ceo, range(1936, 2026), 2),
        "ceo_pay_changes.csv": t_ceo_changes(ceo),
        "ceo_pay_interpolated_runs.csv": t_ceo_runs(ceo),
        "corporate_payouts.csv": t_payouts(pay),
        "corporate_payout_periods.csv": t_payout_periods(pay),
        "investment_annual.csv": t_wide(inv, range(1929, LAST + 1)),
        "investment_periods.csv": t_investment_periods(inv),
        "investment_all_start_years.csv": t_investment_starts(inv),
        "investment_split_years.csv": t_investment_splits(inv),
        "investment_start_year_summary.csv": t_investment_summary(inv),
        "institutions_annual.csv": t_wide(inst, range(1930, 2027)),
        "institution_correlations.csv": t_correlations(s, inst, inc),
        "peer_context.csv": t_peers(),
        "peer_labor_share_start_years.csv": t_peer_starts(),
        "peer_labor_share_sources.csv": t_peer_sources(),
    }
    return {**{OUT / k: v for k, v in f.items()},
            **{EXH / k: v for k, v in charts(s, inc, wl, ceo, pay, inv).items()}}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


CONTROL = {"manifest.csv", "verification.csv", "second_captures.csv"}


def raw_files():
    return sorted(p.name for p in RAW.glob("*.csv") if p.name not in CONTROL)


def check_manifest():
    with (RAW / "manifest.csv").open(encoding="utf-8", newline="") as h:
        man = {m["file"]: m for m in csv.DictReader(h)}
    names = raw_files()
    if set(man) != set(names):
        raise AuditError(f"manifest and raw folder differ: {sorted(set(man) ^ set(names))}")
    for n in names:
        m = man[n]
        if sha(RAW / n) != m["sha256"]:
            raise AuditError(f"hash mismatch: {n}")
        if len(rows(n[:-4])) != int(m["n_rows"]):
            raise AuditError(f"row count mismatch: {n}")
        blank = [k for k in ("source_id", "publisher", "title", "url", "units", "frequency", "coverage",
                             "vintage_or_last_updated", "retrieved_utc", "capture_route") if not m[k].strip()]
        if blank:
            raise AuditError(f"manifest gaps in {n}: {blank}")
    with (RAW / "verification.csv").open(encoding="utf-8", newline="") as h:
        ver = {v["file"] for v in csv.DictReader(h)}
    if set(names) - ver:
        raise AuditError(f"no verification row: {sorted(set(names) - ver)}")
    with (HERE / "source-inventory.csv").open(encoding="utf-8", newline="") as h:
        ids = {x["source_id"] for x in csv.DictReader(h)}
    if {m["source_id"] for m in man.values()} - ids:
        raise AuditError(f"unknown source ids: {sorted({m['source_id'] for m in man.values()} - ids)}")
    return len(names)


def check_no_missing_rows():
    """A dropped row shifts every later value (it happened once: see verification.csv)."""
    for n in raw_files():
        if n.startswith("fred_"):
            t = rows(n[:-4])
            if "year" in t[0]:
                ys = [int(x["year"]) for x in t]
                if ys != list(range(ys[0], ys[-1] + 1)):
                    raise AuditError(f"missing or repeated year: {n}")
            else:
                ds = [int(x["date"][:4]) * 4 + (int(x["date"][5:7]) - 1) // 3 for x in t]
                if ds != list(range(ds[0], ds[-1] + 1)):
                    raise AuditError(f"missing or repeated quarter: {n}")


def check_second_captures():
    with (RAW / "second_captures.csv").open(encoding="utf-8", newline="") as h:
        pts = list(csv.DictReader(h))
    cache = {}
    for p in pts:
        t = cache.setdefault(p["file"], {x[p["key_column"]]: x for x in rows(p["file"][:-4])})
        if abs(float(t[p["key"]][p["value_column"]]) - float(p["value"])) > 1e-9:
            raise AuditError(f"second capture differs: {p}")
    return len(pts)


def check_identities():
    """Published identities that tie the raw extracts to each other."""
    d = load_nipa()
    worst = max(abs(v) for _, i in nipa_identities(d) for v in i.values())
    if worst > 0.0045:
        raise AuditError(f"national accounts identity off by {worst}")
    g, n, c = (fred(k) for k in ("PNFIA", "A593RC1A027NBEA", "A753RC1A027NBEA"))
    worst = max(worst, max(abs(g[y] - n[y] - c[y]) for y in g))
    p, b, h = (fred(k) for k in ("A557RC1A027NBEA", "W790RC1A027NBEA", "W791RC1A027NBEA"))
    worst = max(worst, max(abs(p[y] - b[y] - h[y]) for y in b))
    if worst > 0.0045:
        raise AuditError(f"investment identity off by {worst}")
    g = fred("W987RC1A027NBEA")  # gross less net is depreciation: it must rise and track the nonresidential figure
    dep = {y: g[y] - b[y] for y in b}
    if any(dep[y] <= dep[y - 1] for y in dep if y > 1960) or any(abs(dep[y] / c[y] - 1) > 0.035 for y in dep):
        raise AuditError("gross and net business investment do not fit together")
    t = {x["country"]: x for x in rows("oecd2017_labour_share_table1")}
    for k in ("total_economy", "excl_housing", "excl_primary", "excl_nonmarket"):
        if abs(sum(float(t[x][k]) for x in (*OECD_NAMES.values(), "Italy")) / 7 - float(t["G7"][k])) > 0.0501:
            raise AuditError(f"OECD G7 average {k}")
    ed = {(x["edition"], x["measure"], x["country"], x["year"]): float(x["value"]) for x in rows("jilpt_labour_share")}
    for (e, m, c, y), v in ed.items():
        if e == "2024" and c in ("USA", "CAN") and y <= "2020" and ("2026", m, c, y) in ed:
            if abs(v - ed[("2026", m, c, y)]) > 0.101:
                raise AuditError(f"JILPT editions differ {m} {c} {y}")
    for y, v in d["nos_total"].items():
        if abs(v - d["nos_private"][y] - d["gov_surplus"][y]) > 0.0015:
            raise AuditError(f"operating surplus identity {y}")
    # nonfinancial corporate labor share: BEA level against the BLS index
    b = q_to_annual(quarterly("fred_PRS88003173"))
    ratio = [pct(d["n_comp"][y], d["n_gva"][y]) / b[y] for y in b if y <= LAST]
    if max(ratio) / min(ratio) - 1 > 0.0015:
        raise AuditError("BEA and BLS nonfinancial corporate labor shares disagree")
    # BLS percent level against BLS index (vintages differ from 2023 on)
    lv, ix = quarterly("bls_ted_nfb_labor_share_pct"), quarterly("fred_PRS85006173")
    k = sum(lv[q] / ix[q] for q in lv) / len(lv)
    early = max(abs(lv[q] - k * ix[q]) for q in lv if q < "2021-10-01")
    if early > 0.07:
        raise AuditError(f"BLS level and index disagree by {early}")
    for y in range(1989, 2027):
        for m in ("01", "04", "07", "10"):
            v = [quarterly_cache(f"fred_WFRBS{x}").get(f"{y}-{m}-01") for x in ("T01134", "N09161", "N40188", "B50215")]
            if None not in v and abs(sum(v) - 100) > 0.15:
                raise AuditError(f"wealth shares do not sum: {y}-{m}")
    a, p, g = ({x["year"]: x for x in rows(f"unionstats_{n}")} for n in ("all", "private", "public"))
    for y in a:
        for c in ("employment_k", "members_k", "covered_k"):
            if abs(float(a[y][c]) - float(p[y][c]) - float(g[y][c])) > 0.25:
                raise AuditError(f"union counts {y} {c}")
        for t in (a[y], p[y], g[y]):
            for c, q in (("members_k", "pct_members"), ("covered_k", "pct_covered")):
                if abs(100 * float(t[c]) / float(t["employment_k"]) - float(t[q])) > 0.0502:
                    raise AuditError(f"union rate {y} {q}")
    q, n = quarterly("fred_NCBCEBQ027S"), annual("fred_NCBCEBA027N")
    for y, v in q_to_annual(q).items():
        if abs(v - n[y]) > 1:
            raise AuditError(f"net equity issuance {y}")
    # PSZ 2026 Table 2: size x difference in top 1 percent share = contribution to the gap
    for x in rows("psz2026_table2"):
        if x["pct_national_income"]:
            v = float(x["pct_national_income"]) * (float(x["psz_top1_share_of_item"])
                                                   - float(x["as_top1_share_of_item"])) / 100
            if abs(v - float(x["gap_2019_pp"])) > 0.08:
                raise AuditError(f"PSZ Table 2 {x['item']}")
    # Fed 2017 gross equity file: quarterly flow over annual-rate GDP, so four quarters sum to a year
    p = {x["year"]: x for x in load_payouts(d)}
    for y in (1997, 1998, 1999):
        gap = p[y]["fed2017_gross_issuance_pct_gdp"] - p[y]["fed2017_gross_retirements_pct_gdp"]
        if abs(gap - p[y]["net_issuance_pct_gdp"]) > 0.16:
            raise AuditError(f"gross and net equity issuance {y}")
    t, s = (annual("tpc_cbo_avg_tax_rate_total", c) for c in ("all", "highest"))
    sh = {x["year"]: x for x in rows("tpc_cbo_income_share_before")}
    rt = {x["year"]: x for x in rows("tpc_cbo_avg_tax_rate_total")}
    by = {x["year"]: x for x in rows("tpc_cbo_tax_rate_by_type")}
    for y in sh:
        five = sum(float(sh[y][c]) * float(rt[y][c]) for c in ("lowest", "second", "middle", "fourth", "highest")) / 100
        four = sum(float(sh[y][c]) * float(rt[y][c]) for c in ("p81_90", "p91_95", "p96_99", "top1")) / float(sh[y]["highest"])
        if abs(five - t[int(y)]) > 0.2 or abs(four - s[int(y)]) > 0.12:
            raise AuditError(f"CBO rates and shares {y}")
    for y in by:
        for grp in ("middle", "top1"):
            if abs(sum(float(by[y][f"{grp}_{c}"]) for c in ("individual", "payroll", "corporate", "excise"))
                   - float(rt[y][grp])) > 0.21:
                raise AuditError(f"tax rate by type {y} {grp}")
    for x in rows("census_p60_249_a2"):
        if abs(sum(float(x[c]) for c in ("lowest", "second", "third", "fourth", "highest")) - 100) > 0.21:
            raise AuditError(f"census shares {x['year']}")
        if x["year"] != "2013" and abs(float(x["gini"]) - fred("GINIALLRH")[int(x["year"])]) > 1e-9:
            raise AuditError(f"census gini {x['year']}")
    qs = {}
    for x in rows("spdji_buybacks_quarterly"):
        qs.setdefault(x["quarter_end"][:4], []).append(x)
    for x in rows("spdji_buybacks_annual"):
        if len(qs.get(x["year"], [])) == 4:
            for c in ("dividends", "buybacks"):
                if abs(sum(float(z[c]) for z in qs[x["year"]]) - float(x[c])) > 0.03:
                    raise AuditError(f"S&P {c} {x['year']}")
    return worst


_CACHE = {}


def quarterly_cache(name):
    return _CACHE.setdefault(name, quarterly(name))


def check_snapshot():
    """The 2026-10-24 snapshot of 40 published anchors is kept unchanged."""
    with (HERE / "data" / "verified-observations.csv").open(encoding="utf-8", newline="") as h:
        obs = list(csv.DictReader(h))
    if len(obs) != 40 or len({o["observation_id"] for o in obs}) != 40:
        raise AuditError("snapshot of 2026-10-24 changed")
    return len(obs)


def check():
    n = check_manifest()
    check_no_missing_rows()
    pts = check_second_captures()
    worst = check_identities()
    snap = check_snapshot()
    files = build()
    stale = [str(p.relative_to(HERE)) for p, t in files.items()
             if not p.exists() or p.read_text(encoding="utf-8") != t]
    extra = [p.name for f in (OUT, EXH) for p in f.iterdir() if p not in files and p.suffix in (".csv", ".svg")]
    if stale or extra:
        raise AuditError(f"outputs differ from a rebuild: {stale} unexpected: {extra}")
    print(json.dumps({"validation": "passed", "raw_files": n, "second_capture_points": pts,
                      "largest_national_accounts_residual_usd_bn": round(worst, 4),
                      "snapshot_observations": snap, "outputs_rebuilt_identically": len(files),
                      "note": "Hashes cover saved extracts, not publisher files. No causal claim is tested."}, indent=2))


def refresh_manifest():
    p = RAW / "manifest.csv"
    with p.open(encoding="utf-8", newline="") as h:
        rd = csv.DictReader(h)
        head, body = rd.fieldnames, list(rd)
    for m in body:
        m["sha256"], m["n_rows"] = sha(RAW / m["file"]), len(rows(m["file"][:-4]))
    p.write_text(table(head, [[m[k] for k in head] for m in body]), encoding="utf-8")
    print(f"manifest: {len(body)} rows")


def main(argv):
    cmd = argv[1] if len(argv) == 2 else ""
    if cmd == "build":
        for p, t in build().items():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(t, encoding="utf-8")
        print("built")
    elif cmd in ("--check", "check", "validate"):
        try:
            check()
        except AuditError as e:
            print(f"R3 check failed: {e}", file=sys.stderr)
            return 1
    elif cmd == "manifest":
        refresh_manifest()
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
