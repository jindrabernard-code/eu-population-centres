"""Extract NUTS 3 demographic components and age indicators from Eurostat.

Reads two SDMX-CSV downloads and writes data/nuts3_demography.csv for the
1,149 retained NUTS 3 regions, 2014-2025. Standard library only.

    python3 -B analysis/import_demography.py --download /path/to/new/empty/dir
    python3 -B analysis/import_demography.py /path/with/the/two/csv/files

Sources:
  demo_r_gind3     population change, demographic balance and crude rates
  demo_r_pjanind3  population structure indicators
"""
import csv
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{}/?format=SDMX-CSV&compressed=false"
DATASETS = ("demo_r_gind3", "demo_r_pjanind3")
FIRST, LAST = 2014, 2025
# Croatia recoded its continental counties in NUTS 2021; flows before 2020
# exist only under the old codes. Counties are unchanged, births match 1:1.
HR_OLD_TO_NEW = {
    "HR041": "HR050", "HR042": "HR065", "HR043": "HR064", "HR044": "HR062",
    "HR045": "HR063", "HR046": "HR061", "HR047": "HR021", "HR048": "HR022",
    "HR049": "HR023", "HR04A": "HR024", "HR04B": "HR025", "HR04C": "HR026",
    "HR04D": "HR027", "HR04E": "HR028",
}
GIND = {"JAN": "population", "LBIRTH": "births", "DEATH": "deaths"}
STRUCT = {("MEDAGEPOP", "YR"): "median_age", ("PC_Y65_MAX", "PC"): "pct_65plus",
          ("OLDDEP1", "PC"): "old_age_dependency"}


def read(path, keep):
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["OBS_VALUE"] == "":
                continue
            year = int(r["TIME_PERIOD"])
            if FIRST <= year <= LAST:
                field = keep(r)
                if field:
                    yield r["geo"], year, field, r["OBS_VALUE"], r["OBS_FLAG"]


def main():
    args = sys.argv[1:]
    if args[:1] == ["--download"]:
        src = Path(args[1])
        src.mkdir(parents=True, exist_ok=True)
        for ds in DATASETS:
            urllib.request.urlretrieve(URL.format(ds), src / f"{ds}.csv")
    else:
        src = Path(args[0])
    with open(ROOT / "data/nuts_points.csv") as f:
        regions = sorted(r["geo"] for r in csv.DictReader(f) if len(r["geo"]) == 5)
    wanted = set(regions)
    rows = defaultdict(dict)
    notes = defaultdict(list)

    for geo, year, field, value, flag in read(src / "demo_r_gind3.csv", lambda r: GIND.get(r["indic_de"])):
        target = HR_OLD_TO_NEW.get(geo, geo)
        if target not in wanted or (geo != target and field == "population"):
            continue
        if geo != target and field in rows[(target, year)]:
            continue  # the current code wins where both exist
        rows[(target, year)][field] = value
        if geo != target:
            notes[(target, year)].append(f"{field} from {geo}")
        if flag:
            notes[(target, year)].append(f"{field} flag {flag}")

    for geo, year, field, value, flag in read(
            src / "demo_r_pjanind3.csv", lambda r: STRUCT.get((r["indic_de"], r["unit"]))):
        if geo in wanted:
            rows[(geo, year)][field] = value
            if flag:
                notes[(geo, year)].append(f"{field} flag {flag}")

    # Sardinia: five provinces lack 2019 deaths; carry 2018 forward.
    for geo in regions:
        r19, r18 = rows.get((geo, 2019), {}), rows.get((geo, 2018), {})
        if "deaths" not in r19 and "deaths" in r18 and "births" in r19:
            r19["deaths"] = r18["deaths"]
            notes[(geo, 2019)].append("deaths imputed from 2018")

    fields = ["geo", "year", "population", "births", "deaths",
              "median_age", "pct_65plus", "old_age_dependency", "note"]
    out = ROOT / "data/nuts3_demography.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for geo in regions:
            for year in range(FIRST, LAST + 1):
                r = rows.get((geo, year), {})
                w.writerow({"geo": geo, "year": year, **r, "note": "; ".join(notes[(geo, year)])})
    print(f"{out.relative_to(ROOT)}: {len(regions) * (LAST - FIRST + 1)} rows")


if __name__ == "__main__":
    main()
