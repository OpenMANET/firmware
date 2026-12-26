import * as uloop from "uloop";
uloop.init();
let t0 = clock(true);
function now() { let c = clock(true); return sprintf("%.2f", (c[0] - t0[0]) + (c[1] - t0[1]) / 1e9); }
let fired = 0;
let t;
t = uloop.timer(5000, () => { fired++; printf("%s long timer fired (count %d), remaining now %d\n", now(), fired, t.remaining()); });
printf("%s created, remaining %d\n", now(), t.remaining());
uloop.timer(1000, () => {
	let r = t.remaining();
	printf("%s remaining before set: %d; > 2000: %s\n", now(), r, r > 2000);
	printf("%s set(2000) returns %s, remaining after set: %d\n", now(), t.set(2000), t.remaining());
});
uloop.timer(1500, () => {
	let r = t.remaining();
	printf("%s second request: remaining %d; > 2000: %s (no new set)\n", now(), r, r > 2000);
});
// a timer that was never armed, and one that has fired
let idle = uloop.timer(-1, () => {});
printf("%s unarmed timer remaining: %d\n", now(), idle.remaining());
uloop.timer(6000, () => { printf("%s end: fired %d time(s), remaining %d\n", now(), fired, t.remaining()); uloop.end(); });
// object with "" key, as used for the shared lane
let lanes = {}; lanes[""] = { a: 1 }; lanes["radio1"] = { a: 2 };
printf("lanes keys %J length %d, lanes[\"\"] truthy %s\n", keys(lanes), length(lanes), !!lanes[""]);
delete lanes[""]; printf("after delete: keys %J length %d, lanes[\"\"] %J\n", keys(lanes), length(lanes), lanes[""]);
uloop.run();
