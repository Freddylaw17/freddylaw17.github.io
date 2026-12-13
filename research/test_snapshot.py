import csv
import io
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from snapshot import SPECS, inputs, tally


class TestTables(unittest.TestCase):
    spec = dict(id='id', field='d', areas=['A', 'B'], records=3, unassigned=1)

    def test_counts_and_privacy(self):
        raw = b'id,d,contact\n1,A,private\n2,A,private\n3,,private\n'
        table = tally(raw, self.spec).decode('utf-8-sig')
        self.assertEqual(list(csv.reader(io.StringIO(table))), [
            ['area', 'assignment', 'directory_records'],
            ['A', 'assigned', '2'], ['B', 'assigned', '0'], ['', 'unassigned', '1']])

    def test_bad_rows(self):
        for row in ('1,A', ',A', '3,X', '3,A', '3', '3,A,other'):
            with self.subTest(row=row), self.assertRaises(ValueError):
                tally(('id,d\\n1,A\\n2,B\\n' + row + '\\n').encode(), self.spec)

    def test_source_changed(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / 'sample.csv'
            p.write_text('changed', encoding='utf-8')
            with self.assertRaises(ValueError):
                inputs(p.parent, {'sha256': {p.name: '0' * 64}})

    def test_published_totals(self):
        for city, spec in SPECS.items():
            name = f"ChurchMaps-{city}-{spec['edition']}.csv"
            with Path(__file__).with_name(name).open(encoding='utf-8-sig', newline='') as f:
                rows = list(csv.DictReader(f))
            self.assertEqual([r['area'] for r in rows], spec['areas'] + [''])
            self.assertEqual(sum(int(r['directory_records']) for r in rows), spec['records'])
            self.assertEqual(int(rows[-1]['directory_records']), spec['unassigned'])
