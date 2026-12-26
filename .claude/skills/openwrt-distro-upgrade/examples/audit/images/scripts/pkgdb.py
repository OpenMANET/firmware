import os, re, base64, hashlib, collections
def read_opkg(rootdir):
    """-> dict name -> dict(fields), plus files from info/*.list"""
    pk = collections.OrderedDict()
    cur = None; last = None
    for l in open(rootdir + '/usr/lib/opkg/status', errors='replace'):
        l = l.rstrip('\n')
        if not l:
            cur = None; continue
        if l[0] in ' \t' and cur is not None and last:
            cur[last] += '\n' + l; continue
        k, _, v = l.partition(': ')
        if k == 'Package':
            cur = {'Package': v}; pk[v] = cur
        elif cur is not None:
            cur[k] = v
        last = k
    for n, d in pk.items():
        lf = rootdir + '/usr/lib/opkg/info/' + n + '.list'
        d['_files'] = [x.rstrip('\n') for x in open(lf, errors='replace')] if os.path.exists(lf) else None
    return pk
def read_apk(rootdir):
    """-> dict name -> dict(V, A, D, p, o, files=[(path, sha1hex or None, acl)])"""
    pk = collections.OrderedDict()
    cur = None; d = ''
    for l in open(rootdir + '/lib/apk/db/installed', errors='replace'):
        l = l.rstrip('\n')
        if not l:
            cur = None; continue
        k, v = l[0], l[2:]
        if k == 'P':
            pass
        if cur is None:
            cur = {'files': [], 'dirs': []}
        if k == 'P': pk[v] = cur; cur['P'] = v
        elif k == 'F': d = v; cur['dirs'].append(v)
        elif k == 'R': cur['files'].append(['/' + (d + '/' if d else '') + v, None, None])
        elif k == 'Z': cur['files'][-1][1] = v
        elif k == 'a':
            if cur['files'] and not cur.get('_lastF'):
                cur['files'][-1][2] = v
        elif k == 'M': pass
        else: cur[k] = v
        cur['_lastF'] = (k in 'FM')
    return pk
def vtok(v):
    return [int(x) if x.isdigit() else x for x in re.findall(r'\d+|[A-Za-z]+|[~.+_-]', v)]
def vcmp(a, b):
    """Debian-like compare good enough for flagging: returns -1/0/1"""
    def key(v):
        out = []
        for t in re.findall(r'\d+|[A-Za-z]+|~', v):
            if t == '~': out.append((0, 0, ''))
            elif t.isdigit(): out.append((2, int(t), ''))
            else: out.append((1, 0, t))
        return out
    ka, kb = key(a), key(b)
    # pad: end of string sorts after '~' but before anything else
    n = max(len(ka), len(kb))
    ka += [(0.5, 0, '')] * (n - len(ka)); kb += [(0.5, 0, '')] * (n - len(kb))
    return (ka > kb) - (ka < kb)
