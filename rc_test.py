"""Focused full-circuit RC regression. Run from the project root."""
import csv
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from itertools import product
from dual import run
from map_rc import generate, OUT


def cases():
    for mos,temp,c,i in [('tt',27,1.2,3.3),('ff',125,1.32,3.63),('ss',-40,1.08,2.97),
                         ('snfp',125,1.08,2.97),('fnsp',-40,1.32,3.63)]:
        for rc in ['tt','ff','ss']:
            yield mos,temp,c,i,'together',100,'tt',rc,rc
    for order, ramp in product(['core_first','io_first','together'],[100,0.1]):
        if order!='together' or ramp!=100:
            yield 'tt',27,1.2,3.3,order,ramp,'tt','tt','tt'
    for r,m in [('ff','ss'),('ss','ff')]:
        yield 'tt',27,1.2,3.3,'together',100,'tt',r,m


def regression(matrix, out=OUT, mode=True):
    with ThreadPoolExecutor(16) as pool:
        rows = list(pool.map(partial(run,rc=mode),matrix))
    with (out/'transient.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('mos temp_C core_V io_V order ramp_us bjt res mom status core_at_flag_V io_at_flag_V core_uA io_uA io_assert_V core_assert_V delay_min_us delay_max_us io_off_nA core_off_nA'.split())
        writer.writerows(rows)
    for r in rows:
        print(r[0],r[4:6],r[7:10],r[14:18])
    count = sum(r[9]=='PASS' for r in rows)
    print(f'{count}/{len(rows)} passed functional checks')
    return count==len(rows)


if __name__=='__main__':
    generate()
    raise SystemExit(not regression(cases()))
