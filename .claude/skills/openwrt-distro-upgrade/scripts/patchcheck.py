#!/usr/bin/env python3
"""usage: patchcheck.py <build.log of a V=s build> [<build tree>]

Lists every patch hunk that did not apply exactly while the build ran, and,
when the build directories still exist, says whether each one landed in the
place the patch meant.

Why: the build applies the carried kernel, mac80211, hostapd, netifd and
package patches with "patch -f", which accepts offsets and fuzz without
failing. That output is only in build.log. (The per-board patches applied by
the setup script are in setup.log; build-board.sh checks those separately.)
In the 25.12 upgrade only setup.log was searched for two steps, and a patch
that applied with fuzz 2 after a vendor source update went unnoticed.

A parallel build interleaves the output of packages that are patched at the
same time, so the patch named just above a "Hunk" line is not always the
patch the line belongs to. Each hunk line is therefore matched against the
patch files themselves: a line "Hunk #N succeeded at L (offset K)" belongs to
a patch whose N-th hunk for some file starts at line L-K. Lines that match no
recently applied patch are kept and marked "attribution not confirmed".

Two packages can carry the very same patch (the two Morse drivers do), and
then a hunk line fits both patch files. With the build directories the line
is given to the patch whose package has the hunk's result at the reported
line (to each of them when several do, to the nearest when none does), and
the verdict says so. Without them it is given to the most recently applied
one and the others are named in the verdict. In the 25.12 upgrade seven
hunks of one driver were first looked up in the other driver's sources
because the first fitting patch file was taken.

<build tree>  optional. With it, and while build_dir still holds the patched
              sources (build-board.sh runs this before its final make clean),
              each hunk is looked up in the patched file:
  OK     all of these hold: the hunk's result (context plus added lines) is
         in the file exactly once; its original form (context plus removed
         lines) is nowhere else, so there was one place it could go; and the
         last unindented line above it (the function header, as "diff -p"
         prints it) is the one the patch's @@ line names ("static" and the
         like are ignored in that comparison). When the patch's @@
         line names nothing (device trees, Makefiles, some hand-made patches)
         that last test cannot be made: the verdict stays OK with the note
         "enclosing line not compared", and such hunks are counted apart.
         Look at those by eye once.
  CHECK  anything else: read the patched source at that place. The result is
         there more than once, the original form is still present (a second
         place the hunk could have gone), the result is not found (usually a
         later patch of the series changed the same lines), or the enclosing
         line differs from the one the patch names (the hunk may sit in
         another function, or a later patch added a line between).
A FUZZ hunk is looked up with the ignored context lines left out. Refresh a
patch with fuzz even when it is OK: the next source update can move it to a
wrong place without any error.

Output, one line per hunk, paths relative to the build tree so two builds
compare:
  FUZZ|OFFSET|FAILED <patch> | <file> | <what patch(1) said> | <verdict>
The last line starts with "inexact hunks:" and gives the counts. A complete
run always ends with it; without it the run failed.

Exit status: 0 when there is no FUZZ, no FAILED, no CHECK and no unconfirmed
line (hunks whose location could not be checked because there is no build
directory do not change it); 1 when there is one; anything else is a crash.
"""
import os
import re
import sys

log = sys.argv[1]
tree = os.path.realpath(sys.argv[2]) if len(sys.argv) > 2 else None
bdir = os.path.join(tree, "build_dir") if tree else None
sys.stdout.reconfigure(errors="backslashreplace")

# not anchored: a parallel build sometimes glues two programs' output on one line
RE_APPLY = re.compile(r"Applying (\S+) using ")
RE_FILE = re.compile(r"patching file (\S+)")
RE_HUNK = re.compile(r"Hunk #(\d+) succeeded at (\d+)(?: with fuzz (\d+))?(?: \(offset (-?\d+) lines?\))?\.")
RE_FAIL = re.compile(r"(Hunk #\d+ FAILED at.*|\d+ out of \d+ hunks? FAILED.*|Reversed \(or previously applied\) patch detected.*)")
RE_HDR = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@ ?(.*)")

_cache = {}


def parse_patch(path):
    """-> {file: [(new_start, section, [(tag, text), ...]), ...]} or None.
    Hunks are cut by the line counts of their @@ header, so that what follows
    a hunk (a git signature "-- ", the next file's header) is never read as
    part of it."""
    if path in _cache:
        return _cache[path]
    files = {}; cur = None; hunk = None; a_rem = b_rem = 0
    try:
        fh = open(path, encoding="utf-8", errors="surrogateescape")
    except OSError:
        _cache[path] = None
        return None
    with fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if hunk is not None and (a_rem > 0 or b_rem > 0):
                t = line[:1]
                if t == "\\":
                    continue
                if t == "-":
                    a_rem -= 1
                elif t == "+":
                    b_rem -= 1
                else:
                    # a context line; an empty line is a context line whose
                    # leading blank was stripped
                    a_rem -= 1; b_rem -= 1; t = " "
                hunk.append((t, line[1:]))
                continue
            hunk = None
            if line.startswith("+++ "):
                name = line[4:].split("\t")[0].strip()
                name = name.split("/", 1)[1] if "/" in name else name
                cur = files.setdefault(name, [])
                continue
            m = RE_HDR.match(line)
            if m and cur is not None:
                a_rem = int(m.group(2)) if m.group(2) is not None else 1
                b_rem = int(m.group(4)) if m.group(4) is not None else 1
                hunk = []; cur.append((int(m.group(3)), m.group(5).strip(), hunk))
    _cache[path] = files
    return files


def rel(path):
    m = re.search(r"/(feeds/.*)$", path) or re.search(r"/((?:package|target|tools|toolchain)/.*)$", path)
    return m.group(1) if m else path


def same_file(a, b):
    return a == b or a.endswith("/" + b) or b.endswith("/" + a)


# ---- read the log
hunks = {}     # key -> record (first seen order kept)
recent_p = []  # recently applied patches, absolute paths, newest last
recent_f = []  # recently patched files, newest last
for raw in open(log, encoding="utf-8", errors="replace"):
    line = raw.rstrip("\n")
    m = RE_APPLY.search(line)
    if m:
        p = m.group(1)
        if p in recent_p:
            recent_p.remove(p)
        recent_p.append(p); del recent_p[:-16]
    m = RE_FILE.search(line)
    if m:
        recent_f.append(m.group(1)); del recent_f[:-16]
    m = RE_HUNK.search(line)
    if m:
        n, at, fuzz, off = int(m.group(1)), int(m.group(2)), int(m.group(3) or 0), int(m.group(4) or 0)
        conf = []

        def recency(f):
            # the most recently named file first; files never named last
            for i in range(len(recent_f) - 1, -1, -1):
                if same_file(f, recent_f[i]):
                    return len(recent_f) - i
            return len(recent_f) + 1

        for p in reversed(recent_p):
            pf = parse_patch(p)
            if not pf:
                continue
            names = [f for f in pf if len(pf[f]) >= n and pf[f][n - 1][0] + off == at]
            if not names:
                continue
            names.sort(key=recency)
            conf.append((p, names[0]))
        if conf:
            confirmed = True
        else:
            conf = [(recent_p[-1] if recent_p else "?", recent_f[-1] if recent_f else "?")]; confirmed = False
        # every patch file that fits, most recently applied first
        key = (tuple(sorted((rel(p), f) for p, f in conf)), n, at, off, fuzz)
        hunks.setdefault(key, {"cands": conf, "confirmed": confirmed, "kind": "FUZZ" if fuzz else "OFFSET",
                               "msg": m.group(0)})
        continue
    m = RE_FAIL.search(line)
    if m:
        p = recent_p[-1] if recent_p else "?"; f = recent_f[-1] if recent_f else "?"
        key = (((rel(p), f),), m.group(1))
        hunks.setdefault(key, {"cands": [(p, f)], "confirmed": False, "kind": "FAILED", "msg": m.group(1)})

# ---- index the patched sources
index = None
if bdir and os.path.isdir(bdir):
    index = {}
    for top in sorted(os.listdir(bdir)):
        if not top.startswith("target-"):
            continue
        for root, dirs, names in os.walk(os.path.join(bdir, top)):
            dirs[:] = [d for d in dirs if not (d.startswith("ipkg-") or d in (".pkgdir", ".git", "ipkg-install"))]
            for nm in names:
                index.setdefault(nm, []).append(os.path.join(root, nm))
    if not index:
        index = None


def candidates(patch, f):
    paths = [p for p in index.get(os.path.basename(f), []) if p.endswith("/" + f) and os.path.isfile(p)]
    parts = patch.split("/")
    hint = None
    if parts[:2] == ["target", "linux"]:
        k = [p for p in paths if re.search(r"/linux-[^/]+/linux-\d[^/]*/" + re.escape(f) + "$", p)]
        return k or paths
    if "patches" in parts:
        hint = parts[parts.index("patches") - 1]
    if hint == "mac80211":
        hint = "backports-"
    if hint:
        pref = [p for p in paths
                if any(c.startswith(hint) for c in os.path.relpath(p, bdir).split("/")[1:4])]
        return pref or paths
    return paths


def find(hay, needle):
    if not needle:
        return []
    n = len(needle); first = needle[0]
    return [i for i in range(len(hay) - n + 1) if hay[i] == first and hay[i:i + n] == needle]


def enclosing(lines, idx):
    """the last line above idx that starts with a letter, '_' or '$': what
    diff -p and git print after the @@ of a hunk that starts at idx"""
    for i in range(idx - 1, -1, -1):
        l = lines[i]
        if l and (l[0].isalpha() or l[0] in "_$"):
            return l.rstrip()
    return ""


def strip_storage(l):
    # a function that became static (or stopped being) is still that function
    return re.sub(r"^(?:(?:static|inline|extern|__always_inline|noinline)\s+)+", "", l)


def same_enclosing(enc, section):
    """the patch's @@ text is cut off (40 characters by diff -p, more by git),
    so the two agree when one is the beginning of the other"""
    a = strip_storage(enc); b = strip_storage(section)
    return bool(a) and bool(b) and (a.startswith(b) or b.startswith(a))


def locate(absp, patch, f, n, fuzz, at):
    """-> verdict, note, True when OK without an enclosing line to compare,
    distance in lines between the reported line and the nearest place where
    the result is (None when it is nowhere exactly once)"""
    pf = parse_patch(absp) or (parse_patch(os.path.join(tree, patch)) if tree else None)
    if not pf or f not in pf or len(pf[f]) < n:
        return "CHECK", "hunk not found in the patch file", False, None
    _, section, body = pf[f][n - 1]
    shift = 0; dist = None
    if fuzz:
        lead = 0
        while lead < len(body) and body[lead][0] == " ":
            lead += 1
        trail = 0
        while trail < len(body) and body[-1 - trail][0] == " ":
            trail += 1
        shift = min(fuzz, lead)
        body = body[shift:len(body) - min(fuzz, trail)]
    pre = [t for g, t in body if g in " -"]
    post = [t for g, t in body if g in " +"]
    cands = candidates(patch, f)
    if not cands:
        return "CHECK", "patched file not found under build_dir", False, None
    notes = []; ok = True; nosec = not section
    for c in cands:
        try:
            src = open(c, encoding="utf-8", errors="surrogateescape").read().split("\n")
        except OSError as e:
            ok = False; notes.append("cannot read %s: %s" % (c, e)); continue
        hp = find(src, post); hq = find(src, pre)
        npre = len(hq) - (len(hp) if find(post, pre) else 0)
        where = "/".join(os.path.relpath(c, bdir).split("/")[1:3])
        if len(hp) == 1:
            d = abs(hp[0] + 1 - shift - at)
            dist = d if dist is None else min(dist, d)
        if len(hp) != 1 or npre > 0:
            ok = False
            note = "result found %d time(s), original form %d time(s) elsewhere" % (len(hp), max(npre, 0))
            if not hp:
                # help the reader: where do the hunk's first and last lines sit?
                for name, part in (("first", lambda k: post[:k]), ("last", lambda k: post[-k:])):
                    for k in range(len(post) - 1, 2, -1):
                        h = find(src, part(k))
                        if len(h) == 1:
                            note += "; its %s %d lines are once at line %d below \"%s\"" % (
                                name, k, h[0] + 1, enclosing(src, h[0])[:50])
                            break
                note += " (patch says \"%s\")" % section[:50]
            notes.append(note + " [%s]" % where)
            continue
        # with fuzz the first lines of the hunk were dropped: the enclosing
        # line is looked for above the first line that was kept
        enc = enclosing(src, hp[0])
        if nosec:
            notes.append("once at line %d below \"%s\" [%s]; enclosing line not compared (the patch names none)" % (hp[0] + 1, enc[:60], where))
        elif same_enclosing(enc, section):
            notes.append("once at line %d below \"%s\" as the patch says [%s]" % (hp[0] + 1, enc[:60], where))
        else:
            ok = False
            notes.append("once at line %d below \"%s\" but the patch says \"%s\" [%s]" % (hp[0] + 1, enc[:60], section[:60], where))
    return ("OK" if ok else "CHECK"), "; ".join(sorted(set(notes))), (ok and nosec), dist


count = {"FUZZ": 0, "OFFSET": 0, "FAILED": 0}
unconf = okc = oknosec = chk = notc = bypos = several = 0
printed = set()


def emit(kind, patch, f, msg, verdict):
    line = "%-6s %s | %s | %s | %s" % (kind, patch, f, msg, verdict)
    if line in printed:
        return False
    printed.add(line); count[kind] += 1
    print(line)
    return True


for key, rec in hunks.items():
    kind = rec["kind"]; cands = rec["cands"]
    absp, f = cands[0]; patch = rel(absp)
    others = ", ".join(rel(p) for p, _ in cands[1:])
    if kind == "FAILED":
        if emit(kind, patch, f, rec["msg"], "attribution not confirmed: find this message in build.log"):
            unconf += 1
    elif not rec["confirmed"]:
        if emit(kind, patch, f, rec["msg"],
                "attribution not confirmed (no recently applied patch has this hunk; "
                "the patch file may have changed since this build): find it in build.log"):
            unconf += 1
    elif index is None:
        verdict = "location not checked (no build directory)"
        if others:
            verdict += "; this hunk is also in %s, applied just before: the line may be that patch's" % others
        if emit(kind, patch, f, rec["msg"], verdict):
            notc += 1; several += 1 if others else 0
    else:
        n, at, fuzz = key[1], key[2], key[4]
        res = [(p, ff) + locate(p, rel(p), ff, n, fuzz, at) for p, ff in cands]
        chosen = res; how = ""
        if len(res) > 1:
            exact = [r for r in res if r[5] == 0]
            near = [r for r in res if r[5] is not None]
            if exact:
                chosen = exact
                how = "; given to this patch because its package has the result at the reported line (%d patch files have this hunk)" % len(res)
            elif near:
                m = min(r[5] for r in near)
                chosen = [r for r in near if r[5] == m]
                how = "; given to this patch because its package has the result nearest the reported line, %d lines away (%d patch files have this hunk)" % (m, len(res))
            else:
                chosen = res[:1]
                how = "; %d patch files have this hunk and the result was found in none of their packages" % len(res)
        for p, ff, v, note, ns, _ in chosen:
            if emit(kind, rel(p), ff, rec["msg"], v + " " + note + how):
                bypos += 1 if how else 0
                if v == "OK":
                    okc += 1; oknosec += 1 if ns else 0
                else:
                    chk += 1
print("inexact hunks: fuzz %d, offset %d, failed %d; unconfirmed attribution %d; location OK %d "
      "(of these %d without an enclosing line to compare), CHECK %d, not checked %d; "
      "in more than one patch file: matched by position %d, left to the most recent %d"
      % (count["FUZZ"], count["OFFSET"], count["FAILED"], unconf, okc, oknosec, chk, notc, bypos, several))
sys.exit(0 if not (count["FUZZ"] or count["FAILED"] or chk or unconf) else 1)
