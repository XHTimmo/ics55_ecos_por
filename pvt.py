"""Run the mapped P2 hierarchy in the same 22 stimuli as the RC prototype."""
from views import ROOT,physical
from rc_test import cases,regression

out=ROOT/'build/p2rc'
out.mkdir(exist_ok=True,parents=True)
model=(ROOT/'build/rc/sim.sp').read_text().split('.ends por_mom_scaled')[0]+'.ends por_mom_scaled\n'
lines=[model]
for name,(pins,devices) in physical().items():
    if name=='por_inv':continue
    lines.append(' '.join(['.subckt',name,*pins]))
    lines.extend(' '.join([d.name,*d.pins,d.model,*d.params]).replace('mom_3t','por_mom_scaled') for d in devices)
    lines.append('.ends '+name)
(out/'sim.sp').write_text('\n'.join(lines)+'\n')
raise SystemExit(not regression(cases(),out,'p2'))
