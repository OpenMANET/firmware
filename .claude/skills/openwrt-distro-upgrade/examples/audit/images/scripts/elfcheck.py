#!/usr/bin/env python3
"""Task 3: every ELF in every image (both versions): architecture, PT_INTERP exists, every DT_NEEDED resolves inside the
image (musl rules: rpath/runpath of the requester chain, then /lib:/usr/local/lib:/usr/lib; reserved libc names map to
libc), undefined dynamic symbols are defined in the NEEDED closure.  Every '#!' script: interpreter exists.
Every symlink: target exists.
-> out/elf/<ver>--<image>.txt (problems) and out/elf/<ver>--<image>.elfs.tsv (one line per ELF)"""
import os, sys, collections, posixpath
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from elflib import *
os.makedirs(W + '/out/elf', exist_ok=True)
RESERVED = {'libc', 'libpthread', 'librt', 'libm', 'libdl', 'libutil', 'libxnet'}   # musl ldso/dynlink.c:1073-1087
SYS_PATH = ['/lib', '/usr/local/lib', '/usr/lib']                                   # musl ldso/dynlink.c:1162
EXPECT = {'aarch64': (183, 2, True), 'mipsel': (8, 1, True)}

def load_inv(v, img):
    d = {}
    for line in open('%s/out/inv/%s--%s.tsv' % (W, v, img), encoding='utf-8', errors='surrogateescape'):
        f = line.rstrip('\n').split('\t')
        d[f[0]] = f[1:]
    return d

def resolve(inv, p, depth=0):
    """resolve path p inside the image following symlinks; -> final path or None"""
    if depth > 20: return None
    parts = [x for x in p.split('/') if x]
    cur = ''
    for i, part in enumerate(parts):
        if part == '.': continue
        if part == '..':
            cur = posixpath.dirname(cur); continue
        nxt = cur + '/' + part
        e = inv.get(nxt)
        if e is None: return None
        if e[0] == 'l':
            tgt = e[5]
            if not tgt.startswith('/'): tgt = posixpath.normpath(cur + '/' + tgt)
            rest = '/'.join(parts[i + 1:])
            return resolve(inv, tgt + ('/' + rest if rest else ''), depth + 1)
        cur = nxt
    return cur or '/'

def run(v, img):
    inv = load_inv(v, img)
    r = root(v, img)
    arch = 'mipsel' if img.startswith(('halowlink2', 'heltec')) else 'aarch64'
    exp = EXPECT[arch]
    probs = []; rows = []
    elfs = {}
    for p, e in inv.items():
        if e[0] == 'f' and e[4] == 'elf':
            try:
                elfs[p] = Elf(r + p)
            except Exception as ex:
                probs.append('ELF-PARSE-ERROR\t%s\t%r' % (p, ex))
    # defined symbols per ELF
    defs = {}
    def get_defs(p):
        if p not in defs:
            s = set()
            try:
                for name, bind, typ, shndx, vis in elfs[p].dynsyms():
                    if shndx != 0 and bind in (1, 2) and name: s.add(name)
            except Exception as ex:
                probs.append('DYNSYM-PARSE-ERROR\t%s\t%r' % (p, ex))
            defs[p] = s
        return defs[p]
    libc = resolve(inv, '/lib/libc.so')
    def find_lib(name, chain):
        """chain: list of requesting ELF paths (requester first). returns resolved path / 'LIBC' / None"""
        base = name.split('.so')[0]
        if name.startswith('lib') and base in RESERVED: return libc
        if '/' in name: return resolve(inv, name)
        for q in chain:
            dyn = elfs[q].dynamic() or {}
            rp = dyn.get('runpath') or dyn.get('rpath')
            if rp:
                for d in rp.split(':'):
                    d = d.replace('$ORIGIN', posixpath.dirname(q)).replace('${ORIGIN}', posixpath.dirname(q))
                    t = resolve(inv, d + '/' + name)
                    if t and t in elfs: return t
        for d in SYS_PATH:
            t = resolve(inv, d + '/' + name)
            if t: return t
        return None
    allexports = collections.defaultdict(list)
    for p in elfs:
        if elfs[p].type in (2, 3) and elfs[p].dynamic():
            for s in get_defs(p): allexports[s].append(p)
    nko = 0
    for p in sorted(elfs):
        E = elfs[p]
        if E.type == 1:   # ET_REL: kernel modules etc. (task 8)
            nko += 1
            ok_arch = (E.machine, E.cls, E.le) == exp
            if not ok_arch: probs.append('ARCH-MISMATCH\t%s\t%s' % (p, E.describe()))
            rows.append('\t'.join([p, 'REL', E.describe(), '', '', '']))
            continue
        dyn = E.dynamic()
        fw = p.startswith('/lib/firmware/')
        ok_arch = (E.machine, E.cls, E.le) == exp
        if not ok_arch:
            probs.append('%s\t%s\t%s' % ('FIRMWARE-ELF-OTHER-ARCH' if fw else 'ARCH-MISMATCH', p, E.describe()))
            rows.append('\t'.join([p, 'OTHERARCH', E.describe(), '', '', '']))
            continue
        fp = E.mips_fp_abi() if E.machine == 8 else None
        interp = E.interp
        if interp:
            t = resolve(inv, interp)
            if not t or t not in elfs: probs.append('INTERP-MISSING\t%s\t%s' % (p, interp))
        needed = dyn['needed'] if dyn else []
        # closure
        closure = []; seen = set(); missing = []
        stack = [(n, [p]) for n in needed]
        while stack:
            n, chain = stack.pop(0)
            t = find_lib(n, chain)
            if t is None:
                missing.append((n, chain[0])); continue
            if t in seen: continue
            seen.add(t); closure.append(t)
            if t in elfs:
                if (elfs[t].machine, elfs[t].cls, elfs[t].le) != exp: probs.append('NEEDED-LIB-ARCH\t%s\t%s\t%s' % (p, t, elfs[t].describe()))
                d2 = elfs[t].dynamic()
                if d2:
                    for n2 in d2['needed']: stack.append((n2, [t] + chain))
            else:
                probs.append('NEEDED-NOT-ELF\t%s\t%s' % (p, t))
        for n, by in missing:
            probs.append('NEEDED-MISSING\t%s\t%s\t(needed by %s)' % (p, n, by))
        # undefined symbols
        und = []
        if dyn:
            for name, bind, typ, shndx, vis in E.dynsyms():
                if shndx == 0 and name and bind == 1: und.append(name)
        have = set()
        for t in closure:
            if t in elfs: have |= get_defs(t)
        have |= get_defs(p)
        unres = sorted(set(u for u in und if u not in have))
        is_exe = bool(interp)
        if unres:
            # split: defined by something else in the image (plugin pattern) or by nothing
            nowhere = [u for u in unres if u not in allexports]
            elsewhere = [u for u in unres if u in allexports]
            if is_exe:
                probs.append('EXE-UNDEF-SYMS\t%s\t%d\t%s' % (p, len(unres), ' '.join(unres[:12])))
            else:
                if nowhere: probs.append('LIB-UNDEF-SYMS-NOWHERE\t%s\t%d\t%s' % (p, len(nowhere), ' '.join(nowhere[:12])))
                if elsewhere:
                    provs = collections.Counter()
                    for u in elsewhere:
                        for q in allexports[u]: provs[q] += 1
                    probs.append('LIB-UNDEF-SYMS-FROM-HOST\t%s\t%d\tprovided by e.g. %s' % (p, len(elsewhere), ', '.join('%s(%d)' % x for x in provs.most_common(3))))
        rows.append('\t'.join([p, 'EXE' if is_exe else 'DYN' if dyn else 'STATIC', E.describe() + (' fp_abi=%d isa=%d r%d' % (fp['fp_abi'], fp['isa_level'], fp['isa_rev']) if fp else ''),
                               interp or '', ' '.join(needed), (dyn.get('runpath') or dyn.get('rpath') or '') if dyn else '']))
    # scripts
    nscripts = 0
    for p, e in sorted(inv.items()):
        if e[0] == 'f' and e[4].startswith('script:'):
            nscripts += 1
            line = e[4][7:]
            parts = line.split()
            if not parts:
                probs.append('SHEBANG-EMPTY\t%s' % p); continue
            it = parts[0]
            t = resolve(inv, it)
            if not t or inv[t][0] != 'f':
                probs.append('SHEBANG-INTERP-MISSING\t%s\t%s' % (p, line)); continue
            if not int(inv[t][1], 8) & 0o111: probs.append('SHEBANG-INTERP-NOT-EXEC\t%s\t%s' % (p, line))
            if posixpath.basename(it) == 'env':
                args = [a for a in parts[1:] if not a.startswith('-') and '=' not in a]
                if args:
                    cmd = args[0]
                    found = any(resolve(inv, d + '/' + cmd) for d in ('/usr/sbin', '/usr/bin', '/sbin', '/bin'))
                    if not found: probs.append('SHEBANG-ENV-CMD-MISSING\t%s\t%s' % (p, line))
    # symlinks
    for p, e in sorted(inv.items()):
        if e[0] == 'l':
            tgt = e[5]
            full = tgt if tgt.startswith('/') else posixpath.normpath(posixpath.dirname(p) + '/' + tgt)
            if not resolve(inv, p):
                probs.append('DANGLING-SYMLINK\t%s\t-> %s' % (p, tgt))
    # executables without x bit in PATH dirs, and x-bit files that are neither ELF nor #! script
    for p, e in sorted(inv.items()):
        if e[0] == 'f' and posixpath.dirname(p) in ('/bin', '/sbin', '/usr/bin', '/usr/sbin', '/etc/init.d', '/usr/libexec', '/usr/libexec/rpcd'):
            if not int(e[1], 8) & 0o111: probs.append('NOT-EXECUTABLE-IN-BIN-DIR\t%s\tmode %s' % (p, e[1]))
            if e[4] not in ('elf',) and not e[4].startswith('script:'): probs.append('BIN-DIR-FILE-NOT-ELF-NOT-SCRIPT\t%s\t%s' % (p, e[4]))
    open('%s/out/elf/%s--%s.txt' % (W, v, img), 'w').write('\n'.join(probs) + '\n')
    open('%s/out/elf/%s--%s.elfs.tsv' % (W, v, img), 'w').write('\n'.join(rows) + '\n')
    c = collections.Counter(x.split('\t')[0] for x in probs)
    descr = collections.Counter(x.split('\t')[2] for x in rows if x.split('\t')[1] != 'OTHERARCH')
    print('%s %s: ELF %d (ET_REL %d), scripts %d; problems %s' % (v, img, len(elfs), nko, nscripts, dict(c)))
    print('     ELF kinds:', dict(descr))
for v in VERS:
    for img in IMAGES:
        run(v, img)
