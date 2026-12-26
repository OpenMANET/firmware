import * as fs from 'fs';
function logcall(s) { let f = fs.open(getenv('CASE_OUT') + '/calls.log', 'a'); f.write(s + '\n'); f.close(); }
function do_call(obj, method, args) {
	if (type(obj) == 'object') { args = obj.data; method = obj.method; obj = obj.object; }
	logcall(`ubus call ${obj} ${method} ${args}`);
	if (obj == 'hostapd' && method == 'config_set') return { pid: 1001 };
	if (obj == 'wpa_supplicant' && method == 'config_set') return { pid: 1002 };
	if (obj == 'service' && method == 'get_data') return {};
	return null;
}
const conn = {
	call: function(obj, method, args) { return do_call(obj, method, args); },
	list: function(name) { return [ name ]; },
	error: function() { return null; },
	defer: function() { return null; },
	event: function(n, d) { logcall(`ubus event ${n} ${d}`); },
	publish: function() { return {}; },
	listener: function() { return {}; },
	subscriber: function() { return {}; },
};
function connect() { return conn; }
function call(obj, method, args) { return do_call(obj, method, args); }
function publish() { return { notify: function() {} }; }
function listener() { return {}; }
function guard() {}
function error() { return null; }
const STATUS_NOT_FOUND = 4, STATUS_INVALID_ARGUMENT = 2, STATUS_NOT_SUPPORTED = 8, STATUS_UNKNOWN_ERROR = 9;
export { connect, call, publish, listener, guard, error, STATUS_NOT_FOUND, STATUS_INVALID_ARGUMENT, STATUS_NOT_SUPPORTED, STATUS_UNKNOWN_ERROR };
