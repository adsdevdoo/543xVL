"""Build nominal connector/bracket inspection solids with FreeCAD 1.0 Python.

Not manufacturer CAD. Unspecified corner radii, bend details and screw threads
are simplified; the motherboard/chassis datum remains a physical measurement.
"""
from hashlib import sha256
import json
import math
from pathlib import Path
import FreeCAD as A
import Part
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'mechanical'
V=A.Vector
data=json.loads((OUT/'board-geometry.json').read_text())
def v(pt):return V(pt[0],pt[1],0)
edges=[Part.Arc(v(e['start']),v(e['mid']),v(e['end'])).toShape() if 'mid' in e else Part.makeLine(v(e['start']),v(e['end'])) for e in data['edges']]
board=Part.Face(Part.Wire(Part.__sortEdges__(edges))).extrude(V(0,0,-data['thickness_mm']))
for h in data['j1_holes']:board=board.cut(Part.makeCylinder(h['diameter']/2,4,V(*h['at'],-2)))
posts=[h['at'] for h in data['j1_holes'] if h['number']=='0']
px=sum(p[0] for p in posts)/2;cy=sum(p[1] for p in posts)/2
flange=px+11.43;axis_z=3.8
def box(x,y,z,dx,dy,dz):return Part.makeBox(dx,dy,dz,V(x,y,z))
def face_yz(x,points):
    pts=[V(x,y,z) for y,z in points];return Part.Face(Part.makePolygon(pts+[pts[0]]))
# J1 overall 20.80 depth, 30.81 flange width, 12.50 flange height,
# 5.80 front projection. The flange thickness is a visual 0.7 mm assumption.
body=box(flange-15.0,cy-15.405,0,14.3,30.81,12.5)
flange_solid=box(flange-.7,cy-15.405,0,.7,30.81,12.5)
# Shell envelope: 19.10 width = 16.33 + 2*1.385 from rounded-end outline
# is not dimensioned by this drawing. Use the explicitly dimensioned 16.33
# inner span and mark shell/corner clearance as pending instead of certifying it.
shell=box(flange,cy-16.33/2,axis_z-7.9/2,5.8,16.33,7.9)
connector=body.fuse(flange_solid).fuse(shell)
for sign in [-1,1]:
    y=cy+sign*24.99/2
    connector=connector.fuse(Part.makeCylinder(1.4224,.8128,V(flange,y,axis_z),V(1,0,0)))
    connector=connector.fuse(Part.makeCylinder(2.4,5.8-.8128,V(flange+.8128,y,axis_z),V(1,0,0)))
# Keystone legacy manufacturer's inch drawing: 4.725 x .725, .032 steel,
# type-9 opening .806 x .441, .984 screw pitch, .120 screw holes.
t=.032*25.4;length=4.725*25.4;width=.725*25.4
bend=cy-1.962*25.4
plate=box(flange,bend,axis_z-width/2,t,length,width)
hw=.806*25.4/2;hh=.441*25.4/2;taper=.441*25.4*math.tan(math.radians(10))
cut=face_yz(flange-1,[(cy-hw,axis_z+hh),(cy+hw,axis_z+hh),(cy+hw-taper,axis_z-hh),(cy-hw+taper,axis_z-hh)]).extrude(V(t+2,0,0))
plate=plate.cut(cut)
for sign in [-1,1]:plate=plate.cut(Part.makeCylinder(.120*25.4/2,t+2,V(flange-1,cy+sign*.984*25.4/2,axis_z),V(1,0,0)))
plate=plate.cut(Part.makeCylinder(.187*25.4/2,t+2,V(flange-1,bend+4.213*25.4,axis_z),V(1,0,0)))
# Bent end and toe are nominal envelopes, not a stamping/tooling drawing.
tab=box(flange-10,bend-t,axis_z-width/2,10+t,t,width)
bracket=plate.fuse(tab)
parts=[('PCB',board,'#36765a'),('J1_nominal_envelope',connector,'#415c7b'),('Keystone_9200_1_nominal',bracket,'#a9aeb2')]
doc=A.newDocument('MK543xVL_Mechanics007')
meshes=[];objects=[]
for name,shape,color in parts:
    assert shape.isValid() and shape.Volume>0,name
    obj=doc.addObject('PartDesign::Feature',name);obj.Shape=shape;objects.append(obj)
    shape.exportStep(str(OUT/(name+'.step')))
    vertices,faces=shape.tessellate(.1)
    meshes.append({'name':name,'color':color,'vertices':[[p.x,p.y,p.z] for p in vertices],'faces':[list(f) for f in faces]})
doc.recompute();doc.saveAs(str(OUT/'543xVL-007-mechanical.FCStd'))
Part.export(objects,str(OUT/'543xVL-007-mechanical.step'))
scene={'parts':meshes,'centre':[150,90,0],'j1_flange_x':flange,'j1_axis':[flange,cy,axis_z],'bracket_bend_y':bend}
(OUT/'scene.json').write_text(json.dumps(scene,separators=(',',':'))+'\n',encoding='utf8',newline='\n')
measurements={'source_pcb_sha256':data['pcb_sha256'],'j1_posts_x_mm':px,'j1_centre_y_mm':cy,
    'pcb_post_pitch_mm':abs(posts[0][1]-posts[1][1]),'connector_post_pitch_mm':24.99,
    'j1_flange_x_mm':flange,'pcb_right_edge_x_mm':board.BoundBox.XMax,
    'flange_overhang_mm':round(flange-board.BoundBox.XMax,6),'j1_front_x_mm':flange+5.8,
    'bracket_thickness_mm':t,'bracket_bend_y_mm':bend,'bracket_cutout_pitch_mm':.984*25.4,
    'connector_bracket_hole_centre_mismatch_each_mm':abs(.984*25.4-24.99)/2,
    'nominal_intersection_mm3':round(connector.common(bracket).Volume,6),
    'status':'DIMENSIONAL STUDY - NOT PHYSICAL FIT APPROVAL',
    'pending':['Exact shell outer envelope and corner radii','Bend radius, toe and manufacturing tolerances','Cable hood and screwdriver access','Motherboard slot engagement and chassis screw datum'],
    'sources':{'J1':'../datasheets/amphenol/L77HDE15SD1CH4FVGA.pdf page 1, revision 2',
               'bracket':'reference/keystone-brackets-cutouts.pdf pages 1-3; legacy inch drawing; compare actual supplied part',
               'current_catalog':'../datasheets/keystone/computer-brackets.pdf pages 6-7'}}
(OUT/'dimensions.json').write_text(json.dumps(measurements,indent=2)+'\n',encoding='utf8',newline='\n')
model_sources=['mechanical/board-geometry.json','mechanical/build_model.py','mechanical/reference/keystone-brackets-cutouts.pdf','datasheets/amphenol/L77HDE15SD1CH4FVGA.pdf']
(OUT/'model-sources.json').write_text(json.dumps({p:sha256((ROOT/p).read_bytes()).hexdigest() for p in model_sources},indent=2)+'\n',encoding='utf8',newline='\n')
print(json.dumps(measurements,indent=2))
