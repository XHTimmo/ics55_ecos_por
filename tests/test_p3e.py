import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from p3e import transform
from p3e_check import pvt_ok, startup_result
from spec_check import check


REPORTS = Path(__file__).resolve().parents[1]/'reports/p3e'


def report(name):
    with (REPORTS/f'{name}.csv').open() as stream:
        return list(csv.DictReader(stream))


class CandidateTests(unittest.TestCase):
    def test_legacy_and_current(self):
        rows = report('pvt')
        self.assertTrue(pvt_ok(rows))
        rows[0]['core_uA'] = '1.0'
        self.assertFalse(pvt_ok(rows))

    def test_dynamic_reports(self):
        for name, count in [('compare',65),('holdout',45),('depth',24),('load',24),
                            ('rails',16),('short0.25',6),('short0.5',6),('fine',3)]:
            with self.subTest(name=name):
                rows = report(name)
                self.assertEqual(len(rows),count)
                self.assertEqual(len({(r['case'],r['fall_us'],r['depth'],r['load_fF']) for r in rows}),count)
                for row in rows:
                    self.assertEqual(check(row)['overall_status'],'PASS')
                    for rail in ('core','io'):
                        self.assertEqual(int(row[rail+'_edges']),2)
                        self.assertGreaterEqual(float(row[rail+'_release_us']),5.)
                    self.assertEqual(row['threshold_and_recovery_status'],'PASS')

    def test_startup_rejects_low_io_glitch(self):
        with TemporaryDirectory() as temp:
            wave = Path(temp)/'wave.dat'
            wave.write_text('30e-6 1.2 1.0 1.2\n31e-6 1.2 1.1 0\n145e-6 1.2 3.3 1.2\n')
            result = startup_result(wave, 'p3e', 0, 'c')
            self.assertEqual(result['overall_status'],'FAIL')
            self.assertEqual(result['edges'],3)

    def test_paired_and_startup_reports(self):
        for name, count, edges in [('paired',42,3),('startup',30,1)]:
            rows = report(name)
            self.assertEqual(len(rows),count)
            for r in rows:
                self.assertEqual(int(r['edges']),edges)
                self.assertEqual(r['overall_status'],'PASS')
                if name == 'paired':
                    self.assertGreaterEqual(float(r['release_us']),5.)

    def test_incomplete_netlist(self):
        with self.assertRaises(ValueError):
            transform('.subckt rc_detect c io g cg ig\n.ends rc_detect\n')
