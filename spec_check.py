"""Screen falling thresholds separately from edge/level checks."""
import csv
import sys
from pathlib import Path

LIMITS = {'core': (.80,.90), 'io': (2.40,2.60)}


def check(row):
    out = dict(row, functional_status=row['status'])
    passed = row['status']=='PASS'
    for rail,(lo,hi) in LIMITS.items():
        value = row.get(rail+'_assert_V')
        status = 'MISSING' if value in (None,'') else 'PASS' if lo <= float(value) <= hi else 'LIMIT'
        out[rail+'_threshold_status'] = status
        passed &= status=='PASS'
    out['overall_status'] = 'PASS' if passed else 'FAIL'
    return out


def write_report(path, rows):
    rows = list(rows)
    if not rows:
        raise ValueError('Empty sweep')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    passed = sum(r['overall_status']=='PASS' for r in rows)
    print(f'{path}: {passed}/{len(rows)} within screening limits',flush=True)
    return passed == len(rows)


if __name__=='__main__':
    with Path(sys.argv[1]).open() as f:
        ok = write_report(Path(sys.argv[2]),map(check,csv.DictReader(f)))
    raise SystemExit(not ok)
