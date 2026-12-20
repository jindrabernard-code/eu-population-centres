"""Regional convergence of GDP per inhabitant: beta, sigma and Theil decomposition.

Reads data/nuts_annual.csv and data/nuts_points.csv and writes
  results/convergence-regions.csv      one row per region and sample
  results/convergence-estimates.csv    beta regressions, with and without country effects
  results/inequality.csv               Theil index split into between and within countries
  results/inequality-countries.csv     dispersion inside each country by year (NUTS 3)
Standard library only. Run from the repository root:

    python3 -B analysis/convergence.py
"""
import csv
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDED = ("FRY", "ES63", "ES64", "ES70", "PT20", "PT30")
LAST = 2023  # NUTS 3 GDP for 2024 is incomplete
# (name, NUTS level, first year, countries left out): balanced panels, every
# region of every included country has population and GDP in every year
SAMPLES = [("main", 2, 2014, ()), ("main_excl_ie", 2, 2014, ("IE",)),
           ("nuts3", 3, 2014, ()), ("long", 2, 2003, ())]


def load():
    with open(ROOT / "data/nuts_points.csv") as f:
        geos = [r["geo"] for r in csv.DictReader(f) if not r["geo"].startswith(EXCLUDED)]
    regions = defaultdict(set)
    for g in geos:
        regions[(g[:2], len(g) - 2)].add(g)
    obs = {}
    with open(ROOT / "data/nuts_annual.csv") as f:
        for r in csv.DictReader(f):
            if r["population"] and r["gdp_million_pps"]:
                obs[(r["geo"], int(r["year"]))] = (float(r["population"]), float(r["gdp_million_pps"]))
    return regions, obs


def panel(regions, obs, level, first, leave_out=()):
    """{year: {geo: (pop, gdp)}} for countries complete in every year."""
    countries = sorted({iso for iso, lv in regions if lv == level and iso not in leave_out})
    keep = [iso for iso in countries
            if all((g, y) in obs for g in regions[(iso, level)] for y in range(first, LAST + 1))]
    geos = sorted(g for iso in keep for g in regions[(iso, level)])
    return keep, {y: {g: obs[(g, y)] for g in geos} for y in range(first, LAST + 1)}


def theil(data):
    """Population-weighted Theil T of GDP per head, split by country."""
    P = sum(p for p, _ in data.values())
    Y = sum(e for _, e in data.values())
    by = defaultdict(list)
    for g, v in data.items():
        by[g[:2]].append(v)
    between = within = 0.0
    for vals in by.values():
        pk, yk = sum(p for p, _ in vals), sum(e for _, e in vals)
        between += (yk / Y) * math.log((yk / Y) / (pk / P))
        tk = sum((e / yk) * math.log((e / yk) / (p / pk)) for p, e in vals)
        within += (yk / Y) * tk
    return between + within, between, within


def weighted_cv(vals):
    P = sum(p for p, _ in vals)
    mu = sum(e for _, e in vals) / P
    var = sum(p * (e / p - mu) ** 2 for p, e in vals) / P
    return math.sqrt(var) / mu


def ols(x, y):
    """Slope, HC1 robust standard error, R^2 for y = a + b x."""
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx
    e = [c - my - b * (a - mx) for a, c in zip(x, y)]
    se = math.sqrt(n / (n - 2) * sum(((a - mx) * r) ** 2 for a, r in zip(x, e))) / sxx
    sst = sum((c - my) ** 2 for c in y)
    return b, se, 1 - sum(r * r for r in e) / sst


def ols_fe(x, y, groups):
    """Slope with group fixed effects (within transformation), HC1 errors."""
    idx = defaultdict(list)
    for i, g in enumerate(groups):
        idx[g].append(i)
    xd, yd = [], []
    for members in idx.values():
        if len(members) < 2:
            continue  # a single region carries no within-country information
        mx = sum(x[i] for i in members) / len(members)
        my = sum(y[i] for i in members) / len(members)
        xd += [x[i] - mx for i in members]
        yd += [y[i] - my for i in members]
    G = sum(len(m) > 1 for m in idx.values())
    n = len(xd)
    sxx = sum(a * a for a in xd)
    b = sum(a * c for a, c in zip(xd, yd)) / sxx
    e = [c - b * a for a, c in zip(xd, yd)]
    se = math.sqrt(n / (n - G - 1) * sum((a * r) ** 2 for a, r in zip(xd, e))) / sxx
    sst = sum(c * c for c in yd)
    return b, se, 1 - sum(r * r for r in e) / sst, n, G


def speed(b, T):
    """Implied annual convergence speed and half-life from a per-year slope."""
    if 1 + b * T <= 0 or b >= 0:
        return None, None
    lam = -math.log(1 + b * T) / T
    return lam, math.log(2) / lam


def main():
    regions, obs = load()
    reg_rows, est_rows, ineq_rows = [], [], []
    for name, level, first, leave_out in SAMPLES:
        keep, data = panel(regions, obs, level, first, leave_out)
        T = LAST - first
        d0, d1 = data[first], data[LAST]
        mu0 = sum(e for _, e in d0.values()) / sum(p for p, _ in d0.values())
        mu1 = sum(e for _, e in d1.values()) / sum(p for p, _ in d1.values())
        nat0, nat1 = defaultdict(lambda: [0.0, 0.0]), defaultdict(lambda: [0.0, 0.0])
        for g in d0:
            for src, nat in ((d0, nat0), (d1, nat1)):
                nat[g[:2]][0] += src[g][0]
                nat[g[:2]][1] += src[g][1]
        x, y, xw, yw, grp = [], [], [], [], []
        for g in sorted(d0):
            y0 = d0[g][1] / d0[g][0] * 1e6
            y1 = d1[g][1] / d1[g][0] * 1e6
            rel0, rel1 = y0 / (mu0 * 1e6), y1 / (mu1 * 1e6)
            n0 = nat0[g[:2]][1] / nat0[g[:2]][0] * 1e6
            n1 = nat1[g[:2]][1] / nat1[g[:2]][0] * 1e6
            growth = math.log(rel1 / rel0) / T          # vs EU average, per year
            growth_nat = math.log((y1 / n1) / (y0 / n0)) / T  # vs own country, per year
            x.append(math.log(rel0))
            y.append(growth)
            xw.append(math.log(y0 / n0))
            yw.append(growth_nat)
            grp.append(g[:2])
            reg_rows.append({
                "sample": name, "geo": g, "iso2": g[:2], "first_year": first, "last_year": LAST,
                "population_first": int(d0[g][0]), "population_last": int(d1[g][0]),
                "gdp_pc_pps_first": f"{y0:.0f}", "gdp_pc_pps_last": f"{y1:.0f}",
                "index_eu_first": f"{100 * rel0:.2f}", "index_eu_last": f"{100 * rel1:.2f}",
                "index_country_first": f"{100 * y0 / n0:.2f}", "index_country_last": f"{100 * y1 / n1:.2f}",
                "growth_vs_eu_pct_pa": f"{100 * growth:.4f}",
                "growth_vs_country_pct_pa": f"{100 * growth_nat:.4f}",
            })
        b, se, r2 = ols(x, y)
        lam, hl = speed(b, T)
        bf, sef, r2f, nf, G = ols_fe(x, y, grp)
        lamf, hlf = speed(bf, T)
        for spec, bb, ss, rr, nn, gg, la, hh in (
                ("across EU", b, se, r2, len(x), len(keep), lam, hl),
                ("within countries", bf, sef, r2f, nf, G, lamf, hlf)):
            est_rows.append({
                "sample": name, "nuts_level": level, "first_year": first, "last_year": LAST,
                "specification": spec, "regions": nn, "countries": gg,
                "beta": f"{bb:.5f}", "se_hc1": f"{ss:.5f}", "t": f"{bb / ss:.2f}", "r2": f"{rr:.3f}",
                "speed_pct_pa": f"{100 * la:.2f}" if la else "",
                "half_life_years": f"{hh:.1f}" if hh else "",
                "countries_list": " ".join(keep),
            })
        for year in range(first, LAST + 1):
            t, bt, wt = theil(data[year])
            logs = [math.log(e / p) for p, e in data[year].values()]
            m = sum(logs) / len(logs)
            ineq_rows.append({
                "sample": name, "nuts_level": level, "year": year, "regions": len(data[year]),
                "theil": f"{t:.5f}", "between": f"{bt:.5f}", "within": f"{wt:.5f}",
                "within_share_pct": f"{100 * wt / t:.2f}",
                "sd_log": f"{math.sqrt(sum((v - m) ** 2 for v in logs) / len(logs)):.5f}",
                "cv_weighted": f"{weighted_cv(list(data[year].values())):.5f}",
            })

    # dispersion inside each country, NUTS 3, every complete year
    country_rows = []
    for (iso, level), geos in sorted(regions.items()):
        if level != 3 or len(geos) < 3:
            continue
        for year in range(2000, LAST + 1):
            if all((g, year) in obs for g in geos):
                vals = [obs[(g, year)] for g in geos]
                pc = sorted(e / p for p, e in vals)
                _, _, w = theil({g: obs[(g, year)] for g in geos})
                country_rows.append({
                    "iso2": iso, "year": year, "regions": len(geos),
                    "cv_weighted": f"{weighted_cv(vals):.5f}", "theil": f"{w:.5f}",
                    "max_min_ratio": f"{pc[-1] / pc[0]:.3f}",
                })

    for fname, rows in (("convergence-regions.csv", reg_rows), ("convergence-estimates.csv", est_rows),
                        ("inequality.csv", ineq_rows), ("inequality-countries.csv", country_rows)):
        fields = list(dict.fromkeys(k for r in rows for k in r))
        with open(ROOT / "results" / fname, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(f"results/{fname}: {len(rows)} rows")


if __name__ == "__main__":
    main()
