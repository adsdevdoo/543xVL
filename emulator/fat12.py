"""Minimal bounded FAT12 reader/writer for isolated emulator floppy images."""
import struct

class Fat12:
    def __init__(self,data):
        self.data=bytearray(data)
        self.bps=struct.unpack_from('<H',data,11)[0];self.spc=data[13]
        self.reserved=struct.unpack_from('<H',data,14)[0];self.fats=data[16]
        self.entries=struct.unpack_from('<H',data,17)[0];self.spf=struct.unpack_from('<H',data,22)[0]
        self.root=(self.reserved+self.fats*self.spf)*self.bps
        self.start=self.root+((self.entries*32+self.bps-1)//self.bps)*self.bps
        self.cluster_bytes=self.spc*self.bps
        self.clusters=(len(data)-self.start)//self.cluster_bytes
        if self.bps!=512 or not self.spc or not 1<=self.clusters<4085 or data[510:512]!=b'\x55\xaa':raise ValueError('Expected a bootable FAT12 floppy')
    def fat(self,n):
        offset=self.reserved*self.bps+n*3//2
        pair=int.from_bytes(self.data[offset:offset+2],'little')
        return (pair>>4 if n&1 else pair)&0xfff
    def setfat(self,n,value):
        for table in range(self.fats):
            offset=(self.reserved+table*self.spf)*self.bps+n*3//2
            pair=int.from_bytes(self.data[offset:offset+2],'little')
            pair=(pair&0x000f)|(value<<4) if n&1 else (pair&0xf000)|value
            self.data[offset:offset+2]=pair.to_bytes(2,'little')
    def chain(self,n):
        seen=set()
        while 2<=n<0xff8:
            if n in seen or n>=self.clusters+2:raise ValueError('Invalid FAT chain')
            seen.add(n);yield n;n=self.fat(n)
    def directory(self,cluster=0):
        blocks=[self.data[self.root:self.root+self.entries*32]] if not cluster else [self.data[self.start+(n-2)*self.cluster_bytes:self.start+(n-1)*self.cluster_bytes] for n in self.chain(cluster)]
        for block in blocks:
            for i in range(0,len(block),32):
                e=block[i:i+32]
                if not e[0]:return
                if e[0]==0xe5 or e[11]&8 or e[11]==15:continue
                name=e[:8].decode('ascii').rstrip()+('.'+e[8:11].decode('ascii').rstrip() if e[8:11].strip() else '')
                yield name,e[11],struct.unpack_from('<H',e,26)[0],struct.unpack_from('<I',e,28)[0]
    def read(self,path):
        cluster=0
        for component in path.upper().split('/'):
            found=next((e for e in self.directory(cluster) if e[0]==component),None)
            if not found:raise FileNotFoundError(path)
            _,attr,cluster,size=found
        raw=b''.join(self.data[self.start+(n-2)*self.cluster_bytes:self.start+(n-1)*self.cluster_bytes] for n in self.chain(cluster))
        return raw[:size]
    def write(self,name,content):
        parts=name.upper().split('.')
        if len(parts)>2 or len(parts[0])>8 or (len(parts)>1 and len(parts[1])>3):raise ValueError('Use root 8.3 names')
        short=(parts[0].ljust(8)+(parts[1] if len(parts)>1 else '').ljust(3)).encode('ascii')
        slot=None
        for i in range(self.entries):
            pos=self.root+i*32
            if self.data[pos:pos+11]==short:
                for n in list(self.chain(struct.unpack_from('<H',self.data,pos+26)[0])):self.setfat(n,0)
                slot=pos;break
            if slot is None and self.data[pos] in (0,0xe5):slot=pos
        if slot is None:raise ValueError('Root directory full')
        count=(len(content)+self.cluster_bytes-1)//self.cluster_bytes
        free=[n for n in range(2,self.clusters+2) if not self.fat(n)][:count]
        if len(free)!=count:raise ValueError('Floppy full')
        for i,n in enumerate(free):
            self.setfat(n,free[i+1] if i+1<len(free) else 0xfff)
            pos=self.start+(n-2)*self.cluster_bytes
            self.data[pos:pos+self.cluster_bytes]=content[i*self.cluster_bytes:(i+1)*self.cluster_bytes].ljust(self.cluster_bytes,b'\0')
        entry=bytearray(32);entry[:11]=short;entry[11]=0x20
        struct.pack_into('<HHI',entry,24,0x5d8d,free[0] if free else 0,len(content))
        self.data[slot:slot+32]=entry
