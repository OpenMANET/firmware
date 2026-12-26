#!/usr/bin/env python3
"""Replace one zdiff3 conflict block in a file.

Usage: resolve.py FILE START_LINE < replacement
START_LINE is the 1-based line number of the block's '<<<<<<< ' marker in the
file as it is now. The block runs to the next '>>>>>>> ' line. The
replacement text (stdin) replaces the whole block, markers included.
Use the special replacement '@OURS', '@BASE' or '@THEIRS' to keep one side.
"""
import sys

path, start = sys.argv[1], int(sys.argv[2])
lines = open(path, encoding='utf-8').read().split('\n')
i = start - 1
if not lines[i].startswith('<<<<<<< '):
    sys.exit('line %d is not a conflict start: %r' % (start, lines[i][:60]))
j = i
mid = base = None
while not lines[j].startswith('>>>>>>> '):
    if lines[j].startswith('||||||| ') and base is None:
        base = j
    if lines[j] == '=======' and mid is None:
        mid = j
    j += 1
    if j >= len(lines):
        sys.exit('unterminated conflict')
if base is None or mid is None:
    sys.exit('not a zdiff3 block')
rep = sys.stdin.read()
if rep.strip() == '@OURS':
    new = lines[i + 1:base]
elif rep.strip() == '@BASE':
    new = lines[base + 1:mid]
elif rep.strip() == '@THEIRS':
    new = lines[mid + 1:j]
else:
    if rep.endswith('\n'):
        rep = rep[:-1]
    new = rep.split('\n') if rep != '' else []
lines[i:j + 1] = new
open(path, 'w', encoding='utf-8').write('\n'.join(lines))
left = sum(1 for l in lines if l.startswith('<<<<<<< '))
print('%s: replaced lines %d-%d with %d lines; %d conflict blocks left' % (path, start, j + 1, len(new), left))
