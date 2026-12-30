"""Independent partial brownouts. Run optimize.py baseline before sweeping."""
import argparse
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from itertools import product
from math import isfinite
from probe import NODES, measure
from rc_test import cases
from spec_check import check, write_report
from verify import ROOT, BUILD, NG, LIB

OUT = BUILD/'p3'
MATRIX = list(cases()) + [
    ('tt',27,1.08,3.63,'together',100,'tt','tt','tt'),
    ('tt',27,1.32,2.97,'together',100,'tt','tt','tt'),
    ('ff',85,1.2,3.3,'together',100,'tt','ff','ss'),
    ('ss',0,1.2,3.3,'together',100,'tt','ss','ff'),
]


def simulate(job, step_ns=100, hold_us=2, recovery=False):
    variant,index,fall,load,depth = job
    mos,temp,c,io,_,_,bjt,res,mom = MATRIX[index]
    if not variant.isalnum():
        raise ValueError('Invalid variant name')
    base = OUT/variant
    if not (base/'build/p2rc/sim.sp').is_file():
        raise FileNotFoundError(f'Generate {variant} with optimize.py first')
    run_dir = 'sweep' if step_ns==100 else f'sweep_{step_ns:g}ns'
    if recovery:
        run_dir = f'p3d_{step_ns:g}ns_{hold_us:g}us'
    folder = base/run_dir/f'{index}_{fall}_{load}_{depth}'
    folder.mkdir(parents=True,exist_ok=True)
    a = 45
    b = a+fall+32
    end = b+fall+32

    def supply(high,low,start):
        low = high-depth*(high-low)
        points = [(0,0),(1,0),(11,high),(start,high),(start+fall,low),
                  (start+fall+hold_us,low),(start+fall+hold_us+.1,high),(end,high)]
        return ' '.join(f'{t:.10g}u {v:.10g}' for t,v in points)

    wave = transient(folder, variant, index, supply(c,.45,b), supply(io,1.2,a), end, load, step_ns)
    row = dict(variant=variant,case=index,mos=mos,temp_C=temp,core_V=c,io_V=io,res=res,mom=mom,
               fall_us=fall,load_fF=load,depth=depth)
    if step_ns != 100:
        row['max_step_ns'] = step_ns
    row.update(measure(wave,(a,b),fall,end,hold_us=hold_us,recovery=recovery))
    checked = check(row)
    if recovery:
        checked['threshold_and_recovery_status'] = ('PASS' if checked['overall_status']=='PASS'
            and checked['recovery_status']=='PASS' else 'FAIL')
    return checked


def transient(folder, variant, index, core_pwl, io_pwl, end, load, step_ns):
    base = OUT/variant
    mos,temp,_,_,_,_,bjt,res,mom = MATRIX[index]
    (folder/'.spiceinit').write_text('set ngbehavior=hsa\nset num_threads=1\n')
    deck = f'''P3 dynamic sweep
.lib '{LIB}' {mos}_mos
.lib '{LIB}' {bjt}_bjt
.lib '{LIB}' {res}_res
.lib '{LIB}' {mom}_mom
.include '{ROOT/'analog/por.sp'}'
.include '{base/'build/p2rc/sim.sp'}'
.temp {temp}
.options method=gear maxord=2 trtol=1
Vc c 0 pwl({core_pwl})
Vi io 0 pwl({io_pwl})
Xp c io 0 rst ics55_por_rc
Cload rst 0 {load}f
.control
set wr_singlescale
tran 5n {end:.10g}u 0 {step_ns:g}n
wrdata wave.dat {' '.join('v('+n+')' for n in NODES)}
quit
.endc
.end
'''
    (folder/'test.cir').write_text(deck)
    wave = folder/'wave.dat'
    wave.unlink(missing_ok=True)
    with (folder/'log').open('w') as log:
        subprocess.run([NG,'-b','test.cir'],cwd=folder,stdout=log,stderr=subprocess.STDOUT,
                       env={**os.environ,'OMP_NUM_THREADS':'1'},check=True)
    return wave


def sweep(jobs,filename,workers,step_ns=100, *, hold_us=2, recovery=False):
    if not isfinite(hold_us) or not 0 < hold_us <= 10 or (not recovery and hold_us != 2):
        raise ValueError('Invalid brownout duration')
    if not isfinite(step_ns) or step_ns <= 0:
        raise ValueError('Invalid maximum step')
    with ThreadPoolExecutor(workers) as pool:
        run = partial(simulate, step_ns=step_ns, hold_us=hold_us, recovery=recovery)
        rows = list(pool.map(run,jobs))
    write_report(OUT/filename,rows)
    return rows


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--variants',nargs='+',default=['base'])
    p.add_argument('--cases',nargs='+',type=int,choices=range(15),default=[0,2,3,5,6,9,12,14])
    p.add_argument('--fall',nargs='+',type=float,default=[1.,6.,10.,100.])
    p.add_argument('--load',nargs='+',type=float,default=[50.])
    p.add_argument('--depth',nargs='+',type=float,default=[1.],help='Fraction of nominal drop, 0 < depth <= 1')
    p.add_argument('--workers',type=int,default=16)
    p.add_argument('--step-ns',type=float,default=100,help='Maximum ngspice transient step in ns')
    args = p.parse_args()
    if any(not isfinite(v) or v <= 0 for v in args.fall+args.load+args.depth) or max(args.depth)>1:
        p.error('Invalid stimulus')
    jobs = dict.fromkeys(product(args.variants,args.cases,args.fall,args.load,args.depth))
    filename = 'dynamic.csv' if args.step_ns==100 else f'dynamic_{args.step_ns:g}ns.csv'
    rows = sweep(jobs,filename,args.workers,args.step_ns)
    for name in dict.fromkeys(args.variants):
        group = [r for r in rows if r['variant']==name]
        functional = sum(r['status']=='PASS' for r in group)
        passed = sum(r['overall_status']=='PASS' for r in group)
        print(f'{name}: {functional}/{len(group)} functional, {passed}/{len(group)} within limits')
