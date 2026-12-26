"""Minimal read-only ELF parser (no execution of anything): header, program headers, dynamic section,
dynamic symbols, selected sections."""
import struct
EM = {3: 'x86', 8: 'MIPS', 40: 'ARM', 62: 'x86_64', 183: 'AArch64', 243: 'RISC-V', 137: 'VideoCore3?', 93: 'Xtensa?'}
class Elf:
    def __init__(self, path, data=None):
        self.path = path
        d = data if data is not None else open(path, 'rb').read()
        self.d = d
        assert d[:4] == b'\x7fELF'
        self.cls = d[4]            # 1=32, 2=64
        self.le = d[5] == 1
        self.osabi = d[7]
        e = '<' if self.le else '>'
        self.e = e
        if self.cls == 1:
            (self.type, self.machine, _v, self.entry, self.phoff, self.shoff, self.flags, _eh, self.phentsize, self.phnum,
             self.shentsize, self.shnum, self.shstrndx) = struct.unpack(e + 'HHIIIIIHHHHHH', d[16:52])
        else:
            (self.type, self.machine, _v, self.entry, self.phoff, self.shoff, self.flags, _eh, self.phentsize, self.phnum,
             self.shentsize, self.shnum, self.shstrndx) = struct.unpack(e + 'HHIQQQIHHHHHH', d[16:64])
        self.ph = []
        for i in range(self.phnum):
            o = self.phoff + i * self.phentsize
            if o + self.phentsize > len(d): break
            if self.cls == 1:
                t, off, va, pa, fsz, msz, fl, al = struct.unpack(e + 'IIIIIIII', d[o:o + 32])
            else:
                t, fl, off, va, pa, fsz, msz, al = struct.unpack(e + 'IIQQQQQQ', d[o:o + 56])
            self.ph.append(dict(type=t, off=off, va=va, fsz=fsz, msz=msz, flags=fl))
        self.sh = []
        if self.shoff and self.shnum:
            for i in range(self.shnum):
                o = self.shoff + i * self.shentsize
                if o + self.shentsize > len(d): break
                if self.cls == 1:
                    n, t, fl, addr, off, sz, link, info, al, es = struct.unpack(e + 'IIIIIIIIII', d[o:o + 40])
                else:
                    n, t, fl, addr, off, sz, link, info, al, es = struct.unpack(e + 'IIQQQQIIQQ', d[o:o + 64])
                self.sh.append(dict(name_off=n, type=t, flags=fl, addr=addr, off=off, size=sz, link=link, info=info, entsize=es))
            if self.shstrndx < len(self.sh):
                st = self.sh[self.shstrndx]
                tab = d[st['off']:st['off'] + st['size']]
                for s in self.sh:
                    s['name'] = self._cstr(tab, s['name_off'])
        self._dyn = None
    @staticmethod
    def _cstr(tab, off):
        end = tab.find(b'\0', off)
        if end < 0: end = len(tab)
        return tab[off:end].decode('latin-1')
    def section(self, name):
        for s in self.sh:
            if s.get('name') == name: return s
        return None
    def secdata(self, s):
        if s['type'] == 8: return b''   # NOBITS
        return self.d[s['off']:s['off'] + s['size']]
    def va2off(self, va):
        for p in self.ph:
            if p['type'] == 1 and p['va'] <= va < p['va'] + p['fsz']:
                return va - p['va'] + p['off']
        return None
    @property
    def interp(self):
        for p in self.ph:
            if p['type'] == 3:
                return self.d[p['off']:p['off'] + p['fsz']].split(b'\0')[0].decode('latin-1')
        return None
    def dynamic(self):
        """-> dict(needed=[...], soname, rpath, runpath, tags={tag: [vals]}) or None"""
        if self._dyn is not None: return self._dyn or None
        dp = [p for p in self.ph if p['type'] == 2]
        if not dp:
            self._dyn = {}; return None
        p = dp[0]
        ents = []
        sz = 8 if self.cls == 1 else 16
        fmt = self.e + ('iI' if self.cls == 1 else 'qQ')
        for i in range(p['fsz'] // sz):
            tag, val = struct.unpack(fmt, self.d[p['off'] + i * sz:p['off'] + (i + 1) * sz])
            if tag == 0: break
            ents.append((tag, val))
        tags = {}
        for t, v in ents: tags.setdefault(t, []).append(v)
        strtab_off = self.va2off(tags[5][0]) if 5 in tags else None
        strsz = tags.get(10, [0])[0]
        tab = self.d[strtab_off:strtab_off + strsz] if strtab_off is not None else b''
        g = lambda t: [self._cstr(tab, v) for v in tags.get(t, [])]
        self._dyn = dict(needed=g(1), soname=(g(14) or [None])[0], rpath=(g(15) or [None])[0], runpath=(g(29) or [None])[0], tags=tags)
        return self._dyn
    def dynsyms(self):
        """-> list of (name, bind, type, shndx, vis): from SHT_DYNSYM if section headers exist, else from PT_DYNAMIC
        (DT_SYMTAB/DT_STRTAB; count from DT_HASH nchain, DT_MIPS_SYMTABNO or DT_GNU_HASH)"""
        out = []
        for s in self.sh:
            if s['type'] == 11:  # SHT_DYNSYM
                out += self._syms(s)
        if out: return out
        dyn = self.dynamic()
        if not dyn: return out
        tags = dyn['tags']
        if 6 not in tags or 5 not in tags: return out
        symoff = self.va2off(tags[6][0]); stroff = self.va2off(tags[5][0]); strsz = tags.get(10, [0])[0]
        es = tags.get(11, [16 if self.cls == 1 else 24])[0]
        n = None
        if 0x70000011 in tags: n = tags[0x70000011][0]
        elif 4 in tags:
            ho = self.va2off(tags[4][0])
            # ELF hash words are 32 bit (except alpha/s390x 64-bit, not relevant)
            nbucket, nchain = struct.unpack(self.e + 'II', self.d[ho:ho + 8])
            n = nchain
        elif 0x6ffffef5 in tags:
            ho = self.va2off(tags[0x6ffffef5][0])
            nb, symoffset, bloom_size, bloom_shift = struct.unpack(self.e + 'IIII', self.d[ho:ho + 16])
            ws = 4 if self.cls == 1 else 8
            bo = ho + 16 + bloom_size * ws
            buckets = struct.unpack(self.e + '%dI' % nb, self.d[bo:bo + 4 * nb])
            mx = max(buckets) if buckets else 0
            if mx < symoffset: n = symoffset
            else:
                co = bo + 4 * nb
                i = mx
                while True:
                    h, = struct.unpack(self.e + 'I', self.d[co + 4 * (i - symoffset):co + 4 * (i - symoffset) + 4])
                    if h & 1: break
                    i += 1
                n = i + 1
        else:
            if stroff is not None and symoff is not None and stroff > symoff: n = (stroff - symoff) // es
        if n is None or symoff is None or stroff is None: return out
        tab = self.d[stroff:stroff + strsz]
        for i in range(n):
            b = self.d[symoff + i * es:symoff + (i + 1) * es]
            if len(b) < es: break
            if self.cls == 1:
                nm, val, size, info, other, shndx = struct.unpack(self.e + 'IIIBBH', b[:16])
            else:
                nm, info, other, shndx, val, size = struct.unpack(self.e + 'IBBHQQ', b[:24])
            out.append((self._cstr(tab, nm), info >> 4, info & 15, shndx, other & 3))
        return out
    def symtab(self):
        out = []
        for s in self.sh:
            if s['type'] == 2:
                out += self._syms(s)
        return out
    def _syms(self, s):
        out = []
        strs = self.sh[s['link']]
        tab = self.d[strs['off']:strs['off'] + strs['size']]
        data = self.d[s['off']:s['off'] + s['size']]
        es = 16 if self.cls == 1 else 24
        for i in range(len(data) // es):
            b = data[i * es:(i + 1) * es]
            if self.cls == 1:
                n, val, size, info, other, shndx = struct.unpack(self.e + 'IIIBBH', b)
            else:
                n, info, other, shndx, val, size = struct.unpack(self.e + 'IBBHQQ', b)
            out.append((self._cstr(tab, n), info >> 4, info & 15, shndx, other & 3))
        return out
    def mips_fp_abi(self):
        b = None
        for p in self.ph:
            if p['type'] == 0x70000003: b = self.d[p['off']:p['off'] + p['fsz']]
        if b is None:
            s = self.section('.MIPS.abiflags')
            if s: b = self.secdata(s)
        if not b or len(b) < 24: return None
        ver, isa_level, isa_rev, gpr, cpr1, cpr2, fp_abi = struct.unpack(self.e + 'HBBBBBB', b[:8])
        return dict(isa_level=isa_level, isa_rev=isa_rev, fp_abi=fp_abi)
    def describe(self):
        return '%s %d-bit %s type=%d flags=0x%x' % (EM.get(self.machine, 'EM_%d' % self.machine), 32 if self.cls == 1 else 64, 'LE' if self.le else 'BE', self.type, self.flags)
