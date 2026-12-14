"""Prepare versioned release assets only from a successful complete pipeline."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1];GENERATED=ROOT/'release/generated'
def main():
    report=json.loads((GENERATED/'pipeline.json').read_text())
    if report['status']!='PASS':raise ValueError('Refusing to publish a failed or incomplete pipeline')
    output=GENERATED/'release-assets';output.mkdir(parents=True,exist_ok=True)
    for name,digest in report['kits'].items():
        src=GENERATED/name
        if sha256(src.read_bytes()).hexdigest()!=digest:raise ValueError('Kit changed since pipeline: '+name)
        shutil.copyfile(src,output/name)
    files={'DIAG543X.COM':'diagnostics/bin/DIAG543X.COM','assembly.html':'assembly/assembly.html',
        'passport.html':'testing/passport.html','fit-template-006.pdf':'mechanical/fit-template-006.pdf',
        '543xVL-006-mechanical.step':'mechanical/543xVL-006-mechanical.step',
        'assembly-guide-006.pdf':'docs/print/assembly-guide-006.pdf','test-passport-006.pdf':'docs/print/test-passport-006.pdf'}
    for name,src in files.items():shutil.copyfile(ROOT/src,output/name)
    for name in ['schematic.html','rom.html','troubleshooting.html','electrical.html','electrical.json','emulator.html','revision-diff.html','revision-diff.json']:
        shutil.copyfile(ROOT/'engineering'/name,output/name)
    for name in ['kit.html','kit-library.zip','kit-library.json']:
        shutil.copyfile(GENERATED/'browser-kit'/name,output/name)
    shutil.copyfile(ROOT/'emulator/evidence/results.json',output/'emulator-results.json')
    (output/'SHA256SUMS').write_text(''.join(sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in sorted(output.iterdir()) if p.is_file() and p.name!='SHA256SUMS'),encoding='ascii')
    print('Prepared verified release assets:',output)
if __name__=='__main__':main()
