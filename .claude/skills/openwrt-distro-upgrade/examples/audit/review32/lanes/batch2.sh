#!/bin/bash
# usage: batch2.sh <review32> <sandbox> <side 19|110> <label> <netifd binary or -> <scenario>...
#   scenario = old:<name>:<secs>  (from c5/sc-t)   or   new:<name>  (from lanes/sc, seconds in its "secs" file)
W=$1; N=$2; V=$3; L=$4; NB=$5; shift 5
mkdir -p $W/lanes/res/$L
for s in "$@"; do
  kind=${s%%:*}; rest=${s#*:}
  case $kind in
    old) name=${rest%%:*}; secs=${rest#*:}; sc=$W/c5/sc-t/$name;;
    new) name=$rest; sc=$W/lanes/sc/$name; secs=$(cat $sc/secs);;
  esac
  if [ "$NB" = - ]; then
    NETIFD_DEBUG=8 SBX_DIR=$W/sbx/$N RUN_SECS=$secs bash $W/lanes/run-timed2.sh $V $sc $W/lanes/res/$L/$name > $W/lanes/res/$L.$name.log 2>&1
  else
    NETIFD_BIN=$NB NETIFD_DEBUG=8 SBX_DIR=$W/sbx/$N RUN_SECS=$secs bash $W/lanes/run-timed2.sh $V $sc $W/lanes/res/$L/$name > $W/lanes/res/$L.$name.log 2>&1
  fi
  echo "$(date +%T) $N $L $name done"
done
echo "ALL DONE $N $L"
