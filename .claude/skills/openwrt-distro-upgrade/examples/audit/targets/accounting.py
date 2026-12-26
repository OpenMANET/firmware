#!/usr/bin/python3 -I
# usage: accounting.py paths-targets.tsv fw19 fw110 up2410 up2512 outdir
# Writes outdir/path-accounting.tsv (one row per input row) and outdir/path-accounting-used.md (used targets only).
import sys,os,filecmp
P,F19,F110,U24,U25,OUT=sys.argv[1:7]
USED=('package/','target/linux/bcm27xx/','target/linux/imx/','target/linux/ramips/','target/linux/generic/')
def other(p,to110):
    return p.replace('-6.6','-6.12') if to110 else p.replace('-6.12','-6.6')
N19={ # path -> (what, verdict, note)
'package/firmware/rpi-firmware-nonfree/Makefile':('Pi non-free Wi-Fi/BT firmware package','CARRIED-SAME','byte-identical in fw110'),
'package/kernel/linux/modules/i2c.mk':('adds kmod-i2c-mux-pinctrl','UPSTREAM-HAS-IT','up2512 package/kernel/linux/modules/i2c.mk:294 defines the package; i2c-mux-pinctrl.ko + 51-i2c-mux-pinctrl in all Pi images of both versions'),
'package/kernel/linux/modules/leds.mk':('adds kmod-leds-pwm-multicolor','CARRIED-SAME','same added lines in fw110'),
'package/kernel/linux/modules/pwm.mk':('adds kmod-pwm-gpio (CONFIG_PWM_GPIO module package)','UPSTREAM-HAS-IT','25.12 has kmod-gpio-pwm (fw110 = up2512 package/kernel/linux/modules/gpio.mk:142-148); neither package is selected by any board in either version; halowlink2 builds PWM_GPIO=y into the kernel in both'),
'package/kernel/linux/modules/video.mk':('adds kmod-video-cci, kmod-video-dw9807-vcm, camera sensor packages','CARRIED-SAME','same added lines in fw110'),
'target/linux/bcm27xx/Makefile':('target Makefile change (CI filter)','CARRIED-SAME','same delta'),
'target/linux/bcm27xx/bcm2710/config-6.6':('bcm2710 kernel config: DEV_COREDUMP not set','CARRIED-SAME','same delta in config-6.12'),
'target/linux/bcm27xx/bcm2711/config-6.6':('bcm2711 kernel config: performance governor, DEV_COREDUMP, serdev, USB serial console, SPI, PSTORE','CARRIED-ADAPTED','PSTORE_*COMPRESS_DEFAULT/DEFLATE lines not carried: those symbols exist in neither kernel; resolved PSTORE_* options identical'),
'target/linux/bcm27xx/config-6.6':('bcm27xx kernel config: camera sensors/unicam','CARRIED-ADAPTED','VIDEO_BCM2835_UNICAM -> VIDEO_BCM2835_UNICAM_LEGACY (targets-06)'),
'target/linux/bcm27xx/image/Makefile':('Morse/OpenMANET Pi device profiles and boot-file recipes','CARRIED-SAME','delta vs upstream identical'),
'target/linux/bcm27xx/image/cmdline.txt':('kernel command line (console=ttyUSB0)','CARRIED-SAME','byte-identical; identical in all Pi images'),
'target/linux/bcm27xx/modules/video.mk':('kmod-camera-bcm2835-unicam packaging','CARRIED-ADAPTED','module renamed bcm2835-unicam -> bcm2835-unicam-legacy in 6.12 (targets-06)'),
'target/linux/bcm27xx/patches-6.6/991-0007-spi-support-control-cs-pin-on-init.patch':('SPI core: SPI_CONTROLLER_ENABLE_CS_GPIOD flag (used by mm6108 driver patch)','CARRIED-ADAPTED','rebased to spi_toggle_csgpiod()/chip_select[0]; applied without fuzz in all three bcm27xx builds'),
'target/linux/bcm27xx/patches-6.6/992-0001-Smuggle-board_name-model-into-userspace-via-devicetr.patch':('sysinfo overlay (board_name/model)','CARRIED-ADAPTED','context refresh only; sysinfo.dtbo byte-identical in images'),
'target/linux/generic/hack-6.6/904-debloat_dma_buf.patch':('drops the dma-buf heaps Makefile hunk from the upstream patch','CARRIED-SAME','same delta on the 6.12 version of the patch'),
'target/linux/generic/pending-6.6/981-allow-external-drivers-to-enable-devcoredump.patch':('lets out-of-tree drivers (morse) enable devcoredump','CARRIED-SAME','byte-identical; applied in all six builds'),
'target/linux/imx/cortexa53/config-default':('imx kernel config: DEV_COREDUMP=y','CARRIED-SAME','same delta'),
'target/linux/imx/image/Makefile':('imx image Makefile change','CARRIED-SAME','byte-identical'),
'target/linux/imx/image/cortexa53.mk':('gw_venice profile, gw75xx in SUPPORTED_DEVICES','CARRIED-ADAPTED','1.10 also adds gateworks,imx8mp-gw82xx-2x (targets-08)'),
'target/linux/ramips/dts/mt7621_morse_halowlink2.dts':('HaLowLink2 device tree','CARRIED-ADAPTED','only change: #address-cells/#size-cells added in &sdhci; all other DTB properties equal (dtdiff)'),
'target/linux/ramips/dts/mt7628an_heltec_ht-hd01-v2.dts':('Heltec HT-HD01-V2 device tree','CARRIED-ADAPTED','only change: #address-cells/#size-cells added in &sdhci'),
'target/linux/ramips/image/mt7621.mk':('Device/morse_halowlink2','CARRIED-ADAPTED','adds DEVICE_COMPAT_VERSION := 1.1 (targets-02)'),
'target/linux/ramips/image/mt76x8.mk':('Device/heltec_ht-hd01-v2','CARRIED-SAME','same delta'),
'target/linux/ramips/mt7621/config-6.6':('mt7621 kernel config: devcoredump, hrtimers, multicolor LEDs, PWM, PWM_GPIO, PWM_SYSFS','CARRIED-ADAPTED','PWM_SYSFS not carried: symbol removed in 6.12 (sysfs code is in drivers/pwm/core.c)'),
'target/linux/ramips/mt76x8/config-6.6':('mt76x8 kernel config: DEV_COREDUMP not set','CARRIED-SAME','same delta'),
'target/linux/ramips/patches-6.6/831-mmc-mtk-mmc-support-non-removable-sdio-devices.patch':('mtk-mmc: non-removable SDIO (Morse chip on SDIO)','CARRIED-SAME','byte-identical; applied in both ramips builds'),
'target/linux/ramips/patches-6.6/850-pwm-Add-GPIO-PWM-driver.patch':('backport of the pwm-gpio driver','UPSTREAM-HAS-IT','linux-6.12.122 drivers/pwm/pwm-gpio.c; diff to the 1.9 driver = pwmchip API adaptation only (delta/pwm-gpio-19-vs-612.diff)'),
'target/linux/ramips/patches-6.6/851-leds-pwm-multicolor-default-intensity.patch':('leds-pwm-multicolor default intensity','CARRIED-SAME','byte-identical; applied in both ramips builds'),
'target/linux/ramips/mt7621/base-files/etc/board.d/02_network':('mt7621 network defaults: morse,halowlink2 case','CARRIED-SAME','same added lines (delta md5 equal); the halowlink2 case is identical in both images'),
'target/linux/ramips/mt76x8/base-files/etc/board.d/02_network':('mt76x8 network defaults: heltec,ht-hd01-v2 switch and label-MAC cases','CARRIED-SAME','same added lines (delta md5 equal); the heltec cases are identical in both images'),
}
N110={
'package/kernel/linux/modules/usb.mk':('kmod-usb-dwc3 forced host-only','NEEDED-FOR','keeps 1.9 behaviour: 24.10 built dwc3 host-only, 25.12 would build dual-role; resolved USB_DWC3_* identical on all boards'),
'target/linux/imx/image/cortexa53.mk':('gw_venice profile; +gw82xx-2x in SUPPORTED_DEVICES','NEW','carries the 1.9 delta and adds gateworks,imx8mp-gw82xx-2x (targets-08)'),
'target/linux/ramips/image/mt7621.mk':('Device/morse_halowlink2; +DEVICE_COMPAT_VERSION 1.1','NEEDED-FOR','carries the 1.9 delta; compat 1.1 is needed for keep-config sysupgrade from 1.9 (targets-02)'),
'target/linux/bcm27xx/modules/video.mk':('kmod-camera-bcm2835-unicam packaging for 6.12','NEEDED-FOR','camera support as in 1.9 (driver renamed upstream)'),
'target/linux/bcm27xx/config-6.12':('camera kernel options for 6.12','NEEDED-FOR','camera support as in 1.9'),
'target/linux/bcm27xx/bcm2711/config-6.12':('bcm2711 kernel config delta','NEEDED-FOR','same functional options as 1.9'),
'target/linux/ramips/mt7621/config-6.12':('mt7621 kernel config delta','NEEDED-FOR','HaLowLink2 RGB LEDs (PWM_GPIO, LEDS_PWM_MULTICOLOR), devcoredump'),
'target/linux/ramips/dts/mt7621_morse_halowlink2.dts':('HaLowLink2 device tree','NEEDED-FOR','HaLowLink2 board support; +#address-cells/#size-cells in &sdhci'),
'target/linux/ramips/dts/mt7628an_heltec_ht-hd01-v2.dts':('Heltec HT-HD01-V2 device tree','NEEDED-FOR','Heltec board support; +#address-cells/#size-cells in &sdhci'),
}
def what_default(p):
    b=os.path.basename(p)
    if 'distroconfig' in b: return 'Pi boot config fragment (dtoverlay/dtparam lines for the Morse variants)'
    if '/base-files/' in p: return 'target base-files script'
    if '/patches-' in p and '991-' in b: return 'Morse/Raven device-tree overlay patch'
    return 'target file'
rows=[]; unused={}
for l in open(P):
    ver,st,cls,p=l.rstrip('\n').split('\t')
    is19=ver.startswith('1.9')
    if not p.startswith(USED):
        t=p.split('/')[2]; unused.setdefault(t,[0,0,0]); unused[t][{'A':0,'M':1,'D':2}[st]]+=1
        rows.append((ver,st,cls,p,'file of target "%s"'%t,'-','NOT-USED','no board builds target %s: CONFIG_TARGET_BOARD of all six boards is bcm27xx, imx or ramips in both versions; build logs apply patches only from bcm27xx, generic, imx, ramips'%t)); continue
    if is19:
        o=other(p,True); e110=os.path.exists(os.path.join(F110,o))
        if p in N19: w,v,n=N19[p]
        else:
            same=e110 and filecmp.cmp(os.path.join(F19,p),os.path.join(F110,o),shallow=False)
            if not same: w,v,n=what_default(p),'UNMAPPED','NOT BYTE-IDENTICAL AND NO NOTE'
            else: w,v,n=what_default(p),'CARRIED-SAME','byte-identical in fw110'
        rows.append((ver,st,cls,p,w,(o if e110 else 'absent in fw110'),v,n))
    else:
        o=other(p,False); e19=os.path.exists(os.path.join(F19,o))
        if p in N110: w,v,n=N110[p]
        else:
            w=N19.get(o,(what_default(p),))[0]
            same=e19 and filecmp.cmp(os.path.join(F110,p),os.path.join(F19,o),shallow=False)
            v='NEEDED-FOR'; n=('carries the 1.9 file unchanged' if same else 'carries the 1.9 change (see the 1.9 row)') if e19 else 'UNMAPPED'
            if not e19: v='UNMAPPED'
        rows.append((ver,st,cls,p,w,(o if e19 else 'absent in fw19'),v,n))
with open(os.path.join(OUT,'path-accounting.tsv'),'w') as f:
    f.write('list\tstatus\tclass\tpath\twhat it is\twhere in the other version\tverdict\tevidence\n')
    for r in rows: f.write('\t'.join(r)+'\n')
with open(os.path.join(OUT,'path-accounting-used.md'),'w') as f:
    f.write('| # | list | path | what it is | other version | verdict | evidence |\n|---|---|---|---|---|---|---|\n')
    i=0
    for r in rows:
        if r[6]=='NOT-USED': continue
        i+=1; f.write('| %d | %s %s | `%s` | %s | %s | %s | %s |\n'%(i,'1.9' if r[0].startswith('1.9') else '1.10',r[1],r[3],r[4],('`%s`'%r[5] if '/' in r[5] else r[5]),r[6],r[7]))
with open(os.path.join(OUT,'path-accounting-unused.md'),'w') as f:
    f.write('| target | rows (A / M / D) | verdict |\n|---|---|---|\n')
    for t in sorted(unused): a,m,d=unused[t]; f.write('| %s | %d (%d / %d / %d) | NOT-USED |\n'%(t,a+m+d,a,m,d))
import collections
print(len(rows),'rows;',dict(collections.Counter(r[6] for r in rows)))
print('UNMAPPED:',[r[3] for r in rows if r[6]=='UNMAPPED'])
