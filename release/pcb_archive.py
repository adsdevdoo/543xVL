"""Package the common PCB layers without assembly-specific solder-paste layers."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parents[1]
NAME='543xVL-007-PCB.zip'
LAYERS=('GD5434-F_Cu.gtl','GD5434-B_Cu.gbl','GD5434-F_Mask.gts','GD5434-B_Mask.gbs',
        'GD5434-F_Silkscreen.gto','GD5434-B_Silkscreen.gbo','GD5434-Edge_Cuts.gm1',
        'GD5434-PTH.drl','GD5434-NPTH.drl')
MEMBERS=set(LAYERS)|{'README.txt','FABRICATION.txt'}


def normalized(content):
    # Compare all geometry/attributes; ignore only exporter date comments.
    prefixes=(b'%TF.CreationDate,',b'G04 Created by KiCad ',b'; DRILL file ',b'; #@! TF.CreationDate,')
    return b'\n'.join(line for line in content.splitlines() if not line.startswith(prefixes))


def payloads(dw,ns):
    with ZipFile(dw) as a,ZipFile(ns) as b:
        for archive in (a,b):
            if len(archive.namelist())!=len(set(archive.namelist())) or archive.testzip():
                raise ValueError('Invalid source archive')
        files={}
        for name in LAYERS:
            first,second=a.read(name),b.read(name)
            if normalized(first)!=normalized(second):
                raise ValueError('DW/NS PCB geometry differs: '+name)
            files[name]=first
        notes=a.read('FABRICATION.txt').decode('utf8')
        if notes.splitlines()!=b.read('FABRICATION.txt').decode('utf8').splitlines():
            raise ValueError('DW/NS fabrication instructions differ')
    files['FABRICATION.txt']=notes.replace('\r\n','\n').encode('utf8')
    files['README.txt']=(
        'MK-543xVL-007 / ONE UNIVERSAL PCB\n\n'
        'Upload this ZIP for the bare-board order. Read FABRICATION.txt for settings.\n'
        'U7 accepts ONE wide SN74LS245DW/DWR or narrow SN74LS245NSR.\n'
        'The copper, mask, silkscreen, outline and drills are common to both packages.\n'
        'DB/DBR SSOP and PW TSSOP do not fit.\n\n'
        'This archive contains no solder-paste layers. A stencil is an assembly tool,\n'
        'not another PCB version. Generate the complete kit for your actual parts\n'
        'and use its manufacturing/stencil/ files if printing solder paste.\n'
        'For hand soldering, no stencil is required.\n'
    ).encode('ascii')
    return files


def inspect(path):
    with ZipFile(path) as z:
        if len(z.namelist())!=len(MEMBERS) or set(z.namelist())!=MEMBERS or z.testzip():
            raise ValueError('Expected one PCB layer set without paste or extra files')
        for name in LAYERS:
            data=z.read(name)
            if not data or (name.endswith('.drl') and not data.startswith(b'M48')):
                raise ValueError('Invalid PCB layer: '+name)
        return {n:z.read(n) for n in z.namelist()}


def verify(path=None):
    expected=payloads(ROOT/'gerber/543xVL-007-U7-DW.zip',ROOT/'gerber/543xVL-007-U7-NS.zip')
    if inspect(path or ROOT/'gerber'/NAME)!=expected:
        raise ValueError('Universal PCB archive differs from the checked common layers')


def build(output=None):
    output=output or ROOT/'gerber'/NAME
    files=payloads(ROOT/'gerber/543xVL-007-U7-DW.zip',ROOT/'gerber/543xVL-007-U7-NS.zip')
    output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(output,'w',ZIP_DEFLATED,compresslevel=9) as z:
        for name,content in sorted(files.items()):
            info=ZipInfo(name,(2026,12,16,0,0,0));info.compress_type=ZIP_DEFLATED
            info.external_attr=0o100644<<16;z.writestr(info,content)
    verify(output)
    print('PASS: one universal PCB archive; nine fabrication layers match both U7 exports')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--inspect',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.inspect:inspect(a.inspect);print('PASS: PCB-only ZIP structure; no paste layers')
    else:build(a.output)
