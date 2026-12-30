"""Local KPEX adapter for the community ICS55 process stack."""
import json,os,shutil,sys,hashlib,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from views import ROOT,TOP

base=Path(os.environ.get('COMMUNITY',Path.home()/'ics55-flow.bn9zt2')).resolve()
work=ROOT/'build/physical'
adapter=work/'adapter/kpex'
stack=adapter/'tech/ics55'


def adapt():
    adapter.mkdir(exist_ok=True,parents=True)
    src=base/'tech/kpex'
    link=adapter.parent/'klayout'
    if not link.exists(): link.symlink_to(base/'tech/klayout')
    shutil.copy2(src/'kpex_ics55.py',adapter)
    shutil.copytree(src/'tech',adapter/'tech',dirs_exist_ok=True)
    wrapper=(src/'ics55_kpex.lvs').read_text().replace('def n.purge;', 'def n.combine_devices; self; end\n    def n.purge;')
    (adapter/'ics55_kpex.lvs').write_text('$IO="TGOX_25"\n$lvs_power_name="c,io"\n$lvs_ground_name="g"\n'+wrapper)
    tech=json.loads((src/'ics55_tech.pb.json').read_text())
    for layer in tech['lvs_computed_layers']:
        if layer.get('process_layer_name') in ('NSD','PSD'):
            layer['original_layer_name']=layer['process_layer_name']
    mappings=tech['device_models']['device_model_mappings']
    for model,pins,params in [('re_ppo_sab_3t','A B W','W L'),('mom_3t','PLUS MINUS B','LF NF BM TM'),('vpnp1p2_2x_lp','C B E',''),('vpnp1p2_10x_lp','C B E','')]:
        mappings.append(dict(lvs_device_class_name=model,model_name=model,spice_prefix='X',terminal_names=pins.split(),parameters=[dict(name=p.lower(),lvs_parameter_name=p,lvs_parameter_factor=1e-6 if p in ('W','L') else 1) for p in params.split()]))
    def fix_contacts(r):
        for contact in r['contacts']:
            if contact['contact_name'] in ('NDFCT','PDFCT'):
                contact['device_layer_name']=contact['contact_name'][0]+'SD'
    fix_contacts(tech['process_parasitics']['resistance'])
    (adapter/'ics55_tech.pb.json').write_text(json.dumps(tech))
    shared=stack/'shared.pb.json'
    cfg=json.loads(shared.read_text());cfg['device_models']=tech['device_models']
    cfg['lvs_computed_layers']=tech['lvs_computed_layers']
    shared.write_text(json.dumps(cfg))
    for file in stack.glob('resistance/*.json'):
        cfg=json.loads(file.read_text());fix_contacts(cfg['resistance']);file.write_text(json.dumps(cfg))
    for file in stack.glob('capacitance/*.json'):
        cfg=json.loads(file.read_text())
        for entries in cfg['capacitance']['capacitance'].values():
            for entry in entries[:]:
                for key,val in entry.items():
                    if val=='active': entries.extend([dict(entry,**{key:layer}) for layer in ('NSD','PSD')])
        file.write_text(json.dumps(cfg))
    catalog=stack/'catalog.pb.json'; cfg=json.loads(catalog.read_text())
    for item in [cfg['shared']]+[d['file'] for d in cfg['datasets']]:
        item['sha256']=hashlib.sha256((stack/item['path']).read_bytes()).hexdigest()
    catalog.write_text(json.dumps(cfg))
    return [s['id'] for s in cfg['scenarios']]


def extract(corner):
    osenv=os.environ.copy()
    osenv['PATH']=str(base/'kl/usr/bin')+':'+osenv['PATH']
    osenv['LD_LIBRARY_PATH']=str(base/'kl/usr/lib/klayout')
    path=work/(corner+'.spice'); path.unlink(missing_ok=True)
    with (work/(corner+'.log')).open('w') as log:
        subprocess.run([sys.executable,adapter/'kpex_ics55.py','extract','--pdk','ics55','--gds',work/'core.gds','--schematic',work/'core.spice','--cell',TOP,'--2.5D','--mode','RC','--exclusion-markers','tie','--exclusion-marker-layer','323/12:met1,met2,met3','--corner',corner,'--out-dir',work/('pex_'+corner),'--out-netlist',path],cwd=work,env=osenv,stdout=log,stderr=subprocess.STDOUT,check=True)
    print(corner,path.stat().st_size,flush=True)


if __name__=='__main__':
    corners=adapt()
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(extract,sys.argv[1:] or corners))
