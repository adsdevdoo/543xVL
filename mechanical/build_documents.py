"""Create an actual-size A4 landscape fit template and a self-contained 3D viewer."""
from hashlib import sha256
import json
import math
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib.units import mm
ROOT=Path(__file__).resolve().parents[1];HERE=ROOT/'mechanical'

def build():
    for path,digest in json.loads((HERE/'model-sources.json').read_text()).items():
        if sha256((ROOT/path).read_bytes()).hexdigest()!=digest:raise ValueError('Rebuild FreeCAD model: '+path)
    d=json.loads((HERE/'dimensions.json').read_text());g=json.loads((HERE/'board-geometry.json').read_text())
    c=canvas.Canvas(str(HERE/'fit-template-007.pdf'),pagesize=landscape(A4),invariant=1)
    c.setTitle('MK-543xVL-007 mechanical fit template - actual size')
    def title(text):
        c.setFont('Helvetica-Bold',16);c.drawString(15*mm,195*mm,text)
        c.setFont('Helvetica',9);c.drawString(15*mm,187*mm,'Print at 100% / Actual size. Disable Fit to page. Check the 50 mm calibration bar before use.')
        c.setLineWidth(.2*mm);c.line(15*mm,18*mm,65*mm,18*mm)
        for x in [15,65]:c.line(x*mm,16*mm,x*mm,20*mm)
        c.drawString(30*mm,13*mm,'50.00 mm')
    title('01 / PCB and J1 - top view, scale 1:1')
    x0=15-27.686;y0=165+42.926
    def xy(p):return ((x0+p[0])*mm,(y0-p[1])*mm)
    c.setLineWidth(.18*mm)
    for e in g['edges']:
        if 'mid' not in e:c.line(*xy(e['start']),*xy(e['end']));continue
        a,b,z=e['start'],e['mid'],e['end'];det=2*(a[0]*(b[1]-z[1])+b[0]*(z[1]-a[1])+z[0]*(a[1]-b[1]))
        q=lambda p:p[0]**2+p[1]**2
        cx=(q(a)*(b[1]-z[1])+q(b)*(z[1]-a[1])+q(z)*(a[1]-b[1]))/det
        cy=(q(a)*(z[0]-b[0])+q(b)*(a[0]-z[0])+q(z)*(b[0]-a[0]))/det
        angle=lambda p:math.atan2(p[1]-cy,p[0]-cx)
        start=angle(a);end=(angle(z)-start)%(2*math.pi);mid=(angle(b)-start)%(2*math.pi)
        if mid>end:end-=2*math.pi
        r=math.hypot(a[0]-cx,a[1]-cy);path=c.beginPath();path.moveTo(*xy(a))
        for i in range(1,101):t=start+end*i/100;path.lineTo(*xy([cx+r*math.cos(t),cy+r*math.sin(t)]))
        c.drawPath(path)
    for h in g['j1_holes']:c.circle(*xy(h['at']),h['diameter']/2*mm,stroke=1)
    flange=d['j1_flange_x_mm'];centre=d['j1_centre_y_mm']
    c.setStrokeColorRGB(.1,.35,.65);c.rect(*xy([flange-15,centre+30.81/2]),20.8*mm,30.81*mm)
    c.line(*xy([flange,centre-19]),*xy([flange,centre+19]))
    c.setFillColorRGB(.1,.25,.4);c.setFont('Helvetica',9)
    for i,text in enumerate(['Blue: J1 overall nominal envelope; flange overhang 4.318 mm.',
        'J1 PCB mounting holes: 25.00 mm pitch / 3.20 mm drill; signals: 1.10 mm drill.',
        'J1 drawing: 24.99 mm post pitch, 20.80 +/-0.38 mm overall depth, 30.81 +/-0.38 mm width.',
        'Cut out the paper PCB and compare with the ACTUAL J1, bracket and motherboard slot.',
        'Check both boardlocks, screw access, full slot seating and case fixing without force.']):c.drawString(15*mm,(60-6*i)*mm,text)
    c.showPage();title('02 / Bracket datum and cutout - front view, scale 1:1')
    c.setStrokeColorRGB(0,0,0);c.setFillColorRGB(0,0,0)
    # Rotate the bracket length horizontally on the sheet for an unscaled template.
    x=25;y=120;length=4.725*25.4;width=.725*25.4;hole_x=x+1.962*25.4
    c.rect(x*mm,y*mm,length*mm,width*mm)
    hw=.806*25.4/2;hh=.441*25.4/2;axis=y+width/2;taper=2*hh*math.tan(math.radians(10))
    path=c.beginPath();points=[(hole_x-hw,axis+hh),(hole_x+hw,axis+hh),(hole_x+hw-taper,axis-hh),(hole_x-hw+taper,axis-hh)]
    path.moveTo(points[0][0]*mm,points[0][1]*mm)
    for px,py in points[1:]:path.lineTo(px*mm,py*mm)
    path.close();c.drawPath(path)
    for sign in [-1,1]:c.circle((hole_x+sign*.984*25.4/2)*mm,axis*mm,.120*25.4/2*mm)
    c.circle((x+4.213*25.4)*mm,axis*mm,.187*25.4/2*mm)
    c.setFont('Helvetica',9)
    for i,text in enumerate(['Fold datum at left; cutout centre 1.962 in = 49.8348 mm from datum.',
        'Type 9: nominal 20.4724 x 11.2014 mm; screw pitch 24.9936 mm; holes 3.048 mm.',
        'Legacy 9200 blank: 120.015 x 18.415 mm; nominal steel thickness 0.8128 mm.',
        'Sharp corners / rectangular ends are simplified. This is NOT a bracket manufacturing drawing.',
        'Actual bend radius, toe, corner radii, connector shell outline and chassis datums must be checked.',
        'Sources: Amphenol L77HDE15SD1CH4FVGA rev.2; Keystone prod45-compbrkts pages 1-3.',
        'The current Keystone catalog rounds bracket length to 120.0 mm and offset to 49.9 mm.']):c.drawString(25*mm,(100-7*i)*mm,text)
    c.save()
    html=(HERE/'viewer_template.html').read_text(encoding='utf8').replace('__SCENE__',(HERE/'scene.json').read_text()).replace('__DIMENSIONS__',json.dumps(d))
    (HERE/'viewer.html').write_text(html,encoding='utf8',newline='\n')
    sources=['kicad/GD5434.kicad_pcb','mechanical/export_geometry.py','mechanical/build_model.py','mechanical/build_documents.py','mechanical/viewer_template.html','mechanical/reference/keystone-brackets-cutouts.pdf','datasheets/amphenol/L77HDE15SD1CH4FVGA.pdf']
    files=['model-sources.json','board-geometry.json','dimensions.json','scene.json','viewer.html','fit-template-007.pdf','543xVL-007-mechanical.FCStd','543xVL-007-mechanical.step','PCB.step','J1_nominal_envelope.step','Keystone_9200_1_nominal.step']
    manifest={'sources':{p:sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},'files':{p:sha256((HERE/p).read_bytes()).hexdigest() for p in files},'reference_url':'https://www.keyelco.com/pdfs/prod45-compbrkts.pdf','physical_fit_verified':False,'model_tool':'FreeCAD 1.0.1'}
    (HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8',newline='\n')
    print('Built actual-size two-page fit template and offline 3D viewer')

if __name__=='__main__':build()
