import math
import unittest
from collections import defaultdict

from build import centre, trend, OUT, read, series


class ModelTest(unittest.TestCase):
    def test_spherical_centre(self):
        self.assertAlmostEqual(abs(centre([(0, 179, 1), (0, -179, 1)])[1]), 180)
        self.assertEqual(centre([(0, 0, 1), (0, 90, 1)]), (0, 45))

    def test_growth(self):
        self.assertIsNone(trend([1]*10))
        self.assertAlmostEqual(trend([123*math.exp(.03*i) for i in range(11)]), .03)

    def test_panel(self):
        frames, history = series()
        self.assertEqual(len(frames), 67)
        self.assertEqual(sum(map(len, history.values())), 792)
        self.assertEqual(frames[1960]['DE']['population'], 72542990)
        self.assertEqual(frames[2026]['FR']['population'], 66792845)
        for y, frame in frames.items():
            self.assertEqual(len(frame), 27)
            for metric in ('pop', 'gdp'):
                valid = metric == 'pop' or 2000 <= y <= 2024
                total = 0
                for c, row in frame.items():
                    weight = row[metric+'_share_pct']
                    if valid:
                        self.assertGreater(weight, 0)
                        total += weight
                        self.assertTrue(34 < row[metric+'_lat'] < 70)
                        self.assertTrue(-11 < row[metric+'_lon'] < 35)
                        if 2014 <= y <= 2024:
                            self.assertEqual(row[metric+'_position_year'], y)
                    else:
                        self.assertIsNone(weight)
                self.assertAlmostEqual(total, 100 if valid else 0, places=4)

    def test_exports(self):
        zones, edges = defaultdict(dict), defaultdict(set)
        for r in read(OUT / 'zones.csv'):
            zones[r['year'], r['metric']][r['iso2']] = int(r['dominant_km2'])
        self.assertEqual(len(zones), 92)
        for group in zones.values():
            self.assertEqual(len(group), 27)
            self.assertEqual(sum(group.values()), 4112100)
        for r in read(OUT / 'connections.csv'):
            key = r['year'], r['metric']
            a, b = r['a'], r['b']
            self.assertLess(a,b)
            self.assertGreater(float(r['distance_km']), 0)
            self.assertTrue(0 < float(r['gravity_index']) <= 100)
            self.assertTrue(0 <= int(r['multiway_km2']) <= int(r['overlap_km2']))
            edges[key].add((a,b))
        self.assertEqual(zones.keys(), edges.keys())
        self.assertTrue(all(len(pairs) == 351 for pairs in edges.values()))


if __name__ == '__main__':
    unittest.main()
