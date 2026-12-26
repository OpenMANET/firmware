#!/usr/bin/python3 -I
# usage: t1_nor.py <sysupgrade.bin> <firmware partition size in bytes>
# Finds the squashfs inside a NOR sysupgrade image and prints where rootfs_data starts
# (squashfs end rounded up to a 64 KiB erase block) and how many erase blocks are left.
import sys,struct
d=open(sys.argv[1],'rb').read(); part=int(sys.argv[2],0); EB=65536
i=d.find(b'hsqs')
while i>=0:
    used=struct.unpack('<Q',d[i+40:i+48])[0]
    if 1<<20 < used < len(d) and struct.unpack('<H',d[i+28:i+30])[0]==4: break
    i=d.find(b'hsqs',i+1)
end=i+used; data=(end+EB-1)//EB*EB
print(f"file={len(d)} squashfs at {i} (0x{i:x}) bytes_used={used} squashfs end={end} rootfs_data start={data} (block {data//EB})")
print(f" firmware partition={part} = {part//EB} blocks; rootfs_data = {(part-data)//EB} blocks = {(part-data)//1024} KiB")
print(f" bytes at rootfs_data start: {d[data:data+8].hex()}  file bytes after rootfs_data start: {len(d)-data}")
