#!/usr/bin/python3 -I
# usage: areas.py old.config new.config  -> per functional area: enabled options old/new, lost and gained names
import re,sys
def load(p):
    d={}
    for l in open(p,errors='replace'):
        m=re.match(r'(CONFIG_[A-Za-z0-9_]+)=(.*)',l)
        if m and m.group(2) in ('y','m'): d[m.group(1)[7:]]=m.group(2)
    return d
A=[('SPI',r'^SPI(_|$)'),('MMC/SDIO',r'^(MMC|SDIO)(_|$)'),('USB',r'^USB(_|$)'),('GPIO',r'^GPIO(_|LIB|$)'),('PINCTRL',r'^PINCTRL'),('REGULATOR',r'^REGULATOR'),
('WATCHDOG',r'(WATCHDOG|_WDT$|^WDT)'),('RTC',r'^RTC_'),('I2C',r'^I2C(_|$)'),('SERIAL/TTY',r'^(SERIAL|TTY|VT|UNIX98|HW_CONSOLE)'),('CRYPTO',r'^CRYPTO'),
('NETFILTER',r'^(NF_|NFT_|NETFILTER|IP_NF|IP6_NF|IP_SET|BRIDGE_NF|BRIDGE_EBT|IP_VS)'),('BRIDGE/VLAN',r'^(BRIDGE$|BRIDGE_VLAN|BRIDGE_IGMP|BRIDGE_MRP|VLAN_|STP|LLC|GARP|MRP)'),
('TUN/WG/L2',r'^(TUN|TAP|WIREGUARD|VETH|VXLAN|GRE|NET_IPGRE|L2TP|IPV6_TUNNEL|NET_IPIP|NET_UDP_TUNNEL|LIBCRC32C|BATMAN)'),
('FILESYSTEMS',r'^(SQUASHFS|JFFS2|EXT4|F2FS|VFAT|FAT|MSDOS|EXFAT|NTFS|OVERLAY_FS|TMPFS|FUSE|NFS|CIFS|SMB|AUTOFS|FSCACHE|CACHEFILES|EROFS|NLS|PROC_|SYSFS|DEVTMPFS|CONFIGFS|DEBUG_FS|PSTORE)'),
('MTD',r'^MTD'),('LEDS',r'^(LEDS|NEW_LEDS)'),('HWMON',r'^(HWMON|SENSORS|THERMAL)'),('CAN',r'^CAN'),('VIDEO/MEDIA',r'^(VIDEO|MEDIA|V4L|DVB|BCM2835_VCHIQ|BCM_VIDEOCORE|VCHIQ)'),('PWM',r'^PWM'),
('NET-SCHED',r'^NET_(SCH|CLS|ACT|EMATCH)'),('WIRELESS-CORE',r'^(CFG80211|MAC80211|WLAN|RFKILL|WIRELESS)'),('BT',r'^BT(_|$)'),('INPUT/KEYS',r'^(INPUT|KEYBOARD)'),('POWER/CPUFREQ',r'^(CPU_FREQ|CPU_IDLE|PM$|PM_|POWER_)')]
o=load(sys.argv[1]); n=load(sys.argv[2])
for name,rx in A:
    r=re.compile(rx); so={k for k in o if r.search(k)}; sn={k for k in n if r.search(k)}
    chg=sorted(k for k in so&sn if o[k]!=n[k])
    print("%-14s 1.9=%4d 1.10=%4d | lost: %s | gained: %s | y/m changed: %s"%(name,len(so),len(sn),' '.join(sorted(so-sn)) or '-',' '.join(sorted(sn-so)) or '-',' '.join("%s(%s>%s)"%(k,o[k],n[k]) for k in chg) or '-'))
