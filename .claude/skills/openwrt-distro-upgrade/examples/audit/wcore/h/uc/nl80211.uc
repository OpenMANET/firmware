import * as fs from 'fs';
const konst = {
	NL80211_CMD_GET_WIPHY: 1, NL80211_CMD_SET_WIPHY: 2, NLM_F_DUMP: 0x300,
	NL80211_CMD_GET_INTERFACE: 5, NL80211_CMD_NEW_INTERFACE: 7, NL80211_CMD_DEL_INTERFACE: 8,
};
function request(cmd, flags, args) {
	if (cmd == konst.NL80211_CMD_GET_WIPHY)
		return json(fs.readfile(getenv('PHY_NL')));
	let f = fs.open(getenv('CASE_OUT') + '/calls.log', 'a'); f.write(`nl80211 request ${cmd} ${args}\n`); f.close();
	return true;
}
function error() { return null; }
function waitfor() { return null; }
function listener() { return {}; }
export { konst as "const", request, error, waitfor, listener };
