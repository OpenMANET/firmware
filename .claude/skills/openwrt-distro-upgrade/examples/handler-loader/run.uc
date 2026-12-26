import { handler_load } from "./lib/utils.uc";
let dir = ARGV[0];
let n = 0;
handler_load(dir, (script, data) => { n++; print(`loaded handler ${data.name} from ${script}\n`); });
print(`handler_load returned after ${n} handler(s)\n`);
