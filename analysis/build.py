"""Build the offline EU atlas and its tidy time series. Requires Python and Node.js."""
import csv
import json
import subprocess
from collections import defaultdict
from math import atan2, cos, degrees, exp, hypot, log, radians, sin
from pathlib import Path

from import_data import DATA, read

ROOT = DATA.parent
OUT = ROOT / 'results'
YEARS = range(1960, 2027)
WINDOW = 10
EXCLUDED = {'ES': ['ES63', 'ES64', 'ES70'], 'PT': ['PT20', 'PT30']}


def centre(rows):
    x = y = z = 0
    for lat, lon, weight in rows:
        a, b = radians(lat), radians(lon)
        x += weight * cos(a) * cos(b)
        y += weight * cos(a) * sin(b)
        z += weight * sin(a)
    return round(degrees(atan2(z, hypot(x, y))), 5), round(degrees(atan2(y, x)), 5)


def trend(values):
    """OLS annual slope of log population over the last 10 yearly intervals."""
    if len(values) <= WINDOW:
        return None
    t = range(-5, 6)
    return sum(i * log(p) for i, p in zip(t, values[-11:])) / sum(i*i for i in t)


def annual():
    history = defaultdict(list)
    totals = defaultdict(dict)
    for r in read(DATA / 'population_measurements.csv'):
        c, y, p = r['iso2'], int(r['year']), int(r['population'])
        if y < YEARS.start:
            history[c].append([y, p, r['source_type'], r['territory']])
        if c == 'FR' and r['source_type'] == 'official_nso' and y in YEARS:
            assert r['territory'] == 'Metropolitan France'
            totals[c][y] = (p, 'INSEE', r['comment'])
    for r in read(DATA / 'annual_population_eurostat.csv'):
        c, y, geo = r['iso2'], int(r['year']), r['eurostat_geo']
        if c == 'FR' or geo == 'DE':
            continue
        assert y not in totals[c]
        totals[c][y] = (int(r['population_1_january']), geo, r['eurostat_flag'])
    assert len(totals) == 27 and all(set(t) == set(YEARS) for t in totals.values())
    return totals, history


def regional():
    points = defaultdict(dict)
    for r in read(DATA / 'nuts_points.csv'):
        geo = r['geo']
        points[geo[:2], len(geo)-2][geo] = float(r['lat']), float(r['lon'])
    pop, gdp = {}, {}
    for r in read(DATA / 'nuts_annual.csv'):
        key = r['geo'], int(r['year'])
        for d, name in [(pop, 'population'), (gdp, 'gdp_million_pps')]:
            if r[name]:
                assert key not in d and float(r[name]) > 0
                d[key] = float(r[name])
    return points, pop, gdp


def locations(geo, points, data, years, levels):
    """Never mix regional levels or combine partial country slices."""
    out = {}
    for y in years:
        for level in levels:
            regions = points[geo, level]
            if regions and all((k,y) in data for k in regions):
                coords = centre((*pt, data[k,y]) for k, pt in regions.items())
                mass = sum(data[k,y] for k in regions)
                out[y] = (*coords, level, round(mass, 2))
                break
    return out


def series():
    totals, history = annual()
    points, pop, gdp = regional()
    frames = {y: {} for y in YEARS}
    for c in sorted(totals):
        geo = 'EL' if c == 'GR' else c
        demo = locations(geo, points, pop, range(2000, 2026), [3])
        econ = locations(geo, points, gdp, range(2000, 2025), [3, 2])
        values = []
        for y in YEARS:
            p, src, flag = totals[c][y]
            py = min(demo, key=lambda a: (abs(y-a), a))
            lat, lon, _, regional_pop = demo[py]
            # Apply the continental fraction to the current national vintage.
            sy = max(2000, min(2025, y)) if c in EXCLUDED else None
            fraction = 1 - sum(pop[k,sy] for k in EXCLUDED[c])/pop[c,sy] if sy else 1
            adjusted = round(p*fraction)
            forecast = round(values[-1]*exp(trend(values))) if len(values) > WINDOW else None
            growth = round(100*log(p/values[-1]), 6) if values else None
            values.append(p)
            slope = trend(values)
            gyear = glat = glon = level = mass = None
            if 2000 <= y <= 2024:
                gyear = min(econ, key=lambda a: (abs(y-a), a))
                glat, glon, level, mass = econ[gyear]
                if gyear != y:
                    assert c == 'BE' and y < 2003
                    mass = gdp[geo,y]
            frames[y][c] = dict(
                population=p, source=src, flag=flag, log_growth_pct=growth,
                trend_pct=round(100*slope, 6) if slope is not None else None,
                forecast_from_previous=forecast, map_population=adjusted,
                mainland_share_year=sy, pop_lat=lat, pop_lon=lon, pop_position_year=py,
                pop_nuts_sum=int(regional_pop), gdp_million_pps=mass, gdp_lat=glat,
                gdp_lon=glon, gdp_position_year=gyear, gdp_level=level)
    for frame in frames.values():
        for key, name in [('map_population','pop_share_pct'), ('gdp_million_pps','gdp_share_pct')]:
            total = sum(r[key] or 0 for r in frame.values())
            for row in frame.values():
                row[name] = round(row[key]/total*100, 6) if total else None
    return frames, history


def build():
    OUT.mkdir(exist_ok=True)
    frames, history = series()
    fields = list(frames[1960]['AT'])
    with (OUT / 'centres.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['year', 'iso2', *fields])
        for y, frame in frames.items():
            for c, row in frame.items():
                writer.writerow([y, c, *row.values()])
    with (OUT / 'backtest.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['iso2','first_year','last_year','n','trend_mape_pct','no_change_mape_pct'])
        for c in frames[1960]:
            errors = []
            for year in YEARS:
                row = frames[year][c]
                if row['forecast_from_previous'] is not None:
                    errors.append([abs(100*(guess/row['population'] - 1)) for guess in
                                   (row['forecast_from_previous'], frames[year-1][c]['population'])])
            writer.writerow([c, YEARS.start+WINDOW+1, YEARS.stop-1, len(errors),
                             *(round(sum(e)/len(e), 5) for e in zip(*errors))])
    # Compact, self-contained file, also usable under file://.
    payload = dict(fields=fields, frames={y:{c:list(r.values()) for c,r in frame.items()}
                                       for y,frame in frames.items()}, history=history,
                   shapes=json.loads((DATA / 'boundaries.json').read_text()))
    traces = subprocess.check_output(['node', ROOT / 'analysis/network.js'],
                                      input=json.dumps(payload), text=True)
    payload['traces'] = json.loads(traces)
    template = (ROOT / 'atlas/index.html').read_text()
    for name in ['style.css', 'model.js', 'map.js', 'view.js']:
        template = template.replace('/*'+name+'*/', (ROOT / 'atlas' / name).read_text())
    out = template.replace('/*data*/', json.dumps(payload, separators=(',',':')).replace('<', r'\u003c'))
    (OUT / 'atlas.html').write_text(out)


if __name__ == '__main__':
    build()
