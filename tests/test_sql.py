"""Verify the executable SQL on boundary-month and NULL-community fixtures."""
import sqlite3
import unittest
from pathlib import Path

SQL = Path(__file__).resolve().parents[1] / 'sql'

class SQLTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.db.executescript('''CREATE TABLE crimes (
          year INTEGER, month INTEGER, primary_type TEXT, arrest INTEGER,
          community_area INTEGER, weekday INTEGER, hour INTEGER, season TEXT);
          INSERT INTO crimes VALUES
          (2025,10,'THEFT',1,25,0,12,'Autumn'),
          (2025,11,'THEFT',0,NULL,1,13,'Autumn'),
          (2026,10,'BATTERY',0,25,2,14,'Autumn');
          CREATE TABLE community_areas (area_num INTEGER PRIMARY KEY, name TEXT);
          INSERT INTO community_areas VALUES (25,'Austin');''')
        self.db.execute('ALTER TABLE crimes ADD COLUMN domestic INTEGER')
        self.db.execute('UPDATE crimes SET domestic = (month = 10)')

    def tearDown(self):
        self.db.close()

    def query(self, name):
        return self.db.execute((SQL / (name + '.sql')).read_text(),
            {'comparison_months':10,'last_year':2026}).fetchall()

    def test_equal_month_cutoff(self):
        self.assertEqual(self.query('annual'), [(2025,1,1),(2026,1,0)])
        self.assertEqual(len(self.query('category_year')),2)
        self.assertEqual(len(self.query('monthly')),3)

    def test_null_geography_and_arrest_denominator(self):
        rows = self.query('areas')
        self.assertEqual(sum(r[2] for r in rows),3)
        self.assertEqual(next(r for r in rows if r[0] == 25),(25,'Austin',2,1,0.5))
        self.assertEqual(next(r for r in rows if r[0] is None),(None,None,1,0,0.0))
        theft=next(r for r in self.query('categories') if r[0]=='THEFT')
        self.assertEqual(theft,('THEFT',2,1,0.5))

    def test_domestic_share_uses_equal_months(self):
        self.assertEqual(self.query('domestic'),[(2025,1,1,1.0),(2026,1,1,1.0)])

    def test_complete_year_season_and_time(self):
        self.assertEqual(self.query('season'),[('Autumn',2)])
        self.assertEqual(sum(r[2] for r in self.query('time')),3)

    def test_category_change_shares(self):
        # Base 2024 -> peak 2025 -> end 2026, equal months only (month 11 excluded).
        self.db.executescript('''ALTER TABLE crimes ADD COLUMN description TEXT;
          INSERT INTO crimes(year,month,primary_type,arrest) VALUES
          (2024,1,'THEFT',0),(2025,1,'THEFT',0),(2025,2,'THEFT',0),
          (2025,3,'BATTERY',0),(2025,11,'BATTERY',0);''')
        rows = self.db.execute((SQL / 'category_change.sql').read_text(),
            {'comparison_months':10,'base_year':2024,'peak_year':2025,'end_year':2026}).fetchall()
        by_type = {r[0]: r for r in rows}
        # THEFT: 1 -> 3 -> 0 ; BATTERY: 0 -> 1 -> 1 (month 11 excluded)
        self.assertEqual(by_type['THEFT'][1:5], (1, 3, 0, 2))
        self.assertEqual(by_type['BATTERY'][1:5], (0, 1, 1, 1))
        self.assertAlmostEqual(sum(r[5] for r in rows), 1.0)
        self.assertAlmostEqual(by_type['THEFT'][5], 2/3)

    def test_label_changes_flags_new_label_only(self):
        self.db.execute('ALTER TABLE crimes ADD COLUMN description TEXT')
        old = [(2020,1,'THEFT','OLD')] * 150 + [(2023,5,'THEFT','OLD')] * 120
        new = [(2020,3,'THEFT','NEW')] * 2 + [(2024,8,'THEFT','NEW')] * 100
        self.db.executemany('INSERT INTO crimes(year,month,primary_type,description,arrest) VALUES(?,?,?,?,0)', old + new)
        rows = self.db.execute((SQL / 'label_changes.sql').read_text()).fetchall()
        self.assertEqual(rows, [('THEFT','NEW',202408,2)])
    def test_mix_adjusted_arrest_share(self):
        # Two communities with identical within-category arrest shares but
        # different crime mixes: crude shares differ, adjusted shares match.
        self.db.executescript('''DELETE FROM crimes;
          INSERT INTO community_areas VALUES (29,'North Lawndale');
          INSERT INTO crimes(year,month,primary_type,arrest,community_area) VALUES
          (2025,1,'NARCOTICS',1,25),(2025,1,'THEFT',0,25),(2025,1,'THEFT',0,25),(2025,1,'THEFT',0,25),
          (2025,1,'NARCOTICS',1,29),(2025,1,'NARCOTICS',1,29),(2025,1,'NARCOTICS',1,29),(2025,1,'THEFT',0,29);''')
        rows = {r[0]: r for r in self.query('area_adjusted')}
        self.assertAlmostEqual(rows[25][4], 0.25)
        self.assertAlmostEqual(rows[29][4], 0.75)
        self.assertAlmostEqual(rows[25][5], rows[29][5])
        self.assertAlmostEqual(rows[25][5], 0.5)

    def test_adjusted_excludes_unknown_community(self):
        self.assertNotIn(None, [r[0] for r in self.query('area_adjusted')])

    def test_area_profile_shares_and_location_quotient(self):
        # Austin: 3 THEFT + 1 BATTERY; Loop: 4 BATTERY. Citywide THEFT share 3/8.
        self.db.executescript('''DELETE FROM crimes;
          INSERT INTO community_areas VALUES (32,'Loop');
          INSERT INTO crimes(year,month,primary_type,arrest,community_area) VALUES
          (2025,1,'THEFT',0,25),(2025,1,'THEFT',0,25),(2025,1,'THEFT',0,25),(2025,1,'BATTERY',0,25),
          (2025,1,'BATTERY',0,32),(2025,1,'BATTERY',0,32),(2025,1,'BATTERY',0,32),(2025,1,'BATTERY',0,32),
          (2025,1,'THEFT',0,NULL);''')
        rows = {(r[0], r[3]): r for r in self.query('area_profile')}
        austin_theft = rows[(25, 'THEFT')]
        self.assertEqual(austin_theft[2], 1)              # ranked first in Austin
        self.assertAlmostEqual(austin_theft[5], 0.75)     # share within Austin
        self.assertAlmostEqual(austin_theft[6], 3/8)      # unknown community excluded
        self.assertAlmostEqual(austin_theft[7], 2.0)      # 0.75 / 0.375
        self.assertNotIn((32, 'THEFT'), rows)
        self.assertAlmostEqual(rows[(32, 'BATTERY')][7], 1/(5/8))

    def test_area_change_shares(self):
        self.db.executescript('''DELETE FROM crimes;
          INSERT INTO community_areas VALUES (32,'Loop');
          INSERT INTO crimes(year,month,primary_type,arrest,community_area) VALUES
          (2024,1,'THEFT',0,25),(2025,1,'THEFT',0,25),(2025,1,'THEFT',0,25),
          (2025,1,'THEFT',0,32),(2025,1,'THEFT',0,32),(2026,1,'THEFT',0,32),
          (2025,11,'THEFT',0,32),(2025,1,'THEFT',0,NULL);''')
        rows = {r[0]: r for r in self.db.execute((SQL / 'area_change.sql').read_text(),
            {'comparison_months':10,'base_year':2024,'peak_year':2025,'end_year':2026})}
        self.assertNotIn(None, rows)
        # Austin 1 -> 2 -> 0 ; Loop 0 -> 2 -> 1 (month 11 excluded)
        self.assertEqual(rows[25][2:6], (1, 2, 0, 1))
        self.assertEqual(rows[32][2:6], (0, 2, 1, 2))
        self.assertAlmostEqual(rows[32][6], 2/3)          # share of the rise
        self.assertIsNone(rows[32][7])                    # no base: percent undefined
        self.assertAlmostEqual(rows[25][9], 2/3)          # share of the fall
        self.assertAlmostEqual(rows[25][10], -1.0)        # percent fall

    def test_category_arrest_year_uses_equal_months(self):
        rows = self.query('category_arrest_year')
        self.assertEqual(rows, [('BATTERY',2026,1,0,0.0),('THEFT',2025,1,1,1.0)])

    def test_arrest_composition_shares(self):
        self.db.executescript('''DELETE FROM crimes;
          INSERT INTO crimes(year,month,primary_type,arrest) VALUES
          (2025,1,'NARCOTICS',1),(2025,1,'THEFT',0),(2025,1,'THEFT',0),(2025,1,'THEFT',1);''')
        rows = {r[0]: r for r in self.query('arrest_composition')}
        self.assertEqual(list(rows), ['NARCOTICS','THEFT'])  # ordered by arrests, then name
        self.assertAlmostEqual(rows['NARCOTICS'][4], 0.25)
        self.assertAlmostEqual(rows['NARCOTICS'][5], 0.5)
        self.assertAlmostEqual(sum(r[5] for r in rows.values()), 1.0)

if __name__ == '__main__':
    unittest.main()
