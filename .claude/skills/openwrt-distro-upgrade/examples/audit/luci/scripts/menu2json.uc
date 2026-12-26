// convert menu.d files (parsed with ucode's json(), as dispatcher.uc read_jsonfile does) to one strict JSON doc
import { open, glob, basename } from 'fs';
let out = {};
for (let f in glob(ARGV[length(ARGV)-1] + '/usr/share/luci/menu.d/*.json')) {
	let rv;
	try { rv = json(open(f, "r")); } catch (e) { rv = { "__PARSE_ERROR__": `${e}` }; }
	out[basename(f)] = rv;
}
print(out, "\n");
