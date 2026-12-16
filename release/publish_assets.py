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
    files={'build-environment.json':'release/generated/build-environment.json','DIAG543X.COM':'diagnostics/bin/DIAG543X.COM','assembly.html':'assembly/assembly.html',
        '543xVL-007-PCB.zip':'gerber/543xVL-007-PCB.zip',
        'passport.html':'testing/passport.html','fit-template-007.pdf':'mechanical/fit-template-007.pdf',
        '543xVL-007-mechanical.step':'mechanical/543xVL-007-mechanical.step',
        'assembly-guide-007.pdf':'docs/print/assembly-guide-007.pdf','test-passport-007.pdf':'docs/print/test-passport-007.pdf'}
    for name,src in files.items():shutil.copyfile(ROOT/src,output/name)
    for name in ['schematic.html','rom.html','troubleshooting.html','electrical.html','electrical.json','emulator.html','revision-diff.html','revision-diff.json','registers.html','routing.html','simulations.html','cam-connectivity.html','tolerances.html','bootdisk.html','routing.json','simulations.json','cam-connectivity.json','memory-paths.html','memory-faults.html','bus-logic.html','placement.html','compare.html','memory-paths.json','bus-logic.json','bus-timing.html','rom-trace.html','mutations.html','diagnostic-coverage.html','bus-timing.json','rom-trace.json','mutations.json']:
        shutil.copyfile(ROOT/'engineering'/name,output/name)
    for name in ['kit.html','kit-library.zip','kit-library.json']:
        shutil.copyfile(GENERATED/'browser-kit'/name,output/name)
    shutil.copyfile(ROOT/'mechanical/tolerances.json',output/'tolerances.json')
    shutil.copyfile(ROOT/'gerber/543xVL-007.d356',output/'543xVL-007.d356')
    shutil.copyfile(ROOT/'diagnostics/boot-evidence/results.json',output/'bootdisk-results.json')
    from bootdisk_package import build
    build(output/'543xVL-007-bootdisk-builder.zip')
    shutil.copyfile(ROOT/'diagnostics/blt-evidence/results.json',output/'blt-fault-results.json')
    shutil.copyfile(ROOT/'assembly/placement-data.json',output/'placement-data.json')
    shutil.copyfile(ROOT/'emulator/evidence/results.json',output/'emulator-results.json')
    (output/'SHA256SUMS').write_text(''.join(sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in sorted(output.iterdir()) if p.is_file() and p.name!='SHA256SUMS'),encoding='ascii')
    print('Prepared verified release assets:',output)
if __name__=='__main__':main()
