"""Chart helpers: sorting and the citywide reference line."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from visualize import bars, diverging, lines, ARREST_TOP_N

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

    def test_lines_axis_format_and_fixed_top(self):
        out = lines('t', [2020, 2021], [('A', '#000', {2020: 0.1, 2021: 0.19})],
                    fmt=lambda v: f'{v:.0%}', top=0.2)
        for tick in ('>0%<', '>5%<', '>10%<', '>15%<', '>20%<'):
            self.assertIn(tick, out)
        self.assertIn('>1.0k<', lines('t', [2020], [('A', '#000', {2020: 4000})]))

    def test_diverging_custom_label(self):
        row = {'community_name': 'AUSTIN', 'rise': 5, 'rise_share': 0.5, 'fall': -2, 'fall_share': 0.2}
        self.assertIn('>Austin<', diverging('t', [row], label='community_name'))

if __name__ == '__main__':
    unittest.main()
