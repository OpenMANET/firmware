#!/bin/bash
SBX=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/lead/wd32/sbx110b; R=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/lead/wd32/sbx110b/root; HP=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/morse-user/hb/host110
log() { printf '%s\n' "$*" >> $SBX/log/cmds.log; }
log "persistent_vars_storage.sh $*"; if [ "$1" = READ ]; then v=$(eval echo \"\$STUB_PVS_$2\"); [ -n "$v" ] && { echo "$v"; exit 0; }; exit 1; fi; exit 0
