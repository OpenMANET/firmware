#!/bin/sh
# Point apk at the OpenMANET package repository.
#
# The lines go into customfeeds.list because that is the file LuCI's
# Software page shows and edits. Only lines for the OpenMANET repository are
# rewritten, so a user's own lines stay. This runs on first boot and again on
# the first boot after every sysupgrade, which moves the lines to the new
# release's repository.

. /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/pkgfeed/apktest/cf/etc/openwrt_release

repo="https://openmanet.github.io/packages-repo"
feeds=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/pkgfeed/apktest/cf/etc/apk/repositories.d/customfeeds.list

mkdir -p "${feeds%/*}"
{
	[ -f "$feeds" ] && grep -v -F "${repo}/" "$feeds"
	echo "${repo}/${DISTRIB_RELEASE}/packages/${DISTRIB_ARCH}/openmanet/packages.adb"
	echo "${repo}/${DISTRIB_RELEASE}/targets/${DISTRIB_TARGET}/packages/packages.adb"
} > "${feeds}.new" && mv "${feeds}.new" "$feeds"

exit 0
