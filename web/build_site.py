"""Build the public static project workbench using an explicit public-file allowlist."""
import argparse
import json
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
def build(output):
    output.mkdir(parents=True,exist_ok=True)
    copies={'assembly.html':'assembly/assembly.html','passport.html':'testing/passport.html',
            '543xVL-007-PCB.zip':'gerber/543xVL-007-PCB.zip',
            'compatibility.html':'compatibility/index.html','board.png':'kicad/renders/543xVL-perspective.png',
            'guide.pdf':'docs/print/assembly-guide-007.pdf','worksheet.pdf':'docs/print/test-passport-007.pdf'}
    for name,src in copies.items():shutil.copyfile(ROOT/src,output/name)
    for name in ['schematic','rom','troubleshooting','electrical','emulator','revision-diff','registers','routing','simulations','cam-connectivity','tolerances','bootdisk','memory-paths','memory-faults','bus-logic','placement','compare','bus-timing','rom-trace','mutations','diagnostic-coverage']:
        shutil.copyfile(ROOT/'engineering'/(name+'.html'),output/(name+'.html'))
    for name in ['kit.html','kit-library.zip','kit-library.json']:
        shutil.copyfile(ROOT/'release/generated/browser-kit'/name,output/name)
    for name in ['viewer.html','543xVL-007-mechanical.step','543xVL-007-mechanical.FCStd','fit-template-007.pdf']:
        (output/'mechanical').mkdir(exist_ok=True);shutil.copyfile(ROOT/'mechanical'/name,output/'mechanical'/name)
    version=json.loads((ROOT/'release/version.json').read_text())
    html=(ROOT/'web/template.html').read_text(encoding='utf8').replace('__TAG__',version['tag']).replace('__VERSION__',version['tooling_version'])
    (output/'index.html').write_text(html,encoding='utf8',newline='\n')
    (output/'.nojekyll').write_text('',encoding='ascii')
    print('Static workbench:',output)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=ROOT/'release/generated/site');a=p.parse_args();build(a.output)
