"""Use the same external stimulus and pin measurements on reduced PEX netlists."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import argparse
import subprocess
import os

from verify import LIB, NG
from ip_flow import WORK
from wave import CORNERS
from probe import measure, NODES
from spec_check import check, write_report

PHYS = WORK/'build/physical'


def probes(net):
    # Read the actual gate/drain nodes, since extraction renames internal nets.
    dev = {line.split()[0]:line.split() for line in net.splitlines() if line.startswith('X')}
    terms = [('Xc',2),('Xi',2),('Xgood_Xn',1),('Xclear',2),('Xstop',2),('Xidis',2),
             ('Xclear',1),('Xdet_Xcore_Xa',2),('Xdet_Xio_Xa',2),
             ('Xdet_Xcore_Xb',2),('Xdet_Xio_Xb',2)]
    nodes = ['c','io','rst'] + ['xp.'+dev[d][pin] for d,pin in terms]
    if len(nodes)!=len(NODES):
        raise ValueError('Probe list changed')
    return ' '.join(f'v({node})' for node in nodes)


def run(job):
    corner, fall = job
    folder = PHYS/'dynamic'/f'{corner}_{fall}'
    folder.mkdir(parents=True,exist_ok=True)
    model = (WORK/'build/rc/sim.sp').read_text().split('.ends por_mom_scaled')[0]+'.ends por_mom_scaled\n'
    net = (PHYS/f'{corner}.reduced.spice').read_text().replace('mom_3t','por_mom_scaled').replace('\\$','zz').replace('$','zz')
    (folder/'dut.inc').write_text(model+net+'\n')
    (folder/'.spiceinit').write_text('set ngbehavior=hsa\nset num_threads=1\n')
    a,b,end = 45,77+fall,109+2*fall
    def supply(v,low,t):
        return f'0 0 1u 0 11u {v} {t}u {v} {t+fall}u {low} {t+fall+2}u {low} {t+fall+2.1}u {v} {end}u {v}'
    deck = f'''{WORK.name} PEX TT 27 C
.lib '{LIB}' tt_mos
.lib '{LIB}' tt_bjt
.lib '{LIB}' tt_res
.lib '{LIB}' tt_mom
.include 'dut.inc'
.temp 27
.options method=gear maxord=2 trtol=1
Vc c 0 pwl({supply(1.2,.45,b)})
Vi io 0 pwl({supply(3.3,1.2,a)})
Xp c io 0 rst ics55_por_rc
Cload rst 0 50f
.control
set wr_singlescale
tran 5n {end}u 0 100n
wrdata wave.dat {probes(net)}
quit
.endc
.end
'''
    (folder/'test.cir').write_text(deck)
    wave=folder/'wave.dat'
    wave.unlink(missing_ok=True)
    with (folder/'log').open('w') as log:
        subprocess.run([NG,'-b','test.cir'],cwd=folder,check=True,stdout=log,
                       stderr=subprocess.STDOUT,env={**os.environ,'OMP_NUM_THREADS':'1'})
    result = measure(wave,(a,b),fall,end,recovery=True)
    return check(dict(corner=corner,fall_us=fall,**result))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--r5',action='store_true')
    if parser.parse_args().r5:
        WORK=WORK.parent/'ip_p3dR5'
        PHYS=WORK/'build/physical'
    with ThreadPoolExecutor(10) as pool:
        rows=list(pool.map(run,product(CORNERS,[1,3,6,10])))
    write_report(PHYS/'post.csv',rows)
