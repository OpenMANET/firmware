# usage: ikconfig.py <configs.ko> - print the kernel config embedded between IKCFG_ST and IKCFG_ED
import sys, gzip
d = open(sys.argv[1], 'rb').read()
s = d.index(b'IKCFG_ST') + 8; e = d.index(b'IKCFG_ED', s)
sys.stdout.write(gzip.decompress(d[s:e]).decode())
