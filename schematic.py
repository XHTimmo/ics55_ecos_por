"""Generate hierarchical Xschem views and check a fresh Xschem export."""
import os,subprocess,sys,re
from pathlib import Path
from itertools import groupby
from views import ROOT, TOP, physical, cells_from, Device,flatten

SCH=ROOT/'analog/xschem'
BUILD=ROOT/'build/xschem'
F=Path(os.environ.get('COMMUNITY',Path.home()/'ics55-flow.bn9zt2')).resolve()
header='v {xschem version=3.4.4 file_version=1.2}\nG {}\n'


def group_cells():
    cells=physical()
    for name,(ports,devices) in list(cells.items()):
        grouped=[]
        for key,items in groupby(devices,lambda d:d.name.rsplit('_',1)[0] if d.model=='re_ppo_sab_3t' else d.name):
            chain=list(items)
            # A tapped divider has an externally visible intermediate node.
            if len(chain)==1 or any(d.pins[1] in ports for d in chain[:-1]):
                grouped.extend(chain); continue
            model='chain_'+key[1:]
            nets=['a']+[f't{i}' for i in range(len(chain)-1)]+['b']
            segments=[d._replace(pins=[nets[i],nets[i+1],'sub']) for i,d in enumerate(chain)]
            cells[model]=(['a','b','sub'],segments)
            grouped.append(Device(key,[chain[0].pins[0],chain[-1].pins[1],'g'],model,[]))
        cells[name]=(ports,grouped)
    return cells


def coords(ports):
    return [(-80,20*i-10*(len(ports)-1)) for i in range(len(ports))]


def symbol(name,ports):
    h=len(ports)*10+5
    lines=[header+'K {type=subcircuit\nformat="@name @pinlist @symname"\ntemplate="name=X1"}', 'V {}','S {}','E {}',
           f'B 4 -60 -{h} 60 {h} {{}}',f'T {{{name}}} -60 {-h-20} 0 0 0.24 0.24 {{}}',f'T {{@name}} -60 {h+6} 0 0 0.21 0.21 {{layer=13}}']
    for pin,(x,y) in zip(ports,coords(ports)):
        lines.extend([f'B 5 -82.5 {y-2.5} -77.5 {y+2.5} {{name={pin} dir=inout}}',f'L 4 -80 {y} -60 {y} {{}}',f'T {{{pin}}} -54 {y-6} 0 0 0.22 0.22 {{}}'])
    return '\n'.join(lines)+'\n'


def sheet(name,cells):
    ports,devices=cells[name]
    titles={TOP:'Dual supply reset and discharge', 'rc_detect':'Reference and rail monitors','rc_cmp':'Input pair, mirror and output buffer','por_inv':'Core inverter'}
    title=titles.get(name,f'{len(devices)} series elements   /   {"  ".join(devices[0].params[:2])}')
    lines=[header+'K {}','V {}','S {}','E {}',f'T {{ICS55   /   {name}     {title}}} -260 -180 0 0 0.55 0.55 {{layer=4}}']
    for i,pin in enumerate(ports):
        lines.append(f'C {{iopin.sym}} -250 {i*40} 0 0 {{name=P{i} lab={pin}}}')
    for i,d in enumerate(devices):
        x,y=340*(i%5),250*(i//5)
        model=d.model
        inst=d.name
        if model in cells:
            pins=coords(cells[model][0]); path=model
        else:
            path='ics55_pr/'+model
            inst=inst[1:]
            if model.startswith(('re_','mom')):
                pins=[(0,-30),(0,30),(20,0)]
            elif model.startswith('vpnp'):
                pins=[(20,-30),(-20,0),(20,30)]
            else:
                dy=30 if model.startswith('pm') else -30
                pins=[(20,dy),(-20,0),(20,-dy),(20,0)]
                inst='M'+inst
        params=' '.join(d.params)
        lines.append(f'C {{{path}.sym}} {x} {y} 0 0 {{name={inst} {params}}}')
        assert len(pins)==len(d.pins)
        for j,((dx,dy),pin) in enumerate(zip(pins,d.pins)):
            xx,yy=x+dx,y+dy
            if dx==20 and dy==0:
                lines.append(f'N {xx} {yy} {xx+155} {yy} {{}}'); xx+=155
            lines.append(f'C {{lab_pin.sym}} {xx} {yy} 0 {int(dx>0)} {{name=L{i}_{j} lab={pin}}}')
    return '\n'.join(lines)+'\n'


def check(cells):
    BUILD.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ,XSCHEM_SHAREDIR=os.getenv('XSCHEM_SHAREDIR') or str(F/'x/usr/share/xschem'),XSCHEM_USER_LIBRARY_PATH=str(SCH))
    rc=os.getenv('XSCHEMRC') or str(F/'ics55/libs.tech/xschem/xschemrc')
    command=[os.getenv('XSCHEM') or str(F/'x/usr/bin/xschem'),'-n','-s','-q','-x','--no_x','--rcfile',rc,'-o',BUILD,SCH/(TOP+'.sch')]
    out=BUILD/(TOP+'.spice');out.unlink(missing_ok=True)
    with (BUILD/'netlist.log').open('w') as log:
        subprocess.run(command,cwd=SCH,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    text=out.read_text().replace('**.subckt','.subckt').replace('**.ends','.ends')
    actual=cells_from(text)
    assert set(cells)==set(actual),set(cells)^set(actual)
    def signature(d):
        return d.pins,d.model,sorted(p for p in d.params if p not in ['flag_cc=1','mismod_bjt=0'])
    for name,(ports,devs) in cells.items():
        pins,export=actual[name]
        assert ports==pins and len(devs)==len(export),(name,pins,ports,len(export),len(devs))
        for a,b in zip(devs,export):
            if signature(a)!=signature(b):raise ValueError((name,a,b))
    print('Xschem verified',len(cells),'sheets,',len(flatten(actual)),'devices')


if __name__=='__main__':
    cells=group_cells()
    if '--write' in sys.argv:
        SCH.mkdir(parents=True,exist_ok=True)
        for name,(ports,_) in cells.items():
            (SCH/(name+'.sym')).write_text(symbol(name,ports))
            (SCH/(name+'.sch')).write_text(sheet(name,cells))
    check(cells)
