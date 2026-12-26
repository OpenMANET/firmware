#!/usr/bin/env python3
# usage: python3 -I decode-export.py <tool-results export file> <out md>
# The export result is a JSON array of {type, text}; one text item holds a JSON object with bytes_b64.
import base64, json, sys

items = json.load(open(sys.argv[1], encoding="utf-8"))


def find(o):
    if isinstance(o, dict):
        if "bytes_b64" in o:
            return o
        for v in o.values():
            r = find(v)
            if r:
                return r
    if isinstance(o, list):
        for v in o:
            r = find(v)
            if r:
                return r
    return None


hit = None
for it in items:
    t = it.get("text", "") if isinstance(it, dict) else ""
    i = t.find("{")
    if i < 0:
        continue
    try:
        obj = json.JSONDecoder().raw_decode(t[i:])[0]
    except ValueError:
        continue
    hit = find(obj)
    if hit:
        break
assert hit, "no bytes_b64 found"
data = base64.b64decode(hit["bytes_b64"])
open(sys.argv[2], "wb").write(data)
print("decoded", len(data), "bytes;", {k: (v if not isinstance(v, str) or len(v) < 80 else v[:40] + "...") for k, v in hit.items() if k != "bytes_b64"})
