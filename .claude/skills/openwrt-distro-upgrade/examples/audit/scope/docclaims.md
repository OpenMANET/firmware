# Auditor "docclaims": test the migration document's claims against the sources
You are the only auditor who reads the migration document: /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/src/fw110/docs/openwrt-25.12-migration.md
(about 290 KB of markdown; read it in parts). It is the port's own account: plan, decisions,
progress rows, what was carried/dropped, test results. Treat every factual statement in it as a claim to
be tested against primary sources (see the common brief), not as a fact.
Tasks:
1. Extract the checkable claims, grouped: (a) "X was dropped because upstream has it" / "not functional"
   claims for patches and files; (b) "X was carried/ported" claims; (c) version and commit pins; (d)
   statements about how 24.10/25.12/apk/netifd/hostapd/LuCI behave; (e) build and test results (which
   boards built, what checks passed); (f) open items, deferred items, "needs hardware test" items;
   (g) the owner's decisions recorded in the doc and whether the source implements each one.
   The owner's most recent decisions (2026-12-22) are NOT yet in the doc: OF-A: no "@openwrt" tags on
   upstream feed lines (as in 1.9); IMG-1: keep Morse's 2.2.3 calibration (BCF) set; SC-1, F-k, F-l: keep
   25.12's behaviour; D-L3: keep Morse's newer EU/GB channel rules. List every place in the doc that
   these decisions make out of date (section, sentence) so the lead can update them.
2. Test the claims. Priority: every claim of kind (a) (owner rule: a patch may be dropped only if upstream
   includes it or it is not functional; anything Morse Micro needs must be ported), then (g), (b), (c),
   (d), (e). For (a): open the upstream 25.12 source and show the lines that contain the change, or show
   that they do not. For (e): find the build output/log that supports it; a claim with no artifact
   behind it is "UNSUPPORTED".
3. Report: table of claims tested with verdict TRUE / FALSE / PARTLY / UNSUPPORTED / OUTDATED and the
   evidence; full detail for every claim that is not TRUE. Also list internal contradictions in the doc,
   and items the plan promised (requirements at the top of the doc: keep every package and board
   customization, the custom repository configurations, every supported board working; update
   OpenMANET/packages where needed) that no later section shows as done.
4. Plan-versus-work check: list the plan's steps/requirements and for each the artifact that proves it
   (commit in fw110/pk110/luci110 exports, build output). Mark steps with no proof.
