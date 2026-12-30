"""Convert electrical transitions to picoseconds and replay RTL or synthesized flops."""
import csv,sys,subprocess,os
from pathlib import Path
from verify import BUILD,ROOT


def run(src,binary):
    sim=os.environ.get('VVP') or 'vvp'
    rows=list(csv.DictReader((src/'summary_core.csv').open()))
    matrix={(r['netlist'],r['order']) for r in rows}
    assert len(rows)==18 and matrix=={(n,o) for n in ('core','typ','cbest','cworst','rcbest','rcworst') for o in ('both','io','core')}
    for row in rows:
        assert row['status']=='PASS',row
        name=row['netlist']+'_'+row['order']
        path=BUILD/'replay'/(name+'.txt');path.parent.mkdir(exist_ok=True,parents=True)
        events=list(csv.reader((src/'runs'/name/'events.csv').open()))
        assert len(events)==5
        path.write_text(''.join(f'{round(float(event[0])*1e6)}\n' for event in events))
        subprocess.run([sim,binary,'+stimulus='+str(path)],check=True)


if __name__=='__main__':
    run(Path(sys.argv[1]),sys.argv[2])
