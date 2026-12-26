#!/bin/bash
# sbx-clone.sh <new-name> [patch-file-list...]
# Copy the 1.10 sandbox sbx/110 to sbx/<new-name> (all embedded paths and links re-pointed to the copy), then apply
# source changes as EDITS of the path-rewritten copies: each further argument is "<old-source>:<new-source>:<path below root>";
# the diff old->new is applied with patch(1) to the copy's file. Use with SBX_NAME=<new-name> scripts/run-scenario.sh 110 ...
. "$(dirname "$0")/../env.sh"
set -e
N=$1; shift
cd $W
[ -n "$N" ] && [ "$N" != 110 ] && [ "$N" != 19 ] || { echo "bad name"; exit 1; }
rm -rf "${W:?}/sbx/${N:?}"
cp -a sbx/110 sbx/$N
grep -rIl "$W/sbx/110" sbx/$N | while read f; do [ -L "$f" ] && continue; sed -i -E "s#($W/sbx/110)([^0-9a-zA-Z]|\$)#\1__CLONE__\2#g; s#/sbx/110__CLONE__#/sbx/$N#g" "$f"; done
find sbx/$N -type l | while read l; do t=$(readlink "$l"); case "$t" in "$W/sbx/110/"*) ln -sfn "$W/sbx/$N/${t#$W/sbx/110/}" "$l";; esac; done
left=$(grep -rIl "$W/sbx/110\([^0-9a-zA-Z]\|\$\)" sbx/$N | wc -l); echo "files still naming sbx/110: $left"
for spec in "$@"; do
  IFS=: read old new rel <<< "$spec"
  t=sbx/$N/root/$rel
  diff -u "$old" "$new" > tmp/sbx-$N.$(basename $rel).diff || true
  patch -s "$t" < tmp/sbx-$N.$(basename $rel).diff && rm -f "$t.orig" && echo "patched $rel ($(grep -c '^[-+][^-+]' tmp/sbx-$N.$(basename $rel).diff) changed lines)"
done
