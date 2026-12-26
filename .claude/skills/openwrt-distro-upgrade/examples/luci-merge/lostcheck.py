#!/usr/bin/env python3
"""Lost-change check for a three-way merge.

usage: lostcheck.py REPO PATH BASE OURS THEIRS [FINAL_FILE]

For each side (OURS = upstream, THEIRS = Morse) list the lines that side added
relative to BASE (git diff -U0, '+' lines) that do not occur anywhere in the
final file (whitespace-insensitive, blank lines and lone braces ignored).
Also list BASE lines that the side deleted but that still occur in the final
file while the other side kept them unchanged (possible reverted deletions).
FINAL_FILE defaults to REPO/PATH (the working tree).
"""
import subprocess, sys, re, collections

repo, path, base, ours, theirs = sys.argv[1:6]
final = sys.argv[6] if len(sys.argv) > 6 else f"{repo}/{path}"

def norm(s):
    return re.sub(r'\s+', '', s)

def trivial(n):
    return n in ('', '{', '}', '};', '});', ')', ');', '],', ']', '});', '},', '*/', '/*', '//')

def show(rev):
    r = subprocess.run(['git', '-C', repo, 'show', f'{rev}:{path}'], capture_output=True, text=True)
    return r.stdout.split('\n') if r.returncode == 0 else []

def diff(a, b):
    r = subprocess.run(['git', '-C', repo, 'diff', '-U0', '--no-color', a, b, '--', path],
                       capture_output=True, text=True)
    added, removed = [], []
    for l in r.stdout.split('\n'):
        if l.startswith('+++') or l.startswith('---'):
            continue
        if l.startswith('+'):
            added.append(l[1:])
        elif l.startswith('-'):
            removed.append(l[1:])
    return added, removed

fin = open(final).read().split('\n')
fin_set = collections.Counter(norm(l) for l in fin)
base_lines = show(base)
base_set = collections.Counter(norm(l) for l in base_lines)

for side, rev, other in (('UPSTREAM', ours, theirs), ('MORSE', theirs, ours)):
    added, removed = diff(base, rev)
    other_set = collections.Counter(norm(l) for l in show(other))
    missing = [l for l in added if not trivial(norm(l)) and norm(l) not in fin_set]
    print(f"== {side} added {len(added)} lines; missing from final: {len(missing)}")
    for l in missing:
        print('   - ' + l.strip()[:200])
    # deletions by this side that survive in final although the other side did not touch them
    side_set = collections.Counter(norm(l) for l in show(rev))
    revived = [l for l in removed if not trivial(norm(l)) and norm(l) in fin_set
               and norm(l) not in side_set and norm(l) in other_set]
    print(f"== {side} deleted {len(removed)} lines; still in final (and kept by other side): {len(revived)}")
    for l in revived:
        print('   + ' + l.strip()[:200])
