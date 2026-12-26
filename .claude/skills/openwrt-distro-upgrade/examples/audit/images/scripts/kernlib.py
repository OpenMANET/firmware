"""Kernel image helpers: decompress, find 'Linux version' banner, vermagic, exported-symbol string region."""
import os, re, lzma, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
def kernel_blob(v, img):
    b = boot(v, img)
    for n in ('kernel8.img', 'Image'):
        if os.path.exists(b + '/' + n):
            d = open(b + '/' + n, 'rb').read()
            assert d[56:60] == b'ARMd', 'not a raw arm64 Image'
            return n, d
    d = open(b + '/uImage', 'rb').read()
    size, = struct.unpack('>I', d[12:16])
    comp = d[31]
    assert comp == 3, 'uImage not lzma'
    payload = d[64:64 + size]
    dec = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE)
    out = dec.decompress(payload)
    return 'uImage(lzma)', out
def banner(blob):
    m = re.search(rb'Linux version (\S+) \(([^)]*)\) \(([^\n]*?)\) (#[^\n]*)\n', blob)
    return m.group(0).decode('latin-1').strip() if m else None
IDENT = re.compile(rb"^[A-Za-z_.$][A-Za-z0-9_.$:-]*$")
def export_region(blob, anchors=(b'register_netdevice', b'kmalloc_trace', b'__kmalloc', b'memcpy', b'kfree', b'printk', b'_printk')):
    """Find the __ksymtab_strings area: the longest run of NUL-separated identifier strings (empty strings allowed: empty
    namespaces) around an anchor symbol. Returns (start, end, set(strings))."""
    best = None
    for a in anchors:
        pos = 0
        while True:
            i = blob.find(b'\0' + a + b'\0', pos)
            if i < 0: break
            pos = i + 1
            # expand backwards
            s = i + 1
            while True:
                # previous string ends at s-1 (NUL); find its start
                j = blob.rfind(b'\0', 0, s - 1)
                prev = blob[j + 1:s - 1]
                if prev == b'' or IDENT.match(prev):
                    if s - (j + 1) > 200: break
                    s = j + 1
                    if s <= 1: break
                else: break
            e = i + 1
            while True:
                k = blob.find(b'\0', e)
                if k < 0: break
                cur = blob[e:k]
                if cur == b'' or IDENT.match(cur):
                    if k - e > 200: break
                    e = k + 1
                else: break
            if best is None or (e - s) > (best[1] - best[0]): best = (s, e)
        if best and best[1] - best[0] > 100000: break
    if not best: return None
    strs = set(x.decode('latin-1') for x in blob[best[0]:best[1]].split(b'\0') if x)
    return best[0], best[1], strs

def kernel_exports(blob, arch, load=None):
    """Exact export list: walk the __ksymtab/__ksymtab_gpl entry tables that precede the export string area.
    arm64 (CONFIG_HAVE_ARCH_PREL32_RELOCATIONS): entry = 3 x s32 place-relative offsets (value, name, namespace)
    mips32: entry = 3 x u32 absolute addresses; file offset = address - load address.
    (include/linux/export.h / include/asm-generic/export.h: struct kernel_symbol)
    Returns (set(names), n_entries, table_start, table_end)."""
    reg = export_region(blob)
    s, e, _ = reg
    lo = max(0, s - 600000) & ~3
    best = (0, None, None)
    def name_at(off):
        if arch == 'aarch64':
            d, = struct.unpack_from('<i', blob, off + 4)
            n = off + 4 + d
            d2, = struct.unpack_from('<i', blob, off + 8)
            ns = off + 8 + d2
        else:
            p, = struct.unpack_from('<I', blob, off + 4)
            n = p - load
            p2, = struct.unpack_from('<I', blob, off + 8)
            ns = p2 - load
        return n, ns
    def valid(off):
        if off < 0 or off + 12 > len(blob): return False
        n, ns = name_at(off)
        return s - 64 <= n < e and s - 64 <= ns <= e and blob[n:n+1] != b'\0'
    # find the longest run of consecutive valid 12-byte entries ending near the string area
    for start_mod in range(0, 12, 4):
        off = lo + start_mod
        run_start = None; run = 0
        while off < s + 64:
            if valid(off):
                if run_start is None: run_start = off
                run += 1
            else:
                if run > best[0]: best = (run, run_start, off)
                run_start = None; run = 0
            off += 12
        if run > best[0]: best = (run, run_start, off)
    n, ts, te = best
    names = set()
    for i in range(n):
        o = ts + 12 * i
        p, _ns = name_at(o)
        end = blob.find(b'\0', p)
        names.add(blob[p:end].decode('latin-1'))
    return names, n, ts, te
