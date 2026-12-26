# Auditor "buildsys": board definitions, patch sets, build scripts, CI, feeds, package selection
Path list: /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/lists/paths-buildsys.tsv (257 rows). Path accounting: for EVERY line of your path list give one row: path | what it is | where it is in the other version | verdict. For a 1.9 change (file added or modified by OpenMANET or by Morse fork) the verdict is one of: CARRIED-SAME (same change present in fw110; show how you compared), CARRIED-ADAPTED (present but rewritten: compare the behaviour and say what differs), UPSTREAM-HAS-IT (25.12 already contains the change: cite file and line in up2512 or the upstream commit), DROPPED (not in 1.10 and not upstream: this is a finding unless you prove the code is not functional/not used by the six boards), NOT-USED (belongs to a target/package that none of the six boards builds: prove it from the board configs). For a 1.10 change: NEEDED-FOR (which 1.9 behaviour it preserves), NEW (not in 1.9: is it justified?), or WRONG. The owner rule is: a patch may be dropped only if upstream already includes it or it is not functional; anything Morse Micro needs must be ported.
Tasks:
1. boards/: for each of the six boards compare every file of fw19/boards/<board> with fw110/boards/<board>
   (config fragments, files overlays, patches lists). Then compare the RESOLVED configs
   (/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/b19/out/<board>/config vs /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/build31/out/<board>/config): every CONFIG_PACKAGE_* that 1.9 had =y and
   1.10 lacks (and reverse) must be explained: renamed (prove with the package Makefiles/PROVIDES),
   merged, replaced, intentionally added, or LOST. Do the same for non-package options that affect
   the image (TARGET_*, ROOTFS, IMAGE sizes, BUSYBOX_*, KERNEL_* build options, feature flags).
2. Installed package sets: compare the package manifests in bin/ of both outputs for each image
   (1.9: *.manifest with opkg names; 1.10: *.manifest/apk). Map names; report every package present in
   1.9 and absent in 1.10 with the reason, and version regressions (1.10 older than 1.9).
3. patches/: the patch directory that scripts/openmanet_setup.sh applies to the tree and to feeds. For
   every patch in fw19/patches say where it is in fw110/patches (same / adapted / dropped + proof that
   upstream has it or that it is not functional). For every fw110 patch: apply-check it against the
   pinned source it targets (use the exports; patch --dry-run -p1 in a copy) and confirm in
   /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/build31/out/<board>/setup.log and patch-warnings.txt that it applied without fuzz/rejects on every
   board. Check that no patch is silently skipped (read the script's logic for how failures are handled).
4. scripts/: read openmanet_setup.sh and every other script in both versions; list behaviour differences
   (board list, options, feed handling, patch handling, key handling, version stamping).
5. feeds.conf.default and feed pins: confirm each pinned commit exists in the matching export
   (/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/src/SOURCES.txt) and in feed-state.txt of every board build; list packages that both the
   OpenMANET feed and another feed provide and prove which one the build really used (build.log,
   feeds index, package versions in the manifest).
6. .github/: workflows in fw19 vs fw110 (and pk19/.github vs pk110/.github): triggers, matrix (all six
   boards and all nine images?), artifact names, release steps, signing (usign/opkg in 1.9 vs apk keys in
   1.10: only paths and steps, never key material), package repository publishing paths
   (URL layout that the image's /etc/apk/repositories.d/*.list and 1.9's /etc/opkg/*.conf expect).
   A python checker exists at /home/corey/openmanet-1.10-artifacts/r12/tests/check-workflows.py: you may
   read it but must judge the workflows yourself.
7. Reproducibility of what was audited: prove from version.buildinfo / feeds.buildinfo / config.buildinfo
   in the 1.10 bin folders and feed-state.txt that the nine 1.10 images were built from firmware 2ff40b0b
   and packages 1028454 with the pinned feeds, and that no uncommitted change was in the trees
   (tree-before.txt, tree-after-setup.txt, patch-leftovers-*.txt).
