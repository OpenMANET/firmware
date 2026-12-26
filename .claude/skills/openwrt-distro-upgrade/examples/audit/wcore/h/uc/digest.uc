import * as fs from 'fs';
function md5(s) {
	let tmp = getenv('CASE_OUT') + '/.md5in';
	fs.writefile(tmp, s);
	let p = fs.popen(`md5sum < '${tmp}'`, 'r'); let o = p.read('all'); p.close(); fs.unlink(tmp);
	return substr(o, 0, 32);
}
export { md5 };
