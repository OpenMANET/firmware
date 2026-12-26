'use strict';
// Loads the real /lib/netifd/wireless.uc of the 1.10 image (sandbox copy) with stub ubus/uloop modules and a stub
// "netifd" global, feeds it the UCI sections and records the handler command lines netifd would start.
import * as fs from 'fs';
let SB = getenv('SB'), OUT = getenv('CASE_OUT');
let procs = [];
global.netifd = {
	main_path: SB + '/root/lib/netifd',
	L_CRIT: 0, L_WARNING: 1, L_NOTICE: 2, L_INFO: 3, L_DEBUG: 4,
	log: function(l, m) { if (l < 4) warn(m); },
	process: function(o) { push(procs, o.argv); return { cancel: function() {} }; },
	interface_get_bridge: function(net, obj) {
		if (net != 'lan') return null;
		obj ??= {}; obj.bridge = 'br-lan'; obj['bridge-ifname'] = 'br-lan'; return obj;
	},
	interface_get_enabled: function(net) { return null; },
	device_set: function() {}, interface_handle_link: function() {}, process_check: function() { return true; },
};
let wireless = loadfile(SB + '/root/lib/netifd/wireless.uc')();
let sections = json(fs.readfile(OUT + '/uci.json'));
wireless.config_init({ get_all: function(pkg) { return sections; } });
wireless.config_start();
for (let argv in procs)
	fs.writefile(`${OUT}/json110-${argv[3]}-${argv[2]}.txt`, argv[4]);
fs.writefile(OUT + '/procs110.txt', join('\n', map(procs, (a) => join(' ', slice(a, 0, 4)))) + '\n');
