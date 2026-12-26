#!/usr/bin/env python3
"""Task 5: every ucode file of every image: (a) static module availability: import ... from 'x' / import 'x' /
require('x') -> /usr/lib/ucode/<x>.so or /usr/share/ucode/<x>.uc (dots -> '/'; ucode compiler.c
uc_compiler_expand_module_path) or relative to the script; (b) compile-only syntax check with the host ucode
(-c -o <scratch file>: main.c compile() writes bytecode and returns before uc_vm_execute; nothing is executed),
raw mode first, template mode (-T) if the file is a template.
-> out/ucode/<ver>--<image>.tsv (one line per file), out/ucode/<ver>--<image>.problems.txt"""
import os, sys, re, subprocess, collections, posixpath, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
UCODE = S + '/step20/tree/staging_dir/hostpkg/bin/ucode'
os.makedirs(W + '/out/ucode', exist_ok=True)
SCR = W + '/out/ucode/scratch.out'
IMPORT = re.compile(r'''(?:^|[;\n])\s*import\s+(?:[^'";]*?\s+from\s+)?['"]([^'"]+)['"]''')
REQUIRE = re.compile(r'''\brequire\s*\(\s*['"]([^'"]+)['"]\s*\)''')
REQUIRE_DYN = re.compile(r'''\brequire\s*\(\s*(?!['"])([^)]{1,80})\)''')
def strip_comments(t):
    t = re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), t, flags=re.S)
    t = re.sub(r'(^|[^:"\'\\])//[^\n]*', r'\1', t)
    return t
def is_ucode(p, e, head):
    k = e[4]
    if e[0] != 'f': return None
    if k.startswith('script:') and re.search(r'\bucode\b', k): return 'raw'
    if p.endswith('.ut'): return 'tpl'
    if p.endswith('.uc'):
        if '/templates/' in p or p.startswith('/usr/share/firewall4/templates'): return 'tpl'
        return 'raw'
    if p.startswith('/usr/share/rpcd/ucode/') and k == 'text': return 'raw'
    return None
cache = {}
ABSIMP = re.compile(r'''(import\s+(?:[^'";]*?\s+from\s+)?['"])(/[^'"]+)(['"])''')
def compile_check(path, mode, root_dir):
    raw = open(path, 'rb').read()
    key = (hashlib.sha256(raw).hexdigest(), mode, posixpath.dirname(path)[len(root_dir):], root_dir)
    if key in cache: return cache[key]
    txt = raw.decode('utf-8', errors='replace')
    is_module = bool(re.search(r'(^|\n)\s*export\s', strip_comments(txt)))
    src = path
    note = ''
    if ABSIMP.search(txt):
        # absolute import paths are target paths: compile a scratch copy whose import strings point into the image root
        src = W + '/out/ucode/scratch-src/' + posixpath.basename(path)
        os.makedirs(posixpath.dirname(src), exist_ok=True)
        open(src, 'w').write(ABSIMP.sub(lambda m: m.group(1) + root_dir + m.group(2) + m.group(3), txt))
        note = ' [abs-import paths rewritten to image root]'
    args = [UCODE, '-L', root_dir + '/usr/lib/ucode/*.so', '-L', root_dir + '/usr/share/ucode/*.uc']
    if mode == 'tpl': args.append('-T')
    args += ['-cmodule' if is_module else '-c', '-o', SCR, src]
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=60, cwd=W + '/out/ucode')
        res = (r.returncode, (r.stderr + r.stdout).strip() + note)
    except subprocess.TimeoutExpired:
        res = (-999, 'TIMEOUT')
    cache[key] = res
    return res
def run(v, img):
    r = root(v, img)
    inv = {}
    for line in open('%s/out/inv/%s--%s.tsv' % (W, v, img), encoding='utf-8', errors='surrogateescape'):
        f = line.rstrip('\n').split('\t'); inv[f[0]] = f[1:]
    rows = []; probs = []
    mods_so = set(); mods_uc = set()
    for p in inv:
        if p.startswith('/usr/lib/ucode/') and p.endswith('.so'): mods_so.add(p[len('/usr/lib/ucode/'):-3].replace('/', '.'))
        if p.startswith('/usr/share/ucode/') and p.endswith('.uc'): mods_uc.add(p[len('/usr/share/ucode/'):-3].replace('/', '.'))
    n = 0
    for p, e in sorted(inv.items()):
        if e[0] != 'f' or not (e[4] == 'text' or e[4].startswith('script:')): continue
        mode = is_ucode(p, e, None)
        if not mode: continue
        n += 1
        txt = open(r + p, encoding='utf-8', errors='replace').read()
        code = strip_comments(txt)
        if mode == 'tpl':
            code = '\n'.join(re.findall(r'\{%[-+]?(.*?)[-+]?%\}', txt, flags=re.S) + re.findall(r'\{\{(.*?)\}\}', txt, flags=re.S))
        mods = sorted(set(IMPORT.findall(code)) | set(REQUIRE.findall(code)))
        dyn = sorted(set(x.strip() for x in REQUIRE_DYN.findall(code)))
        missing = []
        for m in mods:
            if '/' in m:
                t = posixpath.normpath(posixpath.join(posixpath.dirname(p), m))
                if t not in inv: missing.append(m)
                continue
            if m in mods_so or m in mods_uc: continue
            rel = posixpath.join(posixpath.dirname(p), m.replace('.', '/'))
            if rel + '.uc' in inv or rel + '.so' in inv: continue
            missing.append(m)
        rc, msg = compile_check(r + p, mode, r)
        used = mode
        if rc != 0:
            alt = 'tpl' if mode == 'raw' else 'raw'
            if alt == 'raw' or re.search(r'\{%|\{\{|\{#', txt):
                rc2, msg2 = compile_check(r + p, alt, r)
                if rc2 == 0: rc, msg, used = rc2, msg2, alt + '(fallback)'
        rows.append('\t'.join([p, used, 'OK' if rc == 0 else 'FAIL rc=%d' % rc, ' '.join(mods), ' '.join(missing), ' | '.join(dyn)]))
        if missing: probs.append('MODULE-MISSING\t%s\t%s' % (p, ' '.join(missing)))
        if rc != 0: probs.append('COMPILE-FAIL\t%s\t%s\t%s' % (p, mode, msg.replace(r, '').replace('\n', ' ⏎ ')[:600]))
    open('%s/out/ucode/%s--%s.tsv' % (W, v, img), 'w').write('\n'.join(rows) + '\n')
    open('%s/out/ucode/%s--%s.problems.txt' % (W, v, img), 'w').write('\n'.join(probs) + ('\n' if probs else ''))
    c = collections.Counter(x.split('\t')[0] for x in probs)
    print('%s %s: ucode files %d; .so modules %d (%s); .uc modules %d; problems %s' % (v, img, n, len(mods_so), ' '.join(sorted(mods_so)), len(mods_uc), dict(c)))
for v in VERS:
    for img in IMAGES: run(v, img)
if os.path.exists(SCR): os.remove(SCR)
