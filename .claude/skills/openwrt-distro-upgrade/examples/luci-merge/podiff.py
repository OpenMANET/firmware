#!/usr/bin/env python3
# Compare two .po/.pot files entry by entry, ignoring '#:' reference lines.
# Prints entries added, removed and changed (msgstr), keyed by (msgctxt, msgid).
import re, sys

def parse(text):
    ents = {}
    for blk in re.split(r'\n[ \t]*\n', text.strip('\n')):
        lines = [l for l in blk.split('\n') if not l.startswith('#:')]
        key = {'msgctxt': '', 'msgid': '', 'msgid_plural': ''}
        val = {}
        cur = None
        for l in lines:
            if l.startswith('#'):
                continue
            m = re.match(r'^(msgctxt|msgid_plural|msgid|msgstr(?:\[\d+\])?) "(.*)"$', l)
            if m:
                cur = m.group(1)
                tgt = key if cur in key else val
                tgt[cur] = m.group(2)
            elif l.startswith('"') and cur:
                tgt = key if cur in key else val
                tgt[cur] += l[1:-1]
        k = (key['msgctxt'], key['msgid'], key['msgid_plural'])
        flags = ' '.join(l for l in lines if l.startswith('#,'))
        ents[k] = (tuple(sorted(val.items())), flags)
    return ents

a = parse(open(sys.argv[1], encoding='utf-8').read())
b = parse(open(sys.argv[2], encoding='utf-8').read())
added = [k for k in b if k not in a]
removed = [k for k in a if k not in b]
changed = [k for k in a if k in b and a[k] != b[k]]
print('added=%d removed=%d changed=%d' % (len(added), len(removed), len(changed)))
if len(sys.argv) > 3:
    for k in added: print('+', k[1][:90], '|', dict(b[k][0]).get('msgstr', '')[:60] or dict(b[k][0]).get('msgstr[0]', '')[:60])
    for k in removed: print('-', k[1][:90])
    for k in changed: print('~', k[1][:90], a[k], '->', b[k])
