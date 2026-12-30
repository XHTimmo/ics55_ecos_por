"""P3D paired brownouts, timer residuals and recovery-delay checks."""
import argparse
from itertools import product

from dynamic_sweep import sweep
from optimize import prepare
from p3c import matrix

CANDIDATES = ('p3cIO', 'p3dAux', 'p3dPar1', 'p3dPar05')
STRESS = (0, 5, 6, 7, 8, 14)
STAGES = ('compare', 'fine', 'short0.5', 'short0.25', 'depth')


def experiment(stage, names):
    if stage == 'compare':
        return matrix(names), 100, 2
    if stage == 'fine':
        return product(names, [6, 7, 8], [1.], [50.], [1.]), 10, 2
    if stage == 'depth':
        return product(names, STRESS, [1., 3.], [50.], [.65, .85]), 50, 2
    if stage in STAGES and stage.startswith('short'):
        return product(names, STRESS, [1.], [50.], [1.]), 50, float(stage[5:])
    raise ValueError(stage)


def summarize(rows):
    for name in dict.fromkeys(r['variant'] for r in rows):
        group = [r for r in rows if r['variant'] == name]
        print(name, len(group), 'cases', end='')
        for key in ('functional_status', 'recovery_status', 'threshold_and_recovery_status'):
            print(f", {key} {sum(r[key]=='PASS' for r in group)}", end='')
        print()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=STAGES)
    parser.add_argument('--workers', type=int, default=16)
    parser.add_argument('--r5', action='store_true', help='Run the additional Rifast trial separately')
    args = parser.parse_args()
    names = ('p3dR5',) if args.r5 else CANDIDATES
    if args.stage == 'depth' and not args.r5:
        names = names[:3]
    for name in names:
        prepare(name)
    jobs, step, hold = experiment(args.stage, names)
    prefix = 'p3d_r5_' if args.r5 else 'p3d_'
    rows = sweep(jobs, prefix+args.stage+'.csv', args.workers, step, hold_us=hold, recovery=True)
    summarize(rows)
