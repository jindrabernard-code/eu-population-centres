"""English carousel on births, migration and ageing in NUTS 3 regions, 2014-2025.

Reads results/growth-components*.csv and data/boundaries.json and writes seven
1080 x 1350 SVG slides to results/linkedin-demography/. Standard library only.
Run analysis/demography.py first and analysis/render_linkedin.py afterwards.

    python3 -B analysis/linkedin_demography.py
"""
import csv
import json
import math
from pathlib import Path

from linkedin_charts import (EDGE, FAINT, GRID, H, INK, MUTED, NAMES, NEUTRAL, REPO, W,
                             footer, header, svg, txt)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results/linkedin-demography"
TOTAL = 7
SOURCE = "Eurostat demo_r_gind3, demo_r_pjanind3 (NUTS 3) · GISCO © EuroGeographics"
NAMES = {**NAMES, "CY": "Cyprus", "LU": "Luxembourg", "MT": "Malta"}
ORDER = ["grow_natural", "grow_migration", "shrink_despite_migration", "shrink_outflow"]
COLOR = {"grow_natural": "#1757ac", "grow_migration": "#6aabf1",
         "shrink_despite_migration": "#f59a62", "shrink_outflow": "#c4501a"}
LABEL = {"grow_natural": "Growing, more births than deaths",
         "grow_migration": "Growing only through migration",
         "shrink_despite_migration": "Shrinking despite net inflow",
         "shrink_outflow": "Shrinking with net outflow"}
SHORT = {"grow_natural": "Growing: births", "grow_migration": "Growing: migration only",
         "shrink_despite_migration": "Shrinking despite inflow",
         "shrink_outflow": "Shrinking: outflow"}
BLUE, ORANGE = "#257de0", "#f47230"


def head(page, kicker, title, sub):
    return header(page, kicker, title, sub, TOTAL)


def foot(note=None):
    return footer(note, SOURCE)


def load():
    with open(ROOT / "results/growth-components.csv") as f:
        regions = list(csv.DictReader(f))
    with open(ROOT / "results/growth-components-countries.csv") as f:
        countries = {r["iso2"]: r for r in csv.DictReader(f)}
    return regions, countries


def signed(v, digits, unit=""):
    """Sign-prefixed number with a true minus sign and no negative zero."""
    s = f"{abs(v):.{digits}f}"
    if float(s) == 0:
        return f"0{unit}"
    return f"{'+' if v > 0 else '−'}{s}{unit}"


def f(r, k):
    return float(r[k])


# ---------------------------------------------------------------- slide 1

def slide_hook(countries):
    eu = countries["EU27"]
    n, dec = int(eu["regions"]), int(eu["regions_natural_decrease"])
    p0 = f(eu, "population_2014")
    nat, mig = f(eu, "natural_pct") * p0 / 100, f(eu, "migration_pct") * p0 / 100
    z, _ = head(1, "EU-27 regional data, 2014–2025",
                ["Most of Europe now has", "more deaths than births"],
                ["Population still grew. The growth came from migration, and it",
                 "is ageing the regions people leave."])
    y = 430
    stats = [
        (f"{100 * dec / n:.0f}%", f"of EU regions recorded more deaths than births ({dec:,} of {n:,})"),
        (f"{f(eu, 'pop_share_grow_migration_pct'):.0f}%", "of Europeans live in a region that grows only through migration"),
        (signed(nat / 1e6, 1, "M"), f"natural change in the EU-27, 2014–2024, against {signed(mig / 1e6, 1, 'M')} net migration"),
    ]
    for big, line in stats:
        z.append(f'<line x1="64" y1="{y-70}" x2="{W-64}" y2="{y-70}" stroke="{GRID}"/>')
        z.append(txt(64, y + 20, big, 84, INK, 700))
        words, lines, cur = line.split(), [], ""
        for w in words:
            if len(cur) + len(w) > 34:
                lines.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}".strip()
        lines.append(cur)
        for i, l in enumerate(lines):
            z.append(txt(430, y - 18 + i * 32, l, 24, MUTED))
        y += 230
    z.append(f'<line x1="64" y1="{y-70}" x2="{W-64}" y2="{y-70}" stroke="{GRID}"/>')
    z.append(txt(64, y - 10, "Swipe for the map, the capitals and the age gap", 24, BLUE, 700))
    z += foot("Natural change = births minus deaths. Net migration = population change minus natural change.")
    return svg(z)


# ---------------------------------------------------------------- slide 2: map

def laea(lat0=52.0, lon0=14.0):
    p0, l0 = math.radians(lat0), math.radians(lon0)

    def pr(lat, lon):
        p, l = math.radians(lat), math.radians(lon)
        k = math.sqrt(2 / (1 + math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l - l0)))
        return (k * math.cos(p) * math.sin(l - l0),
                k * (math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l - l0)))
    return pr


def slide_map(regions, countries):
    eu = countries["EU27"]
    z, top = head(2, "Natural change vs migration, 2014–2025",
                  ["Births, deaths and migration", "in 1,149 regions"],
                  ["Population change split into natural change and net migration.",
                   "Circle area = population in 2025."])
    with open(ROOT / "data/nuts_points.csv") as fh:
        pts = {r["geo"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(fh)}
    with open(ROOT / "data/boundaries.json") as fh:
        bounds = json.load(fh)
    pr = laea()
    xy = {r["geo"]: pr(*pts[r["geo"]]) for r in regions}
    xs, ys = [p[0] for p in xy.values()], [p[1] for p in xy.values()]
    box = (64, top + 20, W - 64, H - 250)
    s = min((box[2] - box[0]) / (max(xs) - min(xs)), (box[3] - box[1]) / (max(ys) - min(ys))) * 0.97
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2

    def screen(p):
        return cx + (p[0] - mx) * s, cy - (p[1] - my) * s

    z.append(f'<clipPath id="mapclip"><rect x="0" y="{box[1]-10}" width="{W}" height="{box[3]-box[1]+20}"/></clipPath>')
    z.append('<g clip-path="url(#mapclip)">')
    eu_iso = {k if k != "EL" else "GR" for k in NAMES}
    for iso, polys in bounds.items():
        fill = "#f4f6f9" if iso in eu_iso else "#fafbfc"
        for poly in polys:
            d = "".join("M" + "L".join("%.1f,%.1f" % screen(pr(lat, lon)) for lon, lat in ring) + "Z" for ring in poly)
            z.append(f'<path d="{d}" fill="{fill}" stroke="{EDGE if iso in eu_iso else GRID}" stroke-width="0.8"/>')
    for r in sorted(regions, key=lambda r: -f(r, "population_2025")):
        x, y = screen(xy[r["geo"]])
        rad = 1.6 + 5.5 * math.sqrt(f(r, "population_2025") / 1e6)
        z.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad:.1f}" fill="{COLOR[r["type"]]}" stroke="#fff" stroke-width="0.8"/>')
    z.append("</g>")
    ly = H - 218
    for i, t in enumerate(ORDER):
        lx, yy = 64 + (i % 2) * 476, ly + (i // 2) * 40
        z.append(f'<circle cx="{lx+9}" cy="{yy-7}" r="9" fill="{COLOR[t]}"/>')
        z.append(txt(lx + 28, yy, LABEL[t], 19, INK, 600))
        z.append(txt(lx + 446, yy, f"{int(eu['regions_' + t])}", 19, MUTED, 400, "end"))
    z.append(txt(W - 64, ly + 74, "number = regions", 15, FAINT, 400, "end"))
    z += foot("Outermost regions are excluded. Net migration includes statistical adjustments.")
    return svg(z)


# ---------------------------------------------------------------- slide 3: stacked bars

def slide_stacked(countries):
    z, top = head(3, "Where people live, by regional trend",
                  ["Share of each country’s population", "by what its region is doing"],
                  ["2025 population in regions growing or shrinking since 2014,",
                   "and whether births or migration drove it."])
    rows = [r for k, r in countries.items() if k != "EU27"]
    rows.sort(key=lambda r: -(f(r, "pop_share_grow_natural_pct") + f(r, "pop_share_grow_migration_pct")))
    rows.append(countries["EU27"])
    x0, x1 = 250, W - 140
    y = top + 30
    for i, t in enumerate(ORDER):
        lx, yy = 64 + (i % 2) * 476, y + (i // 2) * 34
        z.append(f'<rect x="{lx}" y="{yy-15}" width="18" height="18" rx="3" fill="{COLOR[t]}"/>')
        z.append(txt(lx + 28, yy, LABEL[t], 18, INK, 600))
    y += 64
    row_h = (H - 170 - y) / len(rows)
    z.append(txt(W - 64, y - 6, "growing", 15, FAINT, 600, "end"))
    for r in rows:
        y += row_h
        cy = y - row_h / 2
        eu = r["iso2"] == "EU27"
        if eu:
            z.append(f'<line x1="64" y1="{y-row_h+1}" x2="{W-64}" y2="{y-row_h+1}" stroke="{GRID}"/>')
        z.append(txt(64, cy + 6, "EU-27" if eu else NAMES[r["iso2"]], 18, INK, 700 if eu else 600))
        x = x0
        for t in ORDER:
            w = (x1 - x0) * f(r, f"pop_share_{t}_pct") / 100
            if w > 0.5:
                z.append(f'<rect x="{x:.1f}" y="{cy-row_h*0.34:.1f}" width="{max(w-2, 0.5):.1f}" '
                         f'height="{row_h*0.68:.1f}" rx="2" fill="{COLOR[t]}"/>')
            x += w
        grow = f(r, "pop_share_grow_natural_pct") + f(r, "pop_share_grow_migration_pct")
        z.append(txt(W - 64, cy + 6, f"{grow:.0f}%", 17, INK, 700 if eu else 400, "end"))
    z += foot("Cyprus, Luxembourg and Malta have one or two regions each.")
    return svg(z)


# ---------------------------------------------------------------- dot plots

def dotplot(page, kicker, title, sub, rows, lo, hi, ticks, fmt, unit, note, a_key, b_key, a_lab, b_lab,
            a_col, b_col, sort_key):
    z, top = head(page, kicker, title, sub)
    x0, x1 = 290, W - 110
    sx = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
    y = top + 40
    z.append(f'<circle cx="{x0+8}" cy="{y-7}" r="8" fill="{a_col}"/>')
    z.append(txt(x0 + 24, y, a_lab, 18, MUTED))
    bx = x0 + 24 + 9.5 * len(a_lab) + 36
    z.append(f'<circle cx="{bx}" cy="{y-7}" r="7" fill="#fff" stroke="{b_col}" stroke-width="2.5"/>')
    z.append(txt(bx + 16, y, b_lab, 18, MUTED))
    y += 30
    rows = sorted(rows, key=sort_key)
    row_h = min(38, (H - 200 - y) / len(rows))
    top_axis, grid_at = y, len(z)
    for r in rows:
        y += row_h
        cy = y - row_h / 2
        a, b = f(r, a_key), f(r, b_key)
        z.append(txt(64, cy + 6, NAMES[r["iso2"]], 19, INK, 600))
        z.append(f'<line x1="{sx(a):.1f}" y1="{cy:.1f}" x2="{sx(b):.1f}" y2="{cy:.1f}" stroke="{NEUTRAL}" stroke-width="2.5" opacity="0.7"/>')
        z.append(f'<circle cx="{sx(b):.1f}" cy="{cy:.1f}" r="6.5" fill="#fff" stroke="{b_col}" stroke-width="2.5"/>')
        z.append(f'<circle cx="{sx(a):.1f}" cy="{cy:.1f}" r="8" fill="{a_col}" stroke="#fff" stroke-width="2"/>')
        right = a >= b
        z.append(txt(sx(a) + (14 if right else -14), cy + 6, fmt(a), 16, INK, 700, "start" if right else "end"))
    bottom = y + 8
    grid = []
    for t in ticks:
        col = MUTED if t == 0 else GRID
        grid.append(f'<line x1="{sx(t):.1f}" y1="{top_axis+8}" x2="{sx(t):.1f}" y2="{bottom}" stroke="{col}" stroke-width="1"/>')
        grid.append(txt(sx(t), bottom + 26, signed(t, 0, "%" if "%" in fmt(1) else ""), 16, FAINT, 400, "middle"))
    grid.append(txt(x1, bottom + 52, unit, 16, MUTED, 600, "end"))
    z = z[:grid_at] + grid + z[grid_at:]
    z += foot(note)
    return svg(z)


def slide_capital_migration(countries):
    rows = [r for r in countries.values() if r.get("capital_migration_pct")]
    return dotplot(
        4, "Capital areas vs the rest",
        ["Migration fills the capital", "and drains the rest"],
        ["Net migration 2014–2024 as % of the 2014 population.",
         "Slovakia, Poland and Lithuania show the widest split."],
        rows, -8, 22, [-5, 0, 5, 10, 15, 20], lambda v: signed(v, 0, "%"),
        "net migration, % of 2014 population",
        "Paris is the exception: Île-de-France loses people to the rest of France.",
        "capital_migration_pct", "rest_migration_pct", "capital area", "rest of country",
        BLUE, NEUTRAL, lambda r: -(f(r, "capital_migration_pct") - f(r, "rest_migration_pct")))


def slide_age_gap(countries):
    rows = []
    for r in countries.values():
        if r.get("capital_median_age_2014"):
            rows.append({**r,
                         "gap_2014": f(r, "rest_median_age_2014") - f(r, "capital_median_age_2014"),
                         "gap_2025": f(r, "rest_median_age_2025") - f(r, "capital_median_age_2025")})
    for r in rows:
        r["gap_2014"], r["gap_2025"] = str(r["gap_2014"]), str(r["gap_2025"])
    return dotplot(
        6, "The age gap",
        ["How much younger the capital area", "is than the rest of the country"],
        ["Median age, rest of country minus capital area, in years.",
         "In 2014 the Warsaw area was older than the rest of Poland."],
        rows, -2, 7, [-2, 0, 2, 4, 6], lambda v: signed(v, 1),
        "years younger (median age gap)",
        "Population-weighted mean of regional median ages; an approximation of the true median.",
        "gap_2025", "gap_2014", "2025", "2014", ORANGE, NEUTRAL, lambda r: -float(r["gap_2025"]))


# ---------------------------------------------------------------- slide 5: ageing bins

def slide_ageing(regions):
    z, top = head(5, "Shrinking regions age faster",
                  ["Where people leave,", "the median age jumps"],
                  ["Rise in median age 2014–2025 by population change of the region.",
                   "Each bar is the average over the regions in that band."])
    bins = [(-99, -10, "below −10%"), (-10, -5, "−10 to −5%"), (-5, 0, "−5 to 0%"),
            (0, 5, "0 to +5%"), (5, 10, "+5 to +10%"), (10, 999, "above +10%")]
    cols = ["#c4501a", "#f47230", "#f59a62", "#6aabf1", "#257de0", "#1757ac"]
    vals = []
    for lo, hi, lab in bins:
        sel = [f(r, "median_age_change") for r in regions if lo <= f(r, "change_pct") < hi]
        vals.append((lab, sum(sel) / len(sel), len(sel)))
    x0, x1, base, ht = 120, W - 80, H - 300, H - 300 - (top + 90)
    vmax = 5
    bw = (x1 - x0) / len(vals)
    for t in range(0, vmax + 1):
        yy = base - ht * t / vmax
        z.append(f'<line x1="{x0-10}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="{GRID if t else MUTED}" stroke-width="1"/>')
        z.append(txt(x0 - 20, yy + 6, f"+{t}" if t else "0", 16, FAINT, 400, "end"))
    z.append(txt(64, top + 60, "years added to the median age", 16, MUTED, 600))
    for i, ((lab, v, n), col) in enumerate(zip(vals, cols)):
        bx = x0 + i * bw + bw * 0.18
        w = bw * 0.64
        h = ht * v / vmax
        z.append(f'<path d="M{bx:.1f},{base} V{base-h+4:.1f} Q{bx:.1f},{base-h:.1f} {bx+4:.1f},{base-h:.1f} '
                 f'H{bx+w-4:.1f} Q{bx+w:.1f},{base-h:.1f} {bx+w:.1f},{base-h+4:.1f} V{base} Z" fill="{col}"/>')
        z.append(txt(bx + w / 2, base - h - 14, f"+{v:.1f}", 24, INK, 700, "middle"))
        z.append(txt(bx + w / 2, base + 32, lab, 17, INK, 600, "middle"))
        z.append(txt(bx + w / 2, base + 58, f"{n} regions", 15, FAINT, 400, "middle"))
    z.append(txt((x0 + x1) / 2, base + 100, "population change of the region, 2014–2025", 17, MUTED, 600, "middle"))
    z += foot("Shrinking regions lose young adults first, so their age structure shifts fastest.")
    return svg(z)


# ---------------------------------------------------------------- slide 7

def slide_method():
    z, y = head(7, "How this was measured", ["Method, data and caveats"], [])
    blocks = [
        ("Components", ["Natural change = births minus deaths, summed 2014–2024.",
                        "Net migration = population change (1 Jan 2014 to 1 Jan",
                        "2025) minus natural change, as Eurostat defines it."]),
        ("Caveats", ["Net migration absorbs census revisions and statistical",
                     "adjustments, which matters in Croatia and Poland. Refugees",
                     "from Ukraine are counted differently between countries."]),
        ("Data fixes", ["Croatian flows before 2020 are mapped from the NUTS 2016",
                        "county codes. Five Sardinian provinces lack 2019 deaths;",
                        "the 2018 value is carried forward."]),
        ("Ageing", ["Eurostat median age by NUTS 3. Capital-area values are",
                    "population-weighted means of regional medians."]),
    ]
    y += 30
    for title, lines in blocks:
        z.append(txt(64, y, title, 26, INK, 700))
        y += 40
        for line in lines:
            z.append(txt(64, y, line, 22, MUTED))
            y += 32
        y += 30
    z.append(f'<rect x="64" y="{y}" width="{W-128}" height="150" rx="12" fill="#f2f6fa"/>')
    z.append(txt(96, y + 56, "Open data and code", 26, INK, 700))
    z.append(txt(96, y + 100, REPO, 22, BLUE, 600))
    z.append(txt(96, y + 130, "results/growth-components.csv · data/nuts3_demography.csv", 18, MUTED))
    z += foot()
    return svg(z)


def main():
    regions, countries = load()
    OUT.mkdir(parents=True, exist_ok=True)
    slides = {
        "01-hook.svg": slide_hook(countries),
        "02-growth-map.svg": slide_map(regions, countries),
        "03-country-shares.svg": slide_stacked(countries),
        "04-capital-migration.svg": slide_capital_migration(countries),
        "05-ageing.svg": slide_ageing(regions),
        "06-age-gap.svg": slide_age_gap(countries),
        "07-method.svg": slide_method(),
    }
    for name, body in slides.items():
        (OUT / name).write_text(body, encoding="utf-8")
        print(OUT.relative_to(ROOT) / name)


if __name__ == "__main__":
    main()
