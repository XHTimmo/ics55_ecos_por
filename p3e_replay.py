"""Replay the mismatched detector in its full nominal output path, core-first."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import repeat

from dynamic_sweep import OUT, transient
from probe import measure
from spec_check import check, write_report


def replay(root, seed):
    source = root/('nom_0' if seed == 0 else f'all_{seed}')/'mc.cir'
    dut = source.read_text().split('.subckt dut c io g cg ig\n')[1].split('.ends dut')[0]
    variant = root.parent.name
    name = f'{variant}mc{seed}'
    folder = OUT/name/'build/p2rc'
    folder.mkdir(parents=True, exist_ok=True)
    nominal = (root.parent/'build/p2rc/sim.sp').read_text()
    detector = next(line for line in nominal.splitlines() if line.startswith('.subckt rc_detect '))
    top = nominal[nominal.index('.subckt ics55_por_rc'):]
    # The private mismatch library already includes por_mom_scaled.
    (folder/'sim.sp').write_text(f".include '{root/'local.sp'}'\n"
        f'{detector}\n'+dut+'.ends rc_detect\n'+top)
    wave = transient(folder, name, 0,
        '0 0 1u 0 11u 1.2 171u 1.2 177u .45 179u .45 179.1u 1.2 209u 1.2',
        '0 0 15u 0 115u 3.3 133u 3.3 139u 1.2 141u 1.2 141.1u 3.3 209u 3.3',
        209, 50, 100)
    result = measure(wave, (133,171), 6, 209, recovery=True)
    with wave.open() as stream:
        first = next((float(t)*1e6 for t,c,_,rst,*rest in map(str.split, stream)
                      if float(c)>=.4 and float(rst)>float(c)/2), None)
    valid = first is not None and 15+100*2.60/3.3 <= first < 132
    row = check(dict(seed=seed, first_release_us=first, startup_ok=valid, **result))
    row['combined_status'] = ('PASS' if valid and row['overall_status']=='PASS'
                              and row['recovery_status']=='PASS' else 'FAIL')
    return row


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers', type=int, default=16)
    p.add_argument('--name', choices=['p3e','p3dR5'], default='p3e')
    p.add_argument('--first', type=int, default=1001)
    p.add_argument('--count', type=int, default=100)
    args = p.parse_args()
    root = OUT/args.name/f'mc_{args.first}'
    if args.first < 1 or args.count < 1:
        p.error('Seeds and count must be positive')
    with ThreadPoolExecutor(args.workers) as pool:
        rows = list(pool.map(replay, repeat(root), [0, *range(args.first,args.first+args.count)]))
    suffix = '' if (args.first,args.count)==(1001,100) else f'_{args.first}_{args.count}'
    write_report(OUT/f'{args.name}_mc_replay{suffix}.csv', rows)
    print('Combined checks',sum(r['combined_status']=='PASS' for r in rows[1:]),'/',args.count)
    raise SystemExit(any(r['combined_status'] != 'PASS' for r in rows))
