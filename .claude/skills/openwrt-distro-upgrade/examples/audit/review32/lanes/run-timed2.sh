#!/bin/bash
# Run one scenario through the REAL netifd of one side (host build, DUMMY_MODE) with the
# side's handler scripts (path-rewritten copies from the image) and command stubs.
# usage: run-scenario.sh 19|110 <scenario-dir> <result-dir>
# scenario dir: wireless network [mesh11sd matter smart_manager ...] (uci files), optional env (sh vars), optional actions (one per line)
. "/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/review32/h/env.sh"
V=$1; SC=$2; RES=$3
SBX=${SBX_DIR:?set SBX_DIR}; R=$SBX/root; HP=$W/hb/host$V
[ -d "$SBX" ] || { echo "no sandbox"; exit 1; }
mkdir -p "$RES"; rm -rf "${RES:?}"/*
# ---- reset state
rm -f "$SBX/svc-stop-delay"
rm -rf "${R:?}/var/run" "${R:?}/var/state" "${R:?}/tmp" "${R:?}/sys" "${R:?}/var/morse" "${R:?}/etc/morse" "${SBX:?}/log" "${SBX:?}/out" "${SBX:?}/nd/tmp" "${R:?}/etc/config"
mkdir -p $R/var/run $R/var/state $R/tmp/.uci $R/sys/class/net/eth0 $R/sys/class/net/br-lan $R/sys/class/net/br-ahwlan $R/sys/class/ieee80211/phy0/device/net $R/sys/module $SBX/log $SBX/out $SBX/nd/tmp $R/etc/config $R/var/morse $R/etc/morse
echo "d8:3a:dd:aa:bb:cc" > $R/sys/class/net/eth0/address
for b in br-lan br-ahwlan; do echo 1 > $R/sys/class/net/$b/addr_assign_type; echo "d8:3a:dd:aa:bb:c0" > $R/sys/class/net/$b/address; done
echo "0c:bf:74:00:11:22" > $R/sys/class/ieee80211/phy0/macaddress
echo "00:00:00:00:00:00" > $R/sys/class/ieee80211/phy0/address_mask
printf '0c:bf:74:00:11:22\n0c:bf:74:00:11:23\n' > $R/sys/class/ieee80211/phy0/addresses
echo 0 > $R/sys/class/ieee80211/phy0/index
# image default configs first, then scenario files on top
IMG=$(cat $SBX/IMAGE); case $V in 19) IR=$I19/$IMG/root;; 110) IR=$I110/$IMG/root;; esac
for f in mesh11sd smart_manager; do [ -f $IR/etc/config/$f ] && cp $IR/etc/config/$f $R/etc/config/; done
for f in $SC/*; do case "$(basename $f)" in env|actions|README|*.md|timeline|secs) ;; *) cp $f $R/etc/config/;; esac; done
[ -f $R/etc/config/network ] || printf "config interface 'loopback'\n\toption device 'lo'\n\toption proto 'static'\n\toption ipaddr '127.0.0.1'\n\toption netmask '255.0.0.0'\n\nconfig device\n\toption name 'br-lan'\n\toption type 'bridge'\n\tlist ports 'eth0'\n\nconfig interface 'lan'\n\toption device 'br-lan'\n\toption proto 'static'\n\toption ipaddr '10.41.0.1'\n\toption netmask '255.255.0.0'\n\nconfig device\n\toption name 'br-ahwlan'\n\toption type 'bridge'\n\nconfig interface 'ahwlan'\n\toption device 'br-ahwlan'\n\toption proto 'static'\n\toption ipaddr '10.42.0.1'\n\toption netmask '255.255.0.0'\n\nconfig interface 'wwan'\n\toption proto 'static'\n\toption ipaddr '10.43.0.2'\n\toption netmask '255.255.0.0'\n" > $R/etc/config/network
echo '{}' > $R/etc/config/board.json
# module state: by default the driver is "loaded" with the image's modules.d file
rm -f $R/etc/modules.d/mm6108 $R/etc/modules.d/mm8108 $R/etc/modules.d/morse $R/etc/modules.d/morse-test-driver; cp $IR/etc/modules.d/mm6108 $R/etc/modules.d/ 2>/dev/null; cp $IR/etc/modules.d/mm8108 $R/etc/modules.d/ 2>/dev/null
mkdir -p $R/sys/module/morse
set -a; [ -f $SC/env ] && . $SC/env; set +a
[ "$MODULE_LOADED" = 0 ] && rmdir $R/sys/module/morse
[ "$NO_MESH11SD" = 1 ] && rm -f $R/etc/config/mesh11sd
rm -rf "${R:?}/lib/firmware/morse"; mkdir -p $R/lib/firmware/morse
[ -n "$MAKE_BCF" ] && for b in $MAKE_BCF; do : > $R/lib/firmware/morse/$b; done
rm -f $R/etc/modules.d/morse-test-driver
[ "$NO_MODULESD" = 1 ] && rm -f $R/etc/modules.d/mm6108 $R/etc/modules.d/mm8108 $R/etc/modules.d/morse
[ "$TEST_DRIVER" = 1 ] && { rm -f $R/etc/modules.d/mm6108 $R/etc/modules.d/mm8108; echo "morse_test_driver" > $R/etc/modules.d/morse-test-driver; }
[ -n "$MODULESD" ] && { rm -f $R/etc/modules.d/mm6108 $R/etc/modules.d/mm8108; echo "morse country=US" > $R/etc/modules.d/$MODULESD; }
[ -n "$BRIDGE_ADDR_ASSIGN" ] && for b in br-lan br-ahwlan; do echo $BRIDGE_ADDR_ASSIGN > $R/sys/class/net/$b/addr_assign_type; done
export PATH=$SBX/stubbin:$SBX/bbbin
export SBXLOG=$SBX/log
SOCK=$SBX/ubus.sock; rm -f $SOCK
# ---- sh wrapper logs handler invocations
cat > $SBX/bbbin/sh <<EOS
#!/bin/bash
case "\$1:\$3" in ./*.sh:setup|./*.sh:teardown) printf '%s %s %s %s\n' "\$1" "\$3" "\$4" "\$5" >> $SBX/log/handler-args.log; printf 'HANDLER %s %s %s\n' "\$1" "\$3" "\$4" >> $SBX/log/cmds.log; printf '%s %s %s %s %s\n' "\$(/usr/bin/date +%s.%N)" "\$1" "\$2" "\$3" "\$4" >> $SBX/log/handler-times.log;; esac
exec $SBX/bbbin/ash "\$@"
EOS
chmod +x $SBX/bbbin/sh
( cd $SBX && exec $HP/sbin/ubusd -s ubus.sock ) > $SBX/log/ubusd.log 2>&1 &
UPID=$!
for i in $(seq 50); do [ -S $SOCK ] && break; /usr/bin/sleep 0.1; done
( cd $SBX/nd && exec ${NETIFD_BIN:-$HP/sbin/netifd} -s ../ubus.sock -l 5 ${NETIFD_DEBUG:+-d $NETIFD_DEBUG} ) > $SBX/log/netifd.log 2>&1 &
NPID=$!
ub() { ( cd $SBX && $HP/bin/ubus -s ubus.sock "$@" ); }
wait_settled() { # wait until no radio is pending and state stable for 3 polls
  local n=0 last= cur
  for i in $(seq ${SETTLE_POLLS:-150}); do
    /usr/bin/sleep 0.2
    cur=$(ub call network.wireless status 2>/dev/null | tr -d ' \n\t')
    case "$cur" in *'"pending":true'*) n=0; last=; continue;; esac
    [ -n "$cur" ] && [ "$cur" = "$last" ] && n=$((n+1)) || n=0
    last=$cur
    [ $n -ge 4 ] && return 0
  done
  echo "TIMEOUT waiting for settle" >> $SBX/log/cmds.log; return 1
}
T0=$(/usr/bin/date +%s.%N); echo "$T0 START" >> $SBX/log/handler-times.log
( prev=; while :; do
    cur=$(ub call network.wireless status 2>/dev/null | /usr/bin/python3 -I -c '
import sys,json
try: d=json.load(sys.stdin)
except Exception: print("nostatus"); sys.exit()
print(" ".join("%s:up=%s,pending=%s,failed=%s,ifs=%s" % (k, v.get("up"), v.get("pending"), v.get("retry_setup_failed"), "/".join(str(i.get("ifname")) for i in v.get("interfaces",[]))) for k,v in sorted(d.items())))')
    [ "$cur" != "$prev" ] && { echo "$(/usr/bin/date +%s.%N) $cur" >> $SBX/log/poll.log; prev=$cur; }
    /usr/bin/sleep 0.5
  done ) &
PPID_=$!
elapsed() { /usr/bin/python3 -I -c "import time,sys; print(int(time.time()-float(sys.argv[1])))" $T0; }
k=0
if [ -f $SC/timeline ]; then
  while IFS= read -r line; do
    [ -z "$line" ] && continue
    t=${line%% *}; act=${line#* }
    while [ $(elapsed) -lt $t ]; do /usr/bin/sleep 0.5; done
    k=$((k+1)); echo "$(/usr/bin/date +%s.%N) ACTION $act" >> $SBX/log/handler-times.log; echo "ACTION $act" >> $SBX/log/cmds.log
    case "$act" in
      "ubus "*) ub ${act#ubus } >> $RES/action.$k.out 2>&1;;
      "sh "*) ( cd $R && eval "${act#sh }" ) >> $RES/action.$k.out 2>&1;;
      "status") ub call network.wireless status > $RES/status.$k.json 2>&1;;
    esac
  done < $SC/timeline
fi
while [ $(elapsed) -lt ${RUN_SECS:-60} ]; do /usr/bin/sleep 0.5; done
kill $PPID_ 2>/dev/null; wait $PPID_ 2>/dev/null
ub call network.wireless status > $RES/status.end.json 2>&1
echo "$(/usr/bin/date +%s.%N) END" >> $SBX/log/handler-times.log
ub call network.wireless get_validate > $RES/validate.json 2>&1
ub call network.interface dump > $RES/ifdump.json 2>&1
kill $NPID 2>/dev/null; wait $NPID 2>/dev/null
# stop handler shells and module-loader stubs that outlive netifd (only processes of this sandbox)
for p in $(/usr/bin/pgrep -f "$SBX/bbbin/ash ./"); do kill -9 $p 2>/dev/null; done
for p in $(/usr/bin/pgrep -f "$SBX/stubbin/"); do for c in $(/usr/bin/pgrep -P $p); do kill -9 $c 2>/dev/null; done; kill -9 $p 2>/dev/null; done
for p in $(/usr/bin/pgrep -f "$SBX/root/lib/netifd/wireless/dummy.sh"); do kill -9 $p 2>/dev/null; done
# stubs called through their absolute-path links (kmodloader) and sleeps left behind by killed handler shells of this sandbox
for p in $(/usr/bin/pgrep -f "$SBX/root/sbin/"); do for c in $(/usr/bin/pgrep -P $p); do kill -9 $c 2>/dev/null; done; kill -9 $p 2>/dev/null; done
for p in $(/usr/bin/pgrep -u $(/usr/bin/id -u) -x sleep); do /usr/bin/tr '\0' '\n' < /proc/$p/environ 2>/dev/null | /usr/bin/grep -qx "SBXLOG=$SBX/log" && kill -9 $p 2>/dev/null; done
kill $UPID 2>/dev/null; wait $UPID 2>/dev/null
# ---- collect, un-rewriting sandbox paths
unrw() { sed -e "s#$R##g" -e "s#$SBX#<SBX>#g" "$@"; }
for f in cmds.log handler-args.log netifd.log handler-times.log poll.log; do [ -f $SBX/log/$f ] && unrw $SBX/log/$f > $RES/$f; done
mkdir -p $RES/out $RES/varrun
for f in $SBX/out/*; do [ -f "$f" ] && unrw "$f" > $RES/out/$(basename $f); done
( cd $R/var/run && find . -type f | while read f; do mkdir -p $RES/varrun/$(dirname $f); unrw "$f" > $RES/varrun/$f; done )
[ -d $R/etc/morse ] && ( cd $R/etc/morse && find . -type f | while read f; do unrw "$f" > $RES/varrun/etc-morse-$(basename $f); done )
for f in $R/etc/modules.d/mm6108 $R/etc/modules.d/mm8108 $R/etc/modules.d/morse; do [ -f $f ] && cp $f $RES/modules.d-$(basename $f); done
$SBX/stubbin/uci -P $R/var/state show wireless 2>/dev/null | grep '^wireless\._' > $RES/uci-state.txt
$SBX/stubbin/uci show mesh11sd.setup 2>/dev/null > $RES/mesh11sd-setup.txt
for f in $RES/status.*.json $RES/validate.json $RES/ifdump.json; do [ -f $f ] && unrw $f > $f.t && mv $f.t $f; done
exit 0
