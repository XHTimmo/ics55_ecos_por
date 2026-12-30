"""Regress P3E against the frozen P3D matrix and independent stimuli."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from itertools import product

from dual import pwl
from dynamic_sweep import MATRIX, OUT, sweep, transient
from optimize import prepare, regression
from p3d import experiment, STAGES
from spec_check import write_report


def paired(job):
    name, index, fall, skew = job
    folder = OUT/name/'paired'/f'{index}_{fall}_{skew}'
    folder.mkdir(parents=True, exist_ok=True)
    c, io = MATRIX[index][2:4]
    a, b = 45 + max(0, -skew), 45 + max(0, skew)
    full = max(a,b) + fall + 2.1
    end = full + 30

    def stimulus(start, high, low):
        return pwl([(0,0),(1,0),(11,high),(start,high),(start+fall,low),
                    (start+fall+2,low),(start+fall+2.1,high),(end,high)])

    wave = transient(folder,name,index,stimulus(a,c,.45),stimulus(b,io,1.2),end,50,50)
    edges = []
    levels = True
    last = 0
    with wave.open() as stream:
        for line in stream:
            t, core, supply, rst = map(float, line.split()[:4])
            last = t*1e6
            if core >= .4 and (rst > core/2) != bool(len(edges)%2):
                edges.append(last)
            if 44 < last < 45 or end-1 < last:
                levels &= rst >= .9*core
            if 45+fall+1 < last < full-.1:
                levels &= rst <= .1*core
    passed = (last >= end-.001 and levels and len(edges)==3 and 1<edges[0]<44
              and 45 <= edges[1] <= 45+fall+1 and full+5 <= edges[2] < end-1)
    return dict(variant=name,case=index,fall_us=fall,io_minus_core_us=skew,
                edges=len(edges),release_us=round(edges[2]-full,6) if len(edges)==3 else '',
                overall_status='PASS' if passed else 'FAIL')


def startup(job):
    name, index, first = job
    folder = OUT/name/'startup'/f'{index}_{first}_100'
    folder.mkdir(parents=True, exist_ok=True)
    c, io = MATRIX[index][2:4]

    def ramp(high, rail):
        start, duration = (1,10) if first==rail else (20,100)
        return f'0 0 {start}u 0 {start+duration}u {high} 145u {high}'

    path = transient(folder,name,index,ramp(c,'c'),ramp(io,'io'),145,50,100)
    return startup_result(path, name, index, first)


def startup_result(path, name, index, first):
    edges = []
    levels = True
    last = 0
    with path.open() as stream:
        for line in stream:
            t, core, io, rst = map(float, line.split()[:4])
            last = t*1e6
            if core >= .4 and (rst > core/2) != bool(len(edges)%2):
                edges.append((last,core,io))
            if last > 144:
                levels &= rst >= .9*core
    ok = (last >= 144.999 and levels and len(edges)==1 and edges[0][1]>=.9 and edges[0][2]>=2.6)
    time, c, io = edges[0] if edges else ('','','')
    return dict(variant=name,case=index,first=first,edges=len(edges),release_us=time,
                core_V=c,io_V=io,overall_status='PASS' if ok else 'FAIL')


def pvt_ok(rows):
    return (len(rows)==22 and all(r['overall_status']=='PASS' for r in rows)
            and float(rows[0]['core_uA'])+float(rows[0]['io_uA']) <= 4.)


def run(stage, name, workers):
    prepare(name)
    filename = f'{name}_{stage}.csv'
    if stage == 'startup':
        with ThreadPoolExecutor(workers) as pool:
            return write_report(OUT/filename, pool.map(startup, product([name],range(15),['c','io'])))
    if stage == 'paired':
        jobs = product([name],[0,5,6,7,8,11,14],[1.,6.],[-.5,0.,.5])
        with ThreadPoolExecutor(workers) as pool:
            return write_report(OUT/filename, pool.map(paired, jobs))
    if stage == 'pvt':
        regression(name)
        with (OUT/name/'checked.csv').open() as stream:
            return pvt_ok(list(csv.DictReader(stream)))
    if stage in STAGES:
        jobs, step, hold = experiment(stage,[name])
    else:
        cases, falls, loads = {
            'holdout': (range(15), [2.,4.,8.], [50.]),
            'rails': (range(22,26), [1.,2.,6.,10.], [50.]),
            'load': ([0,5,7,8,11,14], [1.,6.], [10.,100.]),
        }[stage]
        jobs = product([name], cases, falls, loads, [1.])
        step, hold = 50, 2
    rows = sweep(jobs, filename, workers, step, hold_us=hold, recovery=True)
    count = sum(r['threshold_and_recovery_status']=='PASS' for r in rows)
    print(f'{name} {stage} including recovery: {count}/{len(rows)}')
    return count == len(rows)


if __name__ == '__main__':
    stages = ('pvt', *STAGES, 'holdout', 'rails', 'load', 'paired', 'startup')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=(*stages,'all'))
    p.add_argument('--workers', type=int, default=16)
    p.add_argument('--r5', action='store_true')
    args = p.parse_args()
    name = 'p3dR5' if args.r5 else 'p3e'
    results = [run(stage,name,args.workers) for stage in (stages if args.stage=='all' else [args.stage])]
    raise SystemExit(not all(results))
