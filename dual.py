"""Dual POR transient tests. PWL timestamps in us."""
import csv
import subprocess
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import os
from verify import ROOT, BUILD, LIB, NG

OUT = BUILD / 'dual'


def pwl(points):
    return ' '.join(f'{t:g}u {v:g}' for t, v in points)


def run(case, precision=False, rc=False):
    precision = precision or rc
    corner, temp, core, io, order, ramp = case[:6]
    bjt = case[6] if len(case)>6 else 'tt'
    out = BUILD/'precision' if precision else OUT
    name = 'ics55_por_precision' if precision else 'ics55_por_dual'
    extra = f".lib '{LIB}' {bjt}_bjt\n.include '{ROOT / 'analog/precision.sp'}'" if precision else ''
    if rc:
        res, mom = case[7:9]
        out = BUILD/('p2rc' if rc=='p2' else 'rc')
        name = 'ics55_por_rc'
        extra = (f".lib '{LIB}' {bjt}_bjt\n.lib '{LIB}' {res}_res\n"
                 f".lib '{LIB}' {mom}_mom\n.include '{out / 'sim.sp'}'")
    work = out / '_'.join(map(str, case))
    work.mkdir(parents=True, exist_ok=True)
    first = 1
    second = first if order == 'together' else first + ramp + 4
    tc = second if order == 'io_first' else first
    ti = second if order == 'core_first' else first
    wait = 18 if precision else 0
    a = second + ramp + 5 + wait
    b = a + 20 + 2*wait
    end = b + 20 + 2*wait
    # Each rail has a partial brownout followed by a complete outage.
    def supply(start, rail, fault, low):
        return pwl([(0, 0), (start, 0), (start+ramp, rail), (fault, rail),
                    (fault+6, low), (fault+8, low), (fault+8.1, rail),
                    *[(fault+12+wait+k/1000, rail*(1-k/100)) for k in range(101)], (fault+15+wait, 0),
                    (fault+15.1+wait, rail), (end, rail)])
    (work / '.spiceinit').write_text('set ngbehavior=hsa\n' + ('set num_threads=1\n' if rc else ''))
    step = 100 if rc else (15 if precision else 5)
    (work / 'test.cir').write_text(f'''Dual POR
.lib '{LIB}' {corner}_mos
.include '{ROOT / 'analog/por.sp'}'
{extra}
.temp {temp}
.options method=gear maxord=2 trtol=1
Vc c 0 pwl({supply(tc, core, b, 0.45)})
Vi io 0 pwl({supply(ti, io, a, 1.2)})
Xp c io 0 rst {name}
Cload rst 0 50f
.control
set wr_singlescale
tran 5n {end}u 0 {step}n
wrdata wave.dat v(c) v(io) v(xp.core_ok) v(xp.io_ok) v(xp.good) v(rst) i(vc) i(vi)
quit
.endc
.end
''')
    wave = work / 'wave.dat'
    wave.unlink(missing_ok=True)
    with (work/'log').open('w') as log:
        subprocess.run([NG, '-b', 'test.cir'], cwd=work, stdout=log, stderr=subprocess.STDOUT, check=True,
                       env={**os.environ, 'OMP_NUM_THREADS':'1'} if rc else None)
    edges = []
    flags = set()
    ic = ii = 0
    n = 0
    delays = []
    off = [0, 0]
    start_good = None
    io_trip = core_trip = None
    with wave.open() as data:
        for line in data:
            t, c, i, cg, ig, good, rst, cc, ci = map(float, line.split())
            t *= 1e6
            if a-1 < t < a:
                ic -= cc*1e6
                ii -= ci*1e6
                n += 1
            if i >= 1.2 and ig > i/2 and io_trip is None:
                io_trip = i
            flag_rail = i if precision else c
            if c >= 0.6 and flag_rail >= 0.6 and cg > flag_rail/2 and core_trip is None:
                core_trip = c
            if a+14+wait < t < a+15+wait:
                off[0] = max(off[0], ci*1e9)
            if b+14+wait < t < b+15+wait:
                off[1] = max(off[1], cc*1e9)
            if c < 0.4:
                start_good = None
                if abs(rst) > 0.1 and b+13+wait < t < b+15+wait:
                    flags.add('core_off')
                continue
            if good < c/2:
                start_good = None
            elif start_good is None:
                start_good = t
            high = rst > c/2
            if high != bool(len(edges) % 2):
                edges.append((t, c, i))
                if high and start_good is not None:
                    delays.append(t-start_good)
                if high and (cg < flag_rail/2 or ig < i/2 or i < 1.2 or start_good is None or t-start_good < 0.1):
                    flags.add('early')
            if t < second and rst > 0.1*c:
                flags.add('startup')
            for f in (a, b):
                if (f-1 < t < f or f+11+wait < t < f+12+wait or f+19+2*wait < t < f+20+2*wait) and rst < 0.9*c:
                    flags.add('high')
                if (f+7 < t < f+8 or f+13+wait < t < f+15+wait) and rst > 0.1*c:
                    flags.add('low')
    windows = [(second, a)]
    for f in (a, b):
        windows.extend([(f,f+7), (f+8,f+11+wait), (f+12+wait,f+12.1+wait), (f+15+wait,f+19+2*wait)])
    if len(edges) != len(windows) or any(not lo <= edge[0] <= hi for edge,(lo,hi) in zip(edges,windows)):
        flags.add('edges')
    if t < end-0.001 or not n:
        flags.add('incomplete')
    (work/'edges.txt').write_text('\n'.join(map(str,edges)))
    values = [core_trip, io_trip, ic/n if n else None, ii/n if n else None]
    if not flags:
        values.extend([edges[1][2],edges[5][1]])
    if precision and not flags:
        values.extend([min(delays), max(delays), *off])
    return (*case, '+'.join(sorted(flags)) or 'PASS', *('' if x is None else round(x,4) for x in values))


if __name__ == '__main__':
    cases = product(['tt','ff','ss','fnsp','snfp'], [-40,27,125], [1.08,1.32], [2.97,3.63], ['core_first','io_first','together'], [0.1,100])
    cases = list(cases) + [('tt',27,1.2,3.3,s,r) for s in ('core_first','io_first','together') for r in (0.1,100)]
    with ThreadPoolExecutor(8) as pool:
        rows = list(pool.map(run,cases))
    with (OUT/'results.csv').open('w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow('corner temp_C core_V io_V order ramp_us status core_trip_V io_trip_V core_uA io_uA io_assert_V core_assert_V'.split())
        writer.writerows(rows)
    count = sum(row[6]=='PASS' for row in rows)
    print(f'{count}/{len(rows)} passed. See build/dual/results.csv')
    raise SystemExit(count != len(rows))
