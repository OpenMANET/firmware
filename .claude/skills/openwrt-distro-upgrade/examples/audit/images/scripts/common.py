import os, re, hashlib, struct
S = '/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad'
A = S + '/a32'
W = A + '/images'
IMAGES = ['rpi3-mm6108-sdio', 'rpi3-mm6108-spi', 'rpi4-mm6108-sdio', 'rpi4-mm6108-spi', 'rpi4-mm8108-usb',
          'raven-mm8108-usb', 'venice-mm8108-usb', 'halowlink2-mm8108', 'heltec_ht-hd01-v2-mm6108']
VERS = {'19': '19', '110': '110-build31'}
BOARD = {'rpi3-mm6108-sdio': 'ekh-bcm2710', 'rpi3-mm6108-spi': 'ekh-bcm2710', 'rpi4-mm6108-sdio': 'ekh-bcm2711',
         'rpi4-mm6108-spi': 'ekh-bcm2711', 'rpi4-mm8108-usb': 'ekh-bcm2711', 'raven-mm8108-usb': 'raven',
         'venice-mm8108-usb': 'venice', 'halowlink2-mm8108': 'halowlink2', 'heltec_ht-hd01-v2-mm6108': 'ht-hd01-v2'}
BUILD = {'19': S + '/b19/out', '110': S + '/build31/out'}
def root(v, img): return '%s/img/%s/%s/root' % (A, VERS[v], img)
def boot(v, img): return '%s/img/%s/%s/boot' % (A, VERS[v], img)
def lls(v, img): return '%s/out/lls/%s--%s.txt' % (W, VERS[v], img)

LLS_RE = re.compile(r'^(\S{10}) (\S+)\s+(.+?) (\d{4}-\d\d-\d\d \d\d:\d\d) squashfs-root(.*)$')
def read_lls(v, img):
    """-> dict path -> dict(type, mode, owner, size, target, dev)"""
    out = {}
    for line in open(lls(v, img), encoding='utf-8', errors='surrogateescape'):
        line = line.rstrip('\n')
        if not line: continue
        m = LLS_RE.match(line)
        assert m, line
        perm, owner, size, date, rest = m.groups()
        t = perm[0]
        target = None
        if t == 'l':
            path, target = rest.split(' -> ', 1)
        else:
            path = rest
        if path == '': path = '/'
        mode = 0
        bits = perm[1:]
        for i, c in enumerate(bits):
            if c != '-' and c not in 'ST':
                mode |= 1 << (8 - i)
        if bits[2] in 'sS': mode |= 0o4000
        if bits[5] in 'sS': mode |= 0o2000
        if bits[8] in 'tT': mode |= 0o1000
        e = dict(type={'-': 'f', 'd': 'd', 'l': 'l', 'c': 'c', 'b': 'b', 'p': 'p', 's': 's'}[t], mode=mode, owner=owner,
                 size=size.strip(), target=target)
        out[path] = e
    return out

def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(1 << 20)
            if not b: break
            h.update(b)
    return h.hexdigest()

def kind_of(path):
    """classify a regular file: elf / script:<interp> / text / binary / empty"""
    with open(path, 'rb') as f:
        head = f.read(4096)
    if not head: return 'empty'
    if head[:4] == b'\x7fELF': return 'elf'
    if head[:2] == b'#!':
        line = head.split(b'\n', 1)[0][2:].decode('latin-1').strip()
        return 'script:' + line
    if b'\0' in head: return 'binary'
    try:
        head.decode('utf-8')
        return 'text'
    except UnicodeDecodeError:
        # may be cut in the middle of a multibyte char
        try:
            head[:-3].decode('utf-8'); return 'text'
        except UnicodeDecodeError:
            return 'binary'
