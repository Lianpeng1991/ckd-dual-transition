# -*- coding: utf-8 -*-
"""Exact three-factor Das Gupta decomposition (all 6 orderings).

The previous implementation in advanced_analysis.py used a midpoint
(two-point) approximation that does not sum exactly to the observed change.
Here each factor effect is the average marginal effect over all 3! = 6
substitution orders, which partitions B1-B0 exactly.
"""
import csv, os, json, itertools, math
from collections import defaultdict

ROOT = r"D:/学习/亚洲5国CKD"
AGE_FILES = [
    os.path.join(ROOT, "主数据-年龄分组", "中国及台湾CKD-年龄组-cause.csv"),
    os.path.join(ROOT, "主数据-年龄分组", "印度和乌兹别克斯坦CKD年龄分组cause.csv"),
    os.path.join(ROOT, "主数据-年龄分组", "日本和印度尼西亚CKD年龄组cause.csv"),
]
LOCS = ["Japan", "Taiwan", "China", "Indonesia", "Uzbekistan", "India"]

def fnum(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None

def read_rows(path):
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        for row in csv.DictReader(fh):
            yield row

def get_age_numbers():
    num = defaultdict(dict)
    rate = defaultdict(dict)
    for fp in AGE_FILES:
        for row in read_rows(fp):
            loc = row["location_name"]
            if loc not in LOCS:
                continue
            if row["measure_name"] == "Deaths":
                meas = "Deaths"
            elif row["measure_name"].startswith("DALY"):
                meas = "DALYs"
            else:
                continue
            if row["sex_name"] != "Both" or row["cause_name"] != "Chronic kidney disease":
                continue
            age, yr = row["age_name"], int(row["year"])
            v = fnum(row["val"])
            if v is None:
                continue
            if yr not in (1990, 2023):
                continue
            if row["metric_name"] == "Number":
                num[(loc, meas, yr)][age] = v
            elif row["metric_name"] == "Rate":
                rate[(loc, meas, yr)][age] = v
    return num, rate

def decompose(num, rate, loc, meas):
    n0 = num.get((loc, meas, 1990), {})
    n1 = num.get((loc, meas, 2023), {})
    r0 = rate.get((loc, meas, 1990), {})
    r1 = rate.get((loc, meas, 2023), {})
    ages = sorted(set(n0) & set(n1) & set(r0) & set(r1))
    if not ages:
        return None

    def pop_at(nn, rr):
        return {a: nn[a] / (rr[a] / 100000.0) for a in ages if rr[a] > 0}

    P0 = pop_at(n0, r0)
    P1 = pop_at(n1, r1)
    common = sorted(set(P0) & set(P1))
    if not common:
        return None
    T0 = sum(P0[a] for a in common)
    T1 = sum(P1[a] for a in common)
    A0 = {a: P0[a] / T0 for a in common}
    A1 = {a: P1[a] / T1 for a in common}
    R0 = {a: r0[a] / 100000.0 for a in common}
    R1 = {a: r1[a] / 100000.0 for a in common}

    # B(sP, sA, sR) with s in {0,1} selecting base/current
    def B(sP, sA, sR):
        P = T0 if sP == 0 else T1
        A = A0 if sA == 0 else A1
        R = R0 if sR == 0 else R1
        return sum(P * A[a] * R[a] for a in common)

    factors = ("P", "A", "R")
    selects = {"P": 0, "A": 1, "R": 2}
    eff = {f: 0.0 for f in factors}
    perms = list(itertools.permutations(factors))
    for order in perms:
        state = [0, 0, 0]
        prev = B(0, 0, 0)
        for f in order:
            j = selects[f]
            state[j] = 1
            cur = B(state[0], state[1], state[2])
            eff[f] += (cur - prev)
            prev = cur
    for f in eff:
        eff[f] /= len(perms)

    B0 = sum(n0[a] for a in common)
    B1 = sum(n1[a] for a in common)
    delta = B1 - B0
    s = eff["P"] + eff["A"] + eff["R"]
    return {
        "loc": loc, "measure": meas,
        "B1990": round(B0, 0), "B2023": round(B1, 0), "delta": round(delta, 0),
        "pop_growth": round(eff["P"], 0),
        "pop_ageing": round(eff["A"], 0),
        "epidemiological": round(eff["R"], 0),
        "pct_pop": round(100 * eff["P"] / delta, 1) if delta else None,
        "pct_age": round(100 * eff["A"] / delta, 1) if delta else None,
        "pct_epi": round(100 * eff["R"] / delta, 1) if delta else None,
        "sum_check": round(s - delta, 6),
        "n_ages": len(common),
    }

if __name__ == "__main__":
    num, rate = get_age_numbers()
    out = {}
    for loc in LOCS:
        out[loc] = {}
        for meas in ("Deaths", "DALYs"):
            out[loc][meas] = decompose(num, rate, loc, meas)
    with open("dasgupta_exact_result.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
    for loc in LOCS:
        for meas in ("Deaths", "DALYs"):
            d = out[loc][meas]
            if not d:
                continue
            print(f"{loc:12s} {meas:6s} {d['B1990']:.0f}->{d['B2023']:.0f} "
                  f"delta={d['delta']:.0f} pop={d['pop_growth']:.0f}({d['pct_pop']}%) "
                  f"age={d['pop_ageing']:.0f}({d['pct_age']}%) "
                  f"epi={d['epidemiological']:.0f}({d['pct_epi']}%) "
                  f"sum={d['pct_pop']+d['pct_age']+d['pct_epi']:.1f}% "
                  f"resid={d['sum_check']}")
