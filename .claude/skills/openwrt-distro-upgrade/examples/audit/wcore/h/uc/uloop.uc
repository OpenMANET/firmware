function timer(t, cb) { return { set: function() {}, cancel: function() {} }; }
function interval(t, cb) { return { set: function() {}, cancel: function() {} }; }
function guard() {}
export { timer, interval, guard };
