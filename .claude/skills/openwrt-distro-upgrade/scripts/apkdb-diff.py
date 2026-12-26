#!/usr/bin/env python3
"""usage: apkdb-diff.py <old package database> <new package database> [<changed-file list>]

Compare the installed-package databases of two unpacked images.

Each database is either apk's <root>/lib/apk/db/installed (OpenWrt 25.12 and
later) or opkg's <root>/usr/lib/opkg/status (24.10 and earlier); the format is
detected. With an opkg database on either side only package names and versions
are compared, because opkg records no per-file checksums.

Prints the package-set difference, every version change and, for two apk
databases, each package whose record changed: which fields, and which files
by recorded checksum. A package whose record changed with no file change has
changed metadata and needs a look, unless the only changed fields are those of
the package file itself (C, S, t): then the same files were packed again and
the .apk came out a few bytes different, which happens when a package stores
build-time file times (confirm with "apk adbdump" on the two .apk files).
Install scripts are not in this database: compare lib/apk/db/scripts.tar.gz
with tarcmp.py.

<changed-file list>: optional file with one path per line, relative to the
image root, of the files that differ between the two images (changed.txt of
compare-builds.sh). Recorded-checksum changes are checked against it.

The last line is a summary for scripts:
  SUMMARY added=N removed=N version_changes=N changed_records=N
          other_fields=N no_file_change=N package_file_only=N unlisted_files=N
other_fields    changed records with a changed field other than C (package
                checksum), S (size), I (installed size) and t (build time)
no_file_change  changed records with no file whose checksum changed and a
                changed field other than C, S and t
package_file_only  changed records with no file whose checksum changed and
                only C, S or t changed (not counted as a failure)
unlisted_files  files with a changed checksum that are not in the list
Exit status 0 when no package was added, removed or changed version and
other_fields, no_file_change and unlisted_files are 0: then the database differs only because of file
changes that the image comparison already lists.
"""
import re
import sys


def parse_apk(p):
    pk = {}; cur = None; d = None; last = None
    for line in open(p, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        if not line:
            cur = None; continue
        k, _, v = line.partition(":")
        if k == "P":
            cur = {"files": {}}; pk[v] = cur; continue
        if cur is None:
            continue
        if k == "F":
            d = v
        elif k == "R":
            last = d + "/" + v; cur["files"][last] = None
        elif k == "Z":
            cur["files"][last] = v
        elif k in ("a", "M"):
            pass
        else:
            cur[k] = v
    return pk


def parse_opkg(p):
    pk = {}; name = None
    for line in open(p, encoding="utf-8", errors="replace"):
        if line.startswith("Package: "):
            name = line[9:].strip(); pk[name] = {"files": {}}
        elif line.startswith("Version: ") and name:
            pk[name]["V"] = line[9:].strip()
        elif not line.strip():
            name = None
    return pk


def load(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        head = f.read(4096)
    if re.search(r"^Package: ", head, re.M):
        return parse_opkg(p), "opkg"
    return parse_apk(p), "apk"


def vnorm(v):
    # opkg writes the package release as "-3", apk as "-r3"
    return re.sub(r"-r(\d+)$", r"-\1", v or "")


a, fa = load(sys.argv[1]); b, fb = load(sys.argv[2])
listed = None
if len(sys.argv) > 3:
    listed = set(l.rstrip("\n") for l in open(sys.argv[3], encoding="utf-8", errors="replace"))
print("packages: old %d (%s) new %d (%s)" % (len(a), fa, len(b), fb))
only_a = sorted(set(a) - set(b)); only_b = sorted(set(b) - set(a))
print("only old (%d): %s" % (len(only_a), " ".join(only_a)))
print("only new (%d): %s" % (len(only_b), " ".join(only_b)))
both = sorted(set(a) & set(b))
vd = [n for n in both if vnorm(a[n].get("V")) != vnorm(b[n].get("V"))]
print("version changes: %d" % len(vd))
for n in vd:
    print("   %s %s -> %s" % (n, a[n].get("V"), b[n].get("V")))

changed = other = nofile = pkgonly = unlisted = 0
if fa == fb == "apk":
    for n in both:
        x = a[n]; y = b[n]; out = []; fields = set(); files = []
        for k in sorted(set(x) | set(y)):
            if k == "files":
                continue
            if x.get(k) != y.get(k):
                fields.add(k); out.append("%s: %s -> %s" % (k, x.get(k), y.get(k)))
        fx = x["files"]; fy = y["files"]
        for f in sorted(set(fx) | set(fy)):
            if fx.get(f, "ABSENT") != fy.get(f, "ABSENT"):
                files.append(f)
                note = " (added)" if f not in fx else " (removed)" if f not in fy else ""
                if listed is not None and not note and f not in listed:
                    note = " (NOT in the changed-file list)"; unlisted += 1
                out.append("file " + f + note)
        if out:
            changed += 1
            if fields - set("CSIt"):
                other += 1
            if not files and fields <= set("CSt"):
                pkgonly += 1
                out.append("no file changed: only the package file differs (%s); "
                           "installed files and metadata are the same" % ", ".join(sorted(fields)))
            elif not files:
                nofile += 1; out.append("NO FILE CHANGED: metadata differs")
            print("==", n)
            for o in out:
                print("  ", o)
else:
    print("(an opkg database is involved: names and versions only; "
          "opkg release '-N' and apk release '-rN' are treated as equal)")
print("SUMMARY added=%d removed=%d version_changes=%d changed_records=%d "
      "other_fields=%d no_file_change=%d package_file_only=%d unlisted_files=%d"
      % (len(only_b), len(only_a), len(vd), changed, other, nofile, pkgonly, unlisted))
sys.exit(0 if not (only_a or only_b or vd or other or nofile or unlisted) else 1)
