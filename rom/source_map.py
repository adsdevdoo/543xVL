"""Export original LINK /l line records; never infer source from disassembly alone."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'rom/src/alpine-1.10b'


def build(map_path,image_path,output):
    text=map_path.read_bytes().decode('cp437')
    files={str(p.relative_to(SOURCE)).replace('\\','/').upper():p for p in SOURCE.rglob('*') if p.is_file()}
    rows=[];current=None;used={}
    for line in text.splitlines():
        m=re.fullmatch(r'Line numbers for .+?\((.+?)\) segment VGA_SEGMENT',line)
        if m:
            name=m[1].replace('\\','/').upper()
            if name not in files:raise ValueError('Unrecognized original source: '+name)
            current=files[name];used[str(current.relative_to(ROOT)).replace('\\','/')]=sha256(current.read_bytes()).hexdigest()
            continue
        if current:
            for n,segment,offset in re.findall(r'(\d+)\s+([0-9A-F]{4}):([0-9A-F]{4})',line):
                if int(segment,16)!=0:raise ValueError('Unexpected ROM segment')
                source=current.read_bytes().decode('cp437').splitlines()
                number=int(n)
                if not 1<=number<=len(source):raise ValueError('Source line outside file')
                rows.append({'offset':int(offset,16),'file':str(current.relative_to(ROOT)).replace('\\','/'),
                             'line':number,'text':source[number-1].rstrip()})
    if len(rows)<4000:raise ValueError('Incomplete LINK line map')
    result={'format':'543xvl-rom-source-map-1','variant':'vlb' if 'vlb' in image_path.name else 'pci',
            'rom_sha256':sha256(image_path.read_bytes()).hexdigest(),'map_sha256':sha256(map_path.read_bytes()).hexdigest(),
            'generator_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'source_sha256':used,
            'lines':sorted(rows,key=lambda x:(x['offset'],x['file'],x['line'])),
            'limitations':['LINK /l maps emitted code/data lines and macro call sites; it is not a complete instruction-level call stack.']}
    output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('map',type=Path);p.add_argument('image',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    print('Exported source lines:',len(build(a.map,a.image,a.output)['lines']))
