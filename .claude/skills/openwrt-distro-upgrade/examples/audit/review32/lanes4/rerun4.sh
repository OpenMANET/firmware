#!/bin/bash
# usage: rerun4.sh <review32> <wireless-device.uc to test>
# Everything of report-lanes4.md in one go (not run as a whole; each step was run on its own). Writes only below <review32>.
# About 45 minutes. The scenario folders lanes/sc/* must not be rewritten while runs are in progress.
set -e
W=$1; F=$2; NB=$W/fu/src/netifd; cd $W; L=lanes4
bash lanes/gen-sc.sh $W > /dev/null
# sandboxes: version under test (l4a..l4k, l4s), 1.9 (u19, u19b..u19f); version 3 sandboxes l3a..l3f and u19 exist from report-lanes3.md
for n in l4a l4b l4c l4d l4e l4f l4g l4h l4i l4j l4k; do bash lanes3/mk-l3.sh $W $n 110 $F; done
bash lanes3/mk-l3.sh $W l4s 110 $F nodummy
for n in u19b u19c u19d u19e u19f; do bash lanes3/mk-l3.sh $W $n 19; done
# unit test of the hook against a model of 24.10's check
bash $L/hook/gen.sh $F $W/$L/hook
HB=${W%/review32}/morse-user/hb/host110
( cd $L/hook && LD_LIBRARY_PATH=$HB/lib $HB/bin/ucode hook.uc > hook.out 2>&1 )
# the earlier scenarios and the four sets with the version under test; the network-switch scenarios on three versions
bash $L/run4.sh $W
bash $L/run-e.sh $W
bash lanes/batch2.sh $W u19e 19 19 - new:e9h new:e9bh new:e5b new:e18b
bash lanes/batch2.sh $W l3e 110 v3 $NB new:e9h new:e9bh new:e5b new:e18b
bash lanes/batch2.sh $W l4j 110 v4 $NB new:e9h new:e9bh new:e5b new:e18b new:e9hr
# comparisons
python3 -I lanes3/cmp23t.py $W v3 v4 > $L/cmp34t.out
bash $L/cmp34.sh $W > $L/cmp34.out
bash lanes/overlap.sh lanes/res/v4 > $L/overlap-v4.out
bash $L/actions.sh $W v4 v3 19 > $L/actions.out
for s in b p n life; do python3 -I lanes/cmp-set.py lanes3/res-$s/v3 $L/res-$s/v4 v3 v4 | tail -n 4; done > $L/cmp-sets.out
python3 -I $L/sum-bridge-v4.py $W > $L/bridge-v4.out
# my two variants of the file: retry reset in the hook (v4r), one debug line in the hook (v4dbg)
for n in l4r l4r2 l4r3; do bash lanes3/mk-l3.sh $W $n 110 $W/$L/src/wireless-device.uc.lanes4r; done
bash lanes/batch2.sh $W l4r 110 v4r $NB new:e9 new:e17 new:e1 new:e12 new:e9b new:e5 new:e16 new:e11 new:e9h new:e9bh
for n in l4d1 l4d2 l4d3 l4d4 l4d5 l4d6 l4d7; do bash lanes3/mk-l3.sh $W $n 110 $W/$L/src/wireless-device.uc.lanes4dbg; done
bash lanes3/mk-l3.sh $W l4ds 110 $W/$L/src/wireless-device.uc.lanes4dbg nodummy
bash $L/run-dbg.sh $W
bash $L/hookcount.sh $W > $L/hookcount.out
echo "RERUN4 DONE"
