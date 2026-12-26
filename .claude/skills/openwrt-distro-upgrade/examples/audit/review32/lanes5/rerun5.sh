#!/bin/bash
# usage: rerun5.sh <review32> <wireless-device.uc to test>
# Everything of report-lanes5.md in one go (not run as a whole; each step was run on its own). Writes only below <review32>.
# About 30 minutes. The scenario folders lanes/sc/* must not be rewritten while runs are in progress.
# Needs the results of report-lanes4.md for 1.9 and version 4 (lanes/res/19, lanes/res/v4, lanes4/res-*).
set -e
W=$1; F=$2; NB=$W/fu/src/netifd; cd $W; L=lanes5
# the scenarios added for this report (g*): generated into a temporary folder, only new folders are copied
bash $L/gen-g.sh $W $W/$L/gtmp > /dev/null
for s in $(ls $L/gtmp); do [ -e lanes/sc/$s ] || cp -r $L/gtmp/$s lanes/sc/$s; done
# sandboxes: version under test (l5a..l5k, l5s); with the dummy handler that can fail: 1.9 (g19a-c), version 4 (g4a-c), version 5 (g5a-c)
for n in l5a l5b l5c l5d l5e l5f l5g l5h l5i l5j l5k; do bash lanes3/mk-l3.sh $W $n 110 $F; done
bash lanes3/mk-l3.sh $W l5s 110 $F nodummy
for n in g19a g19b g19c; do bash $L/mk-l5.sh $W $n 19; done
for n in g4a g4b g4c; do bash $L/mk-l5.sh $W $n 110 $W/lanes4/src/wireless-device.uc.lanes4; done
for n in g5a g5b g5c; do bash $L/mk-l5.sh $W $n 110 $F; done
# unit test of the hook and the reset against a model of 24.10's check
bash $L/hook/gen.sh $F $W/$L/hook
HB=${W%/review32}/morse-user/hb/host110
( cd $L/hook && LD_LIBRARY_PATH=$HB/lib $HB/bin/ucode hook.uc > hook.out 2>&1 )
# the earlier scenarios and the four sets, the switch scenarios, the scenarios for failing and given-up radios
bash $L/run5.sh $W
bash $L/run-e5.sh $W
bash $L/run-g.sh $W
for x in "g19a 19 19 -" "g4a 110 v4 $NB" "g5a 110 v5 $NB"; do bash lanes/batch2.sh $W $x new:gk new:g10 new:g11 new:g12 new:g10m new:g11m; done
# comparisons
python3 -I $L/cmp-runs.py $W v4 v5 > $L/cmp45r.out
python3 -I lanes3/cmp23t.py $W v4 v5 > $L/cmp45t.out
bash lanes4/cmp34.sh $W v4 v5 > $L/cmp45.out
bash lanes/overlap.sh lanes/res/v5 > $L/overlap-v5.out
for s in b p n life; do python3 -I lanes/cmp-set.py lanes4/res-$s/v4 $L/res-$s/v5 v4 v5 | tail -n 4; done > $L/cmp-sets.out
python3 -I $L/sum-bridge-v5.py $W > $L/bridge-v5.out
python3 -I $L/gsum.py $W g1 g2 g3 g4 g5 g6 g6d g7 g9 g10 g10m g11 g11m g12 gk > $L/gsum.out
# one debug line where the reset happens (v5dbg)
for n in d5a d5b d5c d5d d5e; do bash $L/mk-l5.sh $W $n 110 $W/$L/src/wireless-device.uc.lanes5dbg; done
bash lanes3/mk-l3.sh $W d5s 110 $W/$L/src/wireless-device.uc.lanes5dbg nodummy
bash $L/run-dbg5.sh $W
bash $L/resetcount.sh $W > $L/resetcount.out
python3 -I $L/cmp-runs.py $W v5 v5dbg > $L/cmp5dbg.out
bash lanes4/actions.sh $W v5 v5dbg 19 v4 > $L/actions.out
echo "RERUN5 DONE"
