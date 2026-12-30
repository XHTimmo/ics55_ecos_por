"""Map the optional two-stage reset synchronizer and time the register path."""
import os,re,csv,subprocess,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from views import ROOT

work=ROOT/'build'
work.mkdir(exist_ok=True)
lib=Path(os.environ.get('PDK') or Path.home()/'icsprout55-pdk')/'IP/STD_cell/ICsprout55_SC9T_BASIC_SVT/liberty'
libs=sorted(lib.glob('*_basic_nldm.lib'))
assert libs,'Set PDK to the ICS55 PDK root with 9T SVT Liberty'
tt=next(p for p in libs if '_tt_v1p2_25c_' in p.name)


def tool(name,pattern,default):
    return os.environ.get(name) or next(iter(sorted(Path('/nix/store').glob(pattern))),None) or shutil.which(default)


yosys=tool('YOSYS_MAP','*-yosys-0.68/bin/yosys','yosys')
sta=tool('STA','*-opensta/bin/sta','sta')
cmd=f'''read_verilog rtl/por_sync.v
synth -top por_sync
dfflibmap -liberty {tt}
write_verilog -noattr build/sync_ics55.v
design -reset
read_liberty -ignore_miss_func -ignore_miss_dir -ignore_buses {tt}
select DFFRNQX1_9TSVT
write_verilog -selected -noattr build/cell.v
'''
(work/'map.ys').write_text(cmd)
subprocess.run([yosys,'-q','-l','build/mapped.log','build/map.ys'],check=True)
assert (work/'sync_ics55.v').read_text().count('DFFRNQX1_9TSVT')==2


def corner(path):
    label=path.stem.removeprefix('ICsprout55_9TSVT_').removesuffix('_basic_nldm')
    script=f'''read_liberty {path}
read_verilog sync_ics55.v
link_design por_sync
create_clock -period 20 [get_ports clk]
set_clock_transition 0.1 [get_clocks clk]
set_load 0.01 [get_ports reset_n]
report_checks -from [get_cells _0_] -to [get_pins _1_/D] -path_delay min_max -digits 5
exit
'''
    (work/(label+'.tcl')).write_text(script)
    result=subprocess.run([sta,'-no_init','-no_splash',label+'.tcl'],cwd=work,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True)
    (work/(label+'.sta')).write_text(result.stdout)
    scores=re.findall(r'([-0-9.]+)\s+slack \((?:MET|VIOLATED)\)',result.stdout)
    if len(scores)!=2 or 'Error:' in result.stdout: raise ValueError(result.stdout[-1600:])
    return [label,*map(float,scores)]


with ThreadPoolExecutor(4) as pool:
    rows=list(pool.map(corner,libs))
with (work/'timing.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['corner','hold_ns','setup_ns']);w.writerows(rows)
print('50 MHz ideal-clock register path',len(rows),'corners, min hold/setup',min(x[1] for x in rows),min(x[2] for x in rows))
raise SystemExit(any(min(r[1:])<0 for r in rows))
