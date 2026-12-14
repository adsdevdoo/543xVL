"""Read KiCad 9 footprint anchors/angles and independently compare its CLI POS export."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import pcbnew as p
import wx
ROOT=Path(__file__).resolve().parents[1]
QUIET=wx.LogNull()

def build():
    source=ROOT/'kicad/GD5434.kicad_pcb';b=p.LoadBoard(str(source))
    cli=Path(sys.executable).with_name('kicad-cli.exe')
    if not cli.exists():cli=shutil.which('kicad-cli')
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)/'all.csv'
        subprocess.run([str(cli),'pcb','export','pos','--format','csv','--units','mm','--side','both','--output',str(out),str(source)],check=True,capture_output=True)
        native={r['Ref']:r for r in csv.DictReader(out.read_text().splitlines())}
    # Match the existing absolute Gerber export: no auxiliary-origin offset.
    origin=[0.0,0.0]
    rows={}
    for f in b.GetFootprints():
        ref=f.GetReference();pos=f.GetPosition();x,y=p.ToMM(pos.x),p.ToMM(pos.y);angle=f.GetOrientationDegrees()
        if ref not in native:continue # KiCad explicitly excluded test points/edge contacts/net ties.
        r=native[ref]
        assert abs(float(r['PosX'])-x)<.00001 and abs(float(r['PosY'])+y)<.00001,(ref,r,x,y)
        assert abs(float(r['Rot'])-angle)<.00001,(ref,r,angle)
        pads=list(f.Pads());pins=[a for a in pads if a.GetNumber()=='1']
        mount='THT' if any(a.GetDrillSize().x or a.GetDrillSize().y for a in pads) else 'SMD'
        anchor=[x,y];centre_method='native KiCad footprint anchor'
        if ref in ['U2','U3','U4','U5']:
            # Legacy SOJ-40's anchor is not its body centre. The two symmetric
            # rows, 20 pins each, define the centre; the existing SOJ model uses
            # this same -0.635,+0.127 mm footprint-local offset.
            assert len(pads)==40
            xs=[p.ToMM(a.GetPosition().x) for a in pads];ys=[p.ToMM(a.GetPosition().y) for a in pads]
            x=(min(xs)+max(xs))/2;y=(min(ys)+max(ys))/2
            assert abs(x-anchor[0]-.635)<.00001 and abs(y-anchor[1]+.127)<.00001
            centre_method='SOJ-40 symmetric pad-row centre; offset agrees with existing body model'
        rows[ref]={'x_mm':round(x-origin[0],6),'y_mm':round(origin[1]-y,6),'rotation_deg':angle%360,
          'side':'Bottom' if f.IsFlipped() else 'Top','mount':mount,
          'native_anchor':anchor,'native_rotation_deg':angle,'centre_method':centre_method,
          'board_at':[x,y],'pin1':[p.ToMM(pins[0].GetPosition().x),p.ToMM(pins[0].GetPosition().y)] if pins else None,
          'footprint':str(f.GetFPID().GetLibItemName())}
    report={'format':'543xvl-placement-1','revision':'007','origin_board_mm':origin,
      'convention':'mm, X right, Y up; absolute KiCad/Gerber origin (0,0), so Y is negative on this board; both sides use the same board view. KiCad POS angle normalized to [0,360), without JLCPCB library correction. U2-U5 use the symmetric SOJ pad-row centre rather than their displaced native anchor.',
      'status':'REVIEW_ORIENTATION_IN_ASSEMBLY_PREVIEW','rows':rows,'cli_cross_checked':len(rows),
      'source_sha256':{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in ['kicad/GD5434.kicad_pcb','assembly/export_placement.py']}}
    (ROOT/'assembly/placement-data.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
    print('PASS:',len(rows),'KiCad anchors/rotations match CLI POS')
if __name__=='__main__':build()
