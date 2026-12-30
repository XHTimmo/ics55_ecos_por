"""Derive abstract interface views from the exact, unshifted POR GDS."""
import json
import klayout.db as k
from views import ROOT,TOP

out=ROOT/'build/physical'
ly=k.Layout();ly.read(str(out/'core.gds'));cell=ly.top_cell()
assert ly.dbu==.001 and cell.name==TOP
width = 368 if cell.bbox().right>356000 else 356
height = 288 if cell.bbox().top>264000 else 264
boundary=k.Box(0,0,width*1000,height*1000)
assert boundary.contains(cell.bbox().p1) and boundary.contains(cell.bbox().p2)
metal=k.Region(cell.shapes(ly.layer(84,1))).merged()
markers=k.Region(cell.shapes(ly.layer(84,6)))
pins={};access=k.Region()
for shape in cell.shapes(ly.layer(84,1)).each():
    if not shape.is_text(): continue
    text=shape.text
    box=next(p.bbox() for p in markers.each() if p.bbox().contains(k.Point(text.x,text.y)))
    assert (k.Region(box)-metal).is_empty() and text.string not in pins
    pins[text.string]=[box.left,box.bottom,box.right,box.top]
    access.insert(k.Box(0,box.bottom-100,box.right+100,box.top+100))
assert set(pins)=={'c','io','g','rst'} and markers.count()==4
(out/'ports.json').write_text(json.dumps(pins,indent=2)+'\n')

def rect(coords):
    return '      RECT '+' '.join(f'{n/1000:.3f}' for n in coords)+' ;'

lef=['VERSION 5.8 ;','BUSBITCHARS "[]" ;','DIVIDERCHAR "/" ;',f'MACRO {TOP}','  CLASS BLOCK ;','  ORIGIN 0 0 ;',f'  SIZE {width} BY {height} ;']
lib=['library (ics55_por_interface) {','  delay_model : table_lookup;', '  time_unit : "1ns";', '  voltage_unit : "1V";', '  current_unit : "1mA";', '  pulling_resistance_unit : "1kohm";', '  capacitive_load_unit (1,pf);','  leakage_power_unit : "1nW";']
for edge in ('rise','fall'):
    for key,v in [('input_threshold',50),('output_threshold',50),('slew_lower_threshold',20),('slew_upper_threshold',80)]:
        lib.append(f'  {key}_pct_{edge} : {v};')
lib.extend([f'  cell ({TOP}) {{',f'    area : {width*height};', '    is_macro_cell : true;'])
for pin in ('c','io','g','rst'):
    use={'c':'POWER','io':'POWER','g':'GROUND','rst':'SIGNAL'}[pin]
    direction='OUTPUT' if pin=='rst' else 'INOUT'
    lef.extend([f'  PIN {pin}',f'    DIRECTION {direction} ;',f'    USE {use} ;','    PORT','      LAYER MET4 ;',rect(pins[pin]),'    END',f'  END {pin}'])
    if pin=='rst': lib.append('    pin (rst) { direction : output; related_power_pin : "c"; related_ground_pin : "g"; }')
    else: lib.append(f'    pg_pin ({pin}) {{ pg_type : primary_{use.lower()}; voltage_name : {pin}; }}')
lef.append('  OBS')
for layer in range(1,6):
    lef.append(f'    LAYER MET{layer} ;')
    region=k.Region(boundary)
    if layer==4: region-=access
    for p in region.decompose_trapezoids_to_region().each():
        assert p.is_box()
        box=p.bbox(); lef.append(rect([box.left,box.bottom,box.right,box.top]))
lef.extend(['  END',f'END {TOP}','END LIBRARY'])
lib.extend(['  }','}'])
for ext,lines in [('lef',lef),('lib',lib)]:
    (out/f'{TOP}.{ext}').write_text('\n'.join(lines)+'\n')
print('LEF / Liberty interface',pins)
