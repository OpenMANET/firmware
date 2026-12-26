#!/bin/sh
# Runs the proposed 15_openmanet_custom_feeds under busybox ash against a
# temporary root. Usage: test_custom_feeds.sh <path to script>
set -u
script=$1
fail=0
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT

run() {
	sed -e "s|/etc/openwrt_release|$t/etc/openwrt_release|" \
	    -e "s|^feeds=/etc/|feeds=$t/etc/|" "$script" > "$t/s"
	busybox ash "$t/s"; echo "exit=$?"
}
check() { # name, expected file
	if cmp -s "$2" "$t/etc/apk/repositories.d/customfeeds.list"; then echo "PASS $1"
	else echo "FAIL $1"; diff "$2" "$t/etc/apk/repositories.d/customfeeds.list"; fail=1; fi
}
release() { # release arch target
	mkdir -p "$t/etc"
	printf "DISTRIB_ID='OpenMANET'\nDISTRIB_RELEASE='%s'\nDISTRIB_TARGET='%s'\nDISTRIB_ARCH='%s'\n" "$1" "$3" "$2" > "$t/etc/openwrt_release"
}

# 1. Fresh 1.10 install: the file is the one the apk package ships.
release 25.12 aarch64_cortex-a72 bcm27xx/bcm2711
mkdir -p "$t/etc/apk/repositories.d"
printf '# add your custom package feeds here\n#\n# http://www.example.com/path/to/files/packages.adb\n' > "$t/etc/apk/repositories.d/customfeeds.list"
run
cat > "$t/want1" <<'W'
# add your custom package feeds here
#
# http://www.example.com/path/to/files/packages.adb
https://openmanet.github.io/packages-repo/25.12/packages/aarch64_cortex-a72/openmanet/packages.adb
https://openmanet.github.io/packages-repo/25.12/targets/bcm27xx/bcm2711/packages/packages.adb
W
check "fresh install" "$t/want1"

# 2. Second run (no change expected).
run; check "idempotent" "$t/want1"

# 3. A user line is kept; an upgrade to a later release moves only our lines.
echo "https://example.org/my/packages.adb" >> "$t/etc/apk/repositories.d/customfeeds.list"
release 26.06 mipsel_24kc ramips/mt7621
run
cat > "$t/want3" <<'W'
# add your custom package feeds here
#
# http://www.example.com/path/to/files/packages.adb
https://example.org/my/packages.adb
https://openmanet.github.io/packages-repo/26.06/packages/mipsel_24kc/openmanet/packages.adb
https://openmanet.github.io/packages-repo/26.06/targets/ramips/mt7621/packages/packages.adb
W
check "user line kept, release moved" "$t/want3"

# 4. File missing (directory missing too).
rm -rf "$t/etc/apk"
release 25.12 aarch64_cortex-a53 imx/cortexa53
run
printf 'https://openmanet.github.io/packages-repo/25.12/packages/aarch64_cortex-a53/openmanet/packages.adb\nhttps://openmanet.github.io/packages-repo/25.12/targets/imx/cortexa53/packages/packages.adb\n' > "$t/want4"
check "file missing" "$t/want4"

exit $fail
