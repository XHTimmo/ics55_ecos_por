"""Run ngspice POR ramp and brownout tests. Times in us, voltages in V."""
import csv
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FLOW = Path(os.environ.get('COMMUNITY', Path.home() / 'ics55-flow.bn9zt2')).resolve()
LIB = FLOW / 'model/ngspice/ICsprout_55LLULP1225_V1p1_hsp.lib'
NG = os.environ.get('NGSPICE', str(FLOW / 'tools/bin/ngspice'))
BUILD = ROOT / 'build'


def run(case):
    corner, temp, ramp, rail = case
    work = BUILD / f'{corner}_{temp}_{ramp}_{rail}'
    work.mkdir(parents=True, exist_ok=True)
    (work / '.spiceinit').write_text('set ngbehavior=hsa\n')
    top = 1 + ramp
    fall = top + 6
    low = fall + 20
    rise = low + 4
    end = rise + 7
    (work / 'test.cir').write_text(f'''POR ramp and recovery
.lib '{LIB}' {corner}_mos
.include '{ROOT / 'analog/por.sp'}'
.temp {temp}
Vdd vdd 0 pwl(0 0 1u 0 {top}u {rail} {fall}u {rail} {low}u 0.45 {rise}u 0.45 {rise+0.1}u {rail})
Xpor vdd 0 rst ics55_por
Cload rst 0 50f
.control
set wr_singlescale
tran 2n {end}u 0 2n
wrdata wave.dat v(vdd) v(xpor.good) v(rst) i(vdd)
quit
.endc
.end
''')
    wave = work / 'wave.dat'
    wave.unlink(missing_ok=True)
    with (work / 'log').open('w') as log:
        subprocess.run([NG, '-b', 'test.cir'], cwd=work, stdout=log, stderr=subprocess.STDOUT, check=True)
    edges = [[], []]
    current = []
    levels_ok = True
    with wave.open() as data:
        for line in data:
            t, v, good, rst, amps = map(float, line.split())
            t *= 1e6
            if v < 0.4:
                continue
            for history, val in zip(edges, (good, rst)):
                high = val > v / 2
                if high != (len(history) % 2):
                    history.append((t, v))
            if fall - 1 < t < fall:
                current.append(-amps * 1e6)
            if fall - 1 < t < fall or end - 1 < t <= end:
                levels_ok &= rst > 0.9 * v
            if low + 3 < t < rise:
                levels_ok &= rst < 0.1 * v
    good, rst = edges
    ok = levels_ok and t >= end - 0.001 and all(len(h) == 3 and 1 < h[0][0] < fall < h[1][0] < low < rise < h[2][0] < end for h in edges)
    if not ok:
        return (*case, 'FAIL', *([''] * 5))
    delay = rst[0][0] - good[0][0]
    ok = delay > 0 and rst[2][0] > good[2][0]
    values = good[0][1], rst[0][1], rst[1][1], delay, sum(current)/len(current)
    return (*case, 'PASS' if ok else 'FAIL', *(round(x, 4) for x in values))


if __name__ == '__main__':
    cases = product(['tt', 'ff', 'ss', 'fnsp', 'snfp'], [-40, 27, 125], [0.1, 100], [1.08, 1.2, 1.32])
    with ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(run, cases))
    with (BUILD / 'results.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow('corner temp_C ramp_us rail_V status good_V release_V assert_V delay_us iq_uA'.split())
        writer.writerows(rows)
    count = sum(r[4] == 'PASS' for r in rows)
    print(f'{count}/{len(rows)} passed. See build/results.csv')
    raise SystemExit(count != len(rows))
