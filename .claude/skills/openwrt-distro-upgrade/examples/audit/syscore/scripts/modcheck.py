#!/usr/bin/env python3
# modcheck.py ROOT CLS.tsv -> for non-upstream lua / ucode scripts in an unpacked image (excluding /www):
#   MOD <script> <module not found>      CMD <script> <command in system()/popen()/os.execute() not found>
# Heuristic (string literals only). Never executes anything.
import sys, os, re
root, cls = sys.argv[1], sys.argv[2]
PATHS = ['/bin', '/sbin', '/usr/bin', '/usr/sbin']
def ex(p): return os.path.lexists(root + p)
def have(c): return ex(c) if c.startswith('/') else any(ex(d + '/' + c) for d in PATHS)
def lua_mod(m):
    p = m.replace('.', '/')
    return any(ex(x) for x in ('/usr/lib/lua/%s.lua' % p, '/usr/lib/lua/%s/init.lua' % p, '/usr/lib/lua/%s.so' % p,
                               '/usr/lib/lua/5.1/%s.so' % p, '/usr/share/lua/%s.lua' % p))
def uc_mod(m):
    p = m.replace('.', '/')
    return any(ex(x) for x in ('/usr/share/ucode/%s.uc' % p, '/usr/lib/ucode/%s.so' % p, '/usr/share/ucode/%s.so' % p))
SKIPW = set('if then else fi for do done while case esac [ [[ test echo printf cd export exit return set . : true false eval exec local read shift sleep wait kill trap command'.split())
for line in open(cls, encoding='utf-8', errors='replace'):
    c = line.rstrip('\n').split('\t')
    if len(c) < 5: continue
    path, mode, klass, rel19, sheb = c[:5]
    if klass.startswith('UP:') or path.startswith('/www/'): continue
    is_lua = path.endswith('.lua') or 'lua' in sheb
    is_uc = path.endswith('.uc') or 'ucode' in sheb
    if not (is_lua or is_uc): continue
    try: txt = open(root + path, encoding='utf-8', errors='replace').read()
    except OSError: continue
    if is_lua:
        for m in re.finditer(r'''require\s*\(?\s*["']([A-Za-z0-9_.]+)["']''', txt):
            if not lua_mod(m.group(1)): print('MOD', path, m.group(1), klass, rel19, sep='\t')
        calls = re.findall(r'''(?:os\.execute|io\.popen|sys\.exec|sys\.call|util\.exec|luci\.sys\.exec|luci\.util\.exec)\s*\(\s*["']([^"']+)''', txt)
    else:
        for m in re.finditer(r'''(?:import\s+(?:[^;]*?\s+from\s+)?|require\s*\(\s*)["']([A-Za-z0-9_.]+)["']''', txt):
            if not uc_mod(m.group(1)): print('MOD', path, m.group(1), klass, rel19, sep='\t')
        calls = re.findall(r'''(?:system|popen)\s*\(\s*(?:\[\s*)?["'`]([^"'`]+)''', txt)
    for s in calls:
        for seg in re.split(r'&&|\|\||[;|]', s):
            t = seg.strip().split()
            while t and re.match(r'^[A-Za-z_][A-Za-z0-9_]*=', t[0]): t.pop(0)
            if not t: continue
            w = t[0]
            if not re.match(r'^(/[A-Za-z0-9_./+-]+|[A-Za-z_][A-Za-z0-9_.+-]*)$', w) or w in SKIPW: continue
            if not have(w): print('CMD', path, w, klass, rel19, sep='\t')
