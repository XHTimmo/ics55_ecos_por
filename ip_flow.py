"""Stage the experimental POR in a private build tree, separate from P2."""
import argparse
import shutil
import subprocess
import sys
from optimize import prepare
from verify import ROOT
from views import cells_from, flatten

WORK = ROOT/'build/ip_p3e'
VARIANT = 'p3e'


def stage():
    WORK.mkdir(parents=True, exist_ok=True)
    for name in ('views.py','macro.py','layout.py','schematic.py','pv.sh','pex.py',
                 'connectivity.py','reduce.py','wave.py','verify.py','Makefile','map_rc.py',
                 'timing.py','replay.py','integration.py'):
        shutil.copyfile(ROOT/name,WORK/name)
    for directory in ('models','rtl','tests'):
        shutil.copytree(ROOT/directory,WORK/directory,dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('__pycache__'))
    if (ROOT/'local.mk').is_file():
        shutil.copyfile(ROOT/'local.mk',WORK/'local.mk')
    (WORK/'analog').mkdir(exist_ok=True)
    for name in ('por.sp','rc_source.sp'):
        shutil.copyfile(ROOT/'analog'/name,WORK/'analog'/name)
    subprocess.run([sys.executable,'map_rc.py'],cwd=WORK,check=True)
    if not (ROOT/'build/p3/base/build/p2rc/sim.sp').is_file():
        subprocess.run([sys.executable,'optimize.py','baseline'],cwd=ROOT,check=True)
    source = prepare(VARIANT)/'build/p2rc/sim.sp'
    inv = (ROOT/'analog/por.sp').read_text().split('.ends por_inv')[0]+'.ends por_inv\n'
    text = inv+source.read_text().split('.ends por_mom_scaled\n',1)[1].replace('por_mom_scaled','mom_3t')
    parts = flatten(cells_from(text))
    if len(parts)!={'p3e':331,'p3dR5':313}[VARIANT] or len({d.name.lower() for d in parts})!=len(parts):
        raise ValueError('Unexpected candidate device set')
    (WORK/'candidate.sp').write_text(text)


def make(*targets):
    subprocess.run(['make',*targets],cwd=WORK,check=True)


def replay():
    make('replay','gate-replay','mapped-replay','REPLAY_DIR=build/physical','MAPPED_DIR=build')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target',choices=['schematic','layout','pv','pex','cosim-pex','digital','all'])
    parser.add_argument('--r5',action='store_true')
    args=parser.parse_args()
    if args.r5:
        VARIANT = 'p3dR5'
        WORK = ROOT/'build/ip_p3dR5'
    stage()
    subprocess.run([sys.executable,'schematic.py','--write'],cwd=WORK,check=True)
    if args.target in ('digital','all'):
        make('test','timing')
    if args.target == 'all':
        make('pex')
        make('cosim-pex')
        subprocess.run([sys.executable,'ip_post.py',*(['--r5'] if args.r5 else [])],cwd=ROOT,check=True)
        replay()
    elif args.target not in ('schematic','digital'):
        make(args.target)
