#!/bin/sh
# wrapper for the locally built device-tree compiler (dtc 1.7.2, built from source in $S/dtc-host)
# usage: dtc.sh <dtc|fdtget|fdtput|fdtoverlay> args...   e.g. dtc.sh dtc -q -I dtb -O dts -s file.dtb
tool="$1"; shift
LD_LIBRARY_PATH=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/dtc-host/lib exec /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/dtc-host/bin/"$tool" "$@"
