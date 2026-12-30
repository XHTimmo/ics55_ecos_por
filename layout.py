"""ICsprout55 POR hard macro, all coordinates in drawn nm."""
from collections import defaultdict
from itertools import groupby
import klayout.db as k
from ics55_pycell_lib import draw,extra2,layout,tech
from views import TOP,ROOT,physical,flatten,cdl

out=ROOT/'build/physical'
out.mkdir(exist_ok=True,parents=True)
ly=k.Layout()
ly.dbu=.001
cell=ly.create_cell(TOP)
parts=flatten(physical())
buses=defaultdict(list)
ports=['c','io','g','rst']


def box(layer,x1,y1,x2,y2):
    cell.shapes(ly.layer(*tech.LAYERS[layer])).insert(k.Box(x1,y1,x2,y2))


def via(x,y,n):
    box('VIA'+str(n),x-45,y-45,x+45,y+45)
    for j in (n,n+1):
        w=150 if j==2 else 95
        box('MET'+str(j),x-w,y-95,x+w,y+95)


def device(dev,x,y,**kw):
    _,defaults,check,paint=(draw.DEVICES|extra2.DEVICES)[dev]
    p=defaults(dev); p.update(kw,doports=0)
    q=check(dev,p)
    for key in kw:
        if p[key]!=q[key]:
            raise ValueError((dev,key,p[key],q[key]))
    unit=ly.create_cell('p'+str(ly.cells()))
    layout.insert(paint(dev,p),ly,unit)
    cell.insert(k.CellInstArray(unit.cell_index(),k.Trans(x,y)))
    return [v for v in paint(dev,dict(p,doports=1)).layers()[1] if v[4]]


def pars(d):
    return {s.split('=')[0]:float(s.split('=')[1].rstrip('u')) for s in d.params}


def route(net,x,y,track,metal='MET1'):
    if metal=='MET1':
        via(x,y,1)
    box('MET2',min(x,track)-95,y-95,max(x,track)+95,y+95)
    via(track,y,2)
    buses[net].append((track,y,3))


x=4000
for d in parts:
    if len(d.pins)!=4:
        continue
    p=pars(d); w=p['w']; length=p['l']
    y=23000
    points=device(d.model,x,y,w=w,l=length,nf=1,gc='top',guard=0)
    pm=d.model.startswith('p')
    od='od3p3' in d.model
    device('ntap' if pm else 'ptap',x-1350,y,mv=int(od))
    if pm:
        box('NW',x-1500,y-440,x+100,y+650)
    if od:
        for layer in (['NW','TGOX'] if pm else ['TGOX']):
            box(layer,x-1500,y-440,x+round(length*1000)+860,y+round(w*1000)+440)
    for key,metal,dx,dy,_ in points+[('B','MET1',-1100,250,None)]:
        offset=dict(B=-1100,S=-600,G=-100,D=max(1550,dx+350))[key]
        route(d.pins['DGSB'.index(key)],x+dx,y+dy,x+offset,metal)
    x+=max(4200,round(length*1000)+3400)
for d in parts:
    if not d.model.startswith('vpnp'):
        continue
    for key,metal,dx,dy,_ in device(d.model,x,23000):
        route(d.pins['CBE'.index(key)],x+dx,23000+dy,x+dx+dict(B=-600,C=600,E=0)[key])
    x+=16000

# Separate M5 trunks carry the MOM terminals past the device row.
x=3000
for d in parts:
    if d.model!='mom_3t':
        continue
    p=pars(d); y=2800
    for key,metal,dx,dy,_ in device(d.model,x,y,lf=p['lf'],nf=int(p['nf']),bm=1,tm=3,shielding=0):
        nx=x+dx
        if key=='B':
            yy=y+dy
            via(nx,yy,1)
        else:
            yy=y-360
            box('MET2',nx-70,yy-95,nx+70,y+50)
        for n in (2,3,4): via(nx,yy,n)
        for m in ('MET3','MET4'):
            box(m,nx-150,yy-95,nx+150,yy+95)
        buses[d.pins[['PLUS','MINUS','B'].index(key)]].append((nx,yy,5))
    x+=round(p['lf']*1000)+3500

# Alternate end connections on adjacent strips. The substrate uses the common pickup ring.
def resistor_pin(net,xx,yy):
    tracks=[a for group in buses.values() for a,_,m in group if m==3]
    lane=min((xx+j for j in range(-2500,2501,5) if all(abs(xx+j-z)>=330 for z in tracks)),key=lambda a:abs(xx-a))
    route(net,xx,yy,lane)

x=3500
resistors=[d for d in parts if d.model=='re_ppo_sab_3t']
for name,chain in groupby(resistors,lambda d:d.name.rsplit('_',1)[0]):
    group=list(chain)
    for j,d in enumerate(group):
        p=pars(d); y=60000
        device(d.model,x-225,y,w=p['w'],l=p['l'],guard=0)
        bot=y-255; top=y+round(p['l']*1000)+255
        if j==0:
            resistor_pin(d.pins[0],x,bot)
        end=top if j%2==0 else bot
        if j+1==len(group):
            resistor_pin(d.pins[1],x,end)
        else:
            assert d.pins[1]==group[j+1].pins[0]
            box('MET1',x,end-80,x+1350,end+80)
        x+=1350
    x+=500

device('pguard',1500,57000,w=353,l=205)
for xx in (1425,354575): route('g',xx,57500,xx)
cell.flatten(True)
order=ports+sorted(set(buses)-set(ports))
for i,net in enumerate(order):
    y=37000+i*480
    assert y<56000,(y,net)
    pts=buses[net]
    for xx,yy,m in pts:
        box('MET'+str(m),xx-90,min(yy,y)-90,xx+90,max(yy,y)+90)
        via(xx,y,min(m,4))
    lo=400 if net in ports else min(z[0] for z in pts)-150
    box('MET4',lo,y-100,max(z[0] for z in pts)+150,y+100)
    if net in ports:
        box('MET4pin',500,y-90,1000,y+90)
        cell.shapes(ly.layer(*tech.LAYERS['MET4'])).insert(k.Text(net,k.Trans(750,y)))
print(len(parts),'devices',len(buses),'buses',cell.bbox(),x)
opts=k.SaveLayoutOptions();opts.gds2_write_timestamps=False
ly.write(str(out/'core.gds'),opts)
(out/'core.cdl').write_text(cdl(parts))
(out/'core.spice').write_text('* POR physical\n.subckt '+TOP+' c io g rst\n'+'\n'.join(' '.join([d.name,*d.pins,d.model,*d.params]) for d in parts)+'\n.ends '+TOP+'\n')
