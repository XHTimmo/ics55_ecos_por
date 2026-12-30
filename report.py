"""Check the proposed POR limits and summarize the three transistor-level runs."""
import csv
from pathlib import Path
from math import isfinite

BUILD = Path(__file__).resolve().parent / 'build'


def load(name, count, keys, status=None):
    with (BUILD / name / 'results.csv').open() as f:
        rows = list(csv.DictReader(f))
    cases = {tuple(row[k] for k in keys) for row in rows}
    if len(rows) != count or len(cases) != count:
        raise SystemExit(f'{name}: missing or duplicate cases')
    if status and any(r['status'] != status for r in rows):
        raise SystemExit(f'{name}: failed transitions, see build/{name}/results.csv')
    return rows


def check(rows, key, low=None, high=None):
    values = [float(r[key]) for r in rows]
    if not all(map(isfinite, values)):
        raise SystemExit(f'{key}: nonfinite measurement')
    failed = sum((low is not None and v < low) or (high is not None and v > high) for v in values)
    print(f'{key:20} {min(values):10.5f} .. {max(values):10.5f}', end='')
    if low is not None or high is not None:
        print(f'   {failed}/{len(values)} outside target', end='')
    print()
    return failed


if __name__ == '__main__':
    detector = load('detect',135,'mos bjt temp_C io_V'.split(),'OK')
    full = load('precision',462,'mos temp_C core_V io_V order ramp_us bjt'.split(),'PASS')
    steady = load('standby',61,'mos temp_C core_V io_V'.split())
    failures = 0
    print('Detector, independent slow ramps (V)')
    for key, lo, hi in [('core_up',0.90,1.00),('core_down',0.80,0.90),
                        ('io_up',2.60,2.80),('io_down',2.40,2.60)]:
        failures += check(detector,key,lo,hi)
    print('Full circuit, 462 functional cases, 6 us brownout and release delay')
    failures += check(full,'core_assert_V',0.80,0.90)
    failures += check(full,'io_assert_V',2.40,2.60)
    for key in ['delay_min_us','delay_max_us','core_off_nA','io_off_nA']:
        check(full,key)
    print('Standby, 149 us supply current and partial power-down')
    failures += check(steady,'sum_uA',0,5)
    for key in ['core_off_nA','io_off_nA','core_float_V','io_float_V']:
        check(steady,key)
    raise SystemExit(bool(failures))
