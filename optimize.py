"""Rebuild P2 in isolation, screen geometry changes, then run original regressions."""
import argparse
import csv
import shutil
import subprocess
import sys
from itertools import product
from math import ceil
from dynamic_sweep import OUT, sweep
from verify import ROOT
from spec_check import check, write_report

# Scale drawn lengths on a 5 nm grid. These trials are schematic-only.
VARIANTS = {'base':{}, **{key:{key:.8} for key in ('Ci','Cc','Rlead','Rhold','Rio')},
            'both90':{'Ci':.9,'Cc':.9}, 'both80':{'Ci':.8,'Cc':.8},
            'p3a':{'Ci':.81,'Cc':.70,'Rpull':.65,'Rlead':2}}
VARIANTS['p3b'] = {**VARIANTS['p3a'],'Rio':3,'Rifast':3,'Cio':2}
VARIANTS['p3c'] = {**VARIANTS['p3b'],'Rpull':.55,'Rlead':1.75,'Ci':.73,'Cc':.68}
VARIANTS['p3cIO'] = {**VARIANTS['p3c'],'Rifast':4}
VARIANTS['p3cBoost'] = {**VARIANTS['p3c'],'Rfast':4,'Rhold':3,'fast':3,'stop':3,'dis':2}


CLEAR = 'Xclear timer inhibit g g nm1p2_svt_lp w=3u l=0.12u nf=1 mr=1'
# Keep the SVT clear path. The IO-powered inverter drives an OD33 shunt
# even when Core is too low for the original inhibit signal to clear timer.
CLEAR_OPTIONS = {
    'p3dAux': '\n'.join([CLEAR,
        'Xcp core_bad core_ok io io pmod3p3_lp w=0.5u l=0.5u nf=1 mr=1',
        'Xcn core_bad core_ok g g nmod3p3_lp w=0.5u l=0.5u nf=1 mr=1',
        'Xforce timer core_bad g g nmod3p3_lp w=0.5u l=0.5u nf=1 mr=1']),
}
for width in ('0.5', '1'):
    CLEAR_OPTIONS['p3dPar'+width.replace('.', '')] = (
        CLEAR + f'\nXassist timer inhibit g g nm1p2_lvt_lp w={width}u l=0.3u nf=1 mr=1')
for option in CLEAR_OPTIONS:
    VARIANTS[option] = VARIANTS['p3cIO'].copy()
VARIANTS['p3dAux']['Cc'] = .62
CLEAR_OPTIONS['p3dR5'] = CLEAR_OPTIONS['p3dAux']
VARIANTS['p3dR5'] = {**VARIANTS['p3dAux'], 'Rifast':5}
CLEAR_OPTIONS['p3e'] = CLEAR_OPTIONS['p3dAux']
VARIANTS['p3e'] = {'Cc':.53, 'Rlead':.01}


def netlist(scales, name=None):
    lines = (OUT/'base/build/p2rc/sim.sp').read_text().splitlines()
    changed = set()
    for i,line in enumerate(lines):
        parts = line.split()
        if not parts or not parts[0].startswith('X'):
            continue
        key = parts[0][1:].split('_')[0]
        if key not in scales:
            continue
        if key in ('fast','stop','dis','ifast','idis'):
            param = 'w='
        else:
            param = 'lf=' if key.startswith('C') else 'l='
        j = next(j for j,w in enumerate(parts) if w.startswith(param))
        length = round(float(parts[j][len(param):-1])*scales[key]*200)/200
        if length > 200 and key.startswith('R'):
            # Segment each original resistor at the same 5 nm grid as map_rc.
            count = ceil(length/200)
            parts[j] = f'l={round(length/count*200)/200:.3f}u'
            chain = []
            start, end = parts[1:3]
            for k in range(count):
                dest = end if k==count-1 else f'{parts[0]}_mid{k}'
                chain.append(' '.join([f'{parts[0]}_s{k}',start,dest,*parts[3:]]))
                start = dest
            lines[i] = '\n'.join(chain)
            changed.add(key)
            continue
        if not .45 <= length <= 200:
            raise ValueError(key)
        parts[j] = f'{param}{length:.3f}u'
        changed.add(key)
        lines[i] = ' '.join(parts)
    if name in CLEAR_OPTIONS:
        if lines.count(CLEAR) != 1:
            raise ValueError('Expected one P3C timer clear transistor')
        lines[lines.index(CLEAR)] = CLEAR_OPTIONS[name]
    if changed != set(scales):
        raise ValueError(scales)
    text = '\n'.join(lines)+'\n'
    if name == 'p3e':
        from p3e import transform
        return transform(text)
    return text


def prepare(name):
    if name not in VARIANTS:
        raise ValueError(f'Unknown variant {name}')
    folder = OUT/name
    out = folder/'build/p2rc'
    out.mkdir(parents=True,exist_ok=True)
    if name!='base':
        (out/'sim.sp').write_text(netlist(VARIANTS[name], name))
    return folder


def regression(name):
    folder = prepare(name)
    for file in ('map_rc.py','views.py','pvt.py','rc_test.py','dual.py','verify.py'):
        shutil.copyfile(ROOT/file,folder/file)
    if not (folder/'analog').exists():
        (folder/'analog').symlink_to(ROOT/'analog',target_is_directory=True)
    path = folder/'build/p2rc/transient.csv'
    path.unlink(missing_ok=True)
    with (folder/'run.log').open('w') as log:
        def run(*args):
            return subprocess.run([sys.executable,*args],cwd=folder,stdout=log,stderr=subprocess.STDOUT)
        if name=='base':
            run('map_rc.py').check_returncode()
            result = run('pvt.py')
        else:
            result = run('-c',"from rc_test import cases,regression; from verify import BUILD; "
                         "raise SystemExit(not regression(cases(),BUILD/'p2rc','p2'))")
    if not path.exists():
        result.check_returncode()
    if name=='base' and path.read_bytes() != (ROOT/'reports/pvt.csv').read_bytes():
        raise ValueError('P2 differs from archived report, inspect '+str(path))
    with path.open() as f:
        rows = list(map(check,csv.DictReader(f)))
    if len(rows) != 22:
        raise ValueError(f'Incomplete regression in {path}')
    passed = write_report(folder/'checked.csv',rows)
    result.check_returncode()
    return passed


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['baseline','screen','validate'])
    p.add_argument('variants',nargs='*')
    p.add_argument('--workers',type=int,default=16)
    args = p.parse_args()
    if args.action=='baseline':
        regression('base')
    elif args.action=='screen':
        names = list(dict.fromkeys(args.variants)) or ['base','Ci','Cc','Rlead','Rhold','Rio','both90','both80']
        for name in names:
            prepare(name)
        jobs = product(names,[0,2,3,5,6,9,12,14],[6.],[50.],[1.])
        sweep(jobs,'screen.csv',args.workers)
    else:
        if not args.variants:
            p.error('Specify candidates to validate')
        results = [regression(name) for name in args.variants]
        raise SystemExit(not all(results))
