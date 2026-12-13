"""Export revision 005 Gerbers/drills with a package-specific U7 stencil.

Run with KiCad 9 Python. The routed source PCB is never changed.
Both packages use identical copper, solder mask, silk and drill files.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED
import pcbnew
import wx

ROOT = Path(__file__).resolve().parent
QUIET = wx.LogNull()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--u7-package', choices=('dw', 'ns'), required=True)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--source', type=Path, help='Alternative checked KiCad 9 PCB (for source/Gerber comparison)')
    args = parser.parse_args()
    assert pcbnew.Version().startswith('9.'), 'Use KiCad 9 Python'
    cli = Path(sys.executable).with_name('kicad-cli.exe')
    if not cli.exists():
        cli = Path(shutil.which('kicad-cli') or 'kicad-cli')
    output = args.output or ROOT.parent/'gerber'/f'543xVL-005-U7-{args.u7_package.upper()}.zip'
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    source = args.source.resolve() if args.source else ROOT/'GD5434.kicad_pcb'
    with tempfile.TemporaryDirectory(prefix='543xvl-gerbers-') as tmp:
        tmp = Path(tmp)
        plots = tmp/'plots'
        plots.mkdir()
        def run(*command):
            subprocess.run([str(cli), *map(str, command)], check=True, capture_output=True)
        run('pcb','export','gerbers','--layers',
            'F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts,B.Paste',
            '--output',str(plots)+'/',source)
        run('pcb','export','drill','--excellon-separate-th',
            '--output',str(plots)+'/',source)

        # Only F.Paste is exported from this temporary variant. Never export its
        # copper: the source's larger shared DW/NS lands must be retained.
        board = pcbnew.LoadBoard(str(source))
        fp = next(f for f in board.GetFootprints() if f.GetReference() == 'U7')
        centre, length = (4.65, 2.0) if args.u7_package == 'dw' else (3.55, 1.7)
        for pad in fp.Pads():
            p = pad.GetFPRelativePosition()
            sign = 1 if p.x > 0 else -1
            pad.SetFPRelativePosition(pcbnew.VECTOR2I(sign*pcbnew.FromMM(centre),p.y))
            pad.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(length),pcbnew.FromMM(.6)))
            pad.SetShape(pcbnew.PAD_SHAPE_RECT)
            layers = pad.GetLayerSet()
            layers.AddLayer(pcbnew.F_Paste)
            pad.SetLayerSet(layers)
            pad.SetLocalSolderPasteMargin(0)
            pad.SetLocalSolderPasteMarginRatio(0.0)
        variant = tmp/'GD5434.kicad_pcb'
        pcbnew.SaveBoard(str(variant),board)
        paste = tmp/'paste'
        paste.mkdir()
        run('pcb','export','gerbers','--layers','F.Paste','--output',str(paste)+'/',variant)
        paste_files = list(paste.glob('*.gtp'))
        assert len(paste_files) == 1
        shutil.copy2(paste_files[0],plots/paste_files[0].name)
        # The first export's job file excludes the separately generated paste;
        # omit it to avoid publishing an incomplete machine-readable manifest.
        files = sorted(p for p in plots.iterdir() if p.is_file() and p.suffix != '.gbrjob')
        assert len(files) == 11, [p.name for p in files]
        note = (f'MK-543xVL-005 / U7 {args.u7_package.upper()} stencil\n'
                'U7 DW: SN74LS245DW/DWR, wide SOIC-20, 7.5 x 12.8 mm.\n'
                'U7 NS: SN74LS245NSR, narrow SOP-20, 5.3 x 12.6 mm.\n'
                'Fit one U7. Both use pitch 1.27 mm and identical PCB copper.\n'
                'SSOP DB and TSSOP PW do not fit.\n'
                'Fit either U8 DIP ROM or U8A1 PLCC ROM, never both.\n'
                'EPROM: R103=0R. SST27SF512 Flash: R103=10k, DIP socket required.\n'
                'Optional dual-bank Flash: SW1 OR JP4+shunt, with R104=1k; change with power off.\n'
                'JP4 closed=bank 0, open=bank 1. Fit only one bank selector.\n'
                'Paste files cover optional pads too: mask DNP apertures for the selected population.\n'
                'B.Paste is included for backside SMD components including R103.\n'
                'U1 mask expansion 0.04 mm; nominal mask dams 0.12 mm.\n'
                'Manufacturer must support 0.10 mm minimum mask web.\n'
                'See FABRICATION.txt for the required JLCPCB order settings and bevels.\n'
                'Revision 005 has passed CAD checks; hardware is not bench-tested.\n')
        with ZipFile(output,'w',ZIP_DEFLATED) as archive:
            for path in files:
                archive.write(path,path.name)
            archive.writestr('ASSEMBLY.txt',note)
            archive.write(ROOT.parent/'gerber/543xVL-005-FABRICATION.txt','FABRICATION.txt')
    print(output)


if __name__ == '__main__':
    main()
