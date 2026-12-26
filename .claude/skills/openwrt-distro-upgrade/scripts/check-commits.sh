#!/bin/bash
# usage: check-commits.sh <repo> <rev range, e.g. origin/1.9.0-dev..HEAD>
#
# Lists the commits in the range whose message carries an attribution line:
# a co-author trailer, "Generated with", or an assistant's name. The project
# rule in the 25.12 upgrade was that no commit or PR carries one, and that a
# ported commit keeps its original author and loses its co-author trailers.
# A human co-author trailer on a cherry-picked upstream commit is therefore
# reported too: whether to keep it is the owner's decision, not a default.
#
# Also lists every commit that is not authored by the repo's configured user,
# so cherry-picks and ported patches can be checked to have kept their real
# author on purpose.
#
# Exit status: 0 no attribution line, 1 at least one, 2 the range is invalid
# or empty (nothing was checked).
set -u
repo=$1; range=$2
list=$(git -C "$repo" rev-list "$range" 2>/dev/null) || { echo "invalid range '$range' in $repo: nothing checked" >&2; exit 2; }
[ -n "$list" ] || { echo "range '$range' holds no commit: nothing checked" >&2; exit 2; }
me=$(git -C "$repo" config user.name)
bad=0
for c in $list; do
	if git -C "$repo" log -1 --format=%B "$c" | grep -qiE 'co-authored-by|generated with|claude|anthropic'; then
		echo "ATTRIBUTION: $(git -C "$repo" log -1 --format='%h %s' "$c" | cut -c1-100)"; bad=$((bad+1))
	fi
done
echo "commits checked: $(echo "$list" | wc -l); with attribution lines: $bad"
others=$(git -C "$repo" log --format='%h %an: %s' "$range" | grep -v " $me: " | cut -c1-110)
echo "commits by other authors (expected for cherry-picks and ported patches): $(echo -n "$others" | grep -c '')"
[ -n "$others" ] && echo "$others"
[ $bad -eq 0 ]
