"""Natural change vs migration and ageing by NUTS 3 region, 2014-2025.

Reads data/nuts3_demography.csv and data/capital_areas.csv and writes
results/growth-components.csv (one row per region) and
results/growth-components-countries.csv (one row per country, plus EU-27).
Standard library only. Run from the repository root:

    python3 -B analysis/demography.py
"""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = 2014, 2025  # populations on 1 January; flows for 2014..2024
EXCLUDED = ("FRY", "ES63", "ES64", "ES70", "PT20", "PT30")
TYPES = {
    "grow_natural": "Growing, more births than deaths",
    "grow_migration": "Growing only through migration",
    "shrink_despite_migration": "Shrinking despite net inflow",
    "shrink_outflow": "Shrinking with net outflow",
}


def classify(natural, migration):
    if natural + migration >= 0:
        return "grow_natural" if natural >= 0 else "grow_migration"
    return "shrink_despite_migration" if migration > 0 else "shrink_outflow"


def load():
    data = defaultdict(dict)
    with open(ROOT / "data/nuts3_demography.csv") as f:
        for r in csv.DictReader(f):
            if not r["geo"].startswith(EXCLUDED):
                data[r["geo"]][int(r["year"])] = r
    with open(ROOT / "data/capital_areas.csv") as f:
        capital_of = {g: r["iso2"] for r in csv.DictReader(f) for g in r["area_nuts3"].split()}
    return data, capital_of


def main():
    data, capital_of = load()
    regions = []
    for geo, years in sorted(data.items()):
        p0, p1 = float(years[START]["population"]), float(years[END]["population"])
        natural = sum(float(years[y]["births"]) - float(years[y]["deaths"]) for y in range(START, END))
        migration = (p1 - p0) - natural  # net migration including statistical adjustment
        regions.append({
            "geo": geo, "iso2": geo[:2], "capital_area": "yes" if geo in capital_of else "",
            "population_2014": int(p0), "population_2025": int(p1),
            "natural_change": int(natural), "net_migration": int(migration),
            "change_pct": 100 * (p1 - p0) / p0, "natural_pct": 100 * natural / p0,
            "migration_pct": 100 * migration / p0, "type": classify(natural, migration),
            "median_age_2014": float(years[START]["median_age"]),
            "median_age_2025": float(years[END]["median_age"]),
            "pct_65plus_2025": float(years[END]["pct_65plus"]),
        })
    for r in regions:
        r["median_age_change"] = r["median_age_2025"] - r["median_age_2014"]

    groups = defaultdict(list)
    for r in regions:
        groups[r["iso2"]].append(r)
        groups["EU27"].append(r)
    countries = []
    for iso, rs in sorted(groups.items()):
        p0 = sum(r["population_2014"] for r in rs)
        p1 = sum(r["population_2025"] for r in rs)
        row = {"iso2": iso, "regions": len(rs), "population_2014": p0, "population_2025": p1,
               "change_pct": 100 * (p1 - p0) / p0,
               "natural_pct": 100 * sum(r["natural_change"] for r in rs) / p0,
               "migration_pct": 100 * sum(r["net_migration"] for r in rs) / p0}
        for t in TYPES:
            sel = [r for r in rs if r["type"] == t]
            row[f"regions_{t}"] = len(sel)
            row[f"pop_share_{t}_pct"] = 100 * sum(r["population_2025"] for r in sel) / p1
        row["regions_natural_decrease"] = sum(r["natural_change"] < 0 for r in rs)
        for part, sel in (("capital", [r for r in rs if r["capital_area"]]),
                          ("rest", [r for r in rs if not r["capital_area"]])):
            q0 = sum(r["population_2014"] for r in sel)
            if not sel or iso == "EU27" or len(sel) == len(rs):
                continue
            q1 = sum(r["population_2025"] for r in sel)
            row[f"{part}_change_pct"] = 100 * (q1 - q0) / q0
            row[f"{part}_natural_pct"] = 100 * sum(r["natural_change"] for r in sel) / q0
            row[f"{part}_migration_pct"] = 100 * sum(r["net_migration"] for r in sel) / q0
            # population-weighted mean of regional median ages (approximation)
            for y in (2014, 2025):
                k = f"population_{y}"
                row[f"{part}_median_age_{y}"] = (sum(r[f"median_age_{y}"] * r[k] for r in sel)
                                                 / sum(r[k] for r in sel))
        countries.append(row)

    def fmt(rows):
        return [{k: (f"{v:.3f}" if isinstance(v, float) else v) for k, v in r.items()} for r in rows]

    for name, rows in (("growth-components.csv", regions),
                       ("growth-components-countries.csv", countries)):
        fields = list(dict.fromkeys(k for r in rows for k in r))
        with open(ROOT / "results" / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
            w.writeheader()
            w.writerows(fmt(rows))
        print(f"results/{name}: {len(rows)} rows")


if __name__ == "__main__":
    main()
