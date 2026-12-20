#!/bin/bash
# Run openmanet_setup.sh's patch_feeds_packages on a scratch tree.
#
# Usage: test_setup_board_patches.sh [path/to/openmanet_setup.sh]
#
# Checks that a board's patches apply in order, including one that applies
# at an offset (no .orig file) and one on top of another; that setting up
# the same tree again gives the same files and leaves no .orig or .rej
# files; that setting it up for another board takes the first board's
# patches out; and that a patch that does not apply stops setup. Stray
# .orig and .rej files matter because packages such as wifi-scripts
# install whole directories into the image.

set -u
SETUP=${1:-$(dirname "$0")/../openmanet_setup.sh}
WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT
sed -n '/^patch_feeds_packages(){/,/^}/p' "$SETUP" > "$WORK/func.sh"
[ -s "$WORK/func.sh" ] || { echo "FAIL: patch_feeds_packages not found in $SETUP"; exit 1; }
printf '%s\n' 'set -ue -o pipefail' ". '$WORK/func.sh'" 'patch_feeds_packages "$1"' > "$WORK/run.sh"

fails=0
check() { if eval "$2"; then echo "ok: $1"; else echo "FAIL: $1"; fails=$((fails + 1)); fi; }
# run the function the way the script does: errexit on, from the tree top
run() { (cd "$WORK/tree" && bash "$WORK/run.sh" "${1:-b}" > "$WORK/out.txt" 2>&1); }
leftovers() { find "$WORK/tree" -name '*.orig' -o -name '*.rej'; }

mkdir -p "$WORK/tree/pkg" "$WORK/tree/patches/b" "$WORK/tree/patches/c"
printf '%s\n' a b c d e f g h > "$WORK/tree/pkg/list"
printf '%s\n' 1 2 3 4 5 6 7 8 9 > "$WORK/tree/pkg/digits"
cat > "$WORK/tree/patches/b/0001-list.patch" <<'EOF'
--- a/pkg/list
+++ b/pkg/list
@@ -3,6 +3,7 @@
 c
 d
 e
+e2
 f
 g
 h
EOF
# its line numbers are 2 lower than the file's, so it applies at an offset
cat > "$WORK/tree/patches/b/0002-digits.patch" <<'EOF'
--- a/pkg/digits
+++ b/pkg/digits
@@ -1,6 +1,7 @@
 3
 4
 5
+5a
 6
 7
 8
EOF
# changes the line 0001 adds, so it only applies on top of 0001
cat > "$WORK/tree/patches/b/0003-list-on-top.patch" <<'EOF'
--- a/pkg/list
+++ b/pkg/list
@@ -4,5 +4,5 @@
 d
 e
-e2
+e2 changed
 f
 g
EOF

run; rc=$?
check "first setup succeeds" '[ $rc -eq 0 ]'
check "all three patches applied" 'grep -qx "e2 changed" "$WORK/tree/pkg/list" && grep -qx 5a "$WORK/tree/pkg/digits"'
check "no .orig or .rej after the first setup" '[ -z "$(leftovers)" ]'

cp "$WORK/tree/pkg/list" "$WORK/list.1"; cp "$WORK/tree/pkg/digits" "$WORK/digits.1"
run; rc=$?
check "second setup of the same tree succeeds" '[ $rc -eq 0 ]'
check "second setup takes the three patches out and applies them again" '[ "$(grep -c "Taking out previously applied patch" "$WORK/out.txt")" -eq 3 ] && [ "$(grep -c "Patch applied successfully" "$WORK/out.txt")" -eq 3 ]'
check "second setup gives the same files" 'cmp -s "$WORK/list.1" "$WORK/tree/pkg/list" && cmp -s "$WORK/digits.1" "$WORK/tree/pkg/digits"'
check "no .orig or .rej after the second setup" '[ -z "$(leftovers)" ]'

# board c changes the line that b's 0001 adds its line after, so it only
# applies once b's patches are out
cat > "$WORK/tree/patches/c/0001-list-c.patch" <<'EOF'
--- a/pkg/list
+++ b/pkg/list
@@ -2,7 +2,7 @@
 b
 c
 d
-e
+e for c
 f
 g
 h
EOF
run c; rc=$?
check "setting the tree up for board c succeeds" '[ $rc -eq 0 ]'
check "board c's setup takes board b's three patches out" '[ "$(grep -c "Taking out previously applied patch" "$WORK/out.txt")" -eq 3 ]'
check "the tree has board c's change and none of board b's" 'grep -qx "e for c" "$WORK/tree/pkg/list" && ! grep -q e2 "$WORK/tree/pkg/list" && ! grep -qx 5a "$WORK/tree/pkg/digits"'
check "no .orig or .rej after switching boards" '[ -z "$(leftovers)" ]'
run b; rc=$?
check "setting it up for board b again succeeds" '[ $rc -eq 0 ] && cmp -s "$WORK/list.1" "$WORK/tree/pkg/list" && cmp -s "$WORK/digits.1" "$WORK/tree/pkg/digits"'

cat > "$WORK/tree/patches/b/0004-broken.patch" <<'EOF'
--- a/pkg/list
+++ b/pkg/list
@@ -1,3 +1,3 @@
 x
-y
+z
 w
EOF
run; rc=$?
check "a patch that does not apply stops setup" '[ $rc -ne 0 ]'
check "the failure names the patch" 'grep -q "Patch failed: patches/b/0004-broken.patch" "$WORK/out.txt"'

[ $fails -eq 0 ] && echo "all passed" || echo "$fails failed"
[ $fails -eq 0 ]
