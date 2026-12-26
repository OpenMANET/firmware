#!/bin/bash
# Build a sandbox for one side from an unpacked image root.
# usage: [SBX_DIR=<dir>] mk-sandbox.sh 19|110 [image]
# Result: $W/sbx/<side>/{root,bbbin,stubbin,nd,log,out}
set -e
. "$(dirname "$0")/../env.sh"
V=$1; IMG=${2:-rpi4-mm6108-sdio}
case $V in 19) IR=$I19/$IMG/root;; 110) IR=$I110/$IMG/root;; esac
SBX=${SBX_DIR:-$W/sbx/$V}
HP=$W/hb/host$V
BB=$(ls $W/hb/bb$V/busybox-*/busybox)
rm -rf "${SBX:?}"; mkdir -p $SBX/root $SBX/bbbin $SBX/stubbin $SBX/nd/tmp $SBX/log $SBX/out
R=$SBX/root
echo "$IMG" > $SBX/IMAGE
# ---- copy scripts and data from the image (data only; no binaries)
copy() { for p in "$@"; do [ -e "$IR/$p" ] || continue; mkdir -p "$R/$(dirname $p)"; cp -a "$IR/$p" "$R/$(dirname $p)/"; done; }
copy lib/netifd lib/functions.sh lib/functions lib/config lib/wifi usr/share/libubox usr/share/morse-regdb \
     usr/share/hostap usr/share/schema usr/share/ucode etc/config etc/init.d etc/hotplug.d etc/uci-defaults etc/board.d \
     etc/rc.common etc/modules.d sbin/wifi sbin/service sbin/persistent_vars_storage.sh usr/libexec morse etc/rc.button \
     usr/share/morse-board-config usr/share/morse-bcf usr/share/smart_manager etc/diag_override.sh etc/boot-defaults \
     usr/sbin/mesh11sd lib/preinit etc/openmanet-release etc/openwrt_release etc/os-release usr/lib/os-release etc/shinit
chmod -R u+w $R
# ---- rewrite absolute system paths to sandbox paths in every text file we copied
find $R -type f | while read f; do
  if grep -Iq . "$f" 2>/dev/null; then
    sed -i -E "s#(^|[][ \t\"'=(\`<>:;|&,{!])/(lib|usr|var|etc|sys|tmp|sbin|proc|bin|morse|www|rom|overlay)(/|\$|[ \t\"';)])#\1${R}/\2\3#g; s#\\\$\\{IPKG_INSTROOT\\}/#${R}/#g; s#\\\$IPKG_INSTROOT/#${R}/#g; s#(:-)/(lib|usr|var|etc|sys|tmp|sbin|proc|bin)/#\\1${R}/\\2/#g; 1s#^\#!${R}/bin/sh#\#!${SBX}/bbbin/sh#; 1s#^\#!${R}/usr/bin/(env )?ucode#\#!${HP}/bin/ucode#" "$f"
    sed -i -E "s#(^|[ \t\"'=(<>])/sysupgrade\.tgz#\\1${R}/sysupgrade.tgz#g; s#/dev/kmsg#${SBX}/log/kmsg#g" "$f"
  fi
done
mkdir -p $R/var/run $R/var/state $R/var/lock $R/tmp/.uci $R/etc/config $R/etc/morse $R/usr/sbin $R/sbin $R/bin $R/usr/bin $R/lib/firmware/morse $R/sys/class/net $R/sys/class/ieee80211 $R/sys/module $R/proc $R/var/morse
# ---- busybox applets (text/file utilities only; nothing with system effect)
for a in '[' '[[' ash awk basename cat chmod cmp cp cut date dirname echo egrep env expr false fgrep find grep head hexdump id ln ls md5sum mkdir mktemp mv printf pwd readlink realpath rm rmdir sed seq sha256sum sort tail tee test touch tr true uniq wc which xargs yes dd tac stat uname nproc; do ln -s $BB "$SBX/bbbin/$a"; done
# sh wrapper = busybox ash of this side
cat > $SBX/bbbin/sh <<EOS
#!/bin/bash
exec $SBX/bbbin/ash "\$@"
EOS
chmod +x $SBX/bbbin/sh
# ---- stubs
mkstub() { # name body
  cat > "$SBX/stubbin/$1" <<EOS
#!/bin/bash
SBX=$SBX; R=$R; HP=$HP
log() { printf '%s\n' "\$*" >> \$SBX/log/cmds.log; }
$2
EOS
  chmod +x "$SBX/stubbin/$1"
}
mkstub uci 'exec $HP/bin/uci -c $R/etc/config -t $R/tmp/.uci "$@"'
mkstub jshn 'exec $HP/bin/jshn "$@"'
mkstub ubus 'log "ubus $*"
case "$*" in
  *"call network.wireless notify"*|*"call network.wireless"*|*"call network "*|*"call network.interface"*|*"call network.device"*) [ -S $SBX/ubus.sock ] && { cd $SBX; exec $HP/bin/ubus -s ubus.sock "$@"; };;
  *"call service"*) [ -n "$STUB_UBUS_SERVICE_JSON" ] && cat "$STUB_UBUS_SERVICE_JSON";;
esac
exit 0'
mkstub iw 'log "iw $*"
if [ "$1" = phy ] && [ "$3" = interface ] && [ "$4" = add ]; then
  [ -n "$STUB_IW_ADD_RC" ] && exit $STUB_IW_ADD_RC
  mkdir -p $R/sys/class/net/$5 $R/sys/class/ieee80211/$2/device/net/$5; echo "$7" > $R/sys/class/net/$5/.type; echo 0 > $R/sys/class/net/$5/addr_assign_type; echo 00:00:00:00:00:00 > $R/sys/class/net/$5/address
elif [ "$1" = dev ] && [ "$3" = del ]; then
  [ -d $R/sys/class/net/$2 ] || exit 237
  rm -rf "$R/sys/class/net/$2" $R/sys/class/ieee80211/*/device/net/$2
elif [ "$1" = dev ] && [ "$3" = info ]; then
  t=$(cat $R/sys/class/net/$2/.type 2>/dev/null); case "$t" in __ap) t=AP;; mp) t="mesh point";; adhoc) t=IBSS;; esac
  [ -n "$t" ] && printf "Interface %s\n\ttype %s\n" "$2" "$t"
fi
exit 0'
mkstub ip 'log "ip $*"; exit 0'
mkstub morse_cli 'log "morse_cli $*"; [ -n "$STUB_MORSE_CLI_RC" ] && exit $STUB_MORSE_CLI_RC; exit 0'
mkstub iwinfo 'log "iwinfo $*"; if [ "$2" = phyname ]; then echo "${STUB_PHY-phy0}"; fi; if [ "$2" = path ]; then echo "$STUB_PATH"; fi; exit 0'
mkstub hostapd_s1g 'if [ "$1" = "-vfils" ]; then exit ${STUB_HOSTAPD_FILS_RC:-1}; fi
log "hostapd_s1g $*"
for a in "$@"; do case "$a" in *.conf) cp "$a" $SBX/out/ ;; esac; done; exit 0'
mkstub wpa_supplicant_s1g 'log "wpa_supplicant_s1g $*"
for a in "$@"; do case "$a" in *.conf) cp "$a" $SBX/out/ ;; esac; done; exit 0'
mkstub kmodloader 'log "kmodloader $*"; [ -n "$STUB_KMOD_DELAY" ] && /usr/bin/sleep $STUB_KMOD_DELAY; for a in "$@"; do [ -f "$a" ] && { log "  modules.d: $(tr "\n" "|" < $a)"; mkdir -p $R/sys/module/$(awk "\$1 !~ /^#/ && NF {print \$1; exit}" $a); }; done; exit 0'
mkstub rmmod 'log "rmmod $*"; rm -rf "$R/sys/module/$1"; exit 0'
mkstub sleep 'log "sleep $*"; exit 0'
mkstub service 'log "service $*"; if [ "$1" = smart_manager ] && [ "$2" = info ]; then exit ${STUB_SMART_MANAGER_INFO_RC:-0}; fi; exit 0'
mkstub persistent_vars_storage.sh 'log "persistent_vars_storage.sh $*"; if [ "$1" = READ ]; then v=$(eval echo \"\$STUB_PVS_$2\"); [ -n "$v" ] && { echo "$v"; exit 0; }; exit 1; fi; exit 0'
mkstub gpioinfo 'log "gpioinfo $*"; exit ${STUB_GPIOINFO_RC:-1}'
mkstub logger 'log "logger $*"; exit 0'
mkstub hostapd_cli_s1g 'log "hostapd_cli_s1g $*"; exit 0'
mkstub wpa_cli_s1g 'log "wpa_cli_s1g $*"; exit 0'
mkstub jsonfilter 'log "jsonfilter $*"; exit 0'
mkstub ifstatus 'log "ifstatus $*"; exit 0'
mkstub udhcpc 'log "udhcpc $*"; exit 0'
mkstub kill 'log "kill $*"; exit 0'
mkstub killall 'log "killall $*"; exit 1'
mkstub pidof 'log "pidof $*"; exit 1'
mkstub pgrep 'log "pgrep $*"; exit 1'
mkstub ps 'log "ps $*"; exit 0'
mkstub wifi 'log "wifi $*"; exit 0'
mkstub reload_config 'log "reload_config $*"; exit 0'
mkstub fw_printenv 'log "fw_printenv $*"; exit 1'
mkstub fw_setenv 'log "fw_setenv $*"; exit 0'
mkstub lock 'exit 0'
mkstub sync 'exit 0'
mkstub flock 'log "flock $*"; exit 0'
mkstub hotplug-call 'log "hotplug-call $*"; exit 0'
mkstub batctl 'log "batctl $*"; exit 0'
mkstub mesh11sd 'log "mesh11sd $*"; exit 0'
# absolute-path commands used by the scripts
for c in usr/sbin/hostapd_s1g usr/sbin/wpa_supplicant_s1g sbin/kmodloader sbin/uci usr/sbin/iw sbin/ip usr/bin/iwinfo sbin/morse_cli usr/sbin/hostapd_cli_s1g usr/sbin/wpa_cli_s1g sbin/hotplug-call; do mkdir -p $R/$(dirname $c); ln -sf $SBX/stubbin/$(basename $c) $R/$c; done
ln -sf $SBX/stubbin/persistent_vars_storage.sh $R/sbin/persistent_vars_storage.sh
ln -sf $SBX/stubbin/service $R/sbin/service
ln -sf $SBX/stubbin/wifi $R/sbin/wifi.stub
# ---- netifd dummy-mode working dir
ln -s $R/lib/netifd $SBX/nd/examples
ln -s $R/etc/config $SBX/nd/config
printf '#!/bin/sh\nexit 0\n' > $R/lib/netifd/hotplug-cmd; chmod +x $R/lib/netifd/hotplug-cmd
if [ "$V" = 110 ] && [ -z "$SBX_DIR" ]; then
  # ucode library path of the host build gets the image's wifi ucode library + a stub nl80211 module
  mkdir -p $HP/share/ucode; rm -rf "${HP:?}/share/ucode/wifi"; cp -a $R/usr/share/ucode/wifi $HP/share/ucode/
  cat > $HP/share/ucode/nl80211.uc <<'EOU'
// audit harness stub: no netlink on the host
export function request() { return null; };
export function error() { return null; };
EOU
  cp $HP/share/ucode/nl80211.uc $HP/share/ucode/rtnl.uc
fi
echo "sandbox $SBX ready (image $IMG)"
