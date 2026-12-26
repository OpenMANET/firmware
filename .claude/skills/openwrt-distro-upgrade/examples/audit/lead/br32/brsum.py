import json, os, re, sys
base, names = sys.argv[1], sys.argv[2:]
def summ(p):
    if not os.path.isdir(p): return "NO-RESULT"
    br = set(); hb = set()
    for root, _, files in os.walk(p):
        for f in files:
            if f in ("netifd.log", "ifdump.json", "validate.json"): continue
            try: t = open(os.path.join(root, f), errors="replace").read()
            except Exception: continue
            for m in re.finditer(r'"bridge":\s*"([^"]*)"', t): br.add(m.group(1))
            for m in re.finditer(r'^bridge=(\S+)', t, re.M): hb.add(m.group(1))
    ifs = []
    try:
        d = json.load(open(p + "/ifdump.json"))
        for i in d.get("interface", []):
            if i["interface"] in ("lan", "ahwlan", "bnd", "wan"):
                ifs.append("%s:%s" % (i["interface"], "up" if i.get("up") else "down"))
    except Exception as e: ifs.append("ERR")
    up = "?"
    try:
        st = json.load(open(p + "/status.0.json")); up = ",".join("%s=%s" % (k, v.get("up")) for k, v in st.items())
    except Exception: pass
    return "json=%s hostapd=%s radio[%s] %s" % (sorted(br) or "-", sorted(hb) or "-", up, " ".join(sorted(ifs)))
bad = 0
for n in names:
    a, b, c = (summ("%s/%s.%s" % (base, v, n)) for v in ("19", "new", "fb"))
    eq = "SAME" if a == b else "DIFF"
    if a != b: bad += 1
    print("%-16s %s\n   1.9 : %s\n   new : %s\n   stock-netifd fallback: %s" % (n, eq, a, b, c))
print("differences 1.9 vs new:", bad)
