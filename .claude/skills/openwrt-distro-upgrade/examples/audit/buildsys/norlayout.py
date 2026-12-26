# Usage: python3 -I norlayout.py <sysupgrade.bin> <firmware partition bytes> [erase block bytes]
# Finds the squashfs superblock in a NOR sysupgrade image, reads its size and block size,
# and computes how many erase blocks of the firmware partition are left for rootfs_data.
import sys, struct
fn, part = sys.argv[1], int(sys.argv[2]); eb = int(sys.argv[3]) if len(sys.argv) > 3 else 65536
d = open(fn, 'rb').read()
o = d.find(b'hsqs')
while o >= 0:
    inodes, mkfs, bs, frags, comp, blog, flags, noids, maj, minor = struct.unpack_from('<IIIIHHHHHH', d, o + 4)
    if maj == 4 and minor == 0 and (1 << blog) == bs: break
    o = d.find(b'hsqs', o + 1)
used = struct.unpack_from('<Q', d, o + 40)[0]
end = o + used
start_data = (end + eb - 1) // eb * eb
print(f'{fn.split("/")[-1]}: file={len(d)} squashfs@{o} (kernel part {o} B) sqfs_block={bs//1024}k comp={comp} sqfs_bytes={used} sqfs_end={end} rootfs_data@{start_data} partition={part} free={part-start_data} B = {(part-start_data)//eb} erase blocks of {eb//1024}k')
