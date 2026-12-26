#!/bin/sh
# host opkg (same commit 38eccbb1 as the 1.9 image) against a sandbox root; signature checks off (no usign helper on host)
exec /home/corey/omb19/staging_dir/host/bin/opkg --offline-root /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/pkgfeed/apktest/root19 --conf /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/pkgfeed/apktest/opkg19.conf "$@"
