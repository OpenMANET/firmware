#!/usr/bin/env python3
"""Dump a flattened device tree as one line per property: <node path> <prop> = <value>.
Values: printable NUL-terminated string lists are shown as "a","b"; everything
else as hex bytes grouped in 4 (cells). phandle values are numbers that differ
between builds; use --no-phandle to drop 'phandle' / 'linux,phandle' props.
usage: python3 -I fdtdump.py [--no-phandle] <file.dtb>
       python3 -I fdtdump.py --extract <uImage|any blob> <outdir>   (finds FDTs in a blob;
           an lzma-compressed uImage payload is decompressed first)"""
import struct, sys, os, lzma

def parse(b, nophandle=False):
    magic, total, off_struct, off_str, off_rsv, ver, lastcomp, boot, size_str, size_struct = struct.unpack('>10I', b[:40])
    assert magic == 0xd00dfeed, 'not an FDT'
    strs = b[off_str:off_str + size_str]
    p = off_struct; path = []; out = []
    while True:
        tok = struct.unpack('>I', b[p:p + 4])[0]; p += 4
        if tok == 1:
            e = b.index(b'\0', p); name = b[p:e].decode(); p = (e + 4) & ~3
            path.append(name)
            out.append(('/' + '/'.join(path[1:]), None, None))
        elif tok == 2:
            path.pop()
        elif tok == 3:
            ln, noff = struct.unpack('>II', b[p:p + 8]); p += 8
            val = b[p:p + ln]; p = (p + ln + 3) & ~3
            name = strs[noff:strs.index(b'\0', noff)].decode()
            if nophandle and name in ('phandle', 'linux,phandle'):
                continue
            out.append(('/' + '/'.join(path[1:]), name, val))
        elif tok == 4:
            continue
        elif tok == 9:
            break
        else:
            raise ValueError('bad token %x at %d' % (tok, p - 4))
    return out

def fmt(v):
    if v == b'':
        return '<empty>'
    if v[-1:] == b'\0' and len(v) > 1:
        parts = v[:-1].split(b'\0')
        if all(len(x) > 0 and all(32 <= c < 127 for c in x) for x in parts):
            return ','.join('"%s"' % x.decode() for x in parts)
    h = v.hex()
    return '<' + ' '.join(h[i:i + 8] for i in range(0, len(h), 8)) + '>'

def find_fdts(blob):
    i = 0; res = []
    while True:
        i = blob.find(b'\xd0\x0d\xfe\xed', i)
        if i < 0:
            return res
        try:
            total, off_struct, off_str, off_rsv, ver = struct.unpack('>5I', blob[i + 4:i + 24])
            if ver in (16, 17) and 40 <= off_struct < total <= len(blob) - i and off_str < total:
                cand = blob[i:i + total]; parse(cand); res.append((i, cand)); i += total; continue
        except Exception:
            pass
        i += 4

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--extract':
        blob = open(a[1], 'rb').read(); os.makedirs(a[2], exist_ok=True)
        if blob[:4] == b'\x27\x05\x19\x56':                    # uImage header, 64 bytes
            comp = blob[31]; payload = blob[64:64 + struct.unpack('>I', blob[12:16])[0]]
            print('uImage: name %r comp %d (3 = lzma) payload %d bytes' % (blob[32:64].rstrip(b'\0'), comp, len(payload)))
            if comp == 3:
                payload = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE).decompress(payload)
                print('decompressed', len(payload), 'bytes')
            blob = payload
        for n, (off, fdt) in enumerate(find_fdts(blob)):
            open(os.path.join(a[2], 'fdt%d.dtb' % n), 'wb').write(fdt)
            print('fdt%d at offset %d, %d bytes' % (n, off, len(fdt)))
    else:
        nop = '--no-phandle' in a; f = [x for x in a if not x.startswith('--')][0]
        for path, name, val in parse(open(f, 'rb').read(), nop):
            print(path or '/', '{' if name is None else '%s = %s' % (name, fmt(val)))
