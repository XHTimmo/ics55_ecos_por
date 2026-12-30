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
# The expanded capacitor bank occupies two rows below the devices.
expanded = sum(d.model=='mom_3t' for d in parts)>12
shift = 24000 if expanded else 0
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


# Put the hysteresis switches next to the comparator outputs they load.
placement = list(parts)
if expanded:
    for switch, last in [('Xdet_Xi','Xdet_Xio_Xn2'),('Xdet_Xc','Xdet_Xcore_Xn2')]:
        item = next(d for d in placement if d.name==switch)
        placement.remove(item)
        placement.insert(next(j for j,d in enumerate(placement) if d.name==last)+1,item)

x=4000
for d in placement:
    if len(d.pins)!=4:
        continue
    p=pars(d); w=p['w']; length=p['l']
    y=23000+shift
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
    for key,metal,dx,dy,_ in device(d.model,x,23000+shift):
        route(d.pins['CBE'.index(key)],x+dx,23000+shift+dy,x+dx+dict(B=-600,C=600,E=0)[key])
    x+=16000

# Separate M5 trunks carry the MOM terminals past the device row.
x=3000
row=0
for d in parts:
    if d.model!='mom_3t':
        continue
    p=pars(d)
    if expanded and not row and x>340000:
        row=1
        x=3000
    y=2800+row*24000
    args=dict(lf=p['lf'],nf=int(p['nf']),bm=1,tm=3,shielding=0)
    if row:
        # Shift each entire PCell to clear the first row's vertical MET5 wires.
        _,defaults,_,paint=(draw.DEVICES|extra2.DEVICES)[d.model]
        params=dict(defaults(d.model),**args,doports=1)
        offsets=[v[2] for v in paint(d.model,params).layers()[1] if v[4]]
        occupied=[a for group in buses.values() for a,_,m in group if m==5]
        while any(abs(x+dx-z)<450 for dx in offsets for z in occupied):
            x+=5
    for key,metal,dx,dy,_ in device(d.model,x,y,**args):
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
        p=pars(d); y=60000+shift
        device(d.model,x-225,y,w=p['w'],l=p['l'],guard=0)
        bot=y-255; top=y+round(p['l']*1000)+255
        if j==0:
            resistor_pin(d.pins[0],x,bot)
        if d.pins[1]=='ready':
            resistor_pin('ready',x,top if j%2==0 else bot)
        end=top if j%2==0 else bot
        if j+1==len(group):
            resistor_pin(d.pins[1],x,end)
        else:
            assert d.pins[1]==group[j+1].pins[0]
            box('MET1',x,end-80,x+1350,end+80)
        x+=1350
    x+=500

guard_width = 361 if x>353000 else 353
device('pguard',1500,57000+shift,w=guard_width,l=205)
for xx in (1425,1575+guard_width*1000): route('g',xx,57500+shift,xx)
cell.flatten(True)
order=ports+sorted(set(buses)-set(ports))
local_tracks = {}
if expanded:
    # The two comparators share local track heights in disjoint x intervals.
    for prefix,flag in [('Xdet_Xio_', 'Xdet_ib'),('Xdet_Xcore_', 'Xdet_cb')]:
        for j,net in enumerate([prefix+'src',prefix+'l',prefix+'out',flag]):
            local_tracks[net] = 48800+j*550
    local_tracks.update(io_ok=51100,core_ok=51800,Xdet_bias=52500)
for i,net in enumerate(order):
    y=local_tracks.get(net,37000+shift+i*480)
    assert y<56000+shift,(y,net)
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
