'use strict';
import * as ubus from "ubus";
import * as uloop from "uloop";
import { is_equal } from "./utils.uc";
import { access, lsdir } from "fs";

const wds_sta_re = /^(.+)\.sta[0-9]+$/;

const NOTIFY_CMD_UP = 0;
const NOTIFY_CMD_SET_DATA = 1;
const NOTIFY_CMD_PROCESS_ADD = 2;
const NOTIFY_CMD_SET_RETRY = 4;

const DEFAULT_RETRY = 3;
const DEFAULT_SCRIPT_TIMEOUT = 30 * 1000;
/*
 * OpenMANET: netifd on OpenWrt 24.10 put no time limit on a handler run.
 * The Morse handler can reload the kernel module (firmware download and a
 * fixed 5 s wait) before it creates the interfaces, and a run stopped at
 * 30 s is torn down and started again. Its runs get a longer limit; a
 * limit stays, so that a run that hangs is ended and tried again.
 */
const MORSE_SCRIPT_TIMEOUT = 120 * 1000;
/*
 * OpenMANET: netifd on OpenWrt 24.10 ended a setup script 10 s after the
 * radio was taken down or its config was changed, if the script was still
 * running then (wireless_device_setup_cancel()). The same holds for a Morse
 * radio here, so that such a request doesn't wait for the long limit above.
 */
const MORSE_CANCEL_TIMEOUT = 10 * 1000;

/*
 * OpenMANET: netifd on OpenWrt 24.10 ran the handlers of all radios side by
 * side. Here they run one at a time, so that every other radio waits while
 * the Morse handler runs. A Morse radio therefore gets a lane of its own
 * (named after the radio); all other radios share lane "" and run one at a
 * time, as in stock 25.12. A radio's lane is set when the radio is created
 * (wdev.lane), like its script. wdev_lanes holds the run in progress per
 * lane.
 */
let wdev_lanes = {};
let wdev_handler = {};
let handler_timer;

function wireless_config_done()
{
	ubus.call({
		object: "wpa_supplicant",
		method: "mld_start",
		return: "ignore",
		data: { },
	});

	ubus.call({
		object: "service",
		method: "event",
		return: "ignore",
		data: {
			type: "netifd.wireless.done",
			data: {},
		},
	});
}

function delete_wdev(name)
{
	delete netifd.wireless.devices[name];
	gc();
}

function handle_link(dev, data, up)
{
	let config = data.config;
	let bridge_isolate;
	let ap = false;
	if (dev == data.ifname)
		ap = data.type == "vlan" ||
		     (data.type == "vif" && config.mode == "ap");

	let dev_data = {
		external: 2,
		check_vlan: false,
		isolate: !!config.bridge_isolate,
		wireless: true,
		wireless_ap: ap,
	};

	if (ap && config.multicast_to_unicast != null)
		dev_data.multicast_to_unicast = config.multicast_to_unicast ? 1 : 0;

	if (data.type == "vif" && ap) {
		dev_data.wireless_proxyarp = !!config.proxy_arp;
		dev_data.wireless_isolate = !!config.isolate;
	}

	if (up)
		netifd.device_set(dev, dev_data);

	for (let net in config.network)
		netifd.interface_handle_link({
			name: net,
			ifname: dev,
			vlan: config.network_vlan,
			link_ext: true,
			up,
		});
}

function handle_wds_sta_links(data, netdevs)
{
	if (data.type != "vif" && data.type != "vlan")
		return;

	for (let dev in netdevs) {
		let m = match(dev, wds_sta_re);
		if (m && m[1] == data.ifname)
			handle_link(dev, data, true);
	}
}

/*
 * OpenMANET: name the bridge as netifd on OpenWrt 24.10 did
 * (vif_config_add_bridge()). OpenMANET's netifd has that function as
 * interface_list_get_bridge(): with several networks the last one counts,
 * only its bridge is prepared, and there is no bridge if one of them has
 * no device or a device that takes no members. With one network the
 * result is stock 25.12's. A netifd without that call gets stock 25.12's
 * loop, which stops at the first network that exists.
 */
function wdev_add_bridge(networks, obj)
{
	if (netifd.interface_list_get_bridge) {
		netifd.interface_list_get_bridge(networks, obj);
		return;
	}

	for (let net in networks)
		if (netifd.interface_get_bridge(net, obj))
			break;
}

function wdev_config_init(wdev)
{
	let data = wdev.data;
	let config = data.config;
	let interfaces = {};

	let vif_idx = 0;
	for (let vif in data.vif) {
		let vlan_idx = 0, sta_idx = 0;
		let vlans = {}, stas = {};

		if (wdev.disabled_vifs[vif.name])
			continue;
		for (let vlan in vif.vlan) {
			let vlan_name = sprintf("%02d", ++vlan_idx);
			let cur_vlan = vlans[vlan_name] = {
				name: vlan.name,
				config: vlan.config,
			};

			if (wdev.disabled_vifs[vif.name])
				continue;
			wdev_add_bridge(vlan.config.network, cur_vlan);
		}

		for (let sta in vif.sta) {
			let sta_name = sprintf("%02d", ++sta_idx);
			stas[sta_name] = {
				name: sta.name,
				config: sta.config,
			};
		}

		let vif_name = sprintf("%02d", ++vif_idx);
		let iface = interfaces[vif_name] = {
			name: vif.name,
			config: vif.config,
			vlans, stas,
		};

		wdev_add_bridge(vif.config.network, iface);
	}

	wdev.handler_config = {
		config,
		interfaces,
	};

	let prev = wdev.handler_data;
	wdev.handler_data = {};

	if (prev && prev[wdev.name])
		wdev.handler_data[wdev.name] = prev[wdev.name];
}

/*
 * OpenMANET: apply a changed config as netifd on OpenWrt 24.10 did
 * (wdev_set_config_state()). A device that is up is set up again in place
 * only if it is not disabled and allows it (reconf, default on). Otherwise
 * it is torn down first with its previous config, and wdev_teardown_cb()
 * sets it up with the new one; a disabled device is not set up.
 * netifd-morse sets reconf=0 on every Morse radio.
 */
function wdev_apply_config(wdev)
{
	let config = wdev.data.config;

	if (wdev.state == "up" && (config.disabled || config.reconf === false)) {
		wdev.teardown();
		return;
	}

	wdev_config_init(wdev);
	wdev.setup();
}

function wdev_setup_cb(wdev)
{
	if (wdev.state != "setup") {
		if (wdev.state == "up" && wdev.config_change)
			wdev_apply_config(wdev);
		return;
	}

	if (wdev.retry > 0)
		wdev.retry--;
	else
		wdev.retry_setup_failed = true;

	wdev.teardown();
}

function wdev_teardown_cb(wdev)
{
	for (let section, data in wdev.handler_data) {
		if (data.ifname)
			handle_link(data.ifname, data, false);
	}

	wdev.handler_data = {};
	wdev.state = "down";

	if (wdev.delete) {
		delete_wdev(wdev.data.name);
		return;
	}

	if (wdev.config_change)
		wdev_config_init(wdev);

	wdev.setup();
}

function run_handler_cb(lane, wdev, cb)
{
	let cur = wdev_lanes[lane];
	if (!cur || wdev != cur.wdev)
		return;

	wdev.dbg("complete " + cur.op);
	if (cur.timeout)
		cur.timeout.cancel();
	delete wdev_lanes[lane];
	handler_timer.set(1);
	cb(wdev);
}

function run_handler_timeout(lane, wdev, cb)
{
	wdev_lanes[lane].task.cancel();
	run_handler_cb(lane, wdev, cb);
}

function handler_sort_fn(a, b)
{
	return wdev_handler[a].time - wdev_handler[b].time
}

function __run_next_handler_name()
{
	let names = [];

	/* a Morse radio's queued run starts as soon as its own lane is free */
	for (let name, cur in wdev_handler) {
		if (cur.wdev.lane == "")
			push(names, name);
		else if (!wdev_lanes[cur.wdev.lane])
			return name;
	}

	/* the other radios: stock 25.12's choice among them */
	if (!wdev_lanes[""])
		return sort(names, handler_sort_fn)[0];
}

function __run_next_handler()
{
	let name = __run_next_handler_name();
	if (!name)
		return false;

	let cur = wdev_handler[name];
	delete wdev_handler[name];

	let wdev = cur.wdev;
	let op = cur.op;
	let cb = cur.cb;
	let lane = wdev.lane;

	wdev_lanes[lane] = cur;

	wdev.dbg("run " + op);
	wdev.handler_config.data = wdev.handler_data[wdev.name] ?? {};
	cur.task = netifd.process({
		cb: () => run_handler_cb(lane, wdev, cb),
		dir: netifd.wireless.path,
		argv: [ './' + wdev.script, wdev.data.config.type, op, wdev.name, "" + wdev.handler_config ],
		log_prefix: wdev.name,
	});

	if (!cur.task) {
		run_handler_cb(lane, wdev, cb);
		return true;
	}

	let timeout = DEFAULT_SCRIPT_TIMEOUT;
	if (lane != "")
		timeout = MORSE_SCRIPT_TIMEOUT;

	cur.timeout = uloop.timer(timeout,
		() => run_handler_timeout(lane, wdev, cb)
	);

	return true;
}

function run_next_handler()
{
	while (__run_next_handler())
		;

	if (!length(wdev_lanes) && !length(wdev_handler))
		wireless_config_done();
}

function run_handler(wdev, op, cb)
{
	wdev.dbg("queue " + op);
	wdev_handler[wdev.name] = {
		op, wdev, cb,
		time: time()
	};

	run_next_handler();
}

function wdev_setup_hurry(wdev)
{
	if (wdev.lane == "")
		return;

	let cur = wdev_lanes[wdev.lane];
	if (!cur || cur.wdev != wdev || cur.op != "setup" || !cur.timeout)
		return;

	if (cur.timeout.remaining() > MORSE_CANCEL_TIMEOUT)
		cur.timeout.set(MORSE_CANCEL_TIMEOUT);
}

function wdev_proc_reset(wdev)
{
	if (wdev.proc_timer) {
		wdev.proc_timer.cancel();
		delete wdev.proc_timer;
	}

	wdev.procs = [];
}

function __wdev_proc_check(wdev, proc)
{
	if (netifd.process_check(proc.pid, proc.exe))
		return;

	wdev.dbg(`process ${proc.exe}(${proc.pid}) no longer active`);
	wdev.teardown();
	return true;
}

function wdev_proc_check(wdev)
{
	for (let proc in wdev.procs)
		if (__wdev_proc_check(wdev, proc))
			break;
}

function wdev_proc_add(wdev, data)
{
	if (!data.pid || !data.exe)
		return;

	push(wdev.procs, data);

	if (!wdev.proc_timer)
		wdev.proc_timer = uloop.interval(1000, () => wdev_proc_check(wdev));
}


function setup()
{
	if (this.state != "up" && this.state != "down")
		return;

	this.dbg("setup, state=" + this.state);
	/* OpenMANET: as on 24.10, a disabled device is not set up */
	if (!this.autostart || this.retry_setup_failed || this.data.config.disabled)
		return;

	wdev_proc_reset(this);
	delete this.config_change;
	this.state = "setup";
	run_handler(this, "setup", wdev_setup_cb);
}

function teardown()
{
	delete this.cancel_setup;

	this.dbg("teardown, state=" + this.state);
	if (this.state == "teardown" || this.state == "down")
		return;

	wdev_setup_hurry(this);
	wdev_proc_reset(this);
	this.state = "teardown";
	run_handler(this, "teardown", wdev_teardown_cb);
}

function wdev_update_disabled_vifs(wdev)
{
	let cache = wdev.ifindex_cache;
	let prev_disabled = wdev.disabled_vifs;
	let disabled = wdev.disabled_vifs = {};
	let changed;

	let vifs = [];
	for (let vif in wdev.data.vif)
		push(vifs, vif, ...vif.vlan);

	for (let vif in vifs) {
		let enabled, ifindex;

		for (let net in vif.config.network) {
			let state = netifd.interface_get_enabled(net);
			if (!state)
				continue;

			if (state.enabled)
				enabled = true;
			else if (enabled == null)
				enabled = false;
			if (state.ifindex)
				ifindex = state.ifindex;
		}

		let name = vif.name;
		if (enabled == false)
			disabled[name] = true;
		else if (ifindex != cache[name])
			changed = true;

		if (ifindex)
			cache[name] = ifindex;
		else
			delete cache[name];
	}

	if (changed || !is_equal(prev_disabled, disabled))
		wdev.config_change = true;

	/*
	 * OpenMANET: on 24.10 a setup script that was still running was also
	 * ended 10 s after one of the radio's interfaces was switched off or
	 * on with its network (ifdown, ifup): wdev_check_network_enabled().
	 * As for every reload there, the radio also got its setup attempts
	 * back, and a radio that had been given up was set up again
	 * (wdev_handle_config_change()).
	 */
	for (let vif in wdev.data.vif) {
		if (!prev_disabled[vif.name] == !disabled[vif.name])
			continue;

		wdev.retry = DEFAULT_RETRY;
		delete wdev.retry_setup_failed;
		wdev_setup_hurry(wdev);
		break;
	}

	return wdev.config_change;
}

function wdev_reset(wdev)
{
	wdev.retry = DEFAULT_RETRY;
	delete wdev.retry_setup_failed;
}

function update(data)
{
	if (is_equal(this.data, data))
		return;

	if (data) {
		this.data = data;
		this.ifindex_cache = {};
		delete this.retry_setup_failed;
		delete this.delete;
		wdev_setup_hurry(this);
	}

	wdev_reset(this);
	this.config_change = true;
}

function start()
{
	if (this.delete)
		return;

	this.dbg("start, state=" + this.state);
	this.autostart = true;
	if (this.data.config.disabled)
		return;

	wdev_reset(this);

	if (this.state != "down")
		return;

	if (wdev_update_disabled_vifs(this))
		wdev_config_init(this);
	this.setup();
}


function retry_setup()
{
	if (this.delete)
		return;

	if (this.state != "down" || !this.autostart)
		return;

	this.start();
}


function stop()
{
	this.dbg("stop, state=" + this.state);
	this.autostart = false;

	switch (this.state) {
	case "setup":
		this.cancel_setup = true;
		wdev_setup_hurry(this);
		break;
	case "up":
		this.teardown();
		break;
	}
}

function check()
{
	if (!wdev_update_disabled_vifs(this))
		return;

	/*
	 * Defer applying a new config while a handler run is in progress: the
	 * running script keeps its start-time config, and the setup/teardown
	 * callback re-applies once it finishes (config_change stays set).
	 */
	if (this.state != "up" && this.state != "down")
		return;

	wdev_apply_config(this);
}

/*
 * OpenMANET: "wifi reconf" as netifd on OpenWrt 24.10 did it
 * (wireless_device_reconf()): set up a device that is down, and set up a
 * device that is up again in place, unless it has reconf=0; leave a device
 * alone while its handler runs or after its setup failed for good.
 */
function reconf()
{
	this.retry = DEFAULT_RETRY;
	this.autostart = true;

	if (this.retry_setup_failed || this.data.config.disabled)
		return;

	switch (this.state) {
	case "up":
		if (this.data.config.reconf === false)
			return;
		break;
	case "down":
		break;
	default:
		return;
	}

	this.update();
	this.check();
}

function wdev_mark_up(wdev)
{
	wdev.dbg("mark up, state=" + wdev.state);
	if (wdev.state != "setup")
		return;

	if (wdev.cancel_setup || !wdev.autostart || wdev.delete) {
		delete wdev.cancel_setup;
		wdev.teardown();
		return 0;
	}

	wdev_reset(wdev);

	let netdevs = lsdir("/sys/class/net") ?? [];
	for (let section, data in wdev.handler_data) {
		if (!data.ifname)
			continue;

		handle_link(data.ifname, data, true);
		handle_wds_sta_links(data, netdevs);
	}
	wdev.state = "up";

	return 0;
}

function wdev_set_data(wdev, vif, vlan, data)
{
	let config = wdev.handler_config;
	let cur = { name: wdev.name };
	let cur_type = "device";
	if (!config)
		return ubus.STATUS_INVALID_ARGUMENT;

	if (vif) {
		cur = vif = config.interfaces[vif];
		if (!vif)
			return ubus.STATUS_NOT_FOUND;
		cur_type = "vif";
	}

	if (vlan) {
		if (!vif)
			return ubus.STATUS_INVALID_ARGUMENT;

		cur = vlan = vif.vlans[vlan];
		if (!vlan)
			return ubus.STATUS_NOT_FOUND;

		cur_type = "vlan";
	}

	let key = cur.name;
	if (cur_type == "vlan")
		key = vif.name + "/" + vlan.name;

	wdev.handler_data[key] = {
		...cur,
		...data,
		type: cur_type,
		config: cur.config,
	};

	return 0;
}

function notify(req)
{
	let vif = req.args.interface;
	let vlan = req.args.vlan;
	let data = req.args.data;

	switch (req.args.command) {
	case NOTIFY_CMD_UP:
		if (vif || vlan || this.state != "setup")
			return ubus.STATUS_INVALID_ARGUMENT;

		return wdev_mark_up(this);
	case NOTIFY_CMD_SET_DATA:
		return wdev_set_data(this, vif, vlan, data);
	case NOTIFY_CMD_PROCESS_ADD:
		if (this.state != "setup" && this.state != "up")
			return 0;

		wdev_proc_add(this, data);
		return 0;
	case NOTIFY_CMD_SET_RETRY:
		if (data.retry != null)
			this.retry = data.retry;
		else
			this.retry = DEFAULT_RETRY;
		return 0;
	default:
		return ubus.STATUS_INVALID_ARGUMENT;
	}
}

function hotplug(name, add)
{
	let dev = name;
	let m = match(name, wds_sta_re);
	if (m)
		name = m[1];

	for (let section, data in this.handler_data) {
		if (data.ifname != name ||
		    data.type != "vif" && data.type != "vlan")
			continue;

		handle_link(dev, data, add);
	}
}

function get_status_data(wdev, vif, parent_vif)
{
	let key = vif.name;
	if (parent_vif)
		key = parent_vif.name + "/" + vif.name;

	let hdata = wdev.handler_data[key];
	let data = {
		section: vif.name,
		config: vif.config
	};
	if (hdata && hdata.ifname)
		data.ifname = hdata.ifname;
	return data;
}

function get_status_vlans(wdev, vif)
{
	let vlans = [];
	for (let vlan in vif.vlan)
		push(vlans, get_status_data(wdev, vlan, vif));
	return vlans;
}

function get_status_stations(wdev, vif)
{
	let vlans = [];
	for (let vlan in vif.sta)
		push(vlans, get_status_data(wdev, vlan));
	return vlans;
}

function status()
{
	let interfaces = [];
	for (let vif in this.data.vif) {
		let vlans = get_status_vlans(this, vif);
		let stations = get_status_stations(this, vif);
		let data = get_status_data(this, vif);
		push(interfaces, {
			...data,
			vlans, stations
		});
	}
	return {
		up: this.state == "up" && !this.data.config.disabled,
		pending: this.state == "setup" || this.state == "teardown",
		autostart: this.autostart,
		disabled: !!this.data.config.disabled,
		retry_setup_failed: !!this.retry_setup_failed,
		config: this.data.config,
		interfaces
	};
}

function destroy()
{
	this.dbg("destroy");
	this.autostart = false;
	this.delete = true;
	if (this.state != "down") {
		this.stop();
		return;
	}

	delete_wdev(this.data.name);
}

function dbg(msg)
{
	netifd.log(netifd.L_DEBUG, `wireless: ${this.name}: ${msg}\n`);
}

const wdev_proto = {
	update,
	destroy,
	retry_setup,
	reconf,
	start,
	stop,
	setup,
	status,
	teardown,
	check,
	notify,
	hotplug,
	dbg,
};

export function new(data, script, driver)
{
	let wdev = {
		name: data.name,
		script, data,
		lane: data.config.type == "morse" ? data.name : "",
		procs: [],
		vifs: {},
		disabled_vifs: {},
		ifindex_cache: {},

		autostart: true,
		config_change: true,
		state: "down",
	};
	wdev_update_disabled_vifs(wdev);
	wdev_config_init(wdev);
	handler_timer = uloop.timer(1, run_next_handler);
	return proto(wdev, wdev_proto);
};
