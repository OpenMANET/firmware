// ---- model of 24.10 (N19/wireless.c:340-364, 1596-1633), per vif: disabled, network_ifindex
function check19(list) {
	let enabled = -1, ifindex = -1;
	for (let name in list) {
		let n = nets[name];
		if (!n) continue;
		if (n.autostart) enabled = 1; else if (enabled != 1) enabled = 0;
		if (n.ifindex == null) continue;
		ifindex = n.ifindex;
	}
	return [ enabled, ifindex ];
}
function step19(st, data, up) {      // returns [ disabled changed, config_update ]
	let dis_changed = false, update = false;
	for (let vif in data.vif) {
		let s = st[vif.name] ??= { disabled: false, ifindex: 0, vlan: {} };   // calloc
		let r = check19(vif.config.network);
		for (let vlan in vif.vlan) {
			let vs = s.vlan[vlan.name] ??= { ifindex: 0 };
			let vr = check19(vlan.config.network);
			if (!up || vs.ifindex == vr[1]) continue;
			vs.ifindex = vr[1]; update = true;
		}
		let nd = !r[0];
		if (s.disabled == nd && (!up || s.ifindex == r[1])) continue;
		if (s.disabled != nd) dis_changed = true;
		s.disabled = nd; s.ifindex = r[1]; update = true;
	}
	return [ dis_changed, update ];
}
// ---- driver
let seed = 12345;
function rnd(n) { seed = (seed * 1103515245 + 12345) % 2147483648; return int(seed / 65536) % n; }
const NETS = [ "a", "b", "c", "d" ];
function mkdata(collide) {
	let vifs = [];
	let nv = 1 + rnd(3);
	for (let i = 0; i < nv; i++) {
		let net = [];
		for (let k = rnd(4); k > 0; k--) push(net, NETS[rnd(4)]);
		let vlan = [];
		for (let k = rnd(3); k > 0; k--) {
			let vn = [];
			for (let j = rnd(3); j > 0; j--) push(vn, NETS[rnd(4)]);
			push(vlan, { name: collide ? "vif" + rnd(nv) : "vlan" + i + "_" + k, config: { network: vn } });
		}
		let cfg = {};
		if (rnd(8)) cfg.network = net;        // sometimes no network option at all
		push(vifs, { name: "vif" + i, config: cfg, vlan });
	}
	return { name: "radio1", config: { type: "morse" }, vif: vifs };
}
function run(collide, label, lane) {
	let steps = 0, fired = 0, dis19 = 0, mismatch = 0, vlanonly = 0, firstcall_fire = 0, upd_mismatch = 0;
	let resets = 0, reset_mismatch = 0, touched_without_flip = 0, upd_only = 0, upd_only_not_up = 0, firstcall_reset = 0, hook_true = 0;
	for (let trial = 0; trial < 3000; trial++) {
		nets = {};
		for (let n in NETS) if (rnd(4)) nets[n] = { autostart: !!rnd(2), ifindex: rnd(3) ? 10 + rnd(3) : null };
		let data = mkdata(collide);
		let wdev = { name: "radio1", data, lane, disabled_vifs: {}, ifindex_cache: {}, config_change: false };   // no retry key yet, as in new()
		wdev_lanes = {}; wdev_lanes[lane] = { wdev, op: "setup", timeout: timer };
		let st = {};
		for (let s = 0; s < 40; s++) {
			if (s > 0) {                        // one random change per step (step 0 = first call, as from new())
				let n = NETS[rnd(4)];
				switch (rnd(5)) {
				case 0: if (nets[n]) nets[n].autostart = !nets[n].autostart; break;   // ifdown / ifup
				case 1: if (nets[n]) nets[n].ifindex = rnd(3) ? 10 + rnd(3) : null; break;
				case 2: if (nets[n]) delete nets[n]; else nets[n] = { autostart: !!rnd(2), ifindex: null }; break;
				case 3: break;                                                            // nothing changed
				case 4: if (nets[n]) nets[n].autostart = !!rnd(2); break;
				}
			}
			let up = !!rnd(2);
			sets = 0; remaining = 100000; wdev.config_change = false;
			if (s > 0) {                        // any counter and "given up" state before the call
				wdev.retry = rnd(4);
				if (rnd(2)) wdev.retry_setup_failed = true; else delete wdev.retry_setup_failed;
			}
			let retry0 = wdev.retry, failed0 = wdev.retry_setup_failed;
			let cc = wdev_update_disabled_vifs(wdev);
			let r = step19(st, data, up);
			steps++;
			let is_reset = (wdev.retry === DEFAULT_RETRY && !("retry_setup_failed" in wdev));
			let untouched = (wdev.retry === retry0 && wdev.retry_setup_failed === failed0);
			if (r[0]) { resets++; if (!is_reset) reset_mismatch++; if (s == 0) firstcall_reset++; }
			else if (!untouched) touched_without_flip++;
			if (r[1] && !r[0]) { upd_only++; if (!up) upd_only_not_up++; }
			if (sets) fired++;
			if (r[0]) dis19++;
			if (!!sets != r[0]) { mismatch++; if (mismatch <= 3 && lane != "") printf("  (%s) example: trial %d step %d: timer set=%d, 24.10 disabled changed=%s\n", label, trial, s, sets, r[0]); }
			if (s == 0 && sets) firstcall_fire++;
			if (cc && !sets && !r[1]) vlanonly++;
		}
	}
	if (lane == "")
		printf("%s: steps %d; hurry timer set in %d (must be 0: no 10 s rule in the shared lane); 24.10 changed a vif's disabled flag in %d\n", label, steps, fired, dis19);
	else
		printf("%s: steps %d; hurry timer set in %d; 24.10 changed a vif's disabled flag in %d; steps where the two differ: %d; first calls in which it fired: %d; steps with config_change on v5 but no config_update on 24.10 and no hook: %d\n",
			label, steps, fired, dis19, mismatch, firstcall_fire, vlanonly);
	printf("%s: reset: 24.10 changed a vif's disabled flag in %d steps, of these v5 did NOT leave retry=3 and no failed flag in %d; steps without such a change in which v5 touched retry or the failed flag: %d; first calls with a reset: %d; steps where 24.10 reloads without a disabled change (ifindex): %d, of these with the radio not up: %d\n",
		label, resets, reset_mismatch, touched_without_flip, firstcall_reset, upd_only, upd_only_not_up);
}
run(false, "Morse lane, unique names", "radio1");
run(false, "shared lane (radio that is not Morse), unique names", "");
run(true, "Morse lane, a VLAN named like an interface", "radio1");
// ---- wdev_setup_hurry only shortens, and only for a setup run of this radio in its own lane
function hurry_case(label, wdev, lane_entry, rem) {
	sets = 0; remaining = rem;
	wdev_lanes = {}; if (lane_entry) wdev_lanes[wdev.lane] = lane_entry;
	wdev_setup_hurry(wdev);
	printf("hurry %-58s -> set() calls %d, remaining %d\n", label, sets, remaining);
}
let w = { name: "radio1", lane: "radio1" }, other = { name: "radio1", lane: "radio1" }, shared = { name: "radio0", lane: "" };
hurry_case("setup run of this radio, 100 s left", w, { wdev: w, op: "setup", timeout: timer }, 100000);
hurry_case("setup run of this radio, 7 s left", w, { wdev: w, op: "setup", timeout: timer }, 7000);
hurry_case("setup run of this radio, exactly 10 s left", w, { wdev: w, op: "setup", timeout: timer }, 10000);
hurry_case("timer not pending (remaining -1)", w, { wdev: w, op: "setup", timeout: timer }, -1);
hurry_case("teardown run of this radio", w, { wdev: w, op: "teardown", timeout: timer }, 100000);
hurry_case("lane holds a run of another object with the same name", w, { wdev: other, op: "setup", timeout: timer }, 100000);
hurry_case("lane empty (first call from new())", w, null, 100000);
hurry_case("run without timer (process could not start)", w, { wdev: w, op: "setup" }, 100000);
hurry_case("radio in the shared lane", shared, { wdev: shared, op: "setup", timeout: timer }, 100000);
