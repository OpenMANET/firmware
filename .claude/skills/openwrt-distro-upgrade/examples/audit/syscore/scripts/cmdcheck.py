#!/usr/bin/env python3
# cmdcheck.py ROOT CLS.tsv  -> for each non-upstream shell script in an unpacked image:
#   SRC  <script> <sourced file missing in image>
#   CMD  <script> <command word not found in image PATH / builtins / shell functions>
# Heuristic tokenizer: results must be read by a person. Never executes anything.
import sys, os, re
root, cls = sys.argv[1], sys.argv[2]
PATHS = ['/bin', '/sbin', '/usr/bin', '/usr/sbin']
BUILTIN = set('''. : [ [[ alias bg break cd chdir command continue echo eval exec exit export false fg
getopts hash help history jobs kill let local printf pwd read readonly return set shift source test times
trap true type ulimit umask unalias unset wait if then else elif fi for in do done case esac while until
function time ! { } select'''.split())
def exists(p):
    return os.path.lexists(root + p)
def have(cmd):
    if cmd.startswith('/'):
        return exists(cmd)
    return any(exists(d + '/' + cmd) for d in PATHS)
fn_re = re.compile(r'^\s*(?:function\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*\(\)', re.M)
funcs = set()
shell_files = []
for dp, dn, fn in os.walk(root):
    rel = dp[len(root):]
    if rel.startswith(('/proc', '/sys', '/dev', '/lib/modules', '/usr/lib/lua', '/www', '/usr/share/ucode', '/lib/firmware')):
        dn[:] = []
        continue
    for f in fn:
        p = os.path.join(dp, f)
        if os.path.islink(p) or not os.path.isfile(p):
            continue
        try:
            with open(p, 'rb') as fh:
                head = fh.read(4096)
        except OSError:
            continue
        if b'\0' in head:
            continue
        try:
            txt = open(p, encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        if len(txt) > 400000:
            continue
        for m in fn_re.finditer(txt):
            funcs.add(m.group(1))
wanted = []
for line in open(cls, encoding='utf-8', errors='replace'):
    c = line.rstrip('\n').split('\t')
    if len(c) < 5:
        continue
    path, mode, klass, rel19, sheb = c[:5]
    if klass.startswith('UP:'):
        continue
    shell = bool(re.search(r'^#!\s*/bin/(sh|ash|bash)\b|^#!\s*/usr/bin/env\s+(sh|bash)\b', sheb)) or \
        path.startswith(('/etc/init.d/', '/etc/uci-defaults/', '/etc/hotplug.d/', '/etc/board.d/', '/lib/preinit/',
                         '/lib/netifd/proto/', '/lib/upgrade/', '/lib/functions/', '/etc/rc.button/', '/etc/profile.d/')) or \
        'rc.common' in sheb
    if not shell or path.endswith(('.uc', '.lua', '.json', '.py')):
        continue
    wanted.append((path, klass, rel19))
src_re = re.compile(r'(?:^|[;&|({]|\bthen\b|\bdo\b|\belse\b)\s*(?:\.|source)\s+"?(/[A-Za-z0-9_./+-]+)"?')
split_re = re.compile(r'\$\(|`|&&|\|\||[;|&(){}]|\bthen\b|\bdo\b|\belse\b|\belif\b|\bif\b|\bwhile\b|\buntil\b|\bxargs\b(?:\s+-\S+)*|\bexec\b|\bnohup\b|\bnice\b(?:\s+-n\s*\S+)?|\btimeout\b\s+\S+|\bcommand\s+-v\b|\bwhich\b|!\s')
word_re = re.compile(r'^(/[A-Za-z0-9_./+-]+|[A-Za-z_][A-Za-z0-9_.+-]*)$')
assign_re = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*=')
for path, klass, rel19 in wanted:
    try:
        txt = open(root + path, encoding='utf-8', errors='replace').read()
    except OSError:
        continue
    lines = txt.replace('\\\n', ' ').split('\n')
    out = []
    heredoc = None
    for ln in lines:
        if heredoc is not None:
            if ln.strip() == heredoc:
                heredoc = None
            continue
        m = re.search(r'<<-?\s*[\'"\\]?([A-Za-z_][A-Za-z0-9_]*)[\'"]?', ln)
        if m and '<<<' not in ln:
            heredoc = m.group(1)
        ln = re.sub(r'(^|\s)#.*$', '', ln)
        out.append(ln)
    local_funcs = set(m.group(1) for m in fn_re.finditer(txt))
    for ln in out:
        for m in src_re.finditer(ln):
            if not exists(m.group(1)):
                print('SRC', path, m.group(1), klass, rel19, sep='\t')
        # drop quoted strings content to reduce noise, keep $( ) inside double quotes
        ln2 = re.sub(r"'[^']*'", "''", ln)
        for seg in split_re.split(ln2):
            toks = seg.strip().split()
            while toks and assign_re.match(toks[0]):
                toks.pop(0)
            if not toks:
                continue
            w = toks[0].strip('"')
            if not word_re.match(w):
                continue
            if w in BUILTIN or w in funcs or w in local_funcs:
                continue
            if w.endswith(')'):
                continue
            if not have(w):
                print('CMD', path, w, klass, rel19, sep='\t')
