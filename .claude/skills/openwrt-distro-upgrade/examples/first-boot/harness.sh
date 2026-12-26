#!/bin/bash
# usage: harness.sh <rootdir> <board_name> <scriptlist-file>
# Simulates /etc/init.d/boot uci_apply_defaults (v25.12.7 lines 7-20) against a fake root.
set -u
ROOT="$1"; BOARD="$2"; LIST="$3"
SP=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
UP=$SP/upstream.git
mkdir -p "$ROOT"/usr/share/libubox; : > "$ROOT/usr/share/libubox/jshn.sh"; mkdir -p "$ROOT"/{bin,lib/config,lib/functions,etc/config,etc/uci-defaults,etc/init.d,tmp/.uci,tmp/sysinfo,var/state,dev,morse/scripts,usr/share}
echo "$BOARD" > "$ROOT/tmp/sysinfo/board_name"
: > "$ROOT/dev/kmsg"
rw() { sed -E "s#/sbin/uci#uci#g; s#(^|[[:space:]\"'=(<>|;:])/(lib|etc|tmp|usr|morse|var|dev/kmsg|sysupgrade\.tgz|sbin/wifi)([/[:space:]\"';)]|\$)#\1@@R@@/\2\3#g; s#(^|[[:space:]\"'=(<>|;:])/(lib|etc|tmp|usr|morse|var)([/[:space:]\"';)]|\$)#\1@@R@@/\2\3#g; s#@@R@@#$ROOT#g"; }
git -C $UP show v25.12.7:package/base-files/files/lib/functions.sh | rw > "$ROOT/lib/functions.sh"
git -C $UP show v25.12.7:package/system/uci/files/lib/config/uci.sh | rw > "$ROOT/lib/config/uci.sh"
git -C $UP show v25.12.7:package/base-files/files/lib/functions/system.sh | rw > "$ROOT/lib/functions/system.sh"
git -C $UP show v25.12.7:package/base-files/files/lib/functions/uci-defaults.sh | rw > "$ROOT/lib/functions/uci-defaults.sh"
# uci wrapper and mocks
cat > "$ROOT/bin/uci" <<W
#!/bin/sh
exec $SP/ucibuild/uci -c $ROOT/etc/config -t $ROOT/tmp/.uci "\$@"
W
for m in logger iwinfo ubus jsonfilter; do printf '#!/bin/sh\necho "MOCK %s $*" >> %s/mock.log\nexit 1\n' "$m" "$ROOT" > "$ROOT/bin/$m"; done
chmod +x "$ROOT"/bin/*
# install scripts (rewritten) into etc/uci-defaults
while read -r src dst; do [ -n "$src" ] || continue; case "$dst" in /*) mkdir -p "$(dirname "$ROOT$dst")"; rw < "$src" > "$ROOT$dst"; chmod +x "$ROOT$dst";; *) rw < "$src" > "$ROOT/etc/uci-defaults/$dst";; esac; done < "$LIST"
cd "$ROOT/etc/uci-defaults"
export PATH="$ROOT/bin:/usr/bin:/bin"
applied=""
for file in $(LC_ALL=C ls); do
  echo "== $file" >> "$ROOT/run.log"; if busybox ash -c ". $ROOT/lib/functions/system.sh; ( . ./$file )" >> "$ROOT/run.log" 2>&1; then echo "OK   $file"; applied="$applied $file"; else echo "FAIL $file (kept)"; fi
done
uci commit
rm -f $applied
