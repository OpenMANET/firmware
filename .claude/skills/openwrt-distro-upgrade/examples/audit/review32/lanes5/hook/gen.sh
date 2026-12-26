#!/bin/bash
# usage: gen.sh <wireless-device.uc> <dir>  -- builds <dir>/hook.uc from pre.uc + the two functions of the file + post.uc
F=$1; D=$2
{ cat $D/pre.uc; echo "// ---- copied from $(basename $F), lines 358-369"; sed -n '358,369p' $F; echo "// ---- copied from $(basename $F), lines 440-501"; sed -n '440,501p' $F; cat $D/post.uc; } > $D/hook.uc
sed -n '358p;369p;440p;501p' $F
