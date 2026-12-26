S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
A=$S/a32
W=$A/morse-user
SRC=$A/src
I19=$A/img/19
I110=$A/img/110-build31
B19=$S/b19/out
B110=$S/build31/out
T110=$S/step20/tree
UCODE=$T110/staging_dir/hostpkg/bin/ucode
HUCI=$S/hostuci/b-uci/uci
JSHN=$S/hostuci/b-ubox/jshn
IMGS="rpi3-mm6108-sdio rpi3-mm6108-spi rpi4-mm6108-sdio rpi4-mm6108-spi rpi4-mm8108-usb raven-mm8108-usb venice-mm8108-usb halowlink2-mm8108 heltec_ht-hd01-v2-mm6108"
unset -f grep find rg 2>/dev/null; true
