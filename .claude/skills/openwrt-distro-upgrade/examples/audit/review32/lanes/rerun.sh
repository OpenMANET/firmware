#!/bin/bash
# usage: rerun.sh <review32> <wireless-device.uc to test>
# Repeats the tests of report-lanes.md. Writes only below <review32>. Takes about 20 minutes
# (eight sandboxes side by side; the longest scenario runs 600 s).
# This wrapper is assembled from the commands that were run one by one for the report;
# as a whole it was only syntax-checked (bash -n).
set -e
W=$1; WD=$2
[ -d "$W/lanes" ] && [ -f "$WD" ] || { echo "usage: rerun.sh <review32> <wireless-device.uc>"; exit 1; }
NB=$W/fu/src/netifd                      # netifd 25.12 + firmware patches 0001-0003, host build, dummy mode
cd $W
bash lanes/gen-sc.sh $W > /dev/null
# sandboxes: four with the file under test, one more without the dummy handler (like-for-like with f110),
# one more each for 1.9 and for 00404efd (19 and 110wd exist)
for n in l2a l2b l2c l2d; do bash lanes/mk-l.sh $W $n 110 $WD; done
bash lanes/mk-l.sh $W l2s 110 $WD; rm -f $W/sbx/l2s/root/lib/netifd/wireless/dummy.sh
bash lanes/mk-l.sh $W 19b 19
bash lanes/mk-l.sh $W wdb 110 $W/c5/src/wd.head.uc
A="new:m1 new:m2 new:m2m new:m3 new:m4a new:m4b new:m5b new:m6 new:m7a new:m8 new:v2w"
B="new:m7b new:v2a new:v2a2 new:v2b new:v2c new:v2d new:v2f new:v2g new:v2h new:v2w2"
bash lanes/batch2.sh $W l2a 110 v2 $NB old:thang:600 old:tcancel:140 new:v2d new:m7b new:v2w > lanes/batch-l2a.log 2>&1 &
bash lanes/batch2.sh $W l2b 110 v2 $NB old:t130:430 old:d1:170 old:d2:170 old:d3:200 new:v2w2 > lanes/batch-l2b.log 2>&1 &
bash lanes/batch2.sh $W l2c 110 v2 $NB old:t100:260 old:t35:230 old:t20:45 old:tdown:160 new:m6 new:v2c new:m8 > lanes/batch-l2c.log 2>&1 &
bash lanes/batch2.sh $W l2d 110 v2 $NB new:m1 new:m2 new:m2m new:m3 new:m4a new:m4b new:m5b new:m7a new:v2a new:v2a2 new:v2b new:v2f new:v2g new:v2h new:x1 > lanes/batch-l2d.log 2>&1 &
bash lanes/batch2.sh $W 19 19 19 - $A > lanes/batch-19.log 2>&1 &
bash lanes/batch2.sh $W 19b 19 19 - $B > lanes/batch-19b.log 2>&1 &
bash lanes/batch2.sh $W 110wd 110 wd - $A new:x1 > lanes/batch-110wd.log 2>&1 &
bash lanes/batch2.sh $W wdb 110 wd - $B > lanes/batch-wdb.log 2>&1 &
# stop after the radio reported up while the setup run has not ended (v2u): three more sandboxes whose
# service stub can delay "service smart_manager restart" (STUB_SVC_RESTART_DELAY in the scenario's env)
bash lanes/mk-l.sh $W u19 19
bash lanes/mk-l.sh $W uwd 110 $W/c5/src/wd.head.uc
bash lanes/mk-l.sh $W uv2 110 $WD
for n in u19 uwd uv2; do
	sed -i 's#^log "service \$\*"; #log "service $*"; if [ "$1 $2" = "smart_manager restart" ] \&\& [ -n "$STUB_SVC_RESTART_DELAY" ]; then /usr/bin/sleep $STUB_SVC_RESTART_DELAY; fi; #' sbx/$n/stubbin/service
done
bash lanes/batch2.sh $W u19 19 19 - new:v2u > lanes/batch-u19.log 2>&1 &
bash lanes/batch2.sh $W uwd 110 wd - new:v2u > lanes/batch-uwd.log 2>&1 &
bash lanes/batch2.sh $W uv2 110 v2 $NB new:v2u > lanes/batch-uv2.log 2>&1 &
# bridge scenarios and lifecycle sample: reference f110 (= 37b658ac) exists for the bridge sets
bash lanes/run-set.sh $W f110 f110 $W/lanes/sc-life $W/lanes/res-life > lanes/run-life-f110.log 2>&1
for set in "c5/sc:lanes/res-b" "c5/sc-p:lanes/res-p" "c5/sc-n:lanes/res-n" "lanes/sc-life:lanes/res-life"; do
	bash lanes/run-set.sh $W l2s v2 $W/${set%%:*} $W/${set##*:}
done > lanes/run-sets-l2s.log 2>&1
wait
# summaries
python3 -I lanes/digest.py $W t20 t35 t100 t130 thang tdown tcancel d1 d2 d3 > lanes/digest-earlier.out
python3 -I lanes/digest.py $W m1 m2 m2m m3 m4a m4b m5b m6 m7a m7b m8 > lanes/digest-multi.out
python3 -I lanes/digest.py $W v2a v2a2 v2b v2c v2d v2f v2g v2h v2u v2w v2w2 x1 > lanes/digest-stop.out
{ for s in res-b res-p res-n; do python3 -I lanes/cmp-set.py fu/$s/f110 lanes/$s/v2 37b658ac v2; done
  python3 -I lanes/cmp-set.py lanes/res-life/f110 lanes/res-life/v2 37b658ac v2; } > lanes/cmp-sets.out
python3 -I lanes/sum-bridge-v2.py $W > lanes/bridge-v2.out
bash lanes/overlap.sh lanes/res/v2 > lanes/overlap-v2.out
tail -n 1 lanes/bridge-v2.out; cat lanes/cmp-sets.out
echo "digests: lanes/digest-earlier.out lanes/digest-multi.out lanes/digest-stop.out"
