'use strict';
/* Model of netifd's interface table. Classes:
 *  M  no such interface            (ucode.c:126  vlist_find fails  -> NULL)
 *  N  interface without main dev   (ucode.c:129  !dev              -> NULL)
 *  P  device without hotplug_ops   (ucode.c:137                    -> obj, nothing added)
 *  H  device with hotplug_ops, not bridge capable after prepare (ucode.c:143 -> obj, nothing added)
 *  B1,B2,B3  bridges               (ucode.c:146-150                -> bridge, bridge-ifname)
 */
let prepared = [];
let netifd = {
	interface_get_bridge: function(net, obj) {
		let c = substr(net, 0, 1);
		if (c == 'M' || c == 'N')
			return null;
		obj ??= {};
		if (c == 'P')
			return obj;
		push(prepared, net);          /* hotplug_ops->prepare() is called here */
		if (c == 'H')
			return obj;
		obj.bridge = 'br-' + net;
		obj['bridge-ifname'] = 'br-' + net;
		return obj;
	}
};
/* ---- wdev_add_bridge() copied from HEAD wireless-device.uc ---- */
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
/* ---- stock 25.12 loop (wireless-device.uc of v25.12.7, wdev_config_init) ---- */
function stock_add_bridge(networks, iface)
{
	for (let net in networks)
		if (netifd.interface_get_bridge(net, iface))
			break;
}
/* ---- 24.10 netifd wireless.c vif_config_add_bridge(), transcribed line by line ---- */
function c2410_add_bridge(networks, obj)
{
	let dev = null;
	if (!networks)
		return;
	for (let net in networks) {
		let c = substr(net, 0, 1);
		if (c == 'M')           /* iface = vlist_find(); if (!iface) continue; */
			continue;
		if (c == 'N')           /* dev = iface->main_dev.dev; if (!dev) return; */
			return;
		dev = net;
		if (c == 'P')           /* if (!dev->hotplug_ops) return; */
			return;
	}
	if (!dev)
		return;
	push(prepared, dev);            /* dev->hotplug_ops->prepare(dev, &dev) */
	if (substr(dev, 0, 1) == 'H')   /* if (!dev || !dev->type->bridge_capability) return; */
		return;
	obj.bridge = 'br-' + dev;
	obj['bridge-ifname'] = 'br-' + dev;
}
function run(fn, list) {
	prepared = [];
	let obj = { name: 'x' };
	fn(list, obj);
	return { bridge: obj.bridge ?? '-', prepared: join(',', prepared) };
}
let classes = [ 'M', 'N', 'P', 'H', 'B1', 'B2', 'B3' ];
let lists = [ [] ];
let cur = [ [] ];
for (let n = 1; n <= 4; n++) {
	let next = [];
	for (let l in cur)
		for (let c in classes)
			push(next, [ ...l, c ]);
	push(lists, ...next);
	cur = next;
}
let total = 0, d24 = 0, dst = 0, dprep = 0;
let cat24 = {}, catst = {};
for (let l in [ null, ...lists ]) {
	total++;
	let h = run(wdev_add_bridge, l), s = run(stock_add_bridge, l), c = run(c2410_add_bridge, l);
	let key = l == null ? '(no network option)' : '[' + join(' ', l) + ']';
	if (h.bridge != c.bridge) {
		d24++;
		/* classify */
		let hasN = l && index(l, 'N') >= 0, hasH = l && index(l, 'H') >= 0;
		let k = (hasN ? 'N(no device) in list' : '') + (hasN && hasH ? ' + ' : '') + (hasH ? 'H(members, not bridge) in list' : '');
		cat24[k] ??= [];
		push(cat24[k], sprintf("%s head=%s 24.10=%s", key, h.bridge, c.bridge));
	} else if (h.prepared != c.prepared) {
		dprep++;
	}
	if (h.bridge != s.bridge) {
		dst++;
		let nb = length(filter(l ?? [], (x) => substr(x, 0, 1) == 'B'));
		let k = sprintf("%d bridge(s) in list", nb);
		catst[k] ??= [];
		push(catst[k], sprintf("%s head=%s stock=%s", key, h.bridge, s.bridge));
	}
}
printf("cases: %d\nHEAD vs 24.10: different bridge result in %d cases; same bridge but different set of prepare() calls in %d cases\n", total, d24, dprep);
for (let k, v in cat24)
	printf("  class '%s': %d cases, e.g. %s | %s | %s\n", k, length(v), v[0], v[1] ?? '', v[2] ?? '');
printf("HEAD vs stock 25.12: different bridge result in %d cases\n", dst);
for (let k, v in catst)
	printf("  class '%s': %d cases, e.g. %s | %s | %s\n", k, length(v), v[0], v[1] ?? '', v[2] ?? '');
/* single-network and no-network cases in full */
for (let l in [ null, [], ['M'], ['N'], ['P'], ['H'], ['B1'], ['B1','B2'], ['B2','B1'], ['B1','N'], ['N','B1'], ['M','B1'], ['B1','M'], ['B1','P'], ['P','B1'], ['H','B1'], ['B1','H'], ['B1','B2','B3'], ['B1','N','B2'] ]) {
	let h = run(wdev_add_bridge, l), s = run(stock_add_bridge, l), c = run(c2410_add_bridge, l);
	printf("%-22s 24.10: %-6s prep[%s]\tstock25.12: %-6s prep[%s]\tHEAD: %-6s prep[%s]\n", l == null ? '(null)' : '[' + join(' ', l) + ']', c.bridge, c.prepared, s.bridge, s.prepared, h.bridge, h.prepared);
}
