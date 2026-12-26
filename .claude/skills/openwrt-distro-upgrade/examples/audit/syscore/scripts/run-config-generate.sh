#!/bin/bash
# run-config-generate.sh VER(19|110) IMAGE BOARDJSON OUTDIR
# Runs the image's /bin/config_generate in a sandbox: all /etc paths are rewritten to OUTDIR,
# uci and jshn are the host builds (uci with its own config and save dir). Never run as root.
set -e
[ "$(id -u)" != 0 ] || { echo "refusing to run as root"; exit 1; }
. "$(dirname "$0")/../env.sh"
ver=$1; img=$2; bj=$3; out=$4
[ "$ver" = 19 ] && R=$I19/$img/root || R=$I110/$img/root
rm -rf "${out:?}"; mkdir -p "$out/etc/config" "$out/bin" "$out/tmp/uci" "$out/share"
cp "$bj" "$out/etc/board.json"
cp "$R/usr/share/libubox/jshn.sh" "$out/share/jshn.sh"
[ -f "$R/lib/functions/ipv4.sh" ] && cp "$R/lib/functions/ipv4.sh" "$out/share/ipv4.sh"
cat > "$out/bin/uci" <<EOU
#!/bin/sh
exec $UCI -c $out/etc/config -t $out/tmp/uci "\$@"
EOU
cat > "$out/bin/jshn" <<EOU
#!/bin/sh
exec $JSHN "\$@"
EOU
chmod +x "$out/bin/uci" "$out/bin/jshn"
sed -e "s#/etc/board.json#$out/etc/board.json#g" \
    -e "s#/usr/share/libubox/jshn.sh#$out/share/jshn.sh#g" \
    -e "s#/lib/functions/ipv4.sh#$out/share/ipv4.sh#g" \
    -e "s#/etc/config/#$out/etc/config/#g" \
    -e "s#/bin/board_detect#false#g" \
    "$R/bin/config_generate" > "$out/config_generate"
( cd "$out" && PATH="$out/bin:/usr/bin:/bin" bash --posix "$out/config_generate" ) > "$out/stdout.txt" 2> "$out/stderr.txt" || echo "rc=$?" >> "$out/stderr.txt"
for c in network system; do [ -f "$out/etc/config/$c" ] && PATH="$out/bin:/usr/bin:/bin" uci show $c > "$out/show-$c.txt" 2>/dev/null; done
exit 0
