# Auditor "luci": web UI
Sources: /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/src/luci19 (1.9's LuCI = Morse Micro LuCI, 23.05.5 based) vs /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/src/luci110 (OpenMANET/luci
25.12) with /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/src/upluci2512 (upstream 25.12) and mmluci24108 (Morse LuCI 24.10.8) as references; the
OpenMANET feed's luci/ dir in pk19 vs pk110 (luci-app-ekhwizards, -morseapwizard, -morseconfig,
-rangetest, luci-lib-morseui, luci-lib-vivagraphjs, luci-mod-home, luci-theme-morseargon,
luci-theme-openmanetargon); LuCI apps from the Morse feed (morse19/luci vs morse110/luci); and the /www,
/usr/share/luci, /usr/share/rpcd, /usr/lib/lua/luci, /usr/share/ucode/luci trees in the images.
Tasks:
1. What LuCI differs from upstream: diff luci110 vs upluci2512 (every file; classify each change: HaLow
   support / OpenMANET feature / fix) and luci19 vs its own base where you can determine it; then map
   every HaLow/OpenMANET change in luci19 to its place in luci110 (carried / adapted / missing).
2. Installed UI per image: list LuCI packages (manifest + package DB), menu entries
   (/usr/share/luci/menu.d/*.json and legacy lua controllers in 1.9), ACL files
   (/usr/share/rpcd/acl.d/*.json), rpcd plugins (/usr/libexec/rpcd/*, /usr/share/rpcd/ucode/*), views
   (/www/luci-static/resources/view/**). Every page reachable in 1.9 and not in 1.10 is a finding. Every
   page in 1.10 whose menu "depends" (acl, uci, fs) cannot be satisfied in the image is a finding.
3. For every view/JS file in the 1.10 images that is NOT identical to upstream 25.12's: syntax check
   (python3 -I /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/luci17/jscheck.py <file>), and check each rpc.declare / fs.exec / fs.read / uci
   load it performs against (a) an ACL that grants it for the logged-in admin, (b) the existence of the
   called ubus object+method / executable / file in the image. Report each failing call.
4. Runtime environment: 1.9's LuCI may rely on Lua (luci-base lua runtime, luci-compat, lua controllers,
   .htm templates) while 25.12 LuCI is ucode based. List every Lua controller/template/CBI model in
   the 1.9 images and state for each what replaces it in 1.10 (or that it is missing). Is luci-compat/
   luci-lua-runtime needed and installed? uhttpd config for LuCI (ucode vs cgi) in both.
5. HaLow in the standard wireless pages: frequency/channel/bandwidth display and editing for morse
   radios in Network > Wireless, status overview, channel analysis, associated stations: read the JS
   in luci110 (wireless.js, network.js, widgets, iwinfo consumers) and state what a morse radio gets.
   Compare with luci19. The wizards (ekh wizards, morse AP wizard), morseconfig, home page,
   range test: each form's uci writes vs options the 1.10 handler reads (coordinate by reading
   netifd-morse in pk110 yourself).
6. Themes: files, default theme selection (uci-defaults), assets present, login page.
7. Packages page / software management in the UI for apk (luci-app-package-manager vs opkg app),
   attended sysupgrade, firmware upgrade page (flash operations: keep settings, image check calls).
