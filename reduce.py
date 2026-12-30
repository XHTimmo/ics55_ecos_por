"""Preserve full extracted views and reduce short time constants for transient runs."""
import subprocess,sys,csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from connectivity import verify,signature,nx
from views import physical,flatten
from wave import WORK,CORNERS


def reduce(c):
    with (WORK/(c+'.reduce.log')).open('w') as log:
        subprocess.run([Path(sys.executable).parent/'netlist','reduce',WORK/(c+'.spice'),'--ticer-tau','1p','-o',WORK/(c+'.reduced.spice')],stdout=log,stderr=subprocess.STDOUT,check=True)


if __name__=='__main__':
    ref=signature(flatten(physical()),nx.utils.UnionFind())
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(reduce,CORNERS))
    with (WORK/'reduced.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('corner devices nets wire_R wire_C'.split())
        for c in CORNERS:
            w.writerow(verify(WORK/(c+'.reduced.spice'),ref))
