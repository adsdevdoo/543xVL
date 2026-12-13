"""Check mechanical source/export hashes and actual-size PDF page geometry."""
from hashlib import sha256
import json
from pathlib import Path
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1];HERE=ROOT/'mechanical'
def verify():
    m=json.loads((HERE/'manifest.json').read_text())
    for paths,base in [(m['sources'],ROOT),(m['files'],HERE),(json.loads((HERE/'model-sources.json').read_text()),ROOT)]:
        for path,digest in paths.items():
            if sha256((base/path).read_bytes()).hexdigest()!=digest:raise ValueError('Stale mechanical artifact: '+path)
    g=json.loads((HERE/'board-geometry.json').read_text());d=json.loads((HERE/'dimensions.json').read_text())
    assert g['pcb_sha256']==d['source_pcb_sha256']==sha256((ROOT/'kicad/GD5434.kicad_pcb').read_bytes()).hexdigest()
    assert d['flange_overhang_mm']==4.318 and d['nominal_intersection_mm3']==0
    assert len(d['pending'])==4 and m['physical_fit_verified'] is False
    pdf=PdfReader(HERE/'fit-template-005.pdf');assert len(pdf.pages)==2
    for page in pdf.pages:
        assert abs(float(page.mediabox.width)*25.4/72-297)<.01
        assert abs(float(page.mediabox.height)*25.4/72-210)<.01
    return m
if __name__=='__main__':verify();print('PASS: mechanical model sources, dimensional report and actual-size A4 PDF; physical fit still pending')
