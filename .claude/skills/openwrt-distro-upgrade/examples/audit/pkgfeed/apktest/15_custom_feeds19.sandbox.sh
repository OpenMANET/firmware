#!/bin/sh

# Load OpenWrt release information from /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/pkgfeed/apktest/cf19/etc/openwrt_release
# This function sources the release file and exports the distribution variables
# for use throughout the script.
load_openwrt_release() {
    local release_file="/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/pkgfeed/apktest/cf19/etc/openwrt_release"

    if [ -f "$release_file" ]; then
        # Source the release file to load variables
        . "$release_file"

        # Export variables for use in the script
        export DISTRIB_ID
        export DISTRIB_RELEASE
        export DISTRIB_REVISION
        export DISTRIB_TARGET
        export DISTRIB_ARCH
        export DISTRIB_DESCRIPTION
        export DISTRIB_TAINTS

        return 0
    else
        echo "Warning: $release_file not found" >&2
        return 1
    fi
}

# Configure custom feeds in /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/pkgfeed/apktest/cf19/etc/opkg/customfeeds.conf
# This function appends custom feed repositories using the distribution
# release and architecture information.
configure_custom_feeds() {
    local feeds_conf="/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/pkgfeed/apktest/cf19/etc/opkg/customfeeds.conf"
    local feed_base_url="https://openmanet.github.io/packages-repo/${DISTRIB_RELEASE}/packages/${DISTRIB_ARCH}"
    local target_feed_url="https://openmanet.github.io/packages-repo/${DISTRIB_RELEASE}/targets/${DISTRIB_TARGET}"

    # List of feed names to configure
    local feeds="openmanet"

    # Create or clear the custom feeds file
    > "$feeds_conf"

    # Add each feed to the configuration
    for feed in $feeds; do
        echo "src/gz $feed ${feed_base_url}/${feed}" >> "$feeds_conf"
    done

    # Add Feed for Target Specific Packages
    echo "src/gz target ${target_feed_url}/packages" >> "$feeds_conf"

    return 0
}

load_openwrt_release
configure_custom_feeds
