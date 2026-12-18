"""Extract model inputs from the companion eu_teziste project's data/raw cache."""
import csv
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
OMIT = ('FRY', 'ES70', 'ES63', 'ES64', 'PT20', 'PT30')


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def write(name, columns, rows):
    with (DATA / name).open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(columns.split())
        w.writerows(rows)


def extract(raw):
    eu = {r['iso2'] for r in read(DATA / 'first_censuses.csv')}
    eu = (eu - {'GR'}) | {'EL'}
    points = {}
    for level in (2, 3):
        for r in read(raw / 'nuts' / f'nuts{level}_2024.csv'):
            code = r['code']
            if r['cntr'] in eu and not code.startswith(OMIT):
                points[code] = (round(float(r['lat']), 6), round(float(r['lon']), 6))
    write('nuts_points.csv', 'geo lat lon', ((c, *points[c]) for c in sorted(points)))
    keep = set(points) | eu | set(OMIT)
    def series(name):
        out = {}
        for r in read(raw / f'nuts_{name}.csv'):
            if r['geo'] in keep:
                key = (r['geo'], int(r['year']))
                if key in out:
                    raise ValueError(f'Duplicate {key}')
                out[key] = r['value']
        return out
    pop, gdp = series('population'), series('gdp_pps')
    write('nuts_annual.csv', 'geo year population gdp_million_pps',
          ((c, y, pop.get((c,y), ''), gdp.get((c,y), '')) for c,y in sorted(pop.keys() | gdp.keys())))
    # Keep polygon rings, including holes, for a European land mask.
    shapes = {}
    for f in json.loads((raw / 'nuts/nuts0_2021.geojson').read_text())['features']:
        c = f['properties']['NUTS_ID']
        g = f['geometry']
        polygons = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        shapes['GR' if c == 'EL' else c] = [
            [[[round(x,4), round(y,4)] for x,y in ring] for ring in poly]
            for poly in polygons if poly[0][0][0] > -12 and poly[0][0][1] > 30 and (c != 'ES' or poly[0][0][1] > 36)]
    (DATA / 'boundaries.json').write_text(json.dumps(shapes, separators=(',',':'), sort_keys=True)+'\n')


if __name__ == '__main__':
    extract(Path(sys.argv[1]))
