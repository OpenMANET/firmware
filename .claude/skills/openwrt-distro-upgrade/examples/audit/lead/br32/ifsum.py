import json, sys
for p in sys.argv[1:]:
    try:
        d = json.load(open(p + "/ifdump.json"))
    except Exception as e:
        print(p.split("/")[-1], "ERR", e); continue
    out = []
    for i in d.get("interface", []):
        if i["interface"] == "loopback": continue
        out.append("%s up=%s avail=%s pending=%s" % (i["interface"], i.get("up"), i.get("available"), i.get("pending")))
    try:
        st = json.load(open(p + "/status.0.json"))
        for r, v in st.items():
            for ifc in v.get("interfaces", []):
                c = ifc.get("config", {})
                out.append("radio %s up=%s if=%s net=%s" % (r, v.get("up"), ifc.get("ifname"), c.get("network")))
    except Exception as e:
        out.append("status ERR %s" % e)
    print("%-28s %s" % (p.split("/")[-1], " | ".join(out)))
