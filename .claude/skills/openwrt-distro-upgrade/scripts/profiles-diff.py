#!/usr/bin/env python3
"""usage: profiles-diff.py <old profiles.json> <new profiles.json>

Compare two builds' profiles.json, ignoring the fields that change with every
build (checksums, sizes, the source date). Prints the differing keys, if any.
"""
import json, sys

SKIP = ("sha256", "size", "sha256_unsigned", "source_date_epoch")


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in SKIP}
    if isinstance(o, list):
        return [strip(x) for x in o]
    return o


def walk(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append("%s/%s: %s" % (path, k, "only new" if k not in a else "only old"))
            else:
                walk(a[k], b[k], path + "/" + k, out)
    elif a != b:
        out.append("%s: %r -> %r" % (path, a, b))


ra = json.load(open(sys.argv[1])); rb = json.load(open(sys.argv[2]))
out = []
walk(strip(ra), strip(rb), "", out)
print("profiles.json equal apart from checksums, sizes and source date:", not out)
for o in out[:40]:
    print("  ", o[:200])
print("version_code", ra.get("version_code"), "->", rb.get("version_code"),
      "| source_date_epoch", ra.get("source_date_epoch"), "->", rb.get("source_date_epoch"))
