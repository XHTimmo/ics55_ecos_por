"""Quasi-static threshold tests for the compensated dual detector."""
import csv
import subprocess
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from verify import BUILD, ROOT, LIB, NG


def measure(case, rc=False):
    mos, bjt, temp, io = case[:4]
    out = BUILD / ('rc/detect' if rc else 'detect')
    detector = 'rc_detect' if rc else 'pr_detect'
    model = f".include '{ROOT / 'analog/precision.sp'}'"
    if rc:
        res, mom = case[4:]
        model = (f".lib '{LIB}' {res}_res\n.lib '{LIB}' {mom}_mom\n"
                 f".include '{BUILD / 'rc/sim.sp'}'")
    work = out / '_'.join(map(str, case))
    work.mkdir(parents=True, exist_ok=True)
    (work/'.spiceinit').write_text('set ngbehavior=hsa\n')
    (work/'test.cir').write_text(f'''Detector trip points
.lib '{LIB}' {mos}_mos
.lib '{LIB}' {bjt}_bjt
{model}
.temp {temp}
Vc c 0 pwl(0 1.2 401u 1.2 501u 0 601u 1.2)
Vi io 0 pwl(0 0 101u {io} 201u {io} 301u 0 401u {io})
Xd c io 0 cg ig {detector}
.options method=gear
.control
set wr_singlescale
tran 0.2u 601u 0 0.2u
wrdata wave.dat v(c) v(io) v(cg) v(ig) v(xd.h) v(xd.l) i(vc) i(vi)
quit
.endc
.end
''')
    wave = work/'wave.dat'
    wave.unlink(missing_ok=True)
    with (work/'log').open('w') as log:
        subprocess.run([NG,'-b','test.cir'],cwd=work,stdout=log,stderr=subprocess.STDOUT,check=True)
    edges = [[],[]]
    currents = []
    with wave.open() as data:
        for line in data:
            t,c,i,cg,ig,h,l,ic,ii = map(float,line.split())
            t *= 1e6
            if 190<t<200:
                currents.append(-(ic+ii)*1e6)
            if 1.0<i and t<301 and (ig>i/2) != bool(len(edges[0])%2):
                edges[0].append(i)
            if t>401 and (cg<i/2) != bool(len(edges[1])%2):
                edges[1].append(c)
    if t<600.99 or any(len(e)!=2 for e in edges):
        return (*case,'FAIL',str(edges))
    up,down=edges[0]
    fall,rise=edges[1]
    return (*case,'OK',*(round(x,4) for x in [up,down,rise,fall,sum(currents)/len(currents)]))


if __name__=='__main__':
    cases = product(['tt','ff','ss','fnsp','snfp'],['tt','ff','ss'],[-40,27,125],[2.97,3.3,3.63])
    with ThreadPoolExecutor(12) as pool:
        rows = list(pool.map(measure,cases))
    with (BUILD/'detect/results.csv').open('w',newline='') as output:
        writer=csv.writer(output)
        writer.writerow('mos bjt temp_C io_V status io_up io_down core_up core_down detector_uA'.split())
        writer.writerows(rows)
    print(sum(r[4]=='OK' for r in rows),'of',len(rows),'with complete transitions')
    for values in zip(*(r[5:] for r in rows if r[4]=='OK')):
        print(min(values),max(values))
    raise SystemExit(any(r[4]!='OK' for r in rows))
