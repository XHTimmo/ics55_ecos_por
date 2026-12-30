#!/usr/bin/env bash
set -euo pipefail
F=${COMMUNITY:-$HOME/ics55-flow.bn9zt2}
export LD_LIBRARY_PATH=${KLAYOUT_LIBDIR:-$F/kl/usr/lib/klayout}:${LD_LIBRARY_PATH:-}
kl=${KLAYOUT:-$F/kl/usr/bin/klayout}
cd build/physical
args=(-b -rd input="$PWD/core.gds" -rd topcell=ics55_por_rc)
for test in drc ant lvs; do
  case $test in
    drc) deck=drc/ics55.drc; opts=(-rd thr=4 -rd report="$PWD/drc.lyrdb");;
    ant) deck=drc/ics55_ant.drc; opts=(-rd thr=4 -rd report="$PWD/ant.lyrdb");;
    lvs) deck=lvs/ics55.lvs; opts=(-rd IO=TGOX_25 -rd schematic="$PWD/core.cdl" -rd report="$PWD/lvs.lvsdb" -rd target_netlist="$PWD/ext.cdl" -rd schematic_out="$PWD/reduced.cdl" -rd lvs_power_name=c,io -rd lvs_ground_name=g -rd run_mode=flat);;
  esac
  "$kl" "${args[@]}" -r "$F/pv/klayout/$deck" "${opts[@]}" >"$test.log" 2>&1 &
  pids+=("$!")
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
python3 - <<'PY'
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
ok=True
for key in ['drc','ant','lvs.erc']:
    items=ET.parse(key+'.lyrdb').findall('.//item')
    print(key,len(items),Counter(x.findtext('category') for x in items).most_common(15))
    if key!='lvs.erc': ok &= not items and 'rules executed, 0 failed' in Path(key+'.log').read_text()
matched='Congratulations! Netlists match' in Path('lvs.log').read_text()
print('LVS match',matched)
raise SystemExit(not (ok and matched))
PY
exit "$status"
