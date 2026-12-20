"""English carousel on regional convergence of GDP per inhabitant.

Reads the results of analysis/convergence.py and writes six 1080 x 1350 SVG
slides to results/linkedin-convergence/. Standard library only.

    python3 -B analysis/linkedin_convergence.py
"""
import csv
import math
from collections import defaultdict
from pathlib import Path

from linkedin_charts import (FAINT, GDP, GRID, H, INK, MUTED, NEUTRAL, POP, REPO, W,
                             dumbbell, footer, header, svg, txt)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results/linkedin-convergence"
LABELS = {
    "RO32": "Bucharest-Ilfov", "IE05": "Southern Ireland", "EL53": "Western Macedonia",
    "SK01": "Bratislava", "PL91": "Warsaw", "BG31": "North-West Bulgaria", "NL11": "Groningen",
    "HU11": "Budapest", "CZ01": "Prague", "BG41": "South-West (Sofia)", "LT01": "Vilnius region",
}


def read(name):
    with open(ROOT / "results" / name) as f:
        return list(csv.DictReader(f))


def minus(s):
    return s.replace("-", "−")


def estimates():
    return {(r["sample"], r["specification"]): r for r in read("convergence-estimates.csv")}


# ---------------------------------------------------------------- slide 1

def slide_hook(est, ineq):
    long = [r for r in ineq if r["sample"] == "long"]
    a, b = long[0], long[-1]
    ch = lambda k: 100 * (float(b[k]) / float(a[k]) - 1)
    across, within = est[("main", "across EU")], est[("main", "within countries")]
    z, _ = header(1, "Regional GDP per head, EU", ["Europe’s regions converge", "across borders, not within them"],
                  ["Poorer regions catch up with the EU average fast.",
                   "With their own country’s richer regions, barely at all."])
    stats = [
        (minus(f"{ch('between'):.0f}%"), [f"inequality between countries, {a['year']}–{b['year']}",
                                          f"Theil index, {a['regions']} regions in 19 states"]),
        (f"+{ch('within'):.0f}%", ["inequality within countries over the", "same period, same regions"]),
        (f"{float(across['half_life_years']):.0f} yrs", ["to halve a region’s gap to the EU average.",
                                                         f"To its own country’s average: {float(within['half_life_years']):.0f} yrs"]),
    ]
    y = 430
    for big, lines in stats:
        z.append(f'<line x1="64" y1="{y-70}" x2="{W-64}" y2="{y-70}" stroke="{GRID}"/>')
        z.append(txt(64, y + 20, big, 80, INK, 700))
        for i, l in enumerate(lines):
            z.append(txt(440, y - 14 + i * 32, l, 23, MUTED))
        y += 230
    z.append(f'<line x1="64" y1="{y-70}" x2="{W-64}" y2="{y-70}" stroke="{GRID}"/>')
    z.append(txt(64, y - 10, "Swipe for the two scatter plots and the country view", 24, POP, 700))
    z += footer("Half-lives from NUTS 2 regions, 2014–2023, all 27 member states.")
    return svg(z)


# ---------------------------------------------------------------- scatter slides

def scatter(page, kicker, title, sub, pts, xlab, ylab, xticks, xfmt, yticks, slope, intercept, note, labels,
            stat_lines):
    """pts: list of (geo, x, y, population). x is a log value, ticks are given in log units."""
    z, top = header(page, kicker, title, sub)
    x0, x1, y0, y1 = 150, W - 70, top + 60, H - 250
    xmin, xmax = xticks[0][0], xticks[-1][0]
    ymin, ymax = yticks[0], yticks[-1]
    sx = lambda v: x0 + (x1 - x0) * (v - xmin) / (xmax - xmin)
    sy = lambda v: y1 - (y1 - y0) * (v - ymin) / (ymax - ymin)
    for v, lab in xticks:
        z.append(f'<line x1="{sx(v):.1f}" y1="{y0}" x2="{sx(v):.1f}" y2="{y1}" stroke="{GRID}"/>')
        z.append(txt(sx(v), y1 + 28, lab, 16, FAINT, 400, "middle"))
    for v in yticks:
        z.append(f'<line x1="{x0}" y1="{sy(v):.1f}" x2="{x1}" y2="{sy(v):.1f}" stroke="{MUTED if v == 0 else GRID}"/>')
        z.append(txt(x0 - 12, sy(v) + 6, minus(f"{v:+.0f}") if v else "0", 16, FAINT, 400, "end"))
    z.append(txt((x0 + x1) / 2, y1 + 58, xlab, 17, MUTED, 600, "middle"))
    z.append(txt(64, y0 - 22, ylab, 17, MUTED, 600))
    z.append(f'<clipPath id="plot{page}"><rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}"/></clipPath>')
    z.append(f'<g clip-path="url(#plot{page})">')
    for geo, x, y, p in sorted(pts, key=lambda t: -t[3]):
        r = 2.5 + 3.2 * math.sqrt(p / 1e6)
        col = GDP if geo in labels else POP
        z.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="{r:.1f}" fill="{col}" fill-opacity="0.75" '
                 f'stroke="#fff" stroke-width="1"/>')
    xa, xb = xmin, xmax
    z.append(f'<line x1="{sx(xa):.1f}" y1="{sy(intercept + slope * xa):.1f}" x2="{sx(xb):.1f}" '
             f'y2="{sy(intercept + slope * xb):.1f}" stroke="{INK}" stroke-width="2.5"/>')
    z.append("</g>")
    for geo, x, y, p in pts:
        if geo in labels:
            dx, anchor, dy = (labels[geo] + (0,))[:3]
            z.append(txt(sx(x) + dx, sy(y) + 6 + dy, LABELS[geo], 16, INK, 600, anchor))
    by = y0 + 30
    for i, line in enumerate(stat_lines):
        z.append(txt(x1 - 12, by + i * 28, line, 19 if i == 0 else 17, INK if i == 0 else MUTED,
                     700 if i == 0 else 400, "end"))
    z += footer(note)
    return svg(z)


def slide_across(regions, est):
    rows = [r for r in regions if r["sample"] == "main"]
    pts = [(r["geo"], math.log(float(r["index_eu_first"]) / 100), float(r["growth_vs_eu_pct_pa"]),
            float(r["population_last"])) for r in rows]
    n = len(pts)
    mx = sum(p[1] for p in pts) / n
    my = sum(p[2] for p in pts) / n
    e = est[("main", "across EU")]
    slope = 100 * float(e["beta"])
    xt = [(math.log(v / 100), f"{v}") for v in (25, 50, 100, 200, 300)]
    labels = {"RO32": (12, "start"), "IE05": (-12, "end"), "EL53": (12, "start"), "SK01": (12, "start"),
              "BG31": (12, "start"), "NL11": (12, "start")}
    return scatter(
        2, "Across the EU, NUTS 2, 2014–2023",
        ["Poorer regions grow faster", "than the EU average"],
        ["Each circle is a region, area = population. Line = OLS fit.",
         "Orange circles are named."],
        pts, "GDP per head in 2014, EU average = 100 (log scale)",
        "growth vs EU average, % per year", xt, None, [-6, -4, -2, 0, 2, 4, 6, 8, 10],
        slope, my - slope * mx,
        "Southern Ireland’s GDP reflects multinational accounting; without Ireland the slope is steeper.",
        labels,
        [minus(f"slope (beta) {float(e['beta']):.4f} per year"), f"convergence speed {e['speed_pct_pa']}% a year",
         f"gap halves in {float(e['half_life_years']):.0f} years", f"{e['regions']} regions, R² {e['r2']}"])


def slide_within(regions, est):
    rows = [r for r in regions if r["sample"] == "main"]
    by = defaultdict(list)
    for r in rows:
        by[r["iso2"]].append(r)
    pts = []
    for iso, grp in by.items():
        if len(grp) < 2:
            continue
        mx = sum(math.log(float(r["index_eu_first"])) for r in grp) / len(grp)
        my = sum(float(r["growth_vs_eu_pct_pa"]) for r in grp) / len(grp)
        for r in grp:
            pts.append((r["geo"], math.log(float(r["index_eu_first"])) - mx,
                        float(r["growth_vs_eu_pct_pa"]) - my, float(r["population_last"])))
    e = est[("main", "within countries")]
    slope = 100 * float(e["beta"])
    xt = [(math.log(v / 100), f"{v}") for v in (40, 60, 100, 150, 250)]
    labels = {"RO32": (-12, "end", -8), "HU11": (-12, "end", 10), "SK01": (-12, "end"),
              "PL91": (-14, "end"), "IE05": (12, "start")}
    long = est[("long", "within countries")]
    return scatter(
        3, "Within each country, NUTS 2, 2014–2023",
        ["Against their own country,", "poorer regions barely gain"],
        ["Each region relative to the average region of its country.",
         "Rich capitals such as Bucharest and Budapest pulled further ahead."],
        pts, "GDP per head in 2014, country average region = 100 (log scale)",
        "growth vs country average, % per year", xt, None, [-4, -2, 0, 2, 4],
        slope, 0.0,
        f"Over 2003–2023 (19 states) the within-country slope is zero: beta {float(long['beta']):+.4f}, t = {long['t']}.",
        labels,
        [minus(f"slope (beta) {float(e['beta']):.4f} per year"), f"convergence speed {e['speed_pct_pa']}% a year",
         f"gap halves in {float(e['half_life_years']):.0f} years", f"{e['regions']} regions in {e['countries']} states"])


# ---------------------------------------------------------------- slide 4: Theil

def slide_theil(ineq):
    rows = [r for r in ineq if r["sample"] == "long"]
    main = [r for r in ineq if r["sample"] == "main"]
    z, top = header(4, "Where the inequality sits",
                    ["The gap between countries", "shrank by four-fifths"],
                    ["Theil index of regional GDP per head, split into the part",
                     "between countries and the part within them."])
    x0, x1, y0, y1 = 120, W - 70, top + 110, H - 250
    vmax = 0.12
    sy = lambda v: y1 - (y1 - y0) * v / vmax
    bw = (x1 - x0) / len(rows)
    for v in (0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12):
        z.append(f'<line x1="{x0}" y1="{sy(v):.1f}" x2="{x1}" y2="{sy(v):.1f}" stroke="{MUTED if v == 0 else GRID}"/>')
        z.append(txt(x0 - 12, sy(v) + 6, f"{v:.2f}", 15, FAINT, 400, "end"))
    ly = top + 50
    z.append(f'<rect x="64" y="{ly-15}" width="18" height="18" rx="3" fill="{POP}"/>')
    z.append(txt(92, ly, "between countries", 18, INK, 600))
    z.append(f'<rect x="300" y="{ly-15}" width="18" height="18" rx="3" fill="{GDP}"/>')
    z.append(txt(328, ly, "within countries", 18, INK, 600))
    for i, r in enumerate(rows):
        b, w = float(r["between"]), float(r["within"])
        x = x0 + i * bw + 3
        z.append(f'<rect x="{x:.1f}" y="{sy(w):.1f}" width="{bw-6:.1f}" height="{sy(0)-sy(w):.1f}" fill="{GDP}"/>')
        z.append(f'<rect x="{x:.1f}" y="{sy(w+b):.1f}" width="{bw-6:.1f}" height="{sy(w)-sy(w+b)-2:.1f}" rx="2" fill="{POP}"/>')
        if r["year"] in ("2003", "2008", "2013", "2018", "2023"):
            z.append(txt(x + (bw - 6) / 2, y1 + 26, r["year"], 16, FAINT, 400, "middle"))
    a, b = rows[0], rows[-1]
    for r, xx, anchor in ((a, x0 + 3, "start"), (b, x0 + len(rows) * bw - 3, "end")):
        share = float(r["within_share_pct"])
        z.append(txt(xx, sy(float(r["theil"])) - 14, f"{share:.0f}% within", 16, INK, 700, anchor))
    m0, m1 = main[0], main[-1]
    chg = lambda k: 100 * (float(m1[k]) / float(m0[k]) - 1)
    between, within = minus(f"{chg('between'):+.0f}%"), minus(f"{chg('within'):+.0f}%")
    z.append(txt(64, y1 + 70, f"All 27 states, 2014–2023: between {between}, within {within}.", 19, INK, 600))
    z += footer("The 2003 panel lacks Poland, Germany, the Netherlands, Portugal, Greece, Croatia, Denmark and Ireland.")
    return svg(z)


# ---------------------------------------------------------------- slide 5: per-country dispersion

def slide_countries():
    d = defaultdict(dict)
    for r in read("inequality-countries.csv"):
        d[r["iso2"]][int(r["year"])] = r
    rows = []
    for iso, ys in d.items():
        a, b = min(ys), max(ys)
        rows.append({"iso": iso, "y0": a, "y1": b,
                     "v0": float(ys[a]["cv_weighted"]), "v1": float(ys[b]["cv_weighted"])})
    return dumbbell(
        5, "Regional gaps inside each country",
        ["How unequal the regions", "of each country are"],
        ["Coefficient of variation of GDP per head across NUTS 3",
         "regions, population-weighted. 0 = all regions equal."],
        rows, 0.7, [0, 0.2, 0.4, 0.6], lambda v: f"{v:.2f}", "coefficient of variation",
        "Bulgaria and Romania widened most; Austria, Slovakia, Estonia and Latvia narrowed.",
        "gap widened", "gap narrowed")


# ---------------------------------------------------------------- slide 6

def slide_method(est):
    z, y = header(6, "How this was measured", ["Method, data and caveats"], [])
    blocks = [
        ("Beta convergence", ["Regress each region’s yearly growth of GDP per head relative",
                              "to the EU average on its log starting level. Negative beta means",
                              "catch-up; half-life = years to close half of the gap."]),
        ("Within countries", ["Same regression with country fixed effects: each region",
                              "is compared with the other regions of its own country."]),
        ("Theil index", ["Population-weighted inequality of GDP per head, split exactly",
                         "into a between-country and a within-country part."]),
        ("Data and caveats", ["Eurostat GDP in PPS at current prices, NUTS 2 (main) and",
                              "NUTS 3 (check), balanced panels to 2023. GDP is counted at",
                              "the workplace; Irish GDP is inflated by multinationals."]),
    ]
    y += 30
    for title, lines in blocks:
        z.append(txt(64, y, title, 26, INK, 700))
        y += 40
        for line in lines:
            z.append(txt(64, y, line, 22, MUTED))
            y += 32
        y += 26
    z.append(f'<rect x="64" y="{y}" width="{W-128}" height="150" rx="12" fill="#f2f6fa"/>')
    z.append(txt(96, y + 56, "Open data and code", 26, INK, 700))
    z.append(txt(96, y + 100, REPO, 22, POP, 600))
    z.append(txt(96, y + 130, "results/convergence-estimates.csv · results/inequality.csv", 18, MUTED))
    z += footer()
    return svg(z)


def main():
    est, ineq, regions = estimates(), read("inequality.csv"), read("convergence-regions.csv")
    OUT.mkdir(parents=True, exist_ok=True)
    slides = {
        "01-hook.svg": slide_hook(est, ineq),
        "02-across-eu.svg": slide_across(regions, est),
        "03-within-countries.svg": slide_within(regions, est),
        "04-theil.svg": slide_theil(ineq),
        "05-country-dispersion.svg": slide_countries(),
        "06-method.svg": slide_method(est),
    }
    for name, body in slides.items():
        (OUT / name).write_text(body, encoding="utf-8")
        print(OUT.relative_to(ROOT) / name)


if __name__ == "__main__":
    main()
