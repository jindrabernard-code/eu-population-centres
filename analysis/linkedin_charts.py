"""English carousel slides on population vs economic centres and capital concentration.

Reads results/centre-gap.csv, results/capital-share.csv and data/boundaries.json,
writes 1080 x 1350 SVG slides to results/linkedin/. Standard library only.
Run analysis/divergence.py first, then analysis/render_linkedin.py for PNG/PDF.

    python3 -B analysis/linkedin_charts.py
"""
import csv
import json
import math
import os
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results/linkedin"
W, H = 1080, 1350
FONT = os.environ.get("LINKEDIN_FONT", "Noto Sans")  # CairoSVG uses only the first family
INK, MUTED, FAINT, GRID, LAND, EDGE = "#16324a", "#5b6b7a", "#8a97a3", "#e3e8ed", "#f8fafc", "#b9c4cf"
POP, GDP, NEUTRAL = "#257de0", "#f47230", "#aab4be"
REPO = "github.com/jindrabernard-code/eu-population-centres"
SOURCE = "Eurostat demo_r_pjanaggr3, nama_10r_3gdp (NUTS 3, PPS) · GISCO © EuroGeographics"
NAMES = {
    "AT": "Austria", "BE": "Belgium", "BG": "Bulgaria", "CZ": "Czechia", "DE": "Germany",
    "DK": "Denmark", "EE": "Estonia", "EL": "Greece", "ES": "Spain", "FI": "Finland",
    "FR": "France", "HR": "Croatia", "HU": "Hungary", "IE": "Ireland", "IT": "Italy",
    "LT": "Lithuania", "LV": "Latvia", "NL": "Netherlands", "PL": "Poland", "PT": "Portugal",
    "RO": "Romania", "SE": "Sweden", "SI": "Slovenia", "SK": "Slovakia",
}
LONG_SERIES = 2003  # first complete year at or before this counts as a long series


def txt(x, y, s, size=24, fill=INK, weight=400, anchor="start", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')


def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" font-family="{FONT}">'
            f'<rect width="{W}" height="{H}" fill="#ffffff"/>{"".join(body)}</svg>\n')


def header(page, kicker, title_lines, sub_lines, total=6):
    z = [txt(64, 92, kicker.upper(), 20, POP, 700, extra='letter-spacing="2.5"')]
    y = 150
    for line in title_lines:
        z.append(txt(64, y, line, 46, INK, 700))
        y += 56
    y += 6
    for line in sub_lines:
        z.append(txt(64, y, line, 23, MUTED))
        y += 32
    z.append(txt(W - 64, 92, f"{page}/{total}", 20, FAINT, 600, "end"))
    return z, y


def footer(note=None, source=SOURCE):
    z = [f'<line x1="64" y1="{H-90}" x2="{W-64}" y2="{H-90}" stroke="{GRID}" stroke-width="1"/>']
    if note:
        z.append(txt(64, H - 104, note, 17, MUTED))
    z.append(txt(64, H - 58, source, 15, FAINT))
    z.append(txt(64, H - 34, "Data and code: " + REPO, 15, FAINT))
    return z


def load(name):
    series = defaultdict(dict)
    with open(ROOT / "results" / name) as f:
        for r in csv.DictReader(f):
            series[r["iso2"]][int(r["year"])] = r
    return series


def endpoints(series, key):
    rows = []
    for iso, years in series.items():
        if iso not in NAMES:
            continue
        a, b = min(years), max(years)
        rows.append({"iso": iso, "y0": a, "y1": b,
                     "v0": float(years[a][key]), "v1": float(years[b][key])})
    return rows


# ---------------------------------------------------------------- slide 1

def slide_hook(share):
    def pick(iso):
        ys = share[iso]
        a, b = min(ys), max(ys)
        return ys[a], ys[b], a, b

    z, _ = header(1, "EU-27 regional data, 2000–2023",
                  ["Europe is converging.", "Its capitals are pulling away."],
                  ["Poorer member states have caught up fast. Inside them, the",
                   "growth has gathered around the capital city."])
    stats = []
    for iso, city in (("BG", "Sofia"), ("LT", "Vilnius"), ("HU", "Budapest"), ("RO", "Bucharest")):
        s0, s1, a, b = pick(iso)
        stats.append((iso, city, float(s0["gdp_share_pct"]), float(s1["gdp_share_pct"]),
                      float(s0["pop_share_pct"]), float(s1["pop_share_pct"]), a, b,
                      float(s1["gdp_pc_ratio_capital_to_rest"])))
    y = 420
    for iso, city, g0, g1, p0, p1, a, b, ratio in stats:
        z.append(f'<line x1="64" y1="{y-56}" x2="{W-64}" y2="{y-56}" stroke="{GRID}"/>')
        z.append(txt(64, y - 18, f"{city} area · share of {NAMES[iso]}’s GDP", 22, MUTED, 600))
        z.append(txt(64, y + 62, f"{g0:.0f}%", 72, NEUTRAL, 700))
        ax = 64 + 44 * len(f"{g0:.0f}%") + 18
        z.append(f'<path d="M{ax} {y+38} h56 m-16 -12 l16 12 l-16 12" fill="none" '
                 f'stroke="{FAINT}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
        z.append(txt(ax + 80, y + 62, f"{g1:.0f}%", 72, INK, 700))
        z.append(txt(W - 64, y + 10, f"{a}–{b}", 20, FAINT, 600, "end"))
        z.append(txt(W - 64, y + 40, f"population share {p0:.0f}% to {p1:.0f}%", 20, MUTED, 400, "end"))
        z.append(txt(W - 64, y + 68, f"GDP per head {ratio:.1f}× the rest", 20, MUTED, 400, "end"))
        y += 190
    z.append(f'<line x1="64" y1="{y-56}" x2="{W-64}" y2="{y-56}" stroke="{GRID}"/>')
    z.append(txt(64, y + 4, "Swipe for the maps and all 24 countries", 24, POP, 700))
    z += footer("Capital area = capital city plus its commuter belt (NUTS 3). GDP at current PPS.")
    return svg(z)


# ---------------------------------------------------------------- slide 2

def project(lat0, lon0, scale, cx, cy):
    k = math.cos(math.radians(lat0))
    def f(lat, lon):
        return cx + (lon - lon0) * k * 111.32 * scale, cy - (lat - lat0) * 110.57 * scale
    return f


def map_panel(iso, geo_iso, gap, share, x, y, w, h, boundaries):
    ys = gap[iso]
    a, b = min(ys), max(ys)
    years = sorted(ys)
    cap = share[iso][b]["capital"]
    # capital location: point where both distance columns are measured from
    with open(ROOT / "data/capital_areas.csv") as f:
        core = next(r["core_nuts3"] for r in csv.DictReader(f) if r["iso2"] == iso)
    with open(ROOT / "data/nuts_points.csv") as f:
        cpt = next((float(r["lat"]), float(r["lon"])) for r in csv.DictReader(f) if r["geo"] == core)
    pts = [(float(ys[t]["pop_lat"]), float(ys[t]["pop_lon"])) for t in years]
    gts = [(float(ys[t]["gdp_lat"]), float(ys[t]["gdp_lon"])) for t in years]
    allp = pts + gts + [cpt]
    lat0 = (max(p[0] for p in allp) + min(p[0] for p in allp)) / 2
    lon0 = (max(p[1] for p in allp) + min(p[1] for p in allp)) / 2
    k = math.cos(math.radians(lat0))
    span_x = max((max(p[1] for p in allp) - min(p[1] for p in allp)) * k * 111.32, 1)
    span_y = max((max(p[0] for p in allp) - min(p[0] for p in allp)) * 110.57, 1)
    inner_w, inner_h = w - 40, h - 150
    scale = min(inner_w / (span_x * 1.6 + 60), inner_h / (span_y * 1.6 + 60))
    pr = project(lat0, lon0, scale, x + w / 2, y + 90 + inner_h / 2)
    cid = f"clip{iso}"
    z = [f'<clipPath id="{cid}"><rect x="{x}" y="{y+70}" width="{w}" height="{h-100}" rx="8"/></clipPath>',
         f'<rect x="{x}" y="{y+70}" width="{w}" height="{h-100}" rx="8" fill="#dfe7ee"/>',
         f'<g clip-path="url(#{cid})">']
    for poly in boundaries[geo_iso]:
        d = ""
        for ring in poly:
            d += "M" + "L".join(f"{pr(lat, lon)[0]:.1f},{pr(lat, lon)[1]:.1f}" for lon, lat in ring) + "Z"
        z.append(f'<path d="{d}" fill="{LAND}" stroke="{EDGE}" stroke-width="1.5" stroke-linejoin="round"/>')

    def line(seq, color):
        p = " ".join(f"{pr(*q)[0]:.1f},{pr(*q)[1]:.1f}" for q in seq)
        return (f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="2.5" '
                f'stroke-linejoin="round" stroke-linecap="round" opacity="0.85"/>')

    for t, col in ((a, NEUTRAL), (b, INK)):
        p, g = pr(*pts[years.index(t)]), pr(*gts[years.index(t)])
        z.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{g[0]:.1f}" y2="{g[1]:.1f}" '
                 f'stroke="{col}" stroke-width="1.5"/>')
    z += [line(pts, POP), line(gts, GDP)]
    for seq, col in ((pts, POP), (gts, GDP)):
        s, e = pr(*seq[0]), pr(*seq[-1])
        z.append(f'<circle cx="{s[0]:.1f}" cy="{s[1]:.1f}" r="6" fill="#ffffff" stroke="{col}" stroke-width="2.5"/>')
        z.append(f'<circle cx="{e[0]:.1f}" cy="{e[1]:.1f}" r="8" fill="{col}" stroke="#ffffff" stroke-width="2"/>')
    cx_, cy_ = pr(*cpt)
    z.append(f'<rect x="{cx_-8:.1f}" y="{cy_-8:.1f}" width="16" height="16" fill="{INK}" '
             f'stroke="#ffffff" stroke-width="2" transform="rotate(45 {cx_:.1f} {cy_:.1f})"/>')
    right = cx_ < x + w - 140
    z.append(txt(cx_ + (14 if right else -14), cy_ + 6, cap, 19, INK, 700, "start" if right else "end"))
    z.append("</g>")
    # scale bar: 25 km
    sb = 25 * scale
    z.append(f'<line x1="{x+20}" y1="{y+h-46}" x2="{x+20+sb:.1f}" y2="{y+h-46}" stroke="{MUTED}" stroke-width="2"/>')
    z.append(txt(x + 26 + sb, y + h - 40, "25 km", 15, MUTED))
    g0, g1 = float(ys[a]["gap_km"]), float(ys[b]["gap_km"])
    z.append(txt(x, y + 26, NAMES[iso], 28, INK, 700))
    z.append(txt(x, y + 56, f"gap {g0:.0f} km in {a}, {g1:.0f} km in {b}", 19, MUTED, 600))
    return z


def slide_maps(gap, share, boundaries):
    z, top = header(2, "Population centre vs economic centre",
                    ["The economy is drifting away", "from where people live"],
                    ["Mean centre of population and of GDP, from NUTS 3 regions.",
                     "In Bulgaria and Lithuania the two have pulled apart."])
    pw, ph = 460, 440
    for i, (iso, geo) in enumerate((("BG", "BG"), ("LT", "LT"), ("RO", "RO"), ("CZ", "CZ"))):
        px = 64 + (i % 2) * (pw + 32)
        py = top + 10 + (i // 2) * (ph + 14)
        z += map_panel(iso, geo, gap, share, px, py, pw, ph, boundaries)
    ly = H - 118
    items = [("pop", "Population centre", POP), ("gdp", "GDP centre", GDP)]
    lx = 64
    for _, label, col in items:
        z.append(f'<circle cx="{lx+8}" cy="{ly-7}" r="8" fill="{col}"/>')
        z.append(txt(lx + 24, ly, label, 19, INK, 600))
        lx += 230
    z.append(f'<circle cx="{lx+8}" cy="{ly-7}" r="6" fill="#fff" stroke="{FAINT}" stroke-width="2.5"/>')
    z.append(txt(lx + 24, ly, "first year · filled = 2023", 19, MUTED))
    z.append(f'<rect x="{W-250}" y="{ly-15}" width="14" height="14" fill="{INK}" transform="rotate(45 {W-243} {ly-8})"/>')
    z.append(txt(W - 226, ly, "capital city", 19, MUTED))
    z += footer()
    return svg(z)


# ---------------------------------------------------------------- dumbbell slides

def dumbbell(page, kicker, title, sub, rows, vmax, ticks, fmt, unit_label, note, up_label, down_label):
    z, top = header(page, kicker, title, sub)
    groups = [("Long series: from 2000–2003 to 2023", [r for r in rows if r["y0"] <= LONG_SERIES]),
              ("Short series: from the year shown to 2023", [r for r in rows if r["y0"] > LONG_SERIES])]
    x0, x1 = 300, W - 120
    sx = lambda v: x0 + (x1 - x0) * v / vmax
    y = top + 52
    # legend
    z.append(f'<circle cx="{x0+8}" cy="{y-8}" r="7" fill="#fff" stroke="{NEUTRAL}" stroke-width="2.5"/>')
    z.append(txt(x0 + 22, y - 1, "first year", 18, MUTED))
    z.append(f'<circle cx="{x0+138}" cy="{y-8}" r="8" fill="{GDP}"/>')
    z.append(txt(x0 + 152, y - 1, f"2023, {up_label}", 18, MUTED))
    lx = x0 + 152 + 9.6 * len(f"2023, {up_label}") + 30
    z.append(f'<circle cx="{lx}" cy="{y-8}" r="8" fill="{INK}"/>')
    z.append(txt(lx + 14, y - 1, f"2023, {down_label}", 18, MUTED))
    y += 30
    n = sum(len(g) for _, g in groups)
    row_h = min(36, (H - 230 - y - 2 * 52) / n)
    axis_top = y
    for gi, (label, grp) in enumerate(groups):
        y += 40
        z.append(txt(64, y, label, 18, FAINT, 700))
        y += 12
        for r in sorted(grp, key=lambda r: -r["v1"]):
            y += row_h
            cy = y - row_h / 2
            z.append(txt(64, cy + 7, NAMES[r["iso"]], 20, INK, 600))
            if r["y0"] > LONG_SERIES:
                z.append(txt(x0 - 16, cy + 6, str(r["y0"]), 15, FAINT, 400, "end"))
            up = r["v1"] > r["v0"]
            col = GDP if up else INK
            z.append(f'<line x1="{sx(r["v0"]):.1f}" y1="{cy:.1f}" x2="{sx(r["v1"]):.1f}" y2="{cy:.1f}" '
                     f'stroke="{col if up else NEUTRAL}" stroke-width="3" stroke-linecap="round" opacity="0.7"/>')
            z.append(f'<circle cx="{sx(r["v0"]):.1f}" cy="{cy:.1f}" r="6.5" fill="#fff" stroke="{NEUTRAL}" stroke-width="2.5"/>')
            z.append(f'<circle cx="{sx(r["v1"]):.1f}" cy="{cy:.1f}" r="8" fill="{col}" stroke="#fff" stroke-width="2"/>')
            lab_x = max(sx(r["v1"]), sx(r["v0"])) + 14
            z.append(txt(lab_x, cy + 6, fmt(r["v1"]), 17, INK if up else MUTED, 700 if up else 400))
    axis_bottom = y + 8
    grid = []
    for t in ticks:
        grid.append(f'<line x1="{sx(t):.1f}" y1="{axis_top+20}" x2="{sx(t):.1f}" y2="{axis_bottom}" stroke="{GRID}" stroke-width="1"/>')
        grid.append(txt(sx(t), axis_bottom + 26, fmt(t).replace(".0×", "×"), 16, FAINT, 400, "middle"))
    grid.append(txt(x1, axis_bottom + 52, unit_label, 16, MUTED, 600, "end"))
    # grid goes under the marks
    head_len = len(header(page, kicker, title, sub)[0])
    z = z[:head_len] + grid + z[head_len:]
    z += footer(note)
    return svg(z)


def main():
    gap, share = load("centre-gap.csv"), load("capital-share.csv")
    with open(ROOT / "data/boundaries.json") as f:
        boundaries = json.load(f)
    OUT.mkdir(parents=True, exist_ok=True)
    slides = {
        "01-hook.svg": slide_hook(share),
        "02-centre-maps.svg": slide_maps(gap, share, boundaries),
        "03-centre-gap.svg": dumbbell(
            3, "Distance between the two centres",
            ["How far the economic centre", "sits from the population centre"],
            ["Great-circle km between the GDP-weighted and population-",
             "weighted mean centre. Larger = output more concentrated."],
            endpoints(gap, "gap_km"), 90, [0, 20, 40, 60, 80], lambda v: f"{v:.0f}", "km",
            "Italy’s gap is structural: the rich north versus the populous south, stable for 20 years.",
            "gap widened", "gap narrowed"),
        "04-capital-gdp-share.svg": dumbbell(
            4, "Capital-area concentration",
            ["The capital area’s share", "of national GDP"],
            ["Capital city plus commuter belt, NUTS 3 regions.",
             "Fastest rises: Bulgaria, Lithuania, Romania, Hungary."],
            endpoints(share, "gdp_share_pct"), 70, [0, 10, 20, 30, 40, 50, 60, 70],
            lambda v: f"{v:.0f}%", "% of national GDP (PPS)",
            "Ireland’s GDP is inflated by multinational accounting; read its level with care.",
            "share rose", "share fell"),
        "05-capital-premium.svg": dumbbell(
            5, "Capital-area premium",
            ["GDP per head in the capital area", "vs the rest of the country"],
            ["Ratio of GDP per inhabitant. 2.0× = twice the rest.",
             "Part of it is commuting: output counted at work, people at home."],
            endpoints(share, "gdp_pc_ratio_capital_to_rest"), 3.5, [0, 1, 2, 3],
            lambda v: f"{v:.1f}×", "capital area ÷ rest of country",
            "Wider commuter belts lower the ratio; the chosen areas are listed in data/capital_areas.csv.",
            "premium rose", "premium fell"),
        "06-method.svg": slide_method(),
    }
    for name, body in slides.items():
        (OUT / name).write_text(body, encoding="utf-8")
        print(OUT.relative_to(ROOT) / name)


def slide_method():
    z, y = header(6, "How this was measured", ["Method, data and caveats"], [])
    blocks = [
        ("Centres", ["Each NUTS 3 centroid becomes a unit vector on the sphere,",
                     "weighted by population or by GDP; the sum gives the mean centre.",
                     "Only years where every region of a country has both values."]),
        ("Capital areas", ["Capital city plus adjoining NUTS 3 regions that form its",
                           "commuter belt, close to Eurostat metro regions. Malta,",
                           "Luxembourg and Cyprus are left out (one or two regions)."]),
        ("Data", ["Eurostat population on 1 January and regional GDP in million PPS",
                  "(current prices), 2000–2023. NUTS 3 GDP for 2024 is still",
                  "incomplete, so 2023 is the last year shown."]),
        ("Caveats", ["GDP is counted where people work, population where they live.",
                     "PPS shares show relative weight, not real growth. Series start",
                     "in different years; short series are shown separately."]),
    ]
    y += 30
    for title, lines in blocks:
        z.append(txt(64, y, title, 26, INK, 700))
        y += 40
        for line in lines:
            z.append(txt(64, y, line, 22, MUTED))
            y += 32
        y += 34
    z.append(f'<rect x="64" y="{y}" width="{W-128}" height="150" rx="12" fill="#f2f6fa"/>')
    z.append(txt(96, y + 56, "Open data and code", 26, INK, 700))
    z.append(txt(96, y + 100, REPO, 22, POP, 600))
    z.append(txt(96, y + 130, "results/centre-gap.csv · results/capital-share.csv", 18, MUTED))
    z += footer()
    return svg(z)


if __name__ == "__main__":
    main()
