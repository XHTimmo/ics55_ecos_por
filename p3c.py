"""Reproduce the P3C fast-path experiments after optimize.py baseline."""
import argparse
from itertools import product

from dynamic_sweep import OUT, sweep
from spec_check import write_report
from optimize import VARIANTS, prepare

TRIALS = {
    'drive': dict(fast=4, stop=4, dis=4, ifast=2, idis=2),
    'hold': dict(Rhold=3, Rfast=4, Rio=4, Rifast=4),
    'boost': dict(Rhold=3, Rfast=4, fast=4, stop=2, dis=2, ifast=.5, idis=.5),
    'gain': dict(Rhold=2, Rfast=8, fast=2, stop=4, dis=4, Rio=2, ifast=3),
    'delay': dict(Rhold=3, Rfast=8, fast=4, stop=4, dis=4, Rio=4, ifast=.5, idis=2),
}
ORIGINAL = (0, 5, 6, 11, 14)
CANDIDATES = ('p3b', 'p3c', 'p3cBoost', 'p3cIO')


def matrix(names):
    # Preserve the original 25 points and add 4 slew rates at 10 other corners.
    for name in names:
        for case in range(15):
            falls = (1., 3., 6., 10., 100.) if case in ORIGINAL else (1., 3., 6., 10.)
            for fall in falls:
                yield name, case, fall, 50., 1.


def recovery_edges(path):
    # 1 us fall, 2 us plateau, 100 ns rise. Core reaches nominal at 81.1 us.
    times = []
    high = False
    with path.open() as stream:
        for line in stream:
            time, core, _, rst = map(float, line.split()[:4])
            level = rst > core/2
            if core >= .4 and level != high:
                high = level
                if time >= 81e-6:
                    times.append(round((time-81.1e-6)*1e9, 3))
    return {'recovery_edges':len(times), 'relative_to_full_core_ns':' '.join(map(str,times))}


def annotate_recovery(rows):
    for row in rows:
        path = OUT/row['variant']/'sweep_10ns'/f"{row['case']}_1.0_50.0_1.0"/'wave.dat'
        row.update(recovery_edges(path))
    write_report(OUT/'p3c_recovery.csv', rows)


def summarize(rows):
    for name in dict.fromkeys(row['variant'] for row in rows):
        group = [row for row in rows if row['variant'] == name]
        for label, subset in [('original', [r for r in group if int(r['case']) in ORIGINAL]),
                              ('additional', [r for r in group if int(r['case']) not in ORIGINAL])]:
            if subset:
                edges = sum(r['functional_status']=='PASS' for r in subset)
                passed = sum(r['overall_status']=='PASS' for r in subset)
                print(f'{name} {label}: {edges}/{len(subset)} functional, {passed}/{len(subset)} within limits')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['screen', 'compare', 'fine', 'recovery'])
    parser.add_argument('--workers', type=int, default=16)
    args = parser.parse_args()
    if args.stage == 'screen':
        for name, changes in TRIALS.items():
            VARIANTS[name] = {**VARIANTS['p3b'], **changes}
        jobs = product(TRIALS, ORIGINAL, [1., 3.], [50.], [1.])
    elif args.stage == 'compare':
        jobs = matrix(CANDIDATES)
    elif args.stage == 'recovery':
        jobs = product(CANDIDATES, [7, 8], [1.], [50.], [1.])
    else:
        jobs = product(['p3b', 'p3c', 'p3cIO'], [5, 6, 7, 14], [1., 3.], [50.], [1.])
    jobs = list(jobs)
    for name in dict.fromkeys(job[0] for job in jobs):
        prepare(name)
    step = {'fine': 20, 'recovery': 10}.get(args.stage, 100)
    rows = sweep(jobs, f'p3c_{args.stage}.csv', args.workers, step)
    if args.stage == 'recovery':
        annotate_recovery(rows)
    summarize(rows)
