#!/bin/bash
# usage: run-set.sh <review32> <sandbox> <label> <scenario set dir> <result base>
# runs every scenario of the set with the patched netifd (0003) through the settle-based runner
W=$1; N=$2; L=$3; SET=$4; RB=$5
for sc in $SET/*; do
  NETIFD_BIN=$W/fu/src/netifd SBX_DIR=$W/sbx/$N bash $W/h/scripts/run-scenario-nb.sh 110 $sc $RB/$L/$(basename $sc) > /dev/null 2>&1
done
echo "ALL DONE $N $L $(basename $SET)"
