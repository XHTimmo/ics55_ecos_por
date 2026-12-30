"""Seeded TT detector local mismatch screening, separate from process corners."""
import csv, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from statistics import mean, stdev
from verify import BUILD, LIB, NG
from views import physical,flatten

OUT=BUILD/'mc'
DEVICES=flatten(physical(),'rc_detect')
LIMITS=[(.9,1),(.8,.9),(2.6,2.8),(2.4,2.6)]
FIELDS='core_up core_down io_up io_down'.split()


def prepare():
    OUT.mkdir(exist_ok=True,parents=True)
    # ngspice evaluates the library's top-level agauss parameters globally.
    # Expose the same variables as local parameters in private copies.
    defs=[]
    for model in sorted({d.model for d in DEVICES}):
        if model=='mom_3t':
            defs.append((BUILD/'rc/sim.sp').read_text().split('.ends por_mom_scaled')[0]+'.ends por_mom_scaled')
            continue
        src='res/resistor.ckt' if model.startswith('re_') else 'bjt/pnp12_lp.mdl' if model.startswith('vpnp') else 'model_wrapper1_hsp.lib'
        text=(LIB.parent/src).read_text()
        body=re.search(rf'(?ims)^\.subckt {model} .*?^\.ends {model}\b',text)[0]
        body=re.sub(r"(?i)\.inc './mos/", f".inc '{LIB.parent}/mos/",body)
        names=sorted(set(re.findall(r'sigma_mis_\w+',body)))
        if not names:
            raise ValueError(model)
        body=body.replace('.subckt '+model,'.subckt mc_'+model).replace('.ends '+model,'.ends mc_'+model)
        body=re.sub(r'(?m)^\.PARAM', '+ '+' '.join(n+'=0' for n in names)+'\n.PARAM',body,count=1,flags=re.I)
        defs.append(body.replace('sigma_mis_', 'por_draw_'))
    (OUT/'local.sp').write_text('\n'.join(defs)+'\n')


def simulate(case):
    mode,seed=case
    folder=OUT/f'{mode}_{seed}'
    folder.mkdir(exist_ok=True)
    (folder/'.spiceinit').write_text('set ngbehavior=hsa\nset num_threads=1\nsetseed 7781\n')
    lines=['POR local mismatch']+[f".lib '{LIB}' tt_{m}" for m in ('mos','res','bjt','mom')]
    lines.extend([".include '../local.sp'",'.subckt dut c io g cg ig'])
    for d in DEVICES:
        rng=random.Random(f'ics55:{seed}:{d.name}')
        model='mc_'+d.model
        params=list(d.params)
        if d.model=='mom_3t':
            model='por_mom_scaled'  # mr=1; the PDK mismatch fit requires mr=2
        else:
            if d.model.startswith('vpnp'):
                kind,switch,keys='pnp','mismod_bjt',['bjt12_a','bjt12_b']
            elif d.model.startswith('re_'):
                kind,switch,keys='res','resmis_mod',['r']
            else:
                kind,switch='mos','mismod'
                keys=list('abcdef' if d.model.startswith('n') else 'abcd')
            if mode in (kind,'all'):
                params.append(switch+'=1')
                params.extend(f'por_draw_{k}={rng.gauss(0,1):.12g}' for k in keys)
        lines.append(' '.join([d.name,*d.pins,model,*params]))
    lines.extend(['.ends dut','.temp 27','.options method=gear',
        'Vc c 0 pwl(0 1.2 401u 1.2 501u 0 601u 1.2)',
        'Vi io 0 pwl(0 0 101u 3.3 201u 3.3 301u 0 401u 3.3)',
        'Xd c io 0 cg ig dut','.control','set wr_singlescale','tran 0.2u 601u 0 0.2u',
        'wrdata flags.dat v(c) v(io) v(cg) v(ig)','quit','.endc','.end'])
    (folder/'mc.cir').write_text('\n'.join(lines)+'\n')
    data=folder/'flags.dat'
    data.unlink(missing_ok=True)
    with (folder/'log').open('w') as log:
        subprocess.run([NG,'-b','mc.cir'],cwd=folder,stdout=log,stderr=subprocess.STDOUT,check=True)
    edges=[[],[]]
    for line in data.read_text().splitlines():
        t,c,i,cg,ig=map(float,line.split())
        if t<301e-6 and i>1 and (ig>i/2)!=bool(len(edges[0])%2):
            edges[0].append(i)
        if t>401e-6 and (cg<i/2)!=bool(len(edges[1])%2):
            edges[1].append(c)
    if t<600.99e-6:
        raise RuntimeError(folder)
    if any(len(x)!=2 for x in edges):
        return mode,seed,'EDGES','','','',''
    metrics=edges[1][::-1]+edges[0]
    ok=all(lo<=v<=hi for (lo,hi),v in zip(LIMITS,metrics))
    return mode,seed,'PASS' if ok else 'LIMIT',*metrics


if __name__=='__main__':
    prepare()
    n=int(sys.argv[1]) if len(sys.argv)>1 else 100
    first=int(sys.argv[2]) if len(sys.argv)>2 else 1
    if first!=1:
        OUT=BUILD/f'mc_{first}'
        prepare()
    base=simulate(('nom',0))
    print(base,flush=True)
    if base[2]!='PASS':
        raise SystemExit('Nominal detector changed; review baseline')
    with ThreadPoolExecutor(16) as pool:
        rows=list(pool.map(simulate,[(mode,k) for mode in ['all','mos','res','pnp'] for k in range(first,first+(n if mode=='all' else 16))]))
    replay=simulate(('all',first))
    print('Replay',rows[0],replay,flush=True)
    if replay!=rows[0]:
        raise RuntimeError('Nonreproducible sample')
    with (OUT/'samples.csv').open('w',newline='') as f:
        writer=csv.writer(f); writer.writerow(['mode','seed','status',*FIELDS]);writer.writerows([base,*rows])
    for mode in ['all','mos','res','pnp']:
        samples=[r for r in rows if r[0]==mode]
        print(mode,sum(r[2]=='PASS' for r in samples),'/',len(samples),'edges',sum(r[2]=='EDGES' for r in samples))
        for j,key in enumerate(FIELDS):
            values=[r[j+3] for r in samples if r[2]!='EDGES']
            print(key,'mean/std/min/max',*(round(fn(values),6) for fn in (mean,stdev,min,max)))
