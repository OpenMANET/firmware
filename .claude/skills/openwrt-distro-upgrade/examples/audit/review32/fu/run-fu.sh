#!/bin/bash
# usage: run-fu.sh <review32>  -- uncommitted follow-up: patched netifd + worktree wireless-device.uc
W=$1
for set in "c5/sc:fu/res-b" "c5/sc-p:fu/res-p" "c5/sc-n:fu/res-n"; do
  for sc in $W/${set%%:*}/*; do
	NETIFD_BIN=$W/fu/src/netifd SBX_DIR=$W/sbx/f110 bash $W/h/scripts/run-scenario-nb.sh 110 $sc $W/${set##*:}/f110/$(basename $sc) > /dev/null 2>&1
  done
done
echo "ALL DONE f110"
