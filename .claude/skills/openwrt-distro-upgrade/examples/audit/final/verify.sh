#!/bin/bash
# usage: verify.sh <old label> <new label>      e.g. verify.sh 110-build31 110-build32
# Compares every unpacked image of <new> with the same image of <old> (both under $S/a32/img):
# root file system: every path that was added, removed or changed (type, mode, symlink target,
# content); boot partition / NOR kernel the same way. Kernel modules and other binaries change
# with every build (timestamps, build ids), so for ELF files the report says only "elf-changed"
# and they are summarised separately. Output: $S/a32/final/<new>/<image>.{root,boot}.txt
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
A=$S/a32; old=$1; new=$2; O=$A/final/$new; mkdir -p "$O"
for d in "$A/img/$new"/*/; do
	n=$(basename "$d")
	for part in root boot; do
		[ -d "$A/img/$old/$n/$part" ] || { echo "$n: no old $part"; continue; }
		python3 -I "$A/final/treediff.py" "$A/img/$old/$n/$part" "$d$part" > "$O/$n.$part.txt"
		echo "$n $part: $(tail -1 "$O/$n.$part.txt")"
	done
done
