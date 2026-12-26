# Minimal ELF reader (ELF32/ELF64, little endian) for kernel modules. Data only; never executes anything.
import struct
class Elf:
    def __init__(self,path):
        self.d=open(path,'rb').read(); d=self.d
        assert d[:4]==b'\x7fELF', path
        self.is64=(d[4]==2); assert d[5]==1
        if self.is64:
            (self.shoff,)=struct.unpack_from('<Q',d,0x28); self.shentsize,self.shnum,self.shstrndx=struct.unpack_from('<HHH',d,0x3A)
        else:
            (self.shoff,)=struct.unpack_from('<I',d,0x20); self.shentsize,self.shnum,self.shstrndx=struct.unpack_from('<HHH',d,0x2E)
        self.sh=[]
        for i in range(self.shnum):
            o=self.shoff+i*self.shentsize
            if self.is64:
                name,typ,flags,addr,off,size,link,info,align,entsize=struct.unpack_from('<IIQQQQIIQQ',d,o)
            else:
                name,typ,flags,addr,off,size,link,info,align,entsize=struct.unpack_from('<IIIIIIIIII',d,o)
            self.sh.append(dict(name=name,type=typ,off=off,size=size,link=link,entsize=entsize))
        st=self.sh[self.shstrndx]; strs=d[st['off']:st['off']+st['size']]
        for s in self.sh: s['n']=strs[s['name']:strs.index(b'\0',s['name'])].decode()
    def sec(self,name):
        for s in self.sh:
            if s['n']==name: return self.d[s['off']:s['off']+s['size']] if s['type']!=8 else b''
        return None
    def strings(self,name):
        b=self.sec(name)
        return [x.decode(errors='replace') for x in b.split(b'\0') if x] if b else []
    def symbols(self):
        out=[]
        for s in self.sh:
            if s['type']!=2: continue
            strs=self.sh[s['link']]; sb=self.d[strs['off']:strs['off']+strs['size']]
            n=s['size']//s['entsize']
            for i in range(n):
                o=s['off']+i*s['entsize']
                if self.is64: name,info,other,shndx,value,size=struct.unpack_from('<IBBHQQ',self.d,o)
                else: name,value,size,info,other,shndx=struct.unpack_from('<IIIBBH',self.d,o)
                nm=sb[name:sb.index(b'\0',name)].decode(errors='replace')
                out.append((nm,shndx,info>>4,info&15))
        return out
    def undefined(self): return sorted(set(n for n,shndx,bind,typ in self.symbols() if shndx==0 and n))
    def exports(self):
        # names in __ksymtab_strings; namespaces are also stored there, so cross-check with symbols __kstrtab_ if present
        return set(self.strings('__ksymtab_strings'))
    def modinfo(self):
        out={}
        for s in self.strings('.modinfo'):
            if '=' in s:
                k,v=s.split('=',1); out.setdefault(k,[]).append(v)
        return out
