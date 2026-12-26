import json, re, sys
def lenient(s):
    # remove a comma that is followed only by whitespace and a closing brace/bracket
    return re.sub(r',(\s*[}\]])', r'\1', s)
for name in ('menu', 'acl'):
    old = open(name + '.old.json').read()
    new = open(name + '.new.json').read()
    try:
        json.loads(old); print(name, 'old: strict parse OK')
    except Exception as e:
        print(name, 'old: strict parse FAILS:', e)
    n = json.loads(new); print(name, 'new: strict parse OK')
    o = json.loads(lenient(old))
    print(name, 'content equal (old with trailing commas removed vs new):', o == n)
    # duplicate keys check
    def dups(pairs):
        ks = [k for k, _ in pairs]
        d = set(k for k in ks if ks.count(k) > 1)
        if d: print(name, 'DUPLICATE KEYS:', d)
        return dict(pairs)
    json.loads(new, object_pairs_hook=dups)
