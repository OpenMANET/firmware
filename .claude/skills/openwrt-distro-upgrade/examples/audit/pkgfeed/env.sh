S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
A=$S/a32
W=$A/pkgfeed
P19=$A/src/pk19
P110=$A/src/pk110
I19=$A/img/19
I110=$A/img/110-build31
B19=$S/b19/out
B110=$S/build31/out
BOARDS="ekh-bcm2711 ekh-bcm2710 venice raven ht-hd01-v2 halowlink2"
mf19() { ls $B19/$1/bin/targets/*/openmanet-*.manifest; }
mf110() { ls $B110/$1/bin/targets/*/openmanet-*.manifest; }
HB=$S/step20/tree/staging_dir/host/bin
sp() { sed -e "s|$S/step20/tree|\$T110|g" -e "s|/home/corey/omb19|\$T19|g" -e "s|$S|\$S|g"; }
# extract the build-log section of one package dir: logsec <log> <dir-suffix e.g. feeds/openmanet/routing/batman-adv>
logsec() { awk -v d="$2'" 'index($0,"Entering directory") && index($0,d){p=1} p{print} index($0,"Leaving directory") && index($0,d){p=0}' "$1"; }
