// stub of netifd.interface_get_bridge() with the semantics of netifd 2026.02.26 ucode.c:114-153
// nets: name -> { dev: null | { hotplug: bool, bridge: bool, ifname } }
let nets = {
	lan:    { dev: { hotplug: true,  bridge: true,  ifname: "br-lan", m2u: true } },
	ahwlan: { dev: { hotplug: true,  bridge: true,  ifname: "br-ahwlan" } },
	wan:    { dev: { hotplug: false, bridge: false, ifname: "eth1" } },
	bond:   { dev: { hotplug: true,  bridge: false, ifname: "bond0" } },
	nodev:  { dev: null },
};
let calls = 0;
let netifd = {
	interface_get_bridge: function(name, obj) {
		calls++;
		if (type(name) != "string") return null;
		let i = nets[name];
		if (!i) return null;
		if (!i.dev) return null;
		if (type(obj) != "object") obj = {};
		if (!i.dev.hotplug) return obj;
		if (!i.dev.bridge) return obj;
		obj.bridge = i.dev.ifname;
		obj["bridge-ifname"] = i.dev.ifname;
		if (i.dev.m2u) obj.multicast_to_unicast = true;
		return obj;
	}
};
// 24.10 wireless.c vif_config_add_bridge() (lines 145-187), as a model
function model2410(networks) {
	let dev = null;
	if (!networks) return {};
	for (let n in networks) {
		let i = nets[n];
		if (!i) continue;
		dev = i.dev;
		if (!dev) return {};
		if (!dev.hotplug) return {};
	}
	if (!dev) return {};
	if (!dev.bridge) return {};
	let o = { bridge: dev.ifname, "bridge-ifname": dev.ifname };
	if (dev.m2u) o.multicast_to_unicast = true;
	return o;
}
// stock 25.12 loop
function stock2512(networks) {
	let iface = {};
	for (let net in networks)
		if (netifd.interface_get_bridge(net, iface))
			break;
	return iface;
}
function wdev_add_bridge(networks, obj)
{
	let res;

	for (let net in networks) {
		let cur = netifd.interface_get_bridge(net);
		if (!cur)
			continue;
		if (!cur.bridge)
			return;
		res = cur;
	}

	if (!res)
		return;

	for (let k, v in res)
		obj[k] = v;
}
let cases = [ ["lan"], ["ahwlan"], ["missing"], ["wan"], ["nodev"], [], null,
	["lan", "ahwlan"], ["ahwlan", "lan"], ["missing", "lan"], ["lan", "missing"],
	["lan", "wan"], ["wan", "lan"], ["lan", "bond"], ["bond", "lan"], ["lan", "nodev"], ["nodev", "lan"],
	["lan", "ahwlan", "missing"], ["lan", "wan", "ahwlan"] ];
let bad = 0, differ_stock = 0;
for (let c in cases) {
	let o = {}; calls = 0;
	wdev_add_bridge(c, o);
	let n = calls;
	let m = model2410(c), s = stock2512(c);
	let same = sprintf("%J", o) == sprintf("%J", m);
	let sames = sprintf("%J", o) == sprintf("%J", s);
	if (!same) bad++;
	if (!sames) differ_stock++;
	printf("%-28s new=%-14s 24.10=%-14s stock25.12=%-14s %s%s calls=%d\n", sprintf("%J", c), o.bridge ?? "-", m.bridge ?? "-", s.bridge ?? "-", same ? "ok" : "DIFFERS-FROM-24.10", (length(c) == 1 && !sames) ? " SINGLE-NET-CHANGED" : "", n);
}
printf("cases=%d differ from the 24.10 model=%d, differ from stock 25.12=%d\n", length(cases), bad, differ_stock);
