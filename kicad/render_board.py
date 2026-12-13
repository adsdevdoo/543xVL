"""Render the KiCad 9 board with KiCad's raytracer; no image post-processing.

Requires KiCad 9, its Python interpreter and standard 3D model libraries.
The main views show the JP4 two-bank Flash population, with the shunt removed.
"""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cli', type=Path, help='Path to KiCad 9 kicad-cli executable')
    parser.add_argument('--output-dir', type=Path, default=ROOT/'renders')
    parser.add_argument('--bare', action='store_true',
                        help='Render only the bare board; requires KiCad Python (pcbnew and wx)')
    parser.add_argument('--dual-bios', action='store_true',
                        help='Render the optional SW1/R104 Flash population; requires KiCad Python')
    parser.add_argument('--bank-jumper', action='store_true',
                        help='Render JP4/R104 instead of SW1; requires KiCad Python')
    parser.add_argument('--all', action='store_true',
                        help='Regenerate all six views, including the bare board and SW1 alternative')
    args = parser.parse_args()
    if sum([args.bare,args.dual_bios,args.bank_jumper,args.all])>1:parser.error('Select one render variant')
    cli = args.cli or shutil.which('kicad-cli')
    if not cli and os.name == 'nt':
        cli = Path(os.environ.get('ProgramFiles','C:/Program Files'))/'KiCad/9.0/bin/kicad-cli.exe'
    if not cli:
        parser.error('KiCad CLI not found; use --cli PATH')
    version = subprocess.check_output([str(cli),'version'],text=True).strip()
    if not version.startswith('9.'):
        parser.error(f'Requires KiCad 9, found {version}')
    output = args.output_dir.resolve()
    output.mkdir(parents=True,exist_ok=True)
    views = [('perspective','top','330,0,12',3000,1600,'1.4','jumper'),
             ('top','top','0,0,0',3000,1450,'1.6','jumper'),
             ('bottom','bottom','0,0,0',3000,1450,'1.6','jumper')]
    alternatives = [('bare','bare'),('dual-bios','switch'),('jumper-bios','jumper')]
    if args.all:
        views += [(name,'top','330,0,12',3000,1600,'1.4',variant) for name,variant in alternatives]
    elif args.bare or args.dual_bios or args.bank_jumper:
        name,variant = alternatives[0 if args.bare else 1 if args.dual_bios else 2]
        views = [(name,'top','330,0,12',3000,1600,'1.4',variant)]
    source = ROOT/'GD5434.kicad_pcb'
    try:
        import pcbnew
        import wx
    except ImportError:
        parser.error('Rendering requires KiCad Python; see kicad/README.md')
    quiet = wx.LogNull()
    with tempfile.TemporaryDirectory(prefix='543xvl-render-') as temp:
        boards = {}
        for variant in dict.fromkeys(view[-1] for view in views):
            directory = Path(temp)/variant
            directory.mkdir()
            display=directory/source.name
            display.write_text(source.read_text(encoding='utf8').replace('${KIPRJMOD}',ROOT.as_posix()),encoding='utf8')
            board = pcbnew.LoadBoard(str(display))
            for footprint in board.GetFootprints():
                reference = footprint.GetReference()
                if variant == 'bare':footprint.Models().clear()
                elif reference in ['JP4','SW1','R104']:
                    fitted = reference in ['JP4' if variant == 'jumper' else 'SW1','R104']
                    footprint.SetDNP(not fitted)
                    models=footprint.Models()
                    for i in range(len(models)):
                        model=models[i];model.m_Show=fitted;models[i]=model
            shutil.copy2(ROOT/'GD5434.kicad_pro', display.with_suffix('.kicad_pro'))
            pcbnew.SaveBoard(str(display), board)
            boards[variant] = display
        for name,side,rotation,width,height,zoom,variant in views:
            result = Path(temp)/f'543xVL-{name}.png'
            command = [str(cli),'pcb','render','--width',str(width),'--height',str(height),
                       '--side',side,'--rotate',rotation,'--zoom',zoom,'--background','opaque',
                       '--quality','high','--floor','--light-top','0.4','--light-camera','0.2',
                       '--output',str(result),str(boards[variant])]
            with (output/f'{name}.log').open('wb') as log:
                subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,check=True,
                               creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
            shutil.copy2(result,output/result.name)
            print(output/f'543xVL-{name}.png',flush=True)


if __name__ == '__main__':
    main()
