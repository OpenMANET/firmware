#!/usr/bin/env python3
# Builds report.md from report.tmpl.md + the two generated accounting tables.
import sys, io
w = sys.argv[1]
t = open(w + '/report.tmpl.md', encoding='utf-8').read()
reps = [
 ("`$F19/...mt7621.mk:2126-2136`", "`$F19/...mt7621.mk:2126-2137`"),
 ("(`950-0019-...patch:2186-2188` and following). The Pi 3 DTBs already had it in 1.9.",
  "(`$F110/target/linux/bcm27xx/patches-6.12/950-0851-ARM-dts-bcm2711-Provide-a-hook-for-a-WiFi-MAC.patch`, upstream 25.12). The Pi 3 DTBs already had it in 1.9."),
 ("imx8mp-venice-gw73xx.dtsi:115-128,378-385", "imx8mp-venice-gw73xx.dtsi:115-127,378-385"),
 ("`k612/drivers/pwm/core.c:853-858`", "`k612/drivers/pwm/core.c:853-856`"),
 ("Venice: p1 ext4 start 32768 sectors 65536,", "Venice: p1 ext file system (label `kernel`, 8192 blocks of 4096 B, incompat flags 0x42) start 32768 sectors 65536,"),
]
for a, b in reps:
    if t.count(a) != 1:
        sys.exit('replacement text not found exactly once: ' + a[:60])
    t = t.replace(a, b)
for tag, fn in (('@@UNUSED_TABLE@@', 'path-accounting-unused.md'), ('@@USED_TABLE@@', 'path-accounting-used.md')):
    if t.count(tag) != 1:
        sys.exit('tag missing: ' + tag)
    t = t.replace(tag, open(w + '/' + fn, encoding='utf-8').read().rstrip('\n'))
open(w + '/report.md', 'w', encoding='utf-8').write(t)
print('report.md written,', len(t.splitlines()), 'lines')
