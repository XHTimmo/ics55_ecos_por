"""Check MOM scaling with an independent current measurement and verify RC specs."""
import csv
import subprocess
from verify import NG, LIB
from map_rc import OUT
from report import check


def read_rows(name):
    with (OUT/f'{name}.csv').open() as f:
        return list(csv.DictReader(f))


def probe():
    work = OUT/'probe'
    work.mkdir(exist_ok=True)
    (work/'.spiceinit').write_text('set ngbehavior=hsa\nset num_threads=1\n')
    devices = []
    refs = []
    for row in read_rows('geometry'):
        if row['unit']!='fF':
            continue
        idx = len(refs)
        devices.extend([f'V{idx} b{idx} 0 0',
                        f"X{idx} a b{idx} 0 por_mom_scaled {row['geometry']} mr=1 shielding=0"])
        refs.append(float(row['nominal'])/int(row['pieces_per_cell']))
    pins = ' '.join(f'i(v{idx})' for idx in range(len(refs)))
    for corner,scale in [('tt',1),('ff',0.9),('ss',1.1)]:
        circuit = [f'MOM ramp {corner}',f".lib '{LIB}' {corner}_mom",f".include '{OUT/'sim.sp'}'",
                   '.temp 25','Va a 0 pwl(0 0 1u 1)',*devices,'.control','set wr_singlescale',
                   'tran 1n 1u',f'wrdata {corner}.dat {pins}','quit','.endc','.end']
        (work/'test.cir').write_text('\n'.join(circuit)+'\n')
        data = work/f'{corner}.dat'
        data.unlink(missing_ok=True)
        with (work/f'{corner}.log').open('w') as log:
            subprocess.run([NG,'-b','test.cir'],cwd=work,stdout=log,stderr=subprocess.STDOUT,check=True)
        samples = [list(map(float,line.split())) for line in data.read_text().splitlines()]
        sample = min(samples,key=lambda row:abs(row[0]-0.5e-6))
        # dV/dt=1e6 V/s, so current in nA equals capacitance in fF.
        err = max(abs(amps*1e9/(ref*scale)-1) for amps,ref in zip(sample[1:],refs))
        if len(sample)!=len(refs)+1 or samples[-1][0]<0.999e-6 or not err<0.001:
            raise ValueError((corner,err))
        print(corner, 'MOM ramp max relative error', f'{err:.3g}')


if __name__=='__main__':
    probe()
    from map_rc import SOURCE
    if SOURCE.stat().st_mtime > (OUT/'sim.sp').stat().st_mtime:
        raise SystemExit('RC source changed. Run make rc.')
    for name in ('detect','standby','transient'):
        if (OUT/f'{name}.csv').stat().st_mtime < (OUT/'sim.sp').stat().st_mtime:
            raise SystemExit(f'Stale {name} data. Run make rc.')
    slow = read_rows('detect')
    dc = read_rows('standby')
    tran = read_rows('transient')
    if (len(slow),len(dc),len(tran))!=(17,17,22) or any(r['status']!='OK' for r in slow) or any(r['status']!='PASS' for r in tran):
        raise SystemExit('Incomplete RC regression')
    failures = 0
    for rows,key,lo,hi in [(slow,'core_up',0.9,1),(slow,'core_down',0.8,0.9),
                           (slow,'io_up',2.6,2.8),(slow,'io_down',2.4,2.6),
                           (tran,'core_assert_V',0.8,0.9),(tran,'io_assert_V',2.4,2.6),
                           (dc,'sum_uA',0,5)]:
        failures += check(rows,key,lo,hi)
    for key in ['delay_min_us','delay_max_us']:
        check(tran,key)
    for key in ['core_float_V','io_float_V','rst_core_float_V']:
        check(dc,key)
    raise SystemExit(bool(failures))
