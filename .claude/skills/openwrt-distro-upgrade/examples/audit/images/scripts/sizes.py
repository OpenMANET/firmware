#!/usr/bin/env python3
# Task 10: sizes. Reads out/imginfo/*.txt (written by get-sqfs.py) + boot dirs + DTB inside NOR uImage.
import os, re, sys, struct, lzma, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT = os.path.join(W, 'out', 'sizes'); os.makedirs(OUT, exist_ok=True)
EB = 65536
def fw_part_from_uimage(path):
    """decompress the lzma uImage payload, find appended FDT, return [(label, offset, size)] of fixed-partitions"""
    b = open(path, 'rb').read()
    data = b[64:64 + struct.unpack('>I', b[12:16])[0]]
    k = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE).decompress(data)
    res = []
    for blob in (k, b):
        i = 0
        while True:
            i = blob.find(b'\xd0\x0d\xfe\xed', i)
            if i < 0: break
            total = struct.unpack('>I', blob[i + 4:i + 8])[0]
            if 1000 < total < 200000 and i + total <= len(blob):
                res.append(blob[i:i + total])
            i += 4
    return res
def parts(dtb):
    sys.path.insert(0, A + '/tools')
    import fdtdump
    out = fdtdump.parse(dtb)
    lab = {}; reg = {}; comp = {}
    for path, name, val in out:
        if name == 'label' and '/partitions/' in path: lab[path] = val.rstrip(b'\0').decode()
        if name == 'reg' and '/partitions/' in path and len(val) == 8: reg[path] = struct.unpack('>II', val)
        if name == 'erase-block' or name == 'spi-max-frequency': pass
    model = [v for p, n, v in out if p == '/' and n == 'model']
    return (model[0].rstrip(b'\0').decode() if model else '?'), [(lab[p], reg[p][0], reg[p][1]) for p in lab if p in reg]
rows = []
for img in IMAGES:
    for v in ('19', '110'):
        t = open(f'{W}/out/imginfo/{VERS[v]}--{img}.txt').read()
        size = int(re.search(r'^size (\d+)', t, re.M).group(1))
        sq = int(re.search(r"'bytes_used': (\d+)", t).group(1))
        bs = int(re.search(r"'block_size': (\d+)", t).group(1))
        bdir = boot(v, img)
        bsz = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(bdir) for f in fs)
        bn = sum(len(fs) for d, _, fs in os.walk(bdir))
        r = dict(img=img, v=v, file=size, sqfs=sq, sqbs=bs, bootbytes=bsz, bootfiles=bn)
        m = re.findall(r'^p(\d) type (\S+) .*start (\d+) B, size (\d+) B', t, re.M)
        if m:
            r['parts'] = [(int(a), b, int(c), int(d)) for a, b, c, d in m]
            p2 = r['parts'][1]
            r['root_part'] = p2[3]; r['root_free'] = p2[3] - ((sq + EB - 1) // EB) * EB
            r['boot_part'] = r['parts'][0][3]
        else:
            so = int(re.search(r'^squashfs at (\d+)', t, re.M).group(1))
            mk = int(re.search(r'^deadc0de marker at (\d+)', t, re.M).group(1))
            ksz = int(re.search(r'data_size (\d+)', t).group(1))
            dtbs = fw_part_from_uimage(bdir + '/uImage')
            fw = None
            for d in dtbs:
                try:
                    model, ps = parts(d)
                except Exception as e:
                    continue
                for lab, off, sz in ps:
                    if lab == 'firmware': fw = (model, off, sz, ps)
            assert fw, 'no firmware partition found in DTB'
            data_off = ((so + sq + EB - 1) // EB) * EB
            assert data_off == mk, (data_off, mk)
            r.update(kernel=ksz, sq_off=so, fw_model=fw[0], fw_off=fw[1], fw_size=fw[2], data_off=data_off,
                     rootfs_data=fw[2] - data_off, rootfs_data_blocks=(fw[2] - data_off) // EB, allparts=fw[3])
        rows.append(r)
with open(OUT + '/SIZES.txt', 'w') as f:
    for r in rows:
        if 'parts' in r:
            f.write(f"{r['v']:>3} {r['img']:<26} file={r['file']} sqfs_bytes_used={r['sqfs']} sqfs_block={r['sqbs']} "
                    f"boot_part={r['boot_part']} boot_content={r['bootbytes']} ({r['bootfiles']} files, {100*r['bootbytes']/r['boot_part']:.1f}% of partition) "
                    f"root_part={r['root_part']} left_for_overlay={r['root_free']} ({r['root_free']/2**20:.0f} MiB)\n")
        else:
            f.write(f"{r['v']:>3} {r['img']:<26} file={r['file']} kernel_lzma={r['kernel']} sqfs_off={r['sq_off']} sqfs_bytes_used={r['sqfs']} sqfs_block={r['sqbs']} "
                    f"firmware_part(off={r['fw_off']:#x},size={r['fw_size']}={r['fw_size']//EB} blocks; DTB model '{r['fw_model']}') "
                    f"rootfs_data_start={r['data_off']} ({r['data_off']//EB} blocks) rootfs_data={r['rootfs_data']} B = {r['rootfs_data_blocks']} x 64KiB\n")
            f.write('      partitions in DTB: ' + ', '.join(f'{l}@{o:#x}+{s:#x}' for l, o, s in sorted(r['allparts'], key=lambda x: x[1])) + '\n')
print(open(OUT + '/SIZES.txt').read())
