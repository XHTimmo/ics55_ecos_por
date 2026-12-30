"""Compare regenerated GDS, macro interfaces and archived extracted topology."""
from pathlib import Path
import klayout.db as k
from connectivity import verify,signature,nx
from views import ROOT,physical,flatten,TOP
from wave import CORNERS

build=ROOT/'build/physical'
archive=ROOT/'internal/macro'
for filename in ['core.cdl','core.spice','ports.json',TOP+'.lef',TOP+'.lib']:
    assert (build/filename).read_bytes()==(archive/filename).read_bytes(),filename


def shapes(folder):
    ly=k.Layout();ly.read(str(folder/'core.gds'))
    assert ly.dbu==.001 and ly.top_cell().name==TOP
    cells={};labels=[]
    for idx in ly.layer_indexes():
        key=ly.get_info(idx).to_s(); geo=ly.top_cell().shapes(idx)
        cells[key]=k.Region(geo).merged()
        labels.extend((key,s.text.to_s()) for s in geo.each() if s.is_text())
    return cells,sorted(labels)


a,x=shapes(build);b,y=shapes(archive)
assert a.keys()==b.keys() and x==y
for key in a:
    assert (a[key]^b[key]).is_empty(),key
print('PASS GDS polygon XOR and text',len(a),'layers',len(x),'labels')
ref=signature(flatten(physical()),nx.utils.UnionFind())
for c in CORNERS:
    for suffix in ['.spice','.reduced.spice']:
        verify(ROOT/'internal/pex'/(c+suffix),ref)
