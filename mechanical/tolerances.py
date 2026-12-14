"""Publish drawing-supported intervals and explicit unknowns; no nominal-fit PASS."""
from hashlib import sha256
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def radial_clearance(hole_min,pin_max,dx,dy,position_x,position_y):
    if any(v is None for v in [hole_min,pin_max,dx,dy,position_x,position_y]):return None
    if any(v<0 for v in [hole_min,pin_max,position_x,position_y]):raise ValueError('Negative dimension/tolerance')
    return (hole_min-pin_max)/2-((abs(dx)+position_x)**2+(abs(dy)+position_y)**2)**.5

def build():
    d=json.loads((ROOT/'mechanical/dimensions.json').read_text())
    m=json.loads((ROOT/'kicad/validation/mechanical-007.json').read_text())
    rows=[]
    for ref,data in m['connectors'].items():
        rows.append({'ref':ref,'nominal_hole_mm':data['drill_mm'],'finished_hole_minus_tolerance_mm':None,
            'maximum_pin_envelope_mm':None,'relative_position_tolerance_mm':None,
            'nearest_nominal_fab_outlines':data['nearest_fab_outlines'],'guaranteed_clearance_mm':None,'status':'MISSING_TOLERANCES'})
    report={'format':'543xvl-tolerances-1','revision':'007','status':'REVIEW_REQUIRED','physical_hardware_tested':False,
        'drawing_intervals_mm':{'J1_overall_depth':[20.42,21.18],'J1_flange_width':[30.43,31.19],'J1_height':[12.17,12.93]},
        'drawing_notes':['Amphenol drawing rev.2 p.1 explicitly specifies 20.80 +/-0.38, 30.81 +/-0.38 and 12.55 +/-0.38 mm.','Recommended PCB layout is labelled +/-0.05 mm. This does not specify the actual connector pin diameter or the PCB factory finished-hole process.','Unspecified two-decimal connector dimensions use the title-block +/-0.30 mm; this is distinct from the recommended PCB layout tolerance.','Legacy Keystone Type-9 cutout: screw pitch 24.9936 mm, nominal holes 3.048 mm; manufacturing/position tolerances are absent from the selected cutout sheet.'],
        'nominal_mount_pitch_mismatch_per_side_mm':abs(d['pcb_post_pitch_mm']-d['connector_post_pitch_mm'])/2,
        'nominal_bracket_pitch_mismatch_per_side_mm':abs(d['connector_post_pitch_mm']-d['bracket_cutout_pitch_mm'])/2,
        'j1_max_nominal_grid_offset_mm':m['connectors']['J1']['max_grid_offset_from_drawing_mm'],
        'connectors':rows,'pending':['JLCPCB written finished-hole and true-position tolerances for this order','Actual maximum signal-pin cross sections and connector position tolerances','Compressed/uncompressed boardlock envelope and insertion force (rigid-pin model does not apply)','Bracket hole/slot tolerances, bend datum, shell outer radii, screw engagement','Motherboard, chassis, cable hood and screwdriver envelopes'],
        'formula':'Rigid round pin or circumscribed rigid-pin envelope: minimum radial clearance = (finished_hole_min - pin_envelope_max)/2 - hypot(abs(dx)+relative_position_x, abs(dy)+relative_position_y). Sum independent worst-case positional bounds per axis; do not use RSS for a guarantee. Negative means an interference scenario. Positive only clears this model.',
        'source_sha256':{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in ['mechanical/tolerances.py','mechanical/dimensions.json','kicad/validation/mechanical-007.json','datasheets/amphenol/L77HDE15SD1CH4FVGA.pdf','mechanical/reference/keystone-brackets-cutouts.pdf']}}
    (ROOT/'mechanical/tolerances.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print('Tolerance stack: REVIEW_REQUIRED; unknown dimensions remain null')
if __name__=='__main__':build()
