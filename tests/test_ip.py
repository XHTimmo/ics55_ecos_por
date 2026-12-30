import csv
import json
import unittest
from pathlib import Path
from itertools import product
from tempfile import TemporaryDirectory
from unittest.mock import patch

import ip_package
from ip_post import probes
from spec_check import check
from wave import CORNERS


class PreviewTests(unittest.TestCase):
    def test_frozen_post_results(self):
        root = Path(__file__).resolve().parents[1]/'reports/ip'
        with (root/'post.csv').open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),20)
        self.assertEqual({(r['corner'],int(r['fall_us'])) for r in rows},
                         set(product(CORNERS,[1,3,6,10])))
        result = json.loads((root/'status.json').read_text())
        passed = [r for r in rows if check(r)['overall_status']=='PASS' and r['recovery_status']=='PASS']
        self.assertEqual(len(passed),result['pex_combined_pass'])
        if len(passed)<len(rows):
            self.assertTrue(result['blockers'])
            self.assertFalse(result['foundry_signoff'])

    def test_versioned_evidence(self):
        reports = Path(__file__).resolve().parents[1]/'reports'
        for variant, physical in [('p3e','ip'), ('p3dR5','ip_r5')]:
            status = json.loads((reports/physical/'status.json').read_text())
            self.assertEqual(status['candidate'],variant)
            for key, start in [('mc_pass',1001),('mc_holdout_pass',2001)]:
                file = 'mc_replay.csv' if start==1001 else 'mc_replay_2001.csv'
                with (reports/variant/file).open() as f:
                    batch = list(csv.DictReader(f))
                self.assertEqual([int(r['seed']) for r in batch],[0,*range(start,start+100)])
                self.assertEqual(sum(r['combined_status']=='PASS' for r in batch[1:]), status[key])
            with (reports/physical/'post.csv').open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows),20)
            self.assertEqual(sum(r['recovery_status']=='PASS' for r in rows),status['pex_recovery_pass'])
            self.assertEqual(sum(check(r)['overall_status']=='PASS' and r['recovery_status']=='PASS'
                                 for r in rows),status['pex_combined_pass'])

    def test_probes_follow_terminals(self):
        names = 'Xc Xi Xgood_Xn Xclear Xstop Xidis Xdet_Xcore_Xa Xdet_Xio_Xa Xdet_Xcore_Xb Xdet_Xio_Xb'
        text = '\n'.join(f'{name} d{j} g{j} s b model' for j,name in enumerate(names.split()))
        signals = probes(text).split()
        self.assertEqual(signals[:7],['v(c)','v(io)','v(rst)','v(xp.g0)','v(xp.g1)','v(xp.d2)','v(xp.g3)'])
        self.assertEqual(signals[9],'v(xp.d3)')
        with self.assertRaises(KeyError):
            probes(text.replace('Xclear','Xother'))

    def test_manifest_roundtrip_and_corruption(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(ip_package,'DIST',root):
                path = ip_package.archive('source',{'note.txt':b'check'})
                target = ip_package.unpack(path,root/'one','source')
                self.assertEqual((target/'note.txt').read_bytes(),b'check')
                path.write_bytes(path.read_bytes()+b'bad')
                with self.assertRaises(ValueError):
                    ip_package.unpack(path,root/'two','source')
