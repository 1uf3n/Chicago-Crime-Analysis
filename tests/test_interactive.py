"""Interactive dashboard: embedded data, self-containment and script syntax."""
import json, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from interactive import dashboard, dashboard_data, embed_json

def analysis(adjusted=True):
    a = {'window': {'start': '2020-01-01', 'end_exclusive': '2021-11-01', 'comparison_months': 10},
         'areas': [{'community_area': 1, 'community_name': 'Rogers Park', 'incidents': 100, 'arrests': 20, 'arrest_rate': .2},
                   {'community_area': 2, 'community_name': 'West Ridge', 'incidents': 50, 'arrests': 5, 'arrest_rate': .1},
                   {'community_area': None, 'community_name': None, 'incidents': 10, 'arrests': 0, 'arrest_rate': 0}],
         'category_year': [{'year': 2020, 'primary_type': 'THEFT', 'incidents': 80, 'arrests': 8},
                           {'year': 2021, 'primary_type': 'THEFT', 'incidents': 70, 'arrests': 7},
                           {'year': 2020, 'primary_type': 'BATTERY', 'incidents': 40, 'arrests': 10}],
         'time': [{'weekday': d, 'hour': h, 'incidents': d + h} for d in range(7) for h in range(24)]}
    if adjusted:
        a['area_adjusted'] = [{'community_area': 1, 'community_name': 'Rogers Park', 'incidents': 100, 'arrests': 20,
                               'crude_arrest_rate': .2, 'adjusted_arrest_rate': .15},
                              {'community_area': 2, 'community_name': 'West Ridge', 'incidents': 50, 'arrests': 5,
                               'crude_arrest_rate': .1, 'adjusted_arrest_rate': .12}]
    return a

NAMES = {1: 'Rogers Park', 2: 'West Ridge'}
PATHS = {1: 'M0,0 L10,0 L10,10Z', 2: 'M20,0 L30,0 L30,10Z'}

class InteractiveTests(unittest.TestCase):
    def page(self, **kw):
        return dashboard(analysis(**kw), NAMES, PATHS, {'season': '<svg></svg>'}, (0, 0, 40, 20))

    def embedded(self, page):
        return json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', page, re.S).group(1))

    def test_data_shapes(self):
        d = dashboard_data(analysis(), NAMES)
        self.assertEqual([c['area'] for c in d['communities']], [1, 2])   # unknown area excluded
        self.assertAlmostEqual(d['citywide'], 25 / 160)                   # citywide includes unknown area
        self.assertEqual(d['categories']['THEFT'][2021], [70, 7])
        self.assertEqual(d['years'], [2020, 2021])
        self.assertEqual(len(d['time']), 168)

    def test_falls_back_without_adjusted_rates(self):
        page = self.page(adjusted=False)
        self.assertTrue(all(c['adjusted'] is None for c in self.embedded(page)['communities']))
        self.assertNotIn('data-v="adjusted"', page)

    def test_embedded_json_cannot_close_script(self):
        self.assertNotIn('</script>', embed_json({'x': '</script><b>'}))
        self.assertEqual(json.loads(embed_json({'x': '</script>'})), {'x': '</script>'})

    def test_page_is_self_contained(self):
        page = self.page()
        self.assertNotRegex(page, r'<script[^>]+src=|<link[^>]+href=|<img|@import|fetch\(')
        self.assertEqual(page.count('<path data-area='), len(PATHS))
        self.assertEqual(self.embedded(page)['communities'][0]['name'], 'Rogers Park')

    def test_script_syntax(self):
        node = shutil.which('node')
        if not node: self.skipTest('node not installed')
        script = re.findall(r'<script>(.*?)</script>', self.page(), re.S)[0]
        with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f: f.write(script)
        result = subprocess.run([node, '--check', f.name], capture_output=True, text=True)
        Path(f.name).unlink()
        self.assertEqual(result.returncode, 0, result.stderr)

if __name__ == '__main__':
    unittest.main()
