#!/bin/sh
# runs, one after the other (they share the two sandboxes): Morse sweep, mac80211 matrix, mac80211 sweep
. "$(dirname "$0")/../env.sh"; H=$W/h; cd $H
( export CASES=$H/mswcases OUTB=$H/mswout; sh runall.sh mswcases/SWEEP; python3 -I msweep.py report $H/mswout $H/mswcases > msweep-report.txt 2>&1 )
echo "msweep done $(date +%T)"
( export CASES=$H/cases OUTB=$H/out; sh runall.sh cases/LIST; python3 -I agg.py $H/out $H/cases/LIST > agg-matrix.txt 2>&1 )
echo "matrix done $(date +%T)"
( export CASES=$H/swcases OUTB=$H/swout; sh runall.sh swcases/SWEEP; python3 -I sweep.py report $H/swout $H/swcases > sweep-report.txt 2>&1 )
echo "sweep done $(date +%T)"
