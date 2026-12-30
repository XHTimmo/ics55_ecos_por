import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import optimize
from p3c import matrix, ORIGINAL, recovery_edges
from probe import crossing, measure, NODES
from spec_check import check


class P3Tests(unittest.TestCase):
    def test_archive(self):
        with (optimize.ROOT/'reports/pvt.csv').open() as stream:
            rows = list(map(check,csv.DictReader(stream)))
        self.assertEqual(len(rows),22)
        self.assertTrue(all(r['functional_status']=='PASS' for r in rows))
        self.assertEqual([i for i,r in enumerate(rows) if r['overall_status']=='FAIL'],[2,3,5,12,14])

    def test_limits(self):
        row = dict(status='PASS',core_assert_V=.8,io_assert_V=2.6)
        self.assertEqual(check(row)['overall_status'],'PASS')
        for change in [dict(core_assert_V=.79999),dict(io_assert_V=''),dict(status='edges')]:
            self.assertEqual(check({**row,**change})['overall_status'],'FAIL')

    def test_moving_threshold(self):
        hit = crossing([[0,1.2,.8],[3,1.,.1]],2,1)
        self.assertAlmostEqual(hit[0],1.)
        self.assertIsNone(crossing([[0,1.,1.],[1,1.,.7]],2,1))

    def test_missing_io_reset(self):
        with TemporaryDirectory() as directory:
            wave = Path(directory)/'wave.dat'
            for missing in [False,True]:
                with wave.open('w') as f:
                    for t in range(122):
                        low = (not missing and 49<=t<55) or 87<=t<95
                        rst = 1.2 if t>=20 and not low else 0.
                        print(t*1e-6,1.2,3.3,rst,*([0.]*(len(NODES)-3)),file=f)
                row = measure(wave,(45,83),6,121)
                self.assertEqual(row['status'],'FAIL' if missing else 'PASS')
                self.assertEqual(row['io_assert_V']=='' ,missing)
            with self.assertRaises(ValueError):
                measure(wave,(45,83),6,125)

    def test_timer_recovery(self):
        with TemporaryDirectory() as directory:
            wave = Path(directory)/'wave.dat'
            for release, expected in [(91.2, 'FAIL'), (96.2, 'PASS')]:
                with wave.open('w') as f:
                    for tick in range(1211):
                        t = tick/10
                        low = (49 <= t < 59) or (87 <= t < release)
                        rst = 1.2 if t >= 20 and not low else 0.
                        values = [1.2, 3.3, rst] + [0.]*(len(NODES)-3)
                        values[NODES.index('xp.timer')] = .67 if t == 91 else 0.
                        print(t*1e-6, *values, file=f)
                row = measure(wave, (45,83), 6, 121, recovery=True)
                self.assertEqual(row['status'], 'PASS')
                self.assertEqual(row['recovery_status'], expected)
                self.assertEqual(row['core_timer_V'], .67)
                self.assertAlmostEqual(row['core_release_us'], release-91.1)
                self.assertEqual(row['io_edges'], 2)

    def test_timer_shunt(self):
        with TemporaryDirectory() as directory, patch.object(optimize,'OUT',Path(directory)):
            folder = optimize.prepare('base')/'build/p2rc'
            path = folder/'sim.sp'
            path.write_text(optimize.CLEAR+'\n')
            text = optimize.netlist({}, 'p3dR5')
            self.assertIn(optimize.CLEAR, text)
            self.assertIn('Xforce timer core_bad g g nmod3p3_lp', text)
            self.assertIn('Xcp core_bad core_ok io io', text)
            self.assertEqual(optimize.netlist({}), path.read_text())
            path.write_text('')
            with self.assertRaises(ValueError):
                optimize.netlist({}, 'p3dR5')

    def test_recovery_glitch(self):
        with TemporaryDirectory() as directory:
            wave = Path(directory)/'wave.dat'
            wave.write_text('80e-6 0.45 3.3 0\n81.099e-6 1.2 3.3 1.2\n'
                            '81.12e-6 1.2 3.3 0\n82e-6 1.2 3.3 1.2\n')
            self.assertEqual(recovery_edges(wave),
                             {'recovery_edges':3,'relative_to_full_core_ns':'-1.0 20.0 900.0'})

    def test_expanded_matrix(self):
        jobs = list(matrix(['p3c']))
        self.assertEqual(len(jobs),65)
        self.assertEqual(len(set(jobs)),65)
        self.assertEqual(sum(job[1] in ORIGINAL for job in jobs),25)
        self.assertEqual({job[1] for job in jobs if job[2]==1.},set(range(15)))

    def test_width_and_fractional_resistor(self):
        with TemporaryDirectory() as directory, patch.object(optimize,'OUT',Path(directory)):
            folder = optimize.prepare('base')/'build/p2rc'
            (folder/'sim.sp').write_text('XRlead_0 io lead g res l=190.595u\n'
                                         'Xfast fast c hold hold pm w=4u l=0.12u\n')
            lines = optimize.netlist({'Rlead':1.75,'fast':3}).splitlines()
            self.assertEqual(len(lines),3)
            self.assertTrue(all('l=166.770u' in line for line in lines[:2]))
            self.assertIn('w=12.000u l=0.12u',lines[2])

    def test_series_chain(self):
        with TemporaryDirectory() as directory, patch.object(optimize,'OUT',Path(directory)):
            folder = optimize.prepare('base')/'build/p2rc'
            (folder/'sim.sp').write_text('XRio_0 io ihold g res l=168.170u\nXCi_0 lead si g mom lf=19.000u\n')
            lines = optimize.netlist({'Rio':3,'Ci':.81}).splitlines()
            pins = [line.split()[1:3] for line in lines[:-1]]
            self.assertEqual(len(pins),3)
            self.assertEqual([pins[0][0],pins[-1][1]],['io','ihold'])
            self.assertTrue(all(a[1]==b[0] for a,b in zip(pins,pins[1:])))
            self.assertIn('lf=15.390u',lines[-1])
            with self.assertRaises(ValueError):
                optimize.netlist({'missing':.9})
