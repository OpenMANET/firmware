#!/usr/bin/env python3
"""Extract the squashfs root (bytes_used only) of a sysupgrade image into <out>, streaming.
usage: python3 -I get-sqfs.py <image> <out.sqfs>
Prints: disk size, partition table, squashfs superblock facts, trailing metadata length."""
import zlib, struct, sys, os
src, out = sys.argv[1], sys.argv[2]

def sqfs_info(sb):
    assert sb[:4] == b'hsqs'
    inodes, mkfs_time, block_size, frags, comp, block_log, flags, no_ids, vmaj, vmin = struct.unpack('<IIIIHHHHHH', sb[4:32])
    root_inode, bytes_used = struct.unpack('<QQ', sb[32:48])
    return dict(inodes=inodes, mkfs_time=mkfs_time, block_size=block_size, comp=comp, flags=flags, ver='%d.%d' % (vmaj, vmin), bytes_used=bytes_used)

if src.endswith('.gz'):
    f = open(src, 'rb')
    d = zlib.decompressobj(31)
    pos = 0
    head = b''
    parts = None
    target = None  # (start, end)
    of = None
    total_in = os.path.getsize(src)
    while True:
        chunk = f.read(1 << 20)
        if not chunk:
            break
        data = d.decompress(chunk)
        while True:
            if data:
                if parts is None:
                    head += data
                    if len(head) >= 512:
                        mbr = head[:512]
                        assert mbr[510:512] == b'\x55\xaa'
                        parts = []
                        for i in range(4):
                            e = mbr[446 + 16 * i:462 + 16 * i]
                            typ = e[4]; start, n = struct.unpack('<II', e[8:16])
                            boot = e[0]
                            if n:
                                parts.append((i + 1, typ, start, n, boot))
                        print('disk signature %08x' % struct.unpack('<I', mbr[440:444])[0])
                        for p in parts:
                            print('p%d type 0x%02x boot 0x%02x start_sector %d sectors %d (start %d B, size %d B)' % (p[0], p[1], p[4], p[2], p[3], p[2] * 512, p[3] * 512))
                # write wanted range
                if parts is not None:
                    if target is None:
                        # root = last partition
                        rp = parts[-1]
                        target = [rp[2] * 512, rp[2] * 512 + rp[3] * 512, False]
                        of = open(out, 'wb')
                        sbbuf = b''
                    s = max(pos, target[0]); e = min(pos + len(data), target[1])
                    if e > s:
                        piece = data[s - pos:e - pos]
                        of.write(piece)
                        if not target[2]:
                            sbbuf += piece
                            if len(sbbuf) >= 96:
                                info = sqfs_info(sbbuf[:96])
                                used = info['bytes_used']
                                target[1] = min(target[1], target[0] + ((used + 4095) // 4096) * 4096)
                                target[2] = True
                                print('squashfs', info)
                pos += len(data)
            if d.unconsumed_tail:
                data = d.decompress(d.unconsumed_tail)
            else:
                break
        if d.eof:
            break
    trailing = len(d.unused_data) + (total_in - f.tell())
    print('disk bytes (decompressed first gzip member)', pos)
    print('trailing bytes after gzip member (sysupgrade metadata)', trailing)
    of.close()
    # truncate to padded bytes_used
    sz = os.path.getsize(out)
    want = target[1] - target[0]
    if sz > want:
        os.truncate(out, want)
    print('wrote', out, os.path.getsize(out))
else:
    raw = open(src, 'rb').read()
    # uImage header: 64 bytes, data size at offset 12 (BE)
    magic, hcrc, t, size, load, ep, dcrc, os_, arch, typ, comp = struct.unpack('>IIIIIIIBBBB', raw[:32])
    name = raw[32:64].split(b'\0')[0].decode()
    print('image bytes', len(raw))
    print('uImage magic %08x data_size %d load %08x ep %08x os %d arch %d type %d comp %d name %r' % (magic, size, load, ep, os_, arch, typ, comp, name))
    ksz = size + 64
    assert raw[ksz:ksz + 4] == b'hsqs', 'no squashfs after uImage'
    info = sqfs_info(raw[ksz:ksz + 96])
    print('squashfs at', ksz, info)
    used = info['bytes_used']
    open(out, 'wb').write(raw[ksz:ksz + ((used + 4095) // 4096) * 4096])
    # find deadc0de marker
    i = raw.find(b'\xde\xad\xc0\xde', ksz + used)
    print('deadc0de marker at', i, '; bytes after marker (fwtool metadata etc.)', len(raw) - i - 4)
    print('wrote', out, os.path.getsize(out))
