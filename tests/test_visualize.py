"""Chart helpers: sorting and the citywide reference line."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from visualize import bars, ARREST_TOP_N

class VisualizeTests(unittest.TestCase):
    def test_sorted_bars_put_largest_first(self):
        out = bars('t', ['low', 'high', 'mid'], [0.1, 0.3, 0.2], sort=True)
        self.assertLess(out.index('>high<'), out.index('>mid<'))
        self.assertLess(out.index('>mid<'), out.index('>low<'))

    def test_reference_line_drawn(self):
        out = bars('t', ['a', 'b'], [0.1, 0.2], lambda v: f'{v:.1%}', reference=0.15)
        self.assertIn('stroke-dasharray', out)
        self.assertIn('Citywide 15.0%', out)
        self.assertNotIn('stroke-dasharray', bars('t', ['a'], [1]))

    def test_top_n_matches_slides(self):
        self.assertEqual(ARREST_TOP_N, 7)

if __name__ == '__main__':
    unittest.main()
