// Is version 3's choice among the non-Morse radios exactly stock 25.12's function of the non-Morse queue entries?
// Two queues are kept side by side under the same random sequence of queue/start events:
//   mixed = version 3's queue (Morse and non-Morse entries), pure = a stock queue holding only the non-Morse entries.
// Checked at every step: (a) the name list that version 3 hands to sort() equals keys(pure), element by element
// (so any deterministic sort gives the same result); (b) the chosen name equals stock's choice on pure.
let wdev_handler = {};          // mixed queue, as in the file under test
let wdev_lanes = {};
function handler_sort_fn(a, b) { return wdev_handler[a].time - wdev_handler[b].time }
// --- copied from wireless-device.uc.lanes3, lines 280-295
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
// --- stock 25.12 (wd.stock2512.uc lines 200-208), on its own queue
let pure = {};
function pure_sort_fn(a, b) { return pure[a].time - pure[b].time }
function stock_name() { return sort(keys(pure), pure_sort_fn)[0]; }

let seed = 12345;
function rnd(n) { seed = (seed * 1103515245 + 12345) % 2147483648; return int(seed / 65536) % n; }

let steps = 0, checks = 0, bad_list = 0, bad_choice = 0, morse_first = 0, nonempty = 0;
for (let round = 0; round < 4000; round++) {
	wdev_handler = {}; wdev_lanes = {}; pure = {};
	let n = 2 + rnd(7);
	let devs = [];
	for (let i = 0; i < n; i++) {
		let name = "radio" + i;
		push(devs, { name, lane: rnd(3) == 0 ? name : "" });
	}
	let now = 0;
	for (let s = 0; s < 60; s++) {
		steps++;
		if (rnd(3) == 0) now++;                     // time() has a resolution of one second: ties are common
		let w = devs[rnd(n)];
		let ev = rnd(4);
		if (ev < 2) {                               // run_handler(): queue (or re-queue) a run
			wdev_handler[w.name] = { wdev: w, time: now };
			if (w.lane == "") pure[w.name] = { wdev: w, time: now };
		} else if (ev == 2) {                       // a lane becomes free or busy
			let lane = rnd(2) ? "" : w.lane;
			if (wdev_lanes[lane]) delete wdev_lanes[lane]; else wdev_lanes[lane] = { wdev: w };
		}
		// what version 3 hands to sort(): the non-Morse names in the queue's own key order
		let names = [];
		for (let name, cur in wdev_handler)
			if (cur.wdev.lane == "") push(names, name);
		checks++;
		if (sprintf("%J", names) != sprintf("%J", keys(pure))) bad_list++;
		// start every eligible Morse run first (as run_next_handler() does), then compare the non-Morse choice
		let name;
		while ((name = __run_next_handler_name()) != null && wdev_handler[name].wdev.lane != "") {
			morse_first++;
			wdev_lanes[wdev_handler[name].wdev.lane] = wdev_handler[name];
			delete wdev_handler[name];
		}
		let want = wdev_lanes[""] ? null : stock_name();
		if (name != want) bad_choice++;
		if (name != null) {                         // start it, in both queues
			nonempty++;
			wdev_lanes[""] = wdev_handler[name];
			delete wdev_handler[name]; delete pure[name];
		}
	}
}
printf("steps %d, checks %d, non-Morse runs started %d, Morse runs started first %d\n", steps, checks, nonempty, morse_first);
printf("name list differs from keys(stock queue): %d\n", bad_list);
printf("choice differs from stock's choice: %d\n", bad_choice);
// key order facts used above
let o = { a: 1, b: 2, c: 3 }; delete o.b; o.d = 4; o.b = 5; o.a = 6;
printf("keys after delete b, add d, add b, re-assign a: %J\n", keys(o));
let l = []; for (let k, v in o) push(l, k);
printf("for (k, v in o) order:                           %J\n", l);
