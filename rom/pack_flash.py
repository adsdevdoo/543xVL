"""Pack one or two validated 32 KiB VGA BIOS images for an SST27SF512 (64 KiB)."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

def read_bank(path):
    data=Path(path).read_bytes()
    if len(data)!=32768 or data[:3]!=bytes.fromhex('55 AA 40') or sum(data)%256:
        raise ValueError(f'{path}: expected a 32768-byte VGA ROM with 55 AA 40 header and zero checksum')
    return data

def pack(bank0,bank1=None):
    a=read_bank(bank0);b=read_bank(bank1) if bank1 else a
    return a+b

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bank0',type=Path,required=True)
    parser.add_argument('--bank1',type=Path,help='Omit to duplicate bank 0; safest for a single BIOS without SW1')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    try:data=pack(args.bank0,args.bank1)
    except (OSError,ValueError) as e:parser.error(str(e))
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_bytes(data)
    report={'device':'SST27SF512-70-3C-PGE','length':len(data),'sha256':sha256(data).hexdigest(),
            'bank0':{'offset':0,'sha256':sha256(data[:32768]).hexdigest()},
            'bank1':{'offset':32768,'sha256':sha256(data[32768:]).hexdigest()},
            'default_without_SW1':1,'identical_banks':data[:32768]==data[32768:],
            'programming':'Off-board only. Use the exact programmer device profile; read back and compare all 65536 bytes.'}
    args.output.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(f'{args.output}: 65536 bytes, SHA-256 {report["sha256"]}')

if __name__=='__main__':main()
