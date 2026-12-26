import { is_equal } from "./utils.uc";
// Version 5 (firmware 90559291). Does the hook fire in exactly the steps in which 24.10's wdev_check_network_enabled()
// changed vif->disabled?  The two functions under test are copied by gen.sh from the file under review
// (lines 358-369 and 440-501); everything else here is test scaffolding.
const MORSE_CANCEL_TIMEOUT = 10 * 1000;
const DEFAULT_RETRY = 3;
let nets = {};                       // name -> { autostart, ifindex } ; a missing key = network does not exist
let netifd = {
	interface_get_enabled: function(name) {      // N110/ucode.c:245-266
		if (type(name) != "string") return null;
		let n = nets[name];
		if (!n) return null;
		let v = { enabled: !!n.autostart };
		if (n.ifindex != null) v.ifindex = n.ifindex;
		return v;
	}
};
let sets = 0, remaining = 100000;
let timer = { remaining: () => remaining, set: (v) => { sets++; remaining = v; } };
let wdev_lanes = {};
