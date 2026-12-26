#!/bin/bash
# usage: run-all.sh 19|110 [name-glob]   -> runs every scenario in sc/ for one side into res/<V>/<name>
. "$(dirname "$0")/../env.sh"
V=$1; G=${2:-*}
cd $W
for d in sc/$G; do
  n=$(basename $d)
  timeout 120 scripts/run-scenario.sh $V $W/sc/$n $W/res/$V/$n > $W/res/$V.$n.runlog 2>&1 || echo "RUNFAIL $V $n rc=$?"
  [ -s $W/res/$V.$n.runlog ] || rm -f $W/res/$V.$n.runlog
done
echo "done $V"
