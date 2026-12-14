"""Export readable mounting PDFs from a temporary KiCad board; use KiCad Python."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import pcbnew as p
import wx

ROOT=Path(__file__).resolve().parent.parent
quiet=wx.LogNull()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--cli',required=True);a=parser.parse_args()
    board=p.LoadBoard(str(ROOT/'kicad/GD5434.kicad_pcb'))
    for footprint in board.GetFootprints():
        for item in [footprint.Reference(),footprint.Value(),*footprint.GraphicalItems()]:
            if isinstance(item,p.PCB_TEXT) and item.GetLayer() in [p.F_Fab,p.B_Fab]:
                item.SetText('')
    with tempfile.TemporaryDirectory() as temp:
        display=Path(temp)/'GD5434.kicad_pcb';p.SaveBoard(str(display),board)
        for side,name in [('F','front'),('B','back')]:
            subprocess.run([a.cli,'pcb','export','pdf','--output',str(ROOT/f'docs/print/assembly-{name}-006.pdf'),
                '--layers',f'{side}.Fab,{side}.Silkscreen,Edge.Cuts','--sketch-pads-on-fab-layers','--black-and-white',
                '--mode-single',*(['--mirror'] if side=='B' else []),str(display)],check=True,capture_output=True)


if __name__=='__main__':main()
