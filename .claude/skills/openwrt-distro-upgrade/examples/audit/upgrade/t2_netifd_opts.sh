#!/bin/bash
# usage: t2_netifd_opts.sh
# Lists every blobmsg attribute name (.name = "...") in the patched netifd C sources of both versions
# (srcx/nd19 = netifd 2025.05.23 + 1.9 patches, srcx/nd110 = netifd 2026.02.26 + 1.10 patches) as file:name,
# and prints the names that exist in 1.9 but not in 1.10 and the reverse, per source file.
. "$(dirname "$0")/env.sh"
for v in 19 110; do (cd $W/srcx/nd$v && grep -o '\.name = "[^"]*"' *.c | sed 's/\.name = "//; s/"$//' | sort -u) > $W/t2/netifd_opts$v.txt; done
echo "only in 1.9:";  comm -23 $W/t2/netifd_opts19.txt $W/t2/netifd_opts110.txt | tr '\n' ' '; echo
echo "only in 1.10:"; comm -13 $W/t2/netifd_opts19.txt $W/t2/netifd_opts110.txt | tr '\n' ' '; echo
echo "proto handler scripts (image /lib/netifd/proto/*.sh), 1.9 vs 1.10 (rpi4-mm6108-spi):"
for f in $(ls $I19/rpi4-mm6108-spi/root/lib/netifd/proto $I110/rpi4-mm6108-spi/root/lib/netifd/proto | grep '\.sh$' | sort -u); do
  a=$I19/rpi4-mm6108-spi/root/lib/netifd/proto/$f; b=$I110/rpi4-mm6108-spi/root/lib/netifd/proto/$f
  if [ ! -f $a ]; then echo "  $f: only in 1.10"; elif [ ! -f $b ]; then echo "  $f: only in 1.9"; elif cmp -s $a $b; then echo "  $f: identical"; else echo "  $f: differs ($(diff $a $b | grep -c '^[<>]') lines)"; fi
done
