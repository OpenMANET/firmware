#!/bin/sh
# hostapd_defs.sh <build.log> <variant> <outprefix>: -D flags used to compile hostapd/main.o and wpa_supplicant/main.o
log=$1; var=$2; out=$3
for which in hostapd wpa_supplicant; do
  grep -a -- "-c -o [^ ]*/$var/hostapd-[^/ ]*/build/$which/main\.o " "$log" | head -1 | tr ' ' '\n' | grep -a '^-D' | sort -u > "$out.$which.defs"
  echo "$out.$which.defs: $(wc -l < "$out.$which.defs") defines"
done
