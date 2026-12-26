#!/usr/bin/python3 -I
# usage: sqsb.py image [image...]  -> MBR partition table (for .img.gz), FAT/ext boot sector facts, squashfs superblock facts
import sys,gzip,struct
COMP={1:'gzip',2:'lzma',3:'lzo',4:'xz',5:'lz4',6:'zstd'}
def sq(b):
    magic,inodes,mtime,bs,frags,comp,blog,flags,ids,vmaj,vmin,root,used=struct.unpack('<4sIIIIHHHHHHQQ',b[:48])
    return "squashfs v%d.%d block_size=%d comp=%s flags=0x%04x inodes=%d bytes_used=%d"%(vmaj,vmin,bs,COMP.get(comp,comp),flags,inodes,used)
for p in sys.argv[1:]:
    name=p.split('/')[-1]
    if p.endswith('.gz'):
        f=gzip.open(p,'rb'); mbr=f.read(512); parts=[]
        for i in range(4):
            e=mbr[446+16*i:462+16*i]; t=e[4]; st,n=struct.unpack('<II',e[8:16])
            if t: parts.append((i+1,t,e[0],st,n))
        print(name,': disk signature',mbr[440:444][::-1].hex(),'parts',' '.join("p%d type=0x%02x boot=0x%02x start=%d sectors=%d"%x for x in parts))
        pos=512
        for (i,t,bf,st,n) in parts:
            f.read(st*512-pos); blk=f.read(2048); pos=st*512+2048
            if blk[:4]==b'hsqs': print('   p%d:'%i,sq(blk))
            elif blk[82:87]==b'FAT32' or blk[54:59] in (b'FAT16',b'FAT12'):
                bps,spc,rs,nf=struct.unpack('<HBHB',blk[11:17]); lab=blk[71:82] if blk[82:87]==b'FAT32' else blk[43:54]
                print('   p%d: FAT type=%s bytes/sector=%d sectors/cluster=%d reserved=%d fats=%d label=%r'%(i,(blk[82:90] if blk[82:87]==b'FAT32' else blk[54:62]).decode().strip(),bps,spc,rs,nf,lab.decode(errors='replace').strip()))
            elif blk[1080:1082]==b'\x53\xef':
                sb=blk[1024:]; ic,bc=struct.unpack('<II',sb[0:8]); lbs=struct.unpack('<I',sb[24:28])[0]; isz=struct.unpack('<H',sb[88:90])[0]; fi,fc,fr=struct.unpack('<III',sb[92:104])
                print('   p%d: ext magic ok inodes=%d blocks=%d block_size=%d inode_size=%d feat_compat=0x%x incompat=0x%x ro_compat=0x%x label=%r'%(i,ic,bc,1024<<lbs,isz,fi,fc,fr,sb[120:136].rstrip(b'\0').decode(errors='replace')))
            else: print('   p%d: unknown fs'%i)
    else:
        d=open(p,'rb').read(); ih=struct.unpack('>IIIIIII',d[:28]); ksz=64+ih[3]; off=d.find(b'hsqs',ksz)
        print(name,': uImage magic=%08x data_size=%d load=%08x entry=%08x name=%r ; squashfs at offset %d (0x%x)'%(ih[0],ih[3],ih[4],ih[5],d[32:64].rstrip(b'\0').decode(),off,off))
        print('   ',sq(d[off:off+96]))
