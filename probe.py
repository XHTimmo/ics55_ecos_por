"""Measure both partial brownouts, using instantaneous supply-relative thresholds."""
from bisect import bisect_left

NODES = 'c io rst xp.core_ok xp.io_ok xp.good xp.inhibit xp.fast xp.ifast xp.timer xp.xdet.sc xp.xdet.si xp.xdet.ref xp.xdet.h'.split()


def crossing(rows, index, rail):
    for a, b in zip(rows, rows[1:]):
        x, y = a[index] - a[rail]/2, b[index] - b[rail]/2
        if x > 0 >= y:
            return [v + (w-v)*x/(x-y) for v, w in zip(a, b)]
    return None


def measure(path, starts, fall, end, *, hold_us=2, recovery=False):
    with path.open() as f:
        rows = [list(map(float, line.split())) for line in f]
    for r in rows:
        r[0] *= 1e6
    times = [r[0] for r in rows]
    if not rows or times[-1] < end-0.001 or any(len(r) != len(NODES)+1 for r in rows):
        raise ValueError(f'Incomplete transient in {path}')
    edges = []
    for r in rows:
        if r[1] >= .4 and (r[3] > r[1]/2) != bool(len(edges)%2):
            edges.append(r[0])
    a, b = starts
    windows = [(1,a-1)]
    for start, stop in [(a,b),(b,end)]:
        windows.extend([(start,start+fall+hold_us/2),(start+fall+hold_us,stop-1)])
    ok = len(edges)==5 and all(lo <= t <= hi for t,(lo,hi) in zip(edges,windows))
    result = {}
    for name, start, rail, flag, fast in [('io',a,2,5,9),('core',b,1,4,8)]:
        rise = start+fall+hold_us
        segment = rows[bisect_left(times,start)-1:bisect_left(times,rise)]
        ok &= all(r[3] <= .1*r[1] for r in segment if r[0] >= start+fall+hold_us/2)
        if recovery:
            # Evaluate from the end of the 100 ns ramp, including early releases.
            stop = b if name=='io' else end
            events = [t for t in edges if start <= t < stop]
            delay = events[1]-(rise+.1) if len(events)==2 else None
            result[name+'_edges'] = len(events)
            result[name+'_release_us'] = round(delay,6) if delay is not None else ''
            result[name+'_timer_V'] = round(rows[bisect_left(times,rise-1e-7)][10],6)
            result[name+'_hold_status'] = 'PASS' if delay is not None and delay>=5 else 'FAIL'
        for label, idx, ref in [('flag',flag,2),('good',6,1),('assert',3,1)]:
            hit = crossing(segment,idx,ref)
            result[f'{name}_{label}_V'] = round(hit[rail],6) if hit else ''
            result[f'{name}_{label}_us'] = round(hit[0]-start,6) if hit else ''
        result[f'{name}_fast_peak_V'] = round(max(r[fast] for r in segment),6)
    if recovery:
        result['hold_us'] = hold_us
        held = all(result[rail+'_hold_status']=='PASS' for rail in ('io','core'))
        result['recovery_status'] = 'PASS' if ok and held else 'FAIL'
    result['status'] = 'PASS' if ok else 'FAIL'
    return result
