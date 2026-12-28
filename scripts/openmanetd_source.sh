#!/bin/bash

set -euo pipefail

repo=$(mktemp -d)
trap 'rm -rf -- "$repo"' EXIT

git -C "$repo" init --quiet
git -C "$repo" fetch --quiet --depth=1 --no-tags \
    https://github.com/OpenMANET/openmanetd.git refs/heads/main
commit_info=$(git -C "$repo" show --no-patch --format='%H %ct' FETCH_HEAD)
read -r commit timestamp <<< "$commit_info"

# Include the UTC time so multiple commits on a day get ordered APK versions.
date=$(date -u -d "@$timestamp" '+%Y-%m-%d-%H-%M-%S')
printf '%s %s\n' "$commit" "$date"
