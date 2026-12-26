#!/bin/bash
# usage: batch.sh <review32> <sandbox> <side>
W=$1; N=$2; V=$3
run() { SBX_DIR=$W/sbx/$N RUN_SECS=$2 bash $W/c5/t/run-timed.sh $V $W/c5/sc-t/$1 $W/c5/res-t/$N/$1 > $W/c5/res-t/$N.$1.log 2>&1; echo "$(date +%T) $N $1 done"; }
mkdir -p $W/c5/res-t/$N
run t20 45
run t35 230
run d1 170
run d2 170
run d3 200
run tdown 160
run t100 260
run t130 430
run thang 600
echo "ALL DONE $N"
