#!/usr/bin/env python3
"""jscheck.py FILE... : structural JavaScript check (not a full parser).

Tokenizes comments, '...' and "..." strings, template literals with nested
${...}, and regex literals (by previous-token context), and verifies that
(), [], {} and ${} nest and balance. Reports unterminated strings, comments,
templates and regexes, stray/mismatched closers and unclosed openers.
Exit status 1 if any file has a problem.
"""
import re
import sys

KW_BEFORE_REGEX = {'return', 'typeof', 'case', 'do', 'else', 'in', 'of', 'new',
                   'delete', 'void', 'throw', 'instanceof', 'yield', 'await'}
PAIRS = {')': '(', ']': '[', '}': '{'}
IDENT = re.compile(r'[A-Za-z_$\u0080-\uffff][\w$\u0080-\uffff]*')
NUM = re.compile(r'(?:0[xX][0-9a-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+|(?:\d[\d_]*\.?[\d_]*|\.\d[\d_]*)(?:[eE][+-]?\d+)?)n?')


def check(src):
    errs = []
    stack = []  # entries: (char, line) ; '`' marks template ${ frame as '${'
    i, n, line = 0, len(src), 1
    prev = None  # previous significant token kind: 'id', 'num', 'kw', 'punct:<c>', None

    def regex_allowed():
        if prev is None:
            return True
        if prev in ('id', 'num', 'str', 'tpl', 'regex'):
            return False
        if prev.startswith('kw:'):
            return prev[3:] in KW_BEFORE_REGEX
        if prev.startswith('punct:'):
            return prev[6:] not in (')', ']')
        return True

    def scan_template(i, line):
        # i points just after the opening backtick (or after a closing } of ${})
        while i < n:
            c = src[i]
            if c == '\\':
                if i + 1 < n and src[i + 1] == '\n':
                    line += 1
                i += 2
                continue
            if c == '\n':
                line += 1
            if c == '`':
                return i + 1, line, 'end'
            if c == '$' and i + 1 < n and src[i + 1] == '{':
                return i + 2, line, 'expr'
            i += 1
        return i, line, 'eof'

    while i < n:
        c = src[i]
        if c == '\n':
            line += 1
            i += 1
            continue
        if c in ' \t\r\f\v\ufeff\u00a0':
            i += 1
            continue
        if src.startswith('//', i):
            j = src.find('\n', i)
            i = n if j < 0 else j
            continue
        if src.startswith('/*', i):
            j = src.find('*/', i + 2)
            if j < 0:
                errs.append(f'{line}: unterminated block comment')
                break
            line += src.count('\n', i, j)
            i = j + 2
            continue
        if c in '\'"':
            j = i + 1
            start = line
            while j < n and src[j] != c:
                if src[j] == '\\':
                    if j + 1 < n and src[j + 1] == '\n':
                        line += 1
                    j += 2
                    continue
                if src[j] == '\n':
                    errs.append(f'{start}: unterminated string literal')
                    break
                j += 1
            if j >= n:
                errs.append(f'{start}: unterminated string at EOF')
                break
            i = j + 1
            prev = 'str'
            continue
        if c == '`':
            start = line
            i, line, how = scan_template(i + 1, line)
            if how == 'eof':
                errs.append(f'{start}: unterminated template literal')
                break
            if how == 'expr':
                stack.append(('${', line))
                prev = None
                continue
            prev = 'tpl'
            continue
        if c == '/' and regex_allowed():
            j = i + 1
            start = line
            in_class = False
            while j < n:
                d = src[j]
                if d == '\\':
                    j += 2
                    continue
                if d == '\n':
                    errs.append(f'{start}: unterminated regex literal')
                    break
                if in_class:
                    if d == ']':
                        in_class = False
                elif d == '[':
                    in_class = True
                elif d == '/':
                    break
                j += 1
            if j >= n:
                errs.append(f'{start}: unterminated regex at EOF')
                break
            j += 1
            while j < n and (src[j].isalnum() or src[j] == '_'):
                j += 1
            i = j
            prev = 'regex'
            continue
        m = IDENT.match(src, i)
        if m:
            w = m.group(0)
            prev = 'kw:' + w if w in KW_BEFORE_REGEX or w in ('if', 'while', 'for', 'switch', 'catch', 'function', 'class', 'const', 'let', 'var', 'this', 'super', 'null', 'true', 'false', 'undefined') else 'id'
            if prev in ('kw:this', 'kw:super', 'kw:null', 'kw:true', 'kw:false', 'kw:undefined'):
                prev = 'id'
            i = m.end()
            continue
        if c.isdigit() or (c == '.' and i + 1 < n and src[i + 1].isdigit()):
            m = NUM.match(src, i)
            i = m.end() if m and m.end() > i else i + 1
            prev = 'num'
            continue
        if c in '([{':
            stack.append((c, line))
            prev = 'punct:' + c
            i += 1
            continue
        if c in ')]}':
            if not stack:
                errs.append(f'{line}: stray {c!r}')
                i += 1
                prev = 'punct:' + c
                continue
            top, tl = stack.pop()
            if c == '}' and top == '${':
                start = line
                i, line, how = scan_template(i + 1, line)
                if how == 'eof':
                    errs.append(f'{start}: unterminated template literal (after ${{}})')
                    break
                if how == 'expr':
                    stack.append(('${', line))
                    prev = None
                    continue
                prev = 'tpl'
                continue
            if PAIRS[c] != top:
                errs.append(f'{line}: {c!r} closes {top!r} opened at line {tl}')
            i += 1
            prev = 'punct:' + c
            continue
        # other punctuators (multi-char ops are fine one char at a time)
        if src.startswith('=>', i):
            prev = 'punct:=>'
            i += 2
            continue
        if src.startswith('++', i) or src.startswith('--', i):
            # postfix ++/-- after an operand keeps operand context
            i += 2
            continue
        prev = 'punct:' + c
        i += 1
    for top, tl in stack:
        errs.append(f'{tl}: unclosed {top!r}')
    return errs


def main():
    bad = 0
    for p in sys.argv[1:]:
        src = open(p, encoding='utf-8').read()
        errs = check(src)
        if errs:
            bad = 1
            print(f'{p}: {len(errs)} problem(s)')
            for e in errs[:10]:
                print('   ', e)
        else:
            print(f'{p}: OK')
    sys.exit(bad)


if __name__ == '__main__':
    main()
