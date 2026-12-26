#!/bin/bash
# run-set.sh <sandbox-name> <out-root> <scenario-dir>... : run scenarios on the 1.10 side in sandbox sbx/<sandbox-name> into <out-root>/110/<name>
. "$(dirname "$0")/../env.sh"
N=$1; OUT=$2; shift 2
cd $W; mkdir -p $OUT/110
for d in "$@"; do
  n=$(basename $d)
  SBX_NAME=$N timeout 200 scripts/run-scenario.sh 110 $d $W/$OUT/110/$n > $W/$OUT/110.$n.runlog 2>&1 || echo "RUNFAIL $n rc=$?"
  [ -s $W/$OUT/110.$n.runlog ] || rm -f $W/$OUT/110.$n.runlog
done
echo "done $N"
