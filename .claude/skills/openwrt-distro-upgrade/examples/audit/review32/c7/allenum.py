import re, sys
def names(path):
    s = open(path, encoding='utf-8', errors='replace').read()
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'^\s*#.*?$', '', s, flags=re.M)   # drop preprocessor lines inside bodies
    out = []
    for m in re.finditer(r'enum\s+(\w+)\s*\{(.*?)\}\s*;', s, re.S):
        for item in m.group(2).split(','):
            item = item.strip()
            if not item: continue
            n = item.split('=')[0].strip()
            if re.fullmatch(r'\w+', n): out.append((m.group(1), n))
    return out
a = names(sys.argv[1]); b = set(n for _, n in names(sys.argv[2]))
common = [n for _, n in a if n in b]
only = [(e, n) for e, n in a if n not in b]
print('/* enumerators in iwinfo header: %d, also in kernel header: %d */' % (len(a), len(common)))
sys.stderr.write('only in iwinfo header: %s\n' % only)
print('#include <stdio.h>\n#include HDR\nint main(void){')
for n in common: print('printf("%%s %%lld\\n", "%s", (long long)(%s));' % (n, n))
print('return 0;}')
