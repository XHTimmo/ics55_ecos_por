"""Characterize mapped passives with the existing detector and standby fixtures."""
from concurrent.futures import ThreadPoolExecutor
import csv
from functools import partial
import characterize
import standby
from map_rc import OUT
from rc_test import cases


def run():
    matrix = list(cases())
    # Unique PVT combinations used by the transient suite.
    dc = list(dict.fromkeys((m,t,c,i,r,k) for m,t,c,i,_,_,b,r,k in matrix))
    detect = [(m,'tt',t,i,r,k) for m,t,c,i,r,k in dc]
    tests = [('detect', characterize.measure, detect,
              'mos bjt temp_C io_V res mom status io_up io_down core_up core_down detector_uA'),
             ('standby', standby.run, dc,
              'mos temp_C core_V io_V res mom core_uA io_uA sum_uA core_off_nA io_off_nA core_float_V io_float_V rst_core_float_V rst_io_float_V')]
    for name, fn, inputs, header in tests:
        with ThreadPoolExecutor(16) as pool:
            rows = list(pool.map(partial(fn,rc=True),inputs))
        with (OUT/f'{name}.csv').open('w',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(header.split())
            writer.writerows(rows)
        print(name,len(rows),'cases',flush=True)
        if any('FAIL' in row for row in rows):
            raise SystemExit(f'Incomplete measurements in {name}')


if __name__=='__main__':
    run()
