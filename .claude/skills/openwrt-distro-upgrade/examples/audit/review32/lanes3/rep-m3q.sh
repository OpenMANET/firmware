#!/bin/bash
# usage: rep-m3q.sh <review32> <sandbox> <tag> <netifd> <n>  -- runs scenario m3q n times, prints which radio's "mark up" came first each time
W=$1; N=$2; T=$3; NB=$4; n=$5; cd $W
for i in $(seq $n); do
  bash lanes/batch2.sh $W $N 110 rep-$T-$i $NB new:m3q > /dev/null 2>&1
  echo "$T $i: $(grep '^wireless: radio[13]: mark up' lanes/res/rep-$T-$i/m3q/netifd.log | awk '{print $2}' | tr -d ':' | tr '\n' ' ')"
done
