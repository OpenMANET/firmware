#!/bin/bash
# mkroot.sh <root> <netifd-morse dir> : build a scratch root for running the
# netifd-morse uci-defaults scripts on the host with busybox ash.
set -e
ROOT="$1"; PKG="$2"
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
W=/home/corey/firmware/.claude/worktrees/bridge-cse_01R2usXmLLLaVCAvC161JcXd
H=$S/hostuci/inst
CSV=$S/owrt2512/build_dir/target-aarch64_cortex-a72_musl/morse-regdb-2.15.0/ipkg-all/morse-regdb/usr/share/morse-regdb/channels.csv
rm -rf "${ROOT:?}"
mkdir -p "$ROOT"/{bin,etc/config,etc/uci-defaults,lib/functions,lib/config,lib/netifd/morse,usr/share/morse-regdb,var/state,tmp/.uci}
cp "$CSV" "$ROOT/usr/share/morse-regdb/channels.csv"
# uci wrapper: always use the scratch config dir
cat > "$ROOT/bin/uci" <<EOF
#!/bin/sh
LD_LIBRARY_PATH=$H/lib exec $H/bin/uci -c $ROOT/etc/config -t $ROOT/tmp/.uci "\$@"
EOF
cat > "$ROOT/bin/logger" <<EOF
#!/bin/sh
echo "logger: \$*" >> $ROOT/tmp/logger.log
EOF
chmod +x "$ROOT/bin/uci" "$ROOT/bin/logger"
rw() { # rewrite absolute paths in a test copy
	sed -e "s#/lib/functions.sh#$ROOT/lib/functions.sh#g" \
	    -e "s#/lib/config/uci.sh#$ROOT/lib/config/uci.sh#g" \
	    -e "s#/lib/functions/morse.sh#$ROOT/lib/functions/morse.sh#g" \
	    -e "s#/lib/netifd/morse/morse_utils.sh#$ROOT/lib/netifd/morse/morse_utils.sh#g" \
	    -e "s#/usr/share/morse-regdb/channels.csv#$ROOT/usr/share/morse-regdb/channels.csv#g" \
	    -e "s#/sysupgrade.tgz#$ROOT/sysupgrade.tgz#g" \
	    -e "s#/sbin/uci#$ROOT/bin/uci#g" \
	    -e "s#/var/state#$ROOT/var/state#g" "$1" > "$2"
}
rw "$W/package/base-files/files/lib/functions.sh" "$ROOT/lib/functions.sh"
rw "$W/package/system/uci/files/lib/config/uci.sh" "$ROOT/lib/config/uci.sh"
rw "$PKG/lib/netifd/morse/morse_utils.sh" "$ROOT/lib/netifd/morse/morse_utils.sh"
[ -f "$PKG/lib/functions/morse.sh" ] && rw "$PKG/lib/functions/morse.sh" "$ROOT/lib/functions/morse.sh"
for f in "$PKG"/etc/uci-defaults/*; do rw "$f" "$ROOT/etc/uci-defaults/$(basename "$f")"; done
cat > "$ROOT/etc/config/system" <<EOF
config system
	option hostname 'OpenMANET'
EOF
: > "$ROOT/etc/config/wireless"
