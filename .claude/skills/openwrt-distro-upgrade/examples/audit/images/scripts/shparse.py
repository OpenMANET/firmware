"""Best-effort POSIX-shell scanner: returns (commands, functions_defined, sourced_files) for a script text.
commands: list of (line, word) for every word found in command position (assignments, keywords skipped).
It does not execute anything."""
import re
KEYWORDS = {'if', 'then', 'else', 'elif', 'fi', 'do', 'done', 'while', 'until', 'for', 'case', 'esac', 'in', '{', '}', '!', 'function', 'select', 'time'}
ASSIGN = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*(\[[^\]]*\])?\+?=')
WRAPPERS = {'exec', 'command', 'nohup', 'nice', 'env', 'xargs', 'time', 'timeout', 'sudo', 'ionice', 'chroot', 'setsid', 'eval', 'builtin', 'flock', 'start-stop-daemon', 'trap', 'watch', 'lock'}
class Scanner:
    def __init__(self, text):
        self.t = text; self.n = len(text)
        self.cmds = []; self.funcs = set(); self.sourced = []
    def line(self, i): return self.t.count('\n', 0, i) + 1
    def scan(self, start=0, end=None, base=None):
        t = self.t; n = self.n if end is None else end
        i = start
        at_cmd = True
        ctx = []            # stack: 'case-head', 'case-pat', 'case-body', 'sub', 'for-head'
        heredocs = []       # pending (delim, strip_tabs)
        wrapper = None      # previous command word was a wrapper -> next plain word is a command too
        prev_cmd = None
        while i < n:
            c = t[i]
            if c == '\\' and i + 1 < n and t[i + 1] == '\n': i += 2; continue
            if c in ' \t\r': i += 1; continue
            if c == '\n':
                i += 1
                # consume heredoc bodies
                while heredocs:
                    delim, strip = heredocs.pop(0)
                    while i < n:
                        j = t.find('\n', i)
                        if j < 0: j = n
                        ln = t[i:j]
                        i = min(j + 1, n)
                        if (ln.lstrip('\t') if strip else ln) == delim: break
                at_cmd = True; wrapper = None
                if ctx and ctx[-1] == 'for-head': ctx.pop()
                continue
            if c == '#':
                j = t.find('\n', i)
                i = n if j < 0 else j
                continue
            if c == ';':
                if t.startswith(';;', i) or t.startswith(';&', i):
                    i += 2
                    if ctx and ctx[-1] == 'case-body': ctx[-1] = 'case-pat'
                else: i += 1
                at_cmd = True; wrapper = None
                if ctx and ctx[-1] == 'for-head': ctx.pop()
                continue
            if c == '&':
                if t.startswith('&&', i): i += 2
                elif t.startswith('&>', i): i += 2; i = self.skip_word(i, n); continue
                else: i += 1
                at_cmd = True; wrapper = None; continue
            if c == '|':
                i += 2 if t.startswith('||', i) else 1
                at_cmd = True; wrapper = None; continue
            if c == '(':
                if ctx and ctx[-1] == 'case-pat': i += 1; continue   # optional ( before pattern
                if t.startswith('((', i) and at_cmd:
                    j = t.find('))', i)
                    i = n if j < 0 else j + 2; at_cmd = False; continue
                ctx.append('sub'); i += 1; at_cmd = True; continue
            if c == ')':
                if ctx and ctx[-1] == 'case-pat': ctx[-1] = 'case-body'; at_cmd = True
                elif ctx and ctx[-1] == 'sub': ctx.pop(); at_cmd = False
                i += 1; continue
            if c in '<>':
                # redirection
                m = re.match(r'<<-?', t[i:i + 3])
                if t.startswith('<<<', i):
                    i += 3; i = self.skip_ws(i, n); i = self.skip_word(i, n); continue
                if m:
                    strip = m.group(0) == '<<-'
                    i += len(m.group(0)); i = self.skip_ws(i, n)
                    j = self.skip_word(i, n)
                    delim = t[i:j].replace("'", '').replace('"', '').replace('\\', '')
                    heredocs.append((delim, strip)); i = j; continue
                m = re.match(r'[<>]+[&|]?', t[i:])
                i += len(m.group(0)); i = self.skip_ws(i, n)
                if i < n and t[i] == '-': i += 1; continue
                i = self.skip_word(i, n); continue
            # a word
            j = self.skip_word(i, n, scan_subst=True)
            if j == i: i += 1; continue
            w = t[i:j]
            wi = i
            i = j
            # fd-number before redirection, e.g. 2>/dev/null
            if w.isdigit() and i < n and t[i] in '<>': continue
            if ctx and ctx[-1] == 'case-pat':
                if w == 'esac': ctx.pop(); at_cmd = False
                continue
            if ctx and ctx[-1] == 'case-head':
                if w == 'in': ctx[-1] = 'case-pat'
                continue
            if ctx and ctx[-1] == 'for-head':
                continue
            if not at_cmd:
                if wrapper:
                    # first plain non-option word after a wrapper is a command as well
                    if wrapper == 'trap':
                        wrapper = None
                    elif w.startswith('-') or ASSIGN.match(w) or re.match(r'^[0-9.]+[smhd]?$', w):
                        pass
                    else:
                        self.add(wi, w, via=wrapper); wrapper = None
                if prev_cmd in ('.', 'source') and not self.sourced_done:
                    self.sourced.append((self.line(wi), w)); self.sourced_done = True
                continue
            # command position
            if ASSIGN.match(w):
                continue
            if w in KEYWORDS:
                if w == 'case': ctx.append('case-head'); at_cmd = False
                elif w in ('for', 'select'): ctx.append('for-head'); at_cmd = False
                elif w == 'function':
                    i = self.skip_ws(i, n); j = self.skip_word(i, n)
                    self.funcs.add(t[i:j].rstrip('()')); i = j
                    k = self.skip_ws(i, n)
                    if t.startswith('()', k): i = k + 2
                elif w == 'esac':
                    if ctx and ctx[-1] in ('case-body', 'case-pat'): ctx.pop()
                    at_cmd = False
                elif w in ('fi', 'done', '}'): at_cmd = False
                elif w == 'in': pass
                continue
            # function definition?  name ( )
            k = self.skip_ws(i, n)
            m = re.match(r'\(\s*\)', t[k:k + 8])
            if m and re.match(r'^[A-Za-z_][A-Za-z0-9_.:-]*$', w):
                self.funcs.add(w); i = k + len(m.group(0)); at_cmd = True; continue
            if w.endswith('()') and re.match(r'^[A-Za-z_][A-Za-z0-9_.:-]*\(\)$', w):
                self.funcs.add(w[:-2]); at_cmd = True; continue
            self.add(wi, w)
            prev_cmd = self.unq(w); self.sourced_done = False
            at_cmd = False
            wrapper = prev_cmd if prev_cmd in WRAPPERS else None
        return self
    sourced_done = False
    def unq(self, w):
        if len(w) >= 2 and w[0] == w[-1] and w[0] in '"\'': return w[1:-1]
        return w
    def add(self, i, w, via=None):
        self.cmds.append((self.line(i), self.unq(w), via))
    def skip_ws(self, i, n):
        while i < n and self.t[i] in ' \t': i += 1
        return i
    def skip_word(self, i, n, scan_subst=False):
        """advance over one shell word starting at i; recursively scan command substitutions"""
        t = self.t
        while i < n:
            c = t[i]
            if c in ' \t\n;&|<>': break
            if c in '()':
                break
            if c == '\\': i += 2; continue
            if c == "'":
                j = t.find("'", i + 1)
                i = n if j < 0 else j + 1; continue
            if c == '"':
                i = self.skip_dq(i + 1, n); continue
            if c == '`':
                j = i + 1
                while j < n and t[j] != '`':
                    if t[j] == '\\': j += 1
                    j += 1
                self.scan_sub(i + 1, min(j, n)); i = j + 1; continue
            if c == '$' and i + 1 < n:
                d = t[i + 1]
                if d == '(':
                    if t.startswith('$((', i):
                        j = self.match_paren(i + 1, n); i = j; continue
                    j = self.match_paren(i + 1, n)
                    self.scan_sub(i + 2, j - 1); i = j; continue
                if d == '{':
                    i = self.match_brace(i + 1, n); continue
                i += 1; continue
            i += 1
        return i
    def skip_dq(self, i, n):
        t = self.t
        while i < n:
            c = t[i]
            if c == '\\': i += 2; continue
            if c == '"': return i + 1
            if c == '`':
                j = i + 1
                while j < n and t[j] != '`':
                    if t[j] == '\\': j += 1
                    j += 1
                self.scan_sub(i + 1, min(j, n)); i = j + 1; continue
            if c == '$' and i + 1 < n and t[i + 1] == '(':
                if t.startswith('$((', i):
                    i = self.match_paren(i + 1, n); continue
                j = self.match_paren(i + 1, n)
                self.scan_sub(i + 2, j - 1); i = j; continue
            if c == '$' and i + 1 < n and t[i + 1] == '{':
                i = self.match_brace(i + 1, n); continue
            i += 1
        return i
    def match_paren(self, i, n):
        """t[i] == '(' -> index after the matching ')' (quotes respected)"""
        t = self.t; depth = 0
        while i < n:
            c = t[i]
            if c == '\\': i += 2; continue
            if c == "'":
                j = t.find("'", i + 1); i = n if j < 0 else j + 1; continue
            if c == '"':
                # do not scan here (scan_sub will), just skip
                j = i + 1
                while j < n and t[j] != '"':
                    if t[j] == '\\': j += 1
                    j += 1
                i = j + 1; continue
            if c == '(': depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0: return i + 1
            i += 1
        return n
    def match_brace(self, i, n):
        t = self.t; depth = 0
        while i < n:
            c = t[i]
            if c == '\\': i += 2; continue
            if c == "'":
                j = t.find("'", i + 1); i = n if j < 0 else j + 1; continue
            if c == '$' and i + 1 < n and t[i + 1] == '(' and not t.startswith('$((', i):
                j = self.match_paren(i + 1, n); self.scan_sub(i + 2, j - 1); i = j; continue
            if c == '`':
                j = t.find('`', i + 1); j = n if j < 0 else j
                self.scan_sub(i + 1, j); i = j + 1; continue
            if c == '{': depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0: return i + 1
            i += 1
        return n
    def scan_sub(self, a, b):
        if b > a: self.scan(a, b)
def parse(text):
    s = Scanner(text)
    try:
        s.scan()
    except RecursionError:
        pass
    return s.cmds, s.funcs, s.sourced
