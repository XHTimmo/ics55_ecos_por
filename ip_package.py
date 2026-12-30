"""Package the P3E engineering preview separately from the P2 archives."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
from tempfile import TemporaryDirectory

from ip_check import status
from ip_flow import WORK, ROOT
from optimize import netlist, VARIANTS
from views import TOP
from wave import CORNERS

VARIANT = 'p3e'
NAME = 'ics55_ecos_por-p3e-preview'
DIST = ROOT/'dist'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source_files():
    paths = (ROOT/'ip.files').read_text().splitlines()
    if len(set(paths))!=len(paths) or 'ip.files' not in paths:
        raise ValueError('Invalid source manifest')
    entries = {}
    for item in paths:
        src = ROOT/item
        if (item != str(Path(item)) or not src.resolve().is_relative_to(ROOT)
                or Path(item).is_absolute() or '..' in Path(item).parts or src.is_symlink()
                or Path(item).parts[0] in ('build','internal','dist','.git','local.mk')):
            raise ValueError(item)
        entries[item] = src.read_bytes()
    return entries


def internal_files():
    files = ['candidate.sp','build/xschem/'+TOP+'.spice','build/xschem/netlist.log']
    files.extend(str(p.relative_to(WORK)) for p in (WORK/'analog/xschem').glob('*')
                 if p.suffix in ('.sch','.sym'))
    for name in ('cell.v','sync_ics55.v','sync.v','top.v','timing.csv','mapped.log','synth.log'):
        files.append('build/'+name)
    files.extend('build/'+p.name for p in (WORK/'build').glob('*.sta'))
    physical = ['core.gds','core.cdl','core.spice','ports.json',TOP+'.lib',TOP+'.lef',
                'ant.log','ant.lyrdb','drc.log','drc.lyrdb','lvs.log','lvs.erc.lyrdb','lvs.lvsdb',
                'ext.cdl','reduced.cdl','connectivity.csv','reduced.csv','summary_core.csv','post.csv']
    for corner in CORNERS:
        physical.extend(corner+suffix for suffix in ('.spice','.reduced.spice','.log','.reduce.log'))
    for family, names in [('runs',[f'{n}_{o}' for n in ['core',*CORNERS] for o in ['both','io','core']]),
                          ('dynamic',[f'{n}_{t}' for n in CORNERS for t in [1,3,6,10]])]:
        for name in names:
            for leaf in ['wave.dat','test.cir','log']+(['events.csv'] if family=='runs' else []):
                physical.append(f'{family}/{name}/{leaf}')
    files.extend('build/physical/'+name for name in physical)
    entries = {}
    for item in files:
        path = WORK/item
        if path.is_symlink() or not path.resolve().is_relative_to(WORK):
            raise ValueError(item)
        entries[f'build/{WORK.name}/'+item] = path.read_bytes()
    # The simulator model include files, KPEX adapter, and PDK are deliberately excluded.
    return entries


def archive(kind, files):
    manifest = ''.join(f'{digest(files[k])}  {k}\n' for k in sorted(files)).encode()
    files[f'{kind}.sha256'] = manifest
    path = DIST/f'{NAME}-{kind}.tar.gz'
    with path.open('wb') as stream, gzip.GzipFile(filename='',mode='wb',fileobj=stream,mtime=0) as gz:
        with tarfile.open(fileobj=gz,mode='w') as tar:
            for name,data in sorted(files.items()):
                info=tarfile.TarInfo(f'{NAME}/{name}')
                info.size=len(data)
                tar.addfile(info,io.BytesIO(data))
    path.with_name(path.name+'.sha256').write_text(f'{digest(path.read_bytes())}  {path.name}\n')
    return path


def unpack(path, target, kind):
    if digest(path.read_bytes())!=path.with_name(path.name+'.sha256').read_text().split()[0]:
        raise ValueError(path)
    with tarfile.open(path) as tar:
        for item in tar:
            dest = target/item.name
            if not item.isfile() or dest.exists() or not dest.resolve().is_relative_to(target/NAME):
                raise ValueError(item.name)
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(tar.extractfile(item).read())
    root=target/NAME
    for line in (root/f'{kind}.sha256').read_text().splitlines():
        expected, name = line.split('  ',1)
        if not (root/name).resolve().is_relative_to(root) or digest((root/name).read_bytes())!=expected:
            raise ValueError(name)
    return root


def verify_rebuild():
    # Rebuild only geometry and schematics in a temporary tree. The archived
    # full and reduced PEX graphs must both match the new device hierarchy.
    with TemporaryDirectory() as tmp:
        work=Path(tmp)/WORK.name
        work.mkdir()
        for name in ('views.py','layout.py','macro.py','integration.py','connectivity.py',
                     'wave.py','verify.py','schematic.py','Makefile','map_rc.py'):
            (work/name).write_bytes((ROOT/name).read_bytes())
        for name in ('por.sp','rc_source.sp'):
            (work/'analog').mkdir(exist_ok=True)
            (work/'analog'/name).write_bytes((ROOT/'analog'/name).read_bytes())
        inv=(ROOT/'analog/por.sp').read_text().split('.ends por_inv')[0]+'.ends por_inv\n'
        source=netlist(VARIANTS[VARIANT],VARIANT).split('.ends por_mom_scaled\n',1)[1]
        candidate=inv+source.replace('por_mom_scaled','mom_3t')
        if candidate!=(WORK/'candidate.sp').read_text():
            raise ValueError('Rebuild stale schematic before packaging')
        (work/'candidate.sp').write_text(candidate)
        (work/'internal').mkdir()
        for directory in ('macro','pex'):
            (work/'internal'/directory).symlink_to(WORK/'build/physical',target_is_directory=True)
        subprocess.run(['make','layout'],cwd=work,check=True)
        subprocess.run(['python3','schematic.py','--write'],cwd=work,check=True)
        for path in (work/'analog/xschem').iterdir():
            if path.suffix in ('.sch','.sym') and path.read_bytes()!=(WORK/'analog/xschem'/path.name).read_bytes():
                raise ValueError(path.name)
        subprocess.run(['make','ip-xor'],cwd=work,check=True)


def main():
    DIST.mkdir(exist_ok=True)
    result=status(VARIANT)
    report_dir = ROOT/'reports'/('ip' if VARIANT=='p3e' else 'ip_r5')
    if result!=json.loads((report_dir/'status.json').read_text()):
        raise ValueError('Review the changed status before packaging')
    for name in ('connectivity.csv','reduced.csv','post.csv','summary_core.csv','timing.csv'):
        folder=WORK/'build' if name=='timing.csv' else WORK/'build/physical'
        if (folder/name).read_bytes()!=(report_dir/name).read_bytes():
            raise ValueError(f'Review the changed report before freezing {name}')
    verify_rebuild()
    subprocess.run(['make','replay','gate-replay','mapped-replay',
                    'REPLAY_DIR=build/physical','MAPPED_DIR=build'],cwd=WORK,check=True)
    public=source_files()
    public['IP_STATUS.json']=(json.dumps(result,indent=2)+'\n').encode()
    source=archive('source',public)
    restricted=internal_files()
    restricted['source.ref']=digest(public['source.sha256']).encode()+b'\n'
    internal=archive('internal',restricted)
    with TemporaryDirectory() as tmp:
        target=Path(tmp)
        root=unpack(source,target,'source')
        subprocess.run(['make','ip-test'],cwd=root,check=True)
        unpack(internal,target,'internal')
        if digest((root/'source.sha256').read_bytes())!=(root/'source.ref').read_text().strip():
            raise ValueError('Mixed source and internal versions')
        subprocess.run(['python3','ip_check.py',*(['--r5'] if VARIANT=='p3dR5' else [])],cwd=root,check=True)
        if json.loads((root/'IP_STATUS.json').read_text()) != result:
            raise ValueError('Stale status')
        subprocess.run(['make','replay','gate-replay','mapped-replay',
            f'REPLAY_DIR=build/{WORK.name}/build/physical',f'MAPPED_DIR=build/{WORK.name}/build'],cwd=root,check=True)
    print('PASS source and restricted preview package round-trip',source,internal)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--r5',action='store_true')
    if parser.parse_args().r5:
        VARIANT = 'p3dR5'
        NAME = 'ics55_ecos_por-p3dR5-preview'
        WORK = ROOT/'build/ip_p3dR5'
    main()
