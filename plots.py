"""Render measured P2 data without a plotting dependency."""
import csv
from pathlib import Path

base=Path(__file__).parent
out=base/'reports'
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="620" viewBox="0 0 1120 620">','<rect width="1120" height="620" fill="#f6f8fb"/>','<g font-family="DejaVu Sans, sans-serif" fill="#162743">']

def text(x,y,s,n=15):
    svg.append(f'<text x="{x}" y="{y}" font-size="{n}">{s}</text>')


def line(a,b,c,d):
    svg.append(f'<path d="M{a} {b}L{c} {d}" stroke="#cbd6e3"/>')

text(38,45,'ICS55 POR    /    P2     •     1.2 V + 3.3 V',25)
text(38,80,'TT   /   27 °C   /   50 fF   /   typical interconnect   /   simultaneous start',16)
rows=[list(map(float,s.split())) for s in (base/'build/physical/runs/typ_both/wave.dat').read_text().splitlines()]
for t in range(0,141,20):
    x=116+6.6*t;line(x,102,x,311);text(x-5,334,t,13)
text(1058,334,'µs',13)
for idx,(label,rail,color) in enumerate([('Core',1.2,'#3865bf'),('IO',3.3,'#32856d'),('rst_n',1.2,'#c76626')]):
    y=158+idx*74;line(116,y,1040,y);text(38,y-26,label);text(38,y-7,f'{rail} V',12)
    data=' '.join(f'{116+6.6*r[0]*1e6:.2f},{y-46*r[idx+1]/rail:.2f}' for r in rows)
    svg.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.5" points="{data}"/>')
text(38,383,'IO falling threshold    /    local mismatch at TT, 27 °C',19)
for x0,label,file in [(116,'P1   •   seeds 1–100','p1_mismatch'),(443,'P2   •   seeds 1–100','p2_mismatch'),(770,'P2   •   seeds 1001–1100','holdout')]:
    text(x0,411,label,14)
    svg.append(f'<rect x="{x0}" y="474" width="270" height="30" fill="#cceee0"/>')
    for v in (2,2.4,2.6,3):
        y=489-(v-2.5)*150;line(x0,y,x0+270,y);text(x0-34,y+4,str(v),12)
    with (out/(file+'.csv')).open() as f:
        data=[float(row['io_down']) for row in csv.DictReader(f) if row['mode']=='all']
    for i,v in enumerate(data):
        color='#286e60' if 2.4<=v<=2.6 else '#c74931'
        svg.append(f'<circle cx="{x0+i*2.7:.1f}" cy="{489-(v-2.5)*150:.1f}" r="2.1" fill="{color}"/>')
text(38,600,'Green band  2.40–2.60 V     •     Each dot is one detector simulation. The four-threshold check is reported separately.',14)
(out/'summary.svg').write_text('\n'.join(svg+['</g></svg>']))
