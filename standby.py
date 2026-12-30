"""Steady-state current and power-off tests for ics55_por_precision."""
import csv
import subprocess
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from verify import BUILD, ROOT, LIB, NG

OUT = BUILD / 'standby'


def run(case, rc=False):
    mos, temp, core, io = case[:4]
    out = BUILD/'rc/standby' if rc else OUT
    top = 'ics55_por_rc' if rc else 'ics55_por_precision'
    model = f".include '{ROOT / 'analog/precision.sp'}'"
    if rc:
        res, mom = case[4:]
        model = (f".lib '{LIB}' {res}_res\n.lib '{LIB}' {mom}_mom\n"
                 f".include '{BUILD / 'rc/sim.sp'}'")
    work = out / '_'.join(map(str, case))
    work.mkdir(parents=True, exist_ok=True)
    (work/'.spiceinit').write_text('set ngbehavior=hsa\n')
    # The unpowered rail is first clamped, then connected to ground through 1 Gohm.
    (work/'test.cir').write_text(f'''Standby and partial power-down
.lib '{LIB}' {mos}_mos
.lib '{LIB}' tt_bjt
.include '{ROOT / 'analog/por.sp'}'
{model}
.temp {temp}
.options method=gear trtol=1
Xp c io 0 rst {top}
Cload rst 0 50f
Vc cs 0 pwl(0 0 1u {core} 150u {core} 151u 0 800u 0 801u {core})
Vi isrc 0 pwl(0 0 1u {io} 900u {io} 901u 0)
.model rail_sw sw(ron=1 roff=1e9 vt=0.5 vh=0.05)
Vgc gc 0 pwl(0 1 250u 1 251u 0 799u 0 800u 1)
Vgi gi 0 pwl(0 1 1000u 1 1001u 0)
Sc cs c gc 0 rail_sw
Si isrc io gi 0 rail_sw
Cc c 0 10p
Ci io 0 10p
.control
set wr_singlescale
tran 0.5u 1550u 0 0.5u
wrdata wave.dat v(c) v(io) v(rst) i(vc) i(vi)
quit
.endc
.end
''')
    wave = work / 'wave.dat'
    wave.unlink(missing_ok=True)
    with (work/'log').open('w') as log:
        subprocess.run([NG,'-b','test.cir'],cwd=work,stdout=log,stderr=subprocess.STDOUT,check=True)
    samples = iter([149,249,798,999,1549])
    at = next(samples)
    readings = []
    with wave.open() as data:
        for line in data:
            t,c,i,r,cc,ci = map(float,line.split())
            if t*1e6 >= at:
                readings.append((c,i,r,cc,ci))
                at = next(samples,1e9)
    normal, co, cf, io_off, io_float = readings
    current = -(normal[3]+normal[4])*1e6
    values = [-normal[3]*1e6,-normal[4]*1e6,current,co[3]*1e9,io_off[4]*1e9,cf[0],io_float[1],cf[2],io_float[2]]
    return (*case, *(round(x,5) for x in values))


if __name__=='__main__':
    cases = list(product(['tt','ff','ss','fnsp','snfp'],[-40,27,125],[1.08,1.32],[2.97,3.63]))
    cases.append(('tt',27,1.2,3.3))
    with ThreadPoolExecutor(12) as pool:
        rows = list(pool.map(run,cases))
    with (OUT/'results.csv').open('w',newline='') as output:
        writer = csv.writer(output)
        writer.writerow('mos temp_C core_V io_V core_uA io_uA sum_uA core_off_nA io_off_nA core_float_V io_float_V rst_core_float_V rst_io_float_V'.split())
        writer.writerows(rows)
    print('TT nominal', rows[-1])
    for values in zip(*(r[4:] for r in rows)):
        print(min(values), max(values))
