"""Full compensated POR regression with independent rail sequencing."""
import csv
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from itertools import product
from dual import run, BUILD

if __name__ == '__main__':
    orders = ('core_first','io_first','together')
    cases = list(product(['tt','ff','ss','fnsp','snfp'],[-40,27,125],[1.08,1.32],[2.97,3.63],orders,[0.1,100],['tt']))
    cases.extend(product(['tt'],[27],[1.2],[3.3],orders,[0.1,100],['tt']))
    cases.extend(product(['ff','ss'],[-40,125],[1.08,1.32],[2.97,3.63],orders,[100],['ff','ss']))
    with ThreadPoolExecutor(16) as pool:
        rows = list(pool.map(partial(run,precision=True),cases))
    with (BUILD/'precision/results.csv').open('w',newline='') as output:
        writer = csv.writer(output)
        writer.writerow('mos temp_C core_V io_V order ramp_us bjt status core_at_flag_V io_at_flag_V core_uA io_uA io_assert_V core_assert_V delay_min_us delay_max_us io_off_nA core_off_nA'.split())
        writer.writerows(rows)
    count = sum(r[7]=='PASS' for r in rows)
    print(f'{count}/{len(rows)} passed')
    raise SystemExit(count != len(rows))
