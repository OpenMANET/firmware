#!/usr/bin/env python3
# usage: python3 -I t2b_users.py <img19> <img110>
# Emulates 1.10 /lib/preinit/80_mount_root do_mount_root lines 39-51 for passwd/group/shadow:
# kept 1.9 file replaces the ROM file, then ROM lines whose name (field 1) is missing are appended.
# Reports, per image: names only in 1.10 ROM (appended), names only in 1.9 (stay), names in both
# with different content (the 1.9 line wins). Shadow: field 2 is never printed.
import sys, os
i19, i110 = sys.argv[1:3]
def load(p):
    d = {}
    for l in open(p):
        l = l.rstrip('\n')
        if l: d.setdefault(l.split(':')[0], l)
    return d
for img in sorted(os.listdir(i19)):
    print('==', img)
    for f in ('passwd', 'group', 'shadow'):
        a = load(os.path.join(i19, img, 'root/etc', f)); b = load(os.path.join(i110, img, 'root/etc', f))
        only_b = [n for n in b if n not in a]; only_a = [n for n in a if n not in b]
        diff = []
        for n in a:
            if n in b and a[n] != b[n]:
                if f == 'shadow':
                    fa = a[n].split(':'); fb = b[n].split(':')
                    diff.append('%s: fields differing: %s' % (n, [i for i in range(max(len(fa), len(fb))) if (fa + [''] * 9)[i] != (fb + [''] * 9)[i]]))
                else:
                    diff.append('1.9 "%s" vs 1.10 "%s"' % (a[n], b[n]))
        print('  %s: 1.9 %d entries, 1.10 %d; appended from 1.10 ROM: %s; only in 1.9 (stay): %s; same name different line (1.9 wins): %s' % (f, len(a), len(b), [b[n] if f != 'shadow' else n for n in only_b], only_a, diff))
