#!/bin/bash
# usage: rerun3.sh <review32> <wireless-device.uc to test>
# Repeats the tests of report-lanes3.md with the given file in the role of "v3". Writes only below <review32>.
# About 25 minutes. Needs what report-lanes.md's tests left behind: sandboxes 19b, u19 (1.9), l2a..l2d, uv2
# (version 2), reference results fu/res-*/f110, lanes/res-life/f110, lanes/res-*/v2, lanes/res/{19,v2}.
# Assembled from the commands that were run one by one; as a whole only syntax-checked (bash -n).
set -e
W=$1; WD=$2
[ -d "$W/lanes3" ] && [ -f "$WD" ] || { echo "usage: rerun3.sh <review32> <wireless-device.uc>"; exit 1; }
NB=$W/fu/src/netifd; HB=$(dirname $(dirname $W))/a32/morse-user/hb/host110
cd $W
bash lanes/gen-sc.sh $W > /dev/null
for n in l3a l3b l3c l3d l3e l3f; do bash lanes3/mk-l3.sh $W $n 110 $WD; done
bash lanes3/mk-l3.sh $W l3s 110 $WD nodummy
bash lanes3/run3.sh $W                                   # all timed scenarios with v3; new ones also on 1.9 and v2; the sets
for s in e1 r7; do                                       # two scenarios added after run3.sh was written
	bash lanes/batch2.sh $W u19 19 19 - new:$s & bash lanes/batch2.sh $W uv2 110 v2 $NB new:$s & bash lanes/batch2.sh $W l3f 110 v3 $NB new:$s & wait
done
# order of two Morse handlers running side by side: 12 short runs per version
bash lanes3/rep-m3q.sh $W l3a v3x $NB 6 > lanes3/rep-m3q-v3x.out 2>&1 &
bash lanes3/rep-m3q.sh $W l3b v3y $NB 6 > lanes3/rep-m3q-v3y.out 2>&1 &
bash lanes3/rep-m3q.sh $W l2b v2x $NB 6 > lanes3/rep-m3q-v2x.out 2>&1 &
bash lanes3/rep-m3q.sh $W l2c v2y $NB 6 > lanes3/rep-m3q-v2y.out 2>&1 &
wait
# summaries
export SIDES=19,v2,v3
python3 -I lanes/digest.py $W t20 t35 t100 t130 thang tdown tcancel d1 d2 d3 > lanes3/digest-earlier.out
python3 -I lanes/digest.py $W m1 m2 m2m m3 m4a m4b m5b m6 m7a m7b m8 > lanes3/digest-multi.out
python3 -I lanes/digest.py $W v2a v2a2 v2b v2c v2d v2f v2g v2h v2u v2w v2w2 x1 > lanes3/digest-stop.out
python3 -I lanes/digest.py $W r1 r2 r3 r4 r5 r6 r7 u2 u3 e1 > lanes3/digest-new.out
unset SIDES
python3 -I lanes3/cmp23t.py $W > lanes3/cmp23t.out            # which scenarios differ from version 2 (runs, state times)
bash lanes3/cmp23.sh $W > lanes3/cmp23.out                    # same question for the queue's debug sequence
bash lanes/overlap.sh lanes/res/v3 > lanes3/overlap-v3.out    # two runs for one radio at once?
{ for s in res-b res-p res-n res-life; do python3 -I lanes/cmp-set.py lanes/$s/v2 lanes3/$s/v3 v2 v3; done
  echo "--- against 37b658ac"
  for s in res-b res-p res-n; do python3 -I lanes/cmp-set.py fu/$s/f110 lanes3/$s/v3 37b658ac v3; done
  python3 -I lanes/cmp-set.py lanes/res-life/f110 lanes3/res-life/v3 37b658ac v3; } > lanes3/cmp-sets.out
python3 -I lanes3/sum-bridge-v3.py $W > lanes3/bridge-v3.out
( cd lanes3/sel && LD_LIBRARY_PATH=$HB/lib $HB/bin/ucode sel.uc > sel.out )
( cd lanes3/musl && gcc -O1 -w -I../../lanes/musl -I../../lanes/musl/shim -o model3 model3.c && ./model3 > model3.out )
cat lanes3/cmp23t.out lanes3/overlap-v3.out lanes3/cmp-sets.out; tail -n 1 lanes3/bridge-v3.out; cat lanes3/sel/sel.out lanes3/musl/model3.out
