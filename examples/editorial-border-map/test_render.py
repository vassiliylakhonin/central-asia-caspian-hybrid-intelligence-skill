import copy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
import render

HERE = Path(__file__).resolve().parent
CASE = HERE / 'fixtures' / 'khorgos.json'


class BorderCard(unittest.TestCase):
    def setUp(self):
        self.case = render.read_json(CASE)

    def test_render_offline_with_provenance_and_stable_bytes(self):
        with TemporaryDirectory() as work:
            first = Path(work) / "one.png"
            second = Path(work) / "two.png"
            render.render(CASE, first)
            render.render(CASE, second)
            self.assertEqual(first.read_bytes(),second.read_bytes())
            with Image.open(first) as image:
                self.assertEqual(image.size,(1080,1350))
                self.assertIn('76.4 h',image.info['Description'])
                self.assertIn('2024.pdf#page=87',image.info['Sources'])
                self.assertIn('openstreetmap.org/node/2749726033',image.info['Sources'])

    def test_published_values_and_source_discrepancy_stay_separate(self):
        values = {m['name']:m['values'] for m in self.case['markers']}
        self.assertEqual(values['Nur Zholy'],[16.5,22.0])
        self.assertEqual(values['Altynkol'],[76.9,59.9])
        self.assertIn('76.4 h',' '.join(self.case['limits']))

    def test_local_boundary_places_both_checkpoints_in_kazakhstan(self):
        geo = render.read_json(HERE / 'fixtures' / self.case['map']['features'])
        boundary = next(f['geometry']['coordinates'] for f in geo['features']
                        if f['properties']['role'] == 'boundary')
        for m in self.case['markers']:
            lon,lat = m['coordinate']
            intersections = [
                ax+(bx-ax)*(lat-ay)/(by-ay)
                for (ax,ay),(bx,by) in zip(boundary,boundary[1:])
                if ay != by and min(ay,by) <= lat <= max(ay,by)
            ]
            self.assertTrue(intersections)
            # Both sourced points are on the Kazakh (west) side of this border segment.
            self.assertLess(lon,min(intersections),m['name'])

    def test_longitude_latitude_swaps_are_rejected(self):
        changed = copy.deepcopy(self.case)
        changed['markers'][0]['coordinate'].reverse()
        with self.assertRaisesRegex(ValueError,'outside'):
            render.validate(changed)

    def test_both_endpoints_need_sources_and_year_order(self):
        changed = copy.deepcopy(self.case)
        changed['markers'][0]['sources'].pop()
        with self.assertRaisesRegex(ValueError,'sources'):
            render.validate(changed)
        changed=copy.deepcopy(self.case)
        changed['periods']=[2024,2023]
        with self.assertRaisesRegex(ValueError,'ordered'):
            render.validate(changed)

    def test_relative_asset_must_remain_in_case_folder(self):
        with self.assertRaisesRegex(ValueError,'inside'):
            render.local_asset(CASE,'../../render.py')


if __name__=='__main__':
    unittest.main()
