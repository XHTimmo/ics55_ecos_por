"""Nominal dual-rail stimulus and electrical checks on pre/post-layout netlists."""
import csv,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from verify import BUILD,LIB,NG
from views import TOP

WORK=BUILD/'physical'
CORNERS='typ cbest cworst rcbest rcworst'.split()


def simulate(case):
    name,order=case
    folder=WORK/'runs'/f'{name}_{order}'
    folder.mkdir(parents=True,exist_ok=True)
    model=(BUILD/'rc/sim.sp').read_text().split('.ends por_mom_scaled')[0]+'.ends por_mom_scaled\n'
    filename = name+'.reduced.spice' if name in CORNERS else name+'.spice'
    net=(WORK/filename).read_text().replace('mom_3t','por_mom_scaled').replace('\\$','zz').replace('$','zz')
    (folder/'dut.inc').write_text(model+net+'\n')
    (folder/'.spiceinit').write_text('set ngbehavior=hsa\nset num_threads=1\n')
    tc=12 if order=='io' else 1
    ti=12 if order=='core' else 1
    deck=f'''ICS55 POR extracted trajectory
.lib '{LIB}' tt_mos
.lib '{LIB}' tt_bjt
.lib '{LIB}' tt_res
.lib '{LIB}' tt_mom
.include 'dut.inc'
.temp 27
.options method=gear maxord=2 trtol=1
Vc c 0 pwl(0 0 {tc}u 0 {tc+10}u 1.2 90u 1.2 100u 0.45 110u 0.45 112u 1.2)
Vi io 0 pwl(0 0 {ti}u 0 {ti+10}u 3.3 45u 3.3 55u 1.2 65u 1.2 67u 3.3)
Xp c io 0 rst {TOP}
Cl rst 0 50f
.control
set wr_singlescale
tran 50n 140u 0 100n
wrdata wave.dat v(c) v(io) v(rst) i(vc) i(vi)
quit
.endc
.end
'''
    (folder/'test.cir').write_text(deck)
    data=folder/'wave.dat';data.unlink(missing_ok=True)
    with (folder/'log').open('w') as f:
        subprocess.run([NG,'-b','test.cir'],cwd=folder,stdout=f,stderr=subprocess.STDOUT,check=True)
    transitions=[];iq=[];valid=True;prev=None
    for line in data.read_text().splitlines():
        t,c,i,r,ic,ii=map(float,line.split());t*=1e6
        if 42<t<45: iq.append(-(ic+ii)*1e6)
        if c<.4: continue
        if (39<t<45 or 86<t<90 or 135<t<140) and r<.9*c:valid=False
        if (t<max(tc,ti) or 60<t<65 or 105<t<110) and r>.1*c:valid=False
        if (r>c/2)!=bool(len(transitions)%2):
            transitions.append((t,c,i))
        prev=t
    windows=[(max(tc,ti),39),(45,60),(65,86),(90,105),(110,135)]
    valid &= (prev is not None and prev>139.99 and len(transitions)==5 and bool(iq) and
              all(lo<t<hi for (t,_,_),(lo,hi) in zip(transitions,windows)))
    with (folder/'events.csv').open('w') as f:
        for t,c,i in transitions: print(f'{t:.8f},{c:.8f},{i:.8f}',file=f)
    if not valid: return [name,order,'FAIL',str(transitions)]
    return [name,order,'PASS',*(round(v,6) for v in [transitions[0][0],transitions[1][2],transitions[3][1],sum(iq)/len(iq)])]


if __name__=='__main__':
    names=sys.argv[1:] or ['core',*CORNERS]
    cases=[(n,o) for n in names for o in ['both','io','core']]
    with ThreadPoolExecutor(6) as pool:
        rows=list(pool.map(simulate,cases))
    report = 'pre_only.csv' if names==['core'] else 'summary_'+names[0]+'.csv'
    with (WORK/report).open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow('netlist order status release_us io_drop_V core_drop_V current_uA'.split());writer.writerows(rows)
    for row in rows: print(*row)
    raise SystemExit(any(r[2]!='PASS' for r in rows))
