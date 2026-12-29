import hashlib
import unittest
import zipfile
import xml.etree.ElementTree as ET

import run


class Portfolio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = run.load()

    def test_source(self):
        self.assertEqual(hashlib.sha256(run.DATA.read_bytes()).hexdigest(),
                         'a0f0ab49d6326671d6cd83be5c88dcf18007025fe9a53ecd699119c871176ca1')

    def test_parser(self):
        self.assertEqual(run.integer('5e+05'), 500000)
        for v in ['1.1', 'NaN', 'Infinity']:
            with self.assertRaises(ValueError):
                run.integer(v)

    def test_controls(self):
        self.assertEqual(self.db.execute(
            'SELECT count(distinct ID),sum(outcome),sum(line) FROM audit'
        ).fetchone(), (30000, 6636, 5024529680))

    def test_scenarios(self):
        for k, expected in [('baseline', (9506, 1269, 101853500)),
                            ('screened', (7928, 871, 90464000))]:
            self.assertEqual(self.db.execute(
                f'SELECT count(*),sum(outcome),sum({k}) FROM audit WHERE {k}>0'
            ).fetchone(), expected)

    def test_boundaries(self):
        with self.db:
            for bill, pct in [(-1,0),(0,0),(30000,0),(30001,5),(60000,5),
                              (60001,10),(100000,10),(100001,0)]:
                self.db.execute('UPDATE cards SET PAY_0=0,LIMIT_BAL=100000,BILL_AMT1=? WHERE ID=1', (bill,))
                self.assertEqual(self.db.execute('SELECT pct FROM strategy WHERE ID=1').fetchone()[0], pct)
            self.db.rollback()

    def test_outcome_independence(self):
        query = 'SELECT ID,baseline,screened FROM exposure ORDER BY ID'
        before = self.db.execute(query).fetchall()
        with self.db:
            self.db.execute('UPDATE cards SET outcome=1-outcome')
            self.assertEqual(before, self.db.execute(query).fetchall())
            self.db.rollback()

    def test_invalid_data(self):
        for change in ['ID=2','LIMIT_BAL=0','outcome=2','PAY_0=NULL']:
            with self.assertRaises(run.sqlite3.IntegrityError):
                self.db.execute('UPDATE cards SET '+change+' WHERE ID=1')
            self.db.rollback()

    def test_workbook(self):
        with zipfile.ZipFile(run.OUT / 'review.xlsx') as z:
            self.assertIsNone(z.testzip())
            sheet = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
            cells = {c.get('r'): c for c in sheet.iterfind('.//{*}c')}
            self.assertFalse(any(c.get('t') == 'e' for c in cells.values()))
            for key, expected in dict(B6=9506,C7=871,F6=101853500,F7=90464000,F8=11389500).items():
                self.assertIsNotNone(cells[key].find('{*}f'))
                self.assertEqual(float(cells[key].findtext('{*}v')), expected)
