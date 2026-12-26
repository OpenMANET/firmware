import * as supplicant from 'wifi.supplicant';
import { readfile } from 'fs';
let cases = [
	{ name: 'ssid only', ssid: 'meshnet' },
	{ name: 'mesh_id only', mesh_id: 'meshnet' },
	{ name: 'both, different', ssid: 'apname', mesh_id: 'meshnet' },
	{ name: 'neither' },
	{ name: 'mesh_id "0", ssid set', ssid: 'apname', mesh_id: '0' },
	{ name: 'mesh_id empty string, ssid set', ssid: 'apname', mesh_id: '' },
];
let n = 0;
for (let c in cases) {
	let ifname = 'mesh' + n++;
	let data = { phy: 'phy0', config: { band: '2g', frequency: 2437, htmode: 'HT20', country_code: 'US', beacon_int: 100, scan_list: [ 2437 ] } };
	let iface = { config: { mode: 'mesh', ifname, encryption: 'sae', key: 'secretpass' } };
	if (c.ssid != null) iface.config.ssid = c.ssid;
	if (c.mesh_id != null) iface.config.mesh_id = c.mesh_id;
	let list = [];
	supplicant.generate(list, data, iface);
	let f = readfile(ARGV[0] + '/wpa-supplicant-' + ifname + '.conf');
	let m = match(f, /\n\tssid=([^\n]*)/);
	printf("%-32s -> %s | mode line: %s\n", c.name, m ? 'ssid=' + m[1] : '(no ssid line)', match(f, /mode=5/) ? 'mode=5' : 'none');
}
