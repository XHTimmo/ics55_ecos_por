"""Read the generated SPICE hierarchy, preserving named pin order and geometry."""
from pathlib import Path
from collections import namedtuple

ROOT = Path(__file__).resolve().parent
TOP = 'ics55_por_rc'
Device = namedtuple('Device','name pins model params')


def cells_from(text):
    cells = {}
    for line in text.splitlines():
        words = line.split()
        if not words or words[0].startswith('*'):
            continue
        if words[0].lower()=='.subckt':
            devices = []
            cells[words[1]] = (words[2:],devices)
        elif words[0][0].upper()=='X':
            end = next((i for i,w in enumerate(words) if '=' in w),len(words))
            devices.append(Device(words[0],words[1:end-1],words[end-1],words[end:]))
        elif words[0].lower() not in ('.ends','.end'):
            raise ValueError(line)
    return cells


def design():
    inv = (ROOT/'analog/por.sp').read_text().split('.ends por_inv')[0]+'.ends por_inv\n'
    return cells_from(inv+(ROOT/'build/rc/por_rc.sp').read_text())


def physical():
    # Isolated candidate builds use the exact hierarchy used by ngspice.
    candidate = ROOT/'candidate.sp'
    if ROOT.name in ('ip_p3e','ip_p3dR5') and candidate.is_file():
        return cells_from(candidate.read_text())
    # Local M6 is a thick metal. The community three-terminal PCell and
    # recognition deck support unshielded MOM on M1-M3. Keep nominal C_ab.
    from map_rc import capacitance
    cells=design()
    # P2: increase matched pair and mirror area, preserving the aspect ratios.
    for j,d in enumerate(cells['rc_cmp'][1]):
        if d.name in ('Xa','Xb','Xl','Xr'):
            cells['rc_cmp'][1][j]=d._replace(params=['w=5u','l=5u','nf=1','mr=1'])
    for ports,devices in cells.values():
        for j,d in enumerate(devices):
            if d.model!='mom_3t':
                continue
            values=dict(p.split('=') for p in d.params)
            target=capacitance(float(values['lf'][:-1]),int(values['nf']))
            nf=80 if target>120 else 16
            slope=(.207291*3-.0485047)*nf-(.009935717*3+.0769893)
            base=(.0105962*3-.0004827941)*nf-(.00165152*3-.0803382)
            lf=round((target/.52-base)/slope*200)/200
            assert abs(.52*(slope*lf+base)/target-1)<.001
            # Lead compensation selected after P1 post-layout screening.
            lf={'XCi_0':19.0,'XCc_0':25.5}.get(d.name,lf)
            devices[j]=d._replace(params=[f'lf={lf:.3f}u',f'nf={nf}','bm=1','tm=3','mr=1','shielding=0'])
    return cells


def flatten(cells,top=TOP):
    def walk(cell, prefix, pins):
        ports,devices = cells[cell]
        assert len(ports)==len(pins)
        mapping = dict(zip(ports,pins))
        for d in devices:
            name = prefix+d.name
            nodes = [mapping.get(net,prefix+net) for net in d.pins]
            if d.model in cells:
                yield from walk(d.model,name+'_',nodes)
            else:
                yield Device(name,nodes,d.model,d.params)
    return list(walk(top,'',cells[top][0]))


def cdl(devices, name=TOP):
    lines = ['* ICS55 POR',f'.subckt {name} c io g rst']
    for d in devices:
        key = 'M' + d.name[1:] if len(d.pins)==4 else d.name
        if d.model.startswith('vpnp'):
            key='Q'+d.name[1:]
        params = [p for p in d.params if not p.startswith(('mr=','nf=1' if len(d.pins)==4 else 'flag_cc='))]
        if key.startswith('Q'):
            params=['AREA=4p' if '2x_' in d.model else 'AREA=100p']
        lines.append(' '.join([key,*d.pins,d.model,*params]))
    return '\n'.join(lines+[f'.ends {name}', '.end',''])
