#!/bin/bash
# usage: cmp34.sh <review32> [<side A> <side B>]  (default v3 v4) -- for every timed scenario run on side B: is the sequence
# of the queue's debug lines ("wireless: <radio>: ...", no time stamps) the same as on side A?
W=$1; A=${2:-v3}; B=${3:-v4}; cd $W; same=""; diff=""
for d in lanes/res/$B/*/; do
  s=$(basename $d)
  [ -f lanes/res/$A/$s/netifd.log ] || { echo "$s: no $A result"; continue; }
  a=$(grep "^wireless: " lanes/res/$A/$s/netifd.log | sha256sum | cut -c1-12)
  b=$(grep "^wireless: " lanes/res/$B/$s/netifd.log | sha256sum | cut -c1-12)
  if [ "$a" = "$b" ]; then same="$same $s"; else diff="$diff $s"; fi
done
echo "debug sequence same as $A ($(echo $same | wc -w)):$same"
echo "debug sequence differs from $A ($(echo $diff | wc -w)):$diff"
