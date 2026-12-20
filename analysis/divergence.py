"""Population vs economic centres and capital-area concentration.

Writes results/centre-gap.csv and results/capital-share.csv from the NUTS 3
snapshot. Standard library only. Run from the repository root:

    python3 -B analysis/divergence.py
"""
import csv
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R_EARTH = 6371.0088
LAST_YEAR = 2023  # NUTS 3 GDP is incomplete for most states in 2024
EXCLUDED = {"FRY", "ES63", "ES64", "ES70", "PT20", "PT30"}  # outermost regions


def excluded(geo):
    return any(geo.startswith(p) for p in EXCLUDED)


def unit(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return (math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))


def mean_centre(items):
    """items: iterable of ((x, y, z), weight) -> (lat, lon)."""
    sx = sy = sz = 0.0
    for (x, y, z), w in items:
        sx, sy, sz = sx + w * x, sy + w * y, sz + w * z
    return (math.degrees(math.atan2(sz, math.hypot(sx, sy))),
            math.degrees(math.atan2(sy, sx)))


def distance_km(a, b):
    (la1, lo1), (la2, lo2) = [(math.radians(p[0]), math.radians(p[1])) for p in (a, b)]
    h = (math.sin((la2 - la1) / 2) ** 2
         + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)
    return 2 * R_EARTH * math.asin(math.sqrt(h))


def load():
    points = {}
    with open(ROOT / "data/nuts_points.csv") as f:
        for r in csv.DictReader(f):
            if len(r["geo"]) == 5 and not excluded(r["geo"]):
                points[r["geo"]] = (float(r["lat"]), float(r["lon"]))
    regions = defaultdict(set)
    for geo in points:
        regions[geo[:2]].add(geo)
    values = defaultdict(dict)  # (iso, year) -> geo -> (pop, gdp)
    with open(ROOT / "data/nuts_annual.csv") as f:
        for r in csv.DictReader(f):
            geo = r["geo"]
            if geo in points and r["population"] and r["gdp_million_pps"]:
                values[(geo[:2], int(r["year"]))][geo] = (
                    float(r["population"]), float(r["gdp_million_pps"]))
    with open(ROOT / "data/capital_areas.csv") as f:
        capitals = {r["iso2"]: r for r in csv.DictReader(f)}
    return points, regions, values, capitals


def complete_years(regions, values):
    """Yield (iso, year, {geo: (pop, gdp)}) where every NUTS 3 region has both."""
    for (iso, year), obs in sorted(values.items()):
        if year <= LAST_YEAR and len(regions[iso]) > 1 and set(obs) >= regions[iso]:
            yield iso, year, obs


def main():
    points, regions, values, capitals = load()
    gap_rows, share_rows = [], []
    for iso, year, obs in complete_years(regions, values):
        vec = {g: unit(*points[g]) for g in obs}
        pop_c = mean_centre((vec[g], p) for g, (p, _) in obs.items())
        gdp_c = mean_centre((vec[g], e) for g, (_, e) in obs.items())
        row = {
            "year": year, "iso2": iso, "regions": len(obs),
            "pop_lat": f"{pop_c[0]:.5f}", "pop_lon": f"{pop_c[1]:.5f}",
            "gdp_lat": f"{gdp_c[0]:.5f}", "gdp_lon": f"{gdp_c[1]:.5f}",
            "gap_km": f"{distance_km(pop_c, gdp_c):.2f}",
        }
        cap = capitals.get(iso)
        if cap:
            core = points[cap["core_nuts3"]]
            d_pop, d_gdp = distance_km(pop_c, core), distance_km(gdp_c, core)
            row.update(capital=cap["capital"], pop_to_capital_km=f"{d_pop:.2f}",
                       gdp_to_capital_km=f"{d_gdp:.2f}")
            area = cap["area_nuts3"].split()
            pop_tot = sum(p for p, _ in obs.values())
            gdp_tot = sum(e for _, e in obs.values())
            pop_cap = sum(obs[g][0] for g in area)
            gdp_cap = sum(obs[g][1] for g in area)
            ps, gs = 100 * pop_cap / pop_tot, 100 * gdp_cap / gdp_tot
            rest_pc = (gdp_tot - gdp_cap) / (pop_tot - pop_cap)
            share_rows.append({
                "year": year, "iso2": iso, "capital": cap["capital"],
                "pop_share_pct": f"{ps:.3f}", "gdp_share_pct": f"{gs:.3f}",
                "gdp_pc_ratio_capital_to_rest": f"{(gdp_cap / pop_cap) / rest_pc:.3f}",
                "capital_population": int(pop_cap), "national_population": int(pop_tot),
                "capital_gdp_million_pps": f"{gdp_cap:.2f}",
                "national_gdp_million_pps": f"{gdp_tot:.2f}",
            })
        gap_rows.append(row)

    out = ROOT / "results"
    for name, rows in (("centre-gap.csv", gap_rows), ("capital-share.csv", share_rows)):
        fields = list(dict.fromkeys(k for r in rows for k in r))
        with open(out / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    main()
