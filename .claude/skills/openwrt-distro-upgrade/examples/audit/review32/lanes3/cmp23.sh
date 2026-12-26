#!/bin/bash
# usage: cmp23.sh <review32>  -- for every timed scenario run with version 3: is the sequence of the queue's
# debug lines ("wireless: <radio>: ...", no time stamps) the same as with version 2?
W=$1; cd $W; same=""; diff=""
for d in lanes/res/v3/*/; do
  s=$(basename $d)
  [ -f lanes/res/v2/$s/netifd.log ] || { echo "$s: no version 2 result"; continue; }
  a=$(grep "^wireless: " lanes/res/v2/$s/netifd.log | sha256sum | cut -c1-12)
  b=$(grep "^wireless: " lanes/res/v3/$s/netifd.log | sha256sum | cut -c1-12)
  if [ "$a" = "$b" ]; then same="$same $s"; else diff="$diff $s"; fi
done
echo "debug sequence same as version 2 ($(echo $same | wc -w)):$same"
echo "debug sequence differs from version 2 ($(echo $diff | wc -w)):$diff"
