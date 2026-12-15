"""Ship the image builder and our sources, not upstream OS binaries."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[1]
FILES=['diagnostics/bootdisk.py','diagnostics/BOOTDISK.md','diagnostics/bin/DIAG543X.COM','diagnostics/bin/build.json','diagnostics/DIAG543X.ASM','diagnostics/BLTEXT.ASM','diagnostics/BLTEXT.INC','diagnostics/BIOSCHK.ASM','diagnostics/blt_cases.py','diagnostics/bltext-cases.json','diagnostics/report.py','emulator/fat12.py','emulator/dependencies.json','LICENSE']
def build(output):
    with ZipFile(output,'w',ZIP_DEFLATED,compresslevel=9) as z:
        for n in FILES:
            i=ZipInfo(n,(2026,12,14,0,0,0));i.compress_type=ZIP_DEFLATED;i.external_attr=0o100644<<16;z.writestr(i,(ROOT/n).read_bytes())
