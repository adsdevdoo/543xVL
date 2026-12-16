"""Validate and rebuild the revision 007 release, then package representative assembly kits.

Requires KiCad 9/Python, release/requirements.txt, Node.js and Playwright Chromium.
On Linux use --prebuilt-dos only when the separate Windows original-tool build job passed.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cli', type=Path)
    parser.add_argument('--kicad-python', type=Path)
    parser.add_argument('--prebuilt-dos', action='store_true', help='Verify committed DOS evidence instead of rebuilding it (separate Windows CI job required)')
    parser.add_argument('--offline', action='store_true', help='Require cached DOS toolchain')
    parser.add_argument('--reuse-cad', action='store_true', help='Reuse only exact hash-bound CAD evidence for documentation-only CI')
    parser.add_argument('--output', type=Path, default=ROOT/'release/generated')
    a = parser.parse_args()
    cli = a.cli or shutil.which('kicad-cli') or ('C:/Program Files/KiCad/9.0/bin/kicad-cli.exe' if os.name=='nt' else None)
    if not cli:
        parser.error('KiCad 9 CLI not found')
    version = subprocess.check_output([str(cli),'version'],text=True).strip()
    if not version.startswith('9.'):
        parser.error('Use KiCad 9')
    kp = a.kicad_python or (Path(cli).with_name('python.exe') if os.name=='nt' else Path('/usr/bin/python3'))
    output = a.output.resolve(); output.mkdir(parents=True,exist_ok=True)
    report = {'revision':'007','kicad':version,'stages':[],'status':'RUNNING','physical_hardware_tested':False}
    def run(label, command):
        print(label,flush=True)
        with (output/(label+'.log')).open('w',encoding='utf8') as log:
            result = subprocess.run(list(map(str,command)),cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        report['stages'].append({'stage':label,'exit_code':result.returncode})
        if result.returncode:
            print((output/(label+'.log')).read_text(encoding='utf8',errors='replace')[-8000:],flush=True)
            raise RuntimeError(label+' failed; see '+str(output/(label+'.log')))
    py=sys.executable
    try:
        run('environment',[py,ROOT/'release/environment.py'])
        if a.reuse_cad:
            from cad_evidence import verify
            verify()
        else:
            run('drc',[cli,'pcb','drc','--format','json','--schematic-parity','--severity-all','--exit-code-violations',
            '--output',ROOT/'kicad/validation/drc.json',ROOT/'kicad/GD5434.kicad_pcb'])
            run('erc',[cli,'sch','erc','--format','json','--severity-all','--exit-code-violations',
            '--output',ROOT/'kicad/validation/erc.json',ROOT/'kicad/GD5434.kicad_sch'])
            for name in ['validate_revision007','validate_jlcpcb','validate_mechanical']:
                run(name,[kp,ROOT/f'kicad/{name}.py'])
        # Geometry/ROM/BOM evidence is audited below; standard 3D libraries are only needed for rendering.
            for package in ['dw','ns']:
                run('gerber-'+package,[kp,ROOT/'kicad/export_manufacturing.py','--u7-package',package])
            run('cam',[py,ROOT/'kicad/validate_manufacturing.py'])
            from cad_evidence import record
            record()
        run('universal-pcb',[py,ROOT/'release/pcb_archive.py'])
        if not a.prebuilt_dos:
            if os.name!='nt':
                raise RuntimeError('Original DOS toolchain execution requires Windows; use the Windows CI job')
            for variant in ['vlb','pci']:
                run('rom-'+variant,[py,ROOT/'rom/build_rom.py','--variant',variant,'--output-dir',ROOT/f'rom/build/{variant}',*(['--offline'] if a.offline else [])])
                built=ROOT/f'rom/build/{variant}/alpine-1.10b-{variant}.bin'
                if built.read_bytes()!=(ROOT/f'rom/rebuilt/alpine-1.10b-{variant}.bin').read_bytes():
                    raise RuntimeError('Original ROM rebuild differs from published image')
            run('dos',[py,ROOT/'diagnostics/build.py','--test',*(['--offline'] if a.offline else [])])
        report['dos_execution']='separate Windows job / committed binary hash audit' if a.prebuilt_dos else 'original tools executed in this run'
        run('map',[kp,ROOT/'assembly/build_map.py'])
        run('placement',[kp,ROOT/'assembly/export_placement.py'])
        run('browser',['node',ROOT/'assembly/test_browser.cjs'])
        run('passport-web',[py,ROOT/'testing/build_web.py'])
        run('schematic',[py,ROOT/'engineering/export_schematic.py','--cli',cli])
        run('electrical',[py,ROOT/'engineering/electrical.py'])
        run('cirrus-evidence',[py,ROOT/'emulator/run.py','--verify'])
        run('blt-fault-evidence',[py,ROOT/'diagnostics/test_blt.py','--verify'])
        run('bootdisk-evidence',[py,ROOT/'diagnostics/test_bootdisk.py','--verify'])
        run('routing',[py,ROOT/'engineering/routing.py'])
        run('memory-paths',[py,ROOT/'engineering/memory_paths.py'])
        run('bus-logic',[py,ROOT/'engineering/bus_logic.py'])
        run('bus-timing',[py,ROOT/'engineering/bus_timing.py'])
        run('rom-trace',[py,ROOT/'engineering/rom_trace.py'])
        run('cam-connectivity',[py,ROOT/'engineering/cam_connectivity.py','--cli',cli])
        run('simulations',[py,ROOT/'engineering/simulate.py'])
        run('tolerances',[py,ROOT/'mechanical/tolerances.py'])
        run('engineering-web',[py,ROOT/'engineering/build_web.py'])
        run('observatory-web',[py,ROOT/'engineering/build_observatory.py'])
        run('lab-web',[py,ROOT/'engineering/build_lab.py'])
        run('documents',[py,ROOT/'docs/build_guide.py','--cli',cli,'--kicad-python',kp])
        run('mutations',[py,ROOT/'engineering/mutations.py','--cli',cli,'--kicad-python',kp,'--output',output/'mutations'])
        run('validation-web',[py,ROOT/'engineering/build_validation.py'])
        run('validation-browser',['node',ROOT/'engineering/test_validation.cjs'])
        run('lab-tests',['node',ROOT/'engineering/test_lab.cjs'])
        run('observatory-tests',['node',ROOT/'engineering/test_observatory.cjs'])
        run('revision-diff',[py,ROOT/'engineering/revision_diff.py','--cli',cli,'--kicad-python',kp])
        run('mechanical-audit',[py,ROOT/'mechanical/check.py'])
        os.environ['PYTHON']=py
        run('workbench-browser',['node',ROOT/'testing/test_web.cjs'])
        run('unit-tests',[py,'-m','unittest','discover','-s',str(ROOT/'release/tests'),'-v'])
        run('release-audit',[py,ROOT/'kicad/validate_release.py'])
        run('kit-eprom',[py,ROOT/'release/bundle.py','--output',output/'543xVL-007-eprom-dw.zip'])
        run('kit-jp4',[py,ROOT/'release/bundle.py','--rom','flash','--dual-bios','--output',output/'543xVL-007-flash-jp4-dw.zip'])
        run('kit-jp4-ns',[py,ROOT/'release/bundle.py','--rom','flash','--dual-bios','--u7','ns','--output',output/'543xVL-007-flash-jp4-ns.zip'])
        run('kit-mosel',[py,ROOT/'release/bundle.py','--dram','mosel','--rom','flash','--dual-bios','--output',output/'543xVL-007-mosel-flash-jp4-dw.zip'])
        for archive in sorted(output.glob('543xVL-007-*.zip')):
            run('verify-'+archive.stem,[py,ROOT/'release/verify_bundle.py',archive])
        os.environ['PYTHON']=py
        run('kit-browser',['node',ROOT/'release/test_bundle_browser.cjs',*sorted(output.glob('543xVL-007-*.zip'))])
        run('browser-kit-library',[py,ROOT/'release/build_browser_library.py'])
        run('engineering-browser',['node',ROOT/'engineering/test_browser.cjs'])
        run('website',[py,ROOT/'web/build_site.py','--output',output/'site'])
        run('site-browser',['node',ROOT/'web/test_site.cjs',output/'site'])
        for name in ['release-007.json','drc.json','erc.json','manufacturing-007.json']:
            shutil.copyfile(ROOT/'kicad/validation'/name,output/name)
        report['kits']={p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(output.glob('543xVL-007-*.zip'))}
        report['status']='PASS'
        report['electrical_qualification']='REVIEW_REQUIRED; see engineering/electrical.json'
    except Exception as e:
        report['status']='FAIL';report['error']=str(e)
        raise
    finally:
        (output/'pipeline.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print('PASS: release checks and four configuration kits complete',flush=True)


if __name__=='__main__':main()
