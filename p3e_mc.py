"""Independent local mismatch check of the P3E detector using existing P2 models."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor

from dynamic_sweep import OUT
from views import cells_from, flatten


def detector(text):
    body = text.split('.ends por_mom_scaled\n', 1)[1]
    cells = cells_from(body.replace('por_mom_scaled', 'mom_3t'))
    return flatten(cells, 'rc_detect')


def run(name, first, count, workers):
    import mismatch as mc
    folder = OUT/name
    mc.DEVICES = detector((folder/'build/p2rc/sim.sp').read_text())
    mc.OUT = folder/f'mc_{first}'
    mc.prepare()
    cases = [('nom', 0)]+[('all', seed) for seed in range(first, first+count)]
    with ThreadPoolExecutor(workers) as pool:
        rows = list(pool.map(mc.simulate, cases))
    if rows[1] != mc.simulate(cases[1]):
        raise ValueError('Seed replay failed')
    with (mc.OUT/'samples.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['mode', 'seed', 'status', *mc.FIELDS])
        writer.writerows(rows)
    print(rows[0], sum(row[2]=='PASS' for row in rows[1:]), '/', count)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', choices=['p3e','p3cIO','p3dR5'], default='p3e')
    p.add_argument('--first', type=int, default=1001)
    p.add_argument('--count', type=int, default=100)
    p.add_argument('--workers', type=int, default=16)
    args = p.parse_args()
    run(args.name, args.first, args.count, args.workers)
