#!/usr/bin/env python3
"""Task 8: kernel side of every image (both versions).
 - kernel release: lib/modules/<ver>, 'Linux version' banner of the (decompressed) kernel image
 - every .ko: .modinfo (vermagic, depends, name), vermagic string also present in the kernel image,
   every 'depends=' entry exists as <name>.ko (kmodloader rule: '-' == '_') or in modules.builtin
 - every undefined symbol of every .ko is exported by the kernel image (export-name string area) or by another .ko
 - /etc/modules.d and /etc/modules-boot.d entries name an existing .ko
-> out/kmod/<ver>--<image>.{mods.tsv,problems.txt,autoload.tsv}"""
import os, sys, re, collections, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from elflib import *
from kernlib import *
os.makedirs(W + '/out/kmod', exist_ok=True)
norm = lambda s: s.replace('-', '_')
def modinfo(E):
    s = E.section('.modinfo')
    d = collections.defaultdict(list)
    if s:
        for x in E.secdata(s).split(b'\0'):
            if b'=' in x:
                k, _, v = x.decode('latin-1').partition('=')
                d[k].append(v)
    return d
def exports(E):
    s = E.section('__ksymtab_strings')
    names = []
    if s:
        parts = E.secdata(s).split(b'\0')
        # layout: name\0namespace\0 pairs (include/linux/export.h ___EXPORT_SYMBOL)
        if parts and parts[-1] == b'': parts = parts[:-1]
        names = [parts[i].decode('latin-1') for i in range(0, len(parts), 2)]
    n = 0
    for nm in ('__ksymtab', '__ksymtab_gpl'):
        t = E.section(nm)
        if t: n += t['size'] // 12
    return names, n
def run(v, img):
    r = root(v, img)
    probs = []
    mdirs = os.listdir(r + '/lib/modules')
    assert len(mdirs) == 1, mdirs
    kver = mdirs[0]
    md = r + '/lib/modules/' + kver
    kname, blob = kernel_blob(v, img)
    ban = banner(blob)
    kv_banner = ban.split()[2] if ban else None
    if kv_banner != kver: probs.append('KERNEL-VERSION-MISMATCH\tbanner %s vs lib/modules/%s' % (kv_banner, kver))
    arch = 'mipsel' if img.startswith(('halowlink2', 'heltec')) else 'aarch64'
    load = None
    if arch == 'mipsel':
        load, = struct.unpack('>I', open(boot(v, img) + '/uImage', 'rb').read(64)[16:20])
    kexp, kexp_n, kts, kte = kernel_exports(blob, arch, load)
    builtin = set()
    if os.path.exists(md + '/modules.builtin'):
        for l in open(md + '/modules.builtin'):
            builtin.add(norm(os.path.basename(l.strip())[:-3]))
    mods = {}
    for fn in sorted(os.listdir(md)):
        if not fn.endswith('.ko'): continue
        E = Elf(md + '/' + fn)
        mi = modinfo(E)
        ex, nex = exports(E)
        if len(ex) != nex: probs.append('EXPORT-COUNT-MISMATCH\t%s\tstrings %d vs ksymtab entries %d' % (fn, len(ex), nex))
        und = sorted(set(n for (n, bind, typ, shndx, vis) in E.symtab() if shndx == 0 and n and bind in (1, 2)))
        weak = set(n for (n, bind, typ, shndx, vis) in E.symtab() if shndx == 0 and n and bind == 2)
        mods[fn[:-3]] = dict(mi=mi, exports=set(ex), und=und, weak=weak, size=os.path.getsize(md + '/' + fn), E=E)
    names = {norm(n): n for n in mods}
    modexp = collections.defaultdict(list)
    for n, m in mods.items():
        for s in m['exports']: modexp[s].append(n)
    vermagics = collections.Counter()
    rows = []
    for n, m in sorted(mods.items()):
        mi = m['mi']
        vm = (mi.get('vermagic') or ['?'])[0]
        vermagics[vm] += 1
        if not vm.startswith(kver + ' '): probs.append('VERMAGIC-MISMATCH\t%s\t%r vs kernel %s' % (n, vm, kver))
        deps = [d for d in (mi.get('depends') or [''])[0].split(',') if d]
        for d in deps:
            if norm(d) not in names and norm(d) not in builtin:
                probs.append('DEPENDS-MISSING\t%s\t%s' % (n, d))
        unres = []
        for s in m['und']:
            if s in kexp: continue
            if s in modexp:
                # provider must be a declared dependency (modpost puts it in depends=)
                if not any(norm(p) in [norm(d) for d in deps] for p in modexp[s]):
                    probs.append('SYMBOL-PROVIDER-NOT-IN-DEPENDS\t%s\t%s (exported by %s)' % (n, s, ','.join(modexp[s])))
                continue
            if s in m['weak']: continue
            unres.append(s)
        if unres:
            probs.append('UNDEF-SYMBOL-NOT-EXPORTED\t%s\t%d\t%s' % (n, len(unres), ' '.join(unres[:15])))
        rows.append('\t'.join([n, str(m['size']), vm, ','.join(deps), (mi.get('version') or [''])[0], (mi.get('srcversion') or [''])[0], (mi.get('license') or [''])[0], str(len(m['exports'])), str(len(m['und'])),
                               m['E'].describe(), ';'.join(sorted(mi.get('firmware', [])))[:300]]))
    # autoload lists
    auto = []
    for d in ('etc/modules.d', 'etc/modules-boot.d'):
        p = r + '/' + d
        if not os.path.isdir(p): continue
        for fn in sorted(os.listdir(p)):
            fp = p + '/' + fn
            if os.path.islink(fp):
                tgt = os.readlink(fp)
                auto.append('\t'.join([d, fn, 'SYMLINK', tgt]))
                real = os.path.normpath(os.path.join(p, tgt)) if not tgt.startswith('/') else r + tgt
                if not os.path.exists(real): probs.append('AUTOLOAD-DANGLING-LINK\t%s/%s -> %s' % (d, fn, tgt))
                continue
            for line in open(fp, errors='replace'):
                line = line.rstrip('\n')
                if not line.strip(): continue
                mod = line.split(' ')[0]
                name = os.path.basename(mod)
                if name.endswith('.ko'): name = name[:-3]
                ok = norm(name) in names
                auto.append('\t'.join([d, fn, line, 'ok' if ok else ('BUILTIN' if norm(name) in builtin else 'MISSING')]))
                if not ok: probs.append('AUTOLOAD-MODULE-%s\t%s/%s\t%s' % ('BUILTIN' if norm(name) in builtin else 'MISSING', d, fn, line))
    # modules never referenced by any autoload list (loaded on demand only)
    referenced = set()
    for a in auto:
        f = a.split('\t')
        if f[2] != 'SYMLINK': referenced.add(norm(os.path.basename(f[2].split(' ')[0]).replace('.ko', '')))
    # dependency closure of the referenced ones
    changed = True
    while changed:
        changed = False
        for n, m in mods.items():
            if norm(n) in referenced:
                for d in (m['mi'].get('depends') or [''])[0].split(','):
                    if d and norm(d) not in referenced:
                        referenced.add(norm(d)); changed = True
    notauto = sorted(n for n in mods if norm(n) not in referenced)
    base = '%s/out/kmod/%s--%s' % (W, v, img)
    open(base + '.mods.tsv', 'w').write('name\tsize\tvermagic\tdepends\tversion\tsrcversion\tlicense\tn_exports\tn_undef\telf\tfirmware\n' + '\n'.join(rows) + '\n')
    open(base + '.problems.txt', 'w').write('\n'.join(probs) + '\n')
    open(base + '.autoload.tsv', 'w').write('\n'.join(auto) + '\n')
    open(base + '.notauto.txt', 'w').write('\n'.join(notauto) + '\n')
    c = collections.Counter(x.split('\t')[0] for x in probs)
    print('%s %s: kernel %s (%s) banner: %s' % (v, img, kver, kname, ban))
    print('    modules %d, builtin list %d, kernel exports %d, vermagics %s' % (len(mods), len(builtin), len(kexp), dict(vermagics)))
    print('    autoload entries %d, modules not reached by autoload lists %d; problems %s' % (len(auto), len(notauto), dict(c)))
for v in VERS:
    for img in IMAGES:
        run(v, img)
