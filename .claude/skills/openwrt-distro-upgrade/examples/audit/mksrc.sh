#!/bin/bash
# usage: mksrc.sh  - fresh exports for the step-32 audit, straight from git at exact commits
set -eu
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
W=/home/corey/firmware/.claude/worktrees/bridge-cse_01R2usXmLLLaVCAvC161JcXd
A=$S/a32/src; O=/home/corey/omb19; T=$S/step20/tree; U=$S/upstream.git; L=/home/corey/luci; P=/home/corey/packages
: > $A/SOURCES.txt
ex() { # name repo commit
	local d=$A/$1; [ -e "$d" ] && { echo "exists: $1"; return; }
	mkdir "$d"; git -C "$2" archive "$3" | tar -x -C "$d"
	echo "$1 $(git -C "$2" rev-parse "$3^{commit}") $(git -C "$2" rev-parse "$3^{tree}") files=$(find "$d" -type f -o -type l | wc -l)" >> $A/SOURCES.txt
}
ex fw19     $U bee61533fccef0bea87e3fea445c7379755ec333
ex up2410   $U aa8e6a95ffe48a3cdc1dea938da34a44e98d1aa4
ex up2512   $U 9b2171e9c4934faed2e074f9075c26686b55b505
ex fw110    $W 69dd8e9d
ex pk19     $P 1fd1718f38067028dd10ad595a51941614178df4
ex pk110    $P 87222c0
ex luci19   $L 53e65158f7075109d140f8943b4a1f0eb6d84339
ex luci110  $L e841f7775ae034a9bee4463bb547ee3743b6678d
ex upluci2512 $L 4574ce50
ex mmluci24108 $L e54526d7a5
for f in packages routing telephony gateworks; do ex up-$f-19 $O/feeds/$f HEAD; done
for f in packages routing telephony video gateworks; do ex up-$f-110 $T/feeds/$f HEAD; done
cat $A/SOURCES.txt
