"""Check P3E engineering evidence independently of the frozen P2 release."""
import argparse
import csv
import json
import math
from itertools import product
from xml.etree import ElementTree

from ip_flow import WORK
from p3e_check import pvt_ok
from probe import measure
from spec_check import check
from verify import ROOT
from views import TOP, cells_from, flatten
from wave import CORNERS


def require(value, message):
    if not value:
        raise ValueError(message)


def table(path, count):
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows)==count, f'{path}: expected {count} records')
    return rows


def status(variant='p3e'):
    work = WORK.parent/f'ip_{variant}'
    reports = ROOT/'reports'/variant
    devices, nets, height = {'p3e':(331,267,288), 'p3dR5':(313,270,264)}[variant]
    build = work/'build'
    phys = build/'physical'
    issues = []
    pins = json.loads((phys/'ports.json').read_text())
    require(set(pins)=={'c','io','g','rst'}, 'P3E pins')
    lef = (phys/(TOP+'.lef')).read_text()
    lib = (phys/(TOP+'.lib')).read_text()
    require(f'SIZE 368 BY {height}' in lef and f'area : {368*height};' in lib, 'Macro boundary')
    for pin, coords in pins.items():
        require(f'PIN {pin}\n' in lef and f'pin ({pin})' in lib, pin)
        require('RECT '+' '.join(f'{v/1000:.3f}' for v in coords)+' ;' in lef, pin)
    cells = cells_from((work/'candidate.sp').read_text())
    actual = cells_from((phys/'core.spice').read_text())
    require(actual[TOP][0]==['c','io','g','rst'] and flatten(cells)==flatten(actual), 'Flat SPICE mismatch')
    require(len(flatten(actual))==devices, 'Unexpected device count')
    for rule, count in [('drc',629), ('ant',28)]:
        require(not ElementTree.parse(phys/(rule+'.lyrdb')).findall('.//item'), rule)
        require(f'{count} rules executed, 0 failed' in (phys/(rule+'.log')).read_text(),rule)
    require('Congratulations! Netlists match' in (phys/'lvs.log').read_text(), 'LVS')
    erc = len(ElementTree.parse(phys/'lvs.erc.lyrdb').findall('.//item'))
    if erc:
        issues.append(f'ERC: {erc} unresolved markers')
    for filename, suffix in [('connectivity.csv',''), ('reduced.csv','.reduced')]:
        rows = table(phys/filename,5)
        require({r['corner'] for r in rows}=={c+suffix for c in CORNERS},filename)
        require(all(int(r['devices'])==devices and int(r['nets'])==nets and
                    int(r['wire_R'])>0 and int(r['wire_C'])>0 for r in rows),filename)
    trajectories = table(phys/'summary_core.csv',18)
    require({(r['netlist'],r['order']) for r in trajectories}==
            set(product(['core',*CORNERS],['both','io','core'])), 'Trajectory coverage')
    for r in trajectories:
        name = r['netlist']+'_'+r['order']
        require(r['status']=='PASS' and 0<float(r['current_uA'])<=4, name)
        with (phys/'runs'/name/'events.csv').open() as stream:
            events = list(csv.reader(stream))
        require(len(events)==5 and all(float(a[0])<float(b[0]) for a,b in zip(events,events[1:])), name)
        for j,k,key in [(0,0,'release_us'),(1,2,'io_drop_V'),(3,1,'core_drop_V')]:
            require(abs(float(events[j][k])-float(r[key]))<1e-6, name)
    timing = table(build/'timing.csv',16)
    require(len({r['corner'] for r in timing})==16 and all(math.isfinite(float(r[k])) and float(r[k])>=0
            for r in timing for k in ('hold_ns','setup_ns')), 'STA')
    require(pvt_ok(table(reports/'pvt.csv',22)), 'Schematic PVT')
    for test,count in [('compare',65),('holdout',45),('depth',24),('load',24),('fine',3),
                       ('short0.25',6),('short0.5',6),('rails',16)]:
        rows = table(reports/(test+'.csv'),count)
        require(all(r['variant']==variant for r in rows),test)
        ok = sum(check(r)['overall_status']=='PASS' and r['recovery_status']=='PASS' and
                 min(float(r[k+'_release_us']) for k in ('core','io'))>=5 for r in rows)
        if ok<count:
            issues.append(f'Schematic {test}: {ok}/{count} pass thresholds and recovery')
    for test,count in [('paired',42),('startup',30)]:
        rows=table(reports/(test+'.csv'),count)
        require(all(r['variant']==variant for r in rows),test)
        ok=sum(r['overall_status']=='PASS' for r in rows)
        if ok<count:
            issues.append(f'{test}: {ok}/{count} passed')
    post = table(phys/'post.csv',20)
    require({(r['corner'],int(r['fall_us'])) for r in post}==set(product(CORNERS,[1,3,6,10])), 'PEX coverage')
    for row in post:
        fall=int(row['fall_us'])
        path = phys/'dynamic'/f"{row['corner']}_{fall}"/'wave.dat'
        actual = check(measure(path,(45,77+fall),fall,109+2*fall,recovery=True))
        require(all(str(v)==row[k] for k,v in actual.items()),str(path))
    recovered = sum(r['recovery_status']=='PASS' for r in post)
    passed = sum(check(r)['overall_status']=='PASS' and r['recovery_status']=='PASS' for r in post)
    if passed<20:
        issues.append(f'PEX TT: {passed}/20 meet thresholds and recovery')
    detector = table(reports/'detector.csv',101)
    mc = table(reports/'mc_replay.csv',101)
    for rows in (detector,mc):
        require([int(r['seed']) for r in rows]==[0,*range(1001,1101)], 'Mismatch seed coverage')
    if any(r['status']!='PASS' for r in detector):
        issues.append('Standalone detector: invalid edge sequences or thresholds')
    require(mc[0]['combined_status']=='PASS','Nominal replay')
    matched = sum(r['combined_status']=='PASS' and check(r)['overall_status']=='PASS' for r in mc[1:])
    if matched<100:
        issues.append(f'Mismatch replay: {matched}/100 pass startup, thresholds and recovery')
    for filename, key in [('detector_2001.csv','status'),('mc_replay_2001.csv','combined_status')]:
        batch=table(reports/filename,101)
        require([int(r['seed']) for r in batch]==[0,*range(2001,2101)],filename)
        ok=sum(r[key]=='PASS' for r in batch[1:])
        if ok<100:
            issues.append(f'{filename}: {ok}/100 passed')
        if key=='combined_status':
            holdout=ok
    return dict(candidate=variant,classification='engineering preview',devices=devices,erc=erc,
                pex_recovery_pass=recovered,pex_combined_pass=passed,mc_pass=matched,mc_holdout_pass=holdout,
                blockers=issues,foundry_signoff=False)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--signoff',action='store_true')
    parser.add_argument('--r5',action='store_true')
    args=parser.parse_args()
    result=status('p3dR5' if args.r5 else 'p3e')
    print(json.dumps(result,indent=2))
    if args.signoff and result['blockers']:
        raise SystemExit('BLOCKED: engineering preview only. See docs/ip.md')
