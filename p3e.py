"""P3E schematic experiment: compensated sense nodes and independent timer clears."""
import re


def transform(text):
    result = []
    in_cmp = False
    changed = set()
    sizes = {'Xtail': (2.1, 3), 'Xa': (.6, .6), 'Xb': (.6, .6),
             'Xl': (.55, .55), 'Xr': (.55, .55), 'Xp': (1.9, 3),
             'Xn': (.5, .55), 'Xp2': (.5, .5), 'Xn2': (.5, .5)}

    def caps(label, a, b, length, count):
        for j in range(count):
            result.append(f'X{label}_{j} {a} {b} g por_mom_scaled lf={length}u '
                          'nf=80 bm=1 tm=3 mr=1 shielding=0')

    for line in text.splitlines():
        name = line.partition(' ')[0]
        if line.startswith('.subckt rc_cmp '):
            in_cmp = True
        elif line == '.ends rc_cmp':
            in_cmp = False
        elif in_cmp and name in sizes:
            w, l = sizes[name]
            line, count = re.subn(r' w=[\d.]+u l=[\d.]+u ', f' w={w}u l={l}u ', line)
            if count != 1:
                raise ValueError(line)
            changed.add(name)
        elif line.startswith('.subckt rc_detect '):
            # Expose an existing bias-string tap to block false good at low IO.
            line += ' net_Rbias_11'
            changed.add('detector')
        elif line.startswith('XRbias_12 net_Rbias_11 '):
            changed.add('tap')
        elif line == 'Xdet c io g core_ok io_ok rc_detect':
            line = 'Xdet c io g core_ok io_ok ready rc_detect'
            changed.add('instance')
        elif line.startswith('Xi mid io_ok '):
            line = line.replace('mid io_ok g g', 'mid io_ok lower g')
            result.append(line)
            line = 'Xready lower ready g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1'
            changed.add('ready')
        elif name == 'XCbias_0':
            caps('Cbias', 'io', 'bias', 16.9, 10)
            changed.add('bias')
            continue
        elif line.startswith(('Xi fi ib ', 'Xc fc cb ')):
            line = line.replace('w=1u', 'w=0.5u')
        elif line == '.ends rc_detect':
            caps('capsi', 'si', 'g', 20.5, 8)
            caps('capsc', 'sc', 'g', 18.0, 2)
            changed.add('sense')
        elif name == 'Xforce':
            result.extend([line,
                'Xip io_bad io_ok io io pmod3p3_lp w=0.5u l=0.5u nf=1 mr=1',
                'Xin io_bad io_ok g g nmod3p3_lp w=0.5u l=0.5u nf=1 mr=1'])
            line = 'Xiforce timer io_bad g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1'
            changed.add('clear')
        result.append(line)
    if changed != set(sizes) | {'ready','bias','sense','clear','tap','detector','instance'}:
        raise ValueError('Unexpected detector netlist')
    return '\n'.join(result)+'\n'
