#!/bin/sh
# Builds a native uci CLI (25.12 source) into $W/testsb/bin/uci for routing/openmanet_mesh11sd/tests.
W=$(cd "$(dirname "$0")/.." && pwd); B=$W/srcs/ucib; rm -rf "${W:?}/srcs/ucib"; mkdir -p $B/libubox $B/uci $W/testsb/bin
zstd -dc "/home/corey/dl-25.12/libubox-2026.11.02~ff13b89e.tar.zst" | tar -x -C $B/libubox --strip-components=1
zstd -dc "/home/corey/dl-25.12/uci-2025.12.02~66127cd7.tar.zst" | tar -x -C $B/uci --strip-components=1
cd $B/uci && : > uci_config.h && gcc -Os -std=gnu99 -DUCI_PREFIX='"/usr"' -I. -I$B -o $W/testsb/bin/uci cli.c libuci.c file.c util.c delta.c parse.c blob.c $B/libubox/blob.c $B/libubox/blobmsg.c $B/libubox/avl.c $B/libubox/utils.c && echo "built $W/testsb/bin/uci"
