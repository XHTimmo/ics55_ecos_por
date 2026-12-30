"""Deterministic source and restricted-view archives with independent manifests."""
import csv,hashlib,io,gzip,subprocess,sys,tarfile,tempfile,shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parent
VERSION=(ROOT/'VERSION').read_text().strip()
NAME='ics55_ecos_por'
DIST=ROOT/'dist'
INTERNAL=ROOT/'internal'
PHYS=ROOT/'build/physical'
CORNERS=['typ','cbest','cworst','rcbest','rcworst']


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def sources():
    files=(ROOT/'source.files').read_text().splitlines()
    if len(set(files))!=len(files): raise ValueError('duplicate path')
    for entry in files:
        f=ROOT/entry
        if not f.is_file() or f.is_symlink() or not f.resolve().is_relative_to(ROOT) or f.relative_to(ROOT).parts[0] in {'build','internal','dist','local.mk'}:
            raise ValueError(entry)
    return files


def collect():
    paths={}
    for item in ('core.gds','core.cdl','core.spice','ports.json','ics55_por_rc.lib','ics55_por_rc.lef'):
        paths['macro/'+item]=PHYS/item
    for item in ['drc.log','ant.log','lvs.log','drc.lyrdb','ant.lyrdb','lvs.lvsdb','lvs.erc.lyrdb','ext.cdl','reduced.cdl','connectivity.csv','reduced.csv','summary_core.csv']:
        paths['evidence/'+item]=PHYS/item
    for name in ['core',*CORNERS]:
        if name!='core':
            for ext in ['.spice','.reduced.spice','.reduce.log','.log']:
                paths['pex/'+name+ext]=PHYS/(name+ext)
        for order in ['both','io','core']:
            for leaf in ('events.csv','wave.dat','log','test.cir'):
                rel=f'runs/{name}_{order}/{leaf}'
                paths['evidence/'+rel]=PHYS/rel
    for item in ['samples.csv','summary.txt']:
        paths['evidence/mc/'+item]=ROOT/'build/mc'/item
    paths['evidence/ics55_por_rc.spice']=ROOT/'build/xschem/ics55_por_rc.spice'
    paths['evidence/pvt.csv']=ROOT/'build/p2rc/transient.csv'
    paths['evidence/mc/holdout.csv']=ROOT/'build/mc_1001/samples.csv'
    for path in (ROOT/'build').glob('*.sta'):
        paths['digital/sta/'+path.name]=path
    for item in ['sync.v','top.v','synth.log','cell.v','sync_ics55.v','mapped.log','timing.csv']:
        paths['digital/'+item]=ROOT/'build'/item
    if any(not f.is_file() or not f.stat().st_size for f in paths.values()):
        raise SystemExit([str(f) for f in paths.values() if not f.is_file() or not f.stat().st_size])
    for path,src in paths.items():
        dest=INTERNAL/path;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(src,dest)
    (INTERNAL/'VERSION').write_text(VERSION+'\n')
    (INTERNAL/'source.sha256').write_text(''.join(f'{digest(ROOT/p)}  {p}\n' for p in sorted(sources())))
    (INTERNAL/'MANIFEST.sha256').write_text(''.join(f'{digest(INTERNAL/p)}  {p}\n' for p in sorted([*paths,'VERSION','source.sha256'])))
    evidence()


def evidence():
    for base,listing in [(INTERNAL,INTERNAL/'MANIFEST.sha256'),(ROOT,INTERNAL/'source.sha256')]:
        for row in listing.read_text().splitlines():
            h,path=row.split('  ',1)
            if not (base/path).resolve().is_relative_to(base) or digest(base/path)!=h:
                raise ValueError(path)
    if (INTERNAL/'VERSION').read_text().strip()!=VERSION: raise ValueError('version mismatch')
    import xml.etree.ElementTree as ET
    ev=INTERNAL/'evidence'
    for name,total in [('drc',629),('ant',28)]:
        assert not ET.parse(ev/(name+'.lyrdb')).findall('.//item')
        assert f'{total} rules executed, 0 failed' in (ev/(name+'.log')).read_text()
    assert 'Congratulations! Netlists match' in (ev/'lvs.log').read_text()
    assert len(ET.parse(ev/'lvs.erc.lyrdb').findall('.//item'))==6
    for name in ['connectivity','reduced']:
        rows=list(csv.DictReader((ev/(name+'.csv')).open()))
        assert len(rows)==5 and {r['corner'].split('.')[0] for r in rows}==set(CORNERS)
        assert all(int(r['devices'])==305 and int(r['nets'])==264 for r in rows)
    rows=list(csv.DictReader((ev/'summary_core.csv').open()))
    assert len(rows)==18 and all(r['status']=='PASS' for r in rows)
    for row in rows:
        events=list(csv.reader((ev/'runs'/(row['netlist']+'_'+row['order'])/'events.csv').open()))
        assert len(events)==5
        for j,k,key in [(0,0,'release_us'),(1,2,'io_drop_V'),(3,1,'core_drop_V')]:
            assert abs(float(events[j][k])-float(row[key]))<1e-6
    for archived,report in [(ev/'pvt.csv','pvt'),(ev/'summary_core.csv','trajectories'),(ev/'mc/samples.csv','p2_mismatch'),(ev/'mc/holdout.csv','holdout'),(INTERNAL/'digital/timing.csv','timing'),(ev/'connectivity.csv','connectivity'),(ev/'reduced.csv','reduced')]:
        assert digest(archived)==digest(ROOT/'reports'/(report+'.csv')),report
    timings=list(csv.DictReader((INTERNAL/'digital/timing.csv').open()))
    assert len(timings)==16 and all(min(float(r['hold_ns']),float(r['setup_ns']))>=0 for r in timings)
    print('PASS source and internal digests, PV, RC and waveform evidence')


def archive(kind):
    DIST.mkdir(exist_ok=True)
    path=DIST/f'{NAME}-{VERSION}-{kind}.tar.gz'
    if kind=='source': files=sources()
    else:
        evidence()
        files=['internal/MANIFEST.sha256']+['internal/'+row.split('  ',1)[1] for row in (INTERNAL/'MANIFEST.sha256').read_text().splitlines()]
    with path.open('wb') as output,gzip.GzipFile(filename='',mode='wb',fileobj=output,mtime=0) as gz,tarfile.open(fileobj=gz,mode='w') as tar:
        for item in sorted(files):
            data=(ROOT/item).read_bytes();meta=tarfile.TarInfo(f'{NAME}/{item}');meta.size=len(data);meta.mode=0o644
            tar.addfile(meta,io.BytesIO(data))
    path.with_name(path.name+'.sha256').write_text(f'{digest(path)}  {path.name}\n')
    print(path)
    return path


def check(kinds):
    with tempfile.TemporaryDirectory() as temp:
        for kind in kinds:
            path=DIST/f'{NAME}-{VERSION}-{kind}.tar.gz'
            assert path.with_name(path.name+'.sha256').read_text().split()[0]==digest(path)
            with tarfile.open(path) as tar:
                for item in tar:
                    assert item.isfile() and (Path(temp)/item.name).resolve().is_relative_to(Path(temp))
                    tar.extract(item,temp)
        subprocess.run(['make','test',*(['evidence','replay','gate-replay','mapped-replay'] if len(kinds)>1 else [])],cwd=Path(temp)/NAME,check=True)


if __name__=='__main__':
    action=sys.argv[1]
    if action=='collect': collect()
    elif action=='evidence':evidence()
    elif action=='check':check(sys.argv[2:])
    elif action in ('source','internal'):archive(action)
    else:raise SystemExit(action)
