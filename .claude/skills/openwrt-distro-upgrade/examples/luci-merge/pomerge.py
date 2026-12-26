#!/usr/bin/env python3
"""Entry-level three-way merge of gettext .po files, used as a translation
memory before msgmerge.

usage: pomerge.py BASE OURS THEIRS OUT LOG [PROV]
  BASE   = merge base version (may be '-' if the file did not exist)
  OURS   = upstream version (kept as the starting point; may be '-')
  THEIRS = Morse version (may be '-')
  OUT    = merged translation memory to write
  LOG    = append decisions (taken / conflicts) here

Rules, keyed by (msgctxt, msgid), non-obsolete entries only:
  * start from all of OURS' entries;
  * an entry only THEIRS has is added when THEIRS translates it;
  * when OURS does not translate an entry (empty, fuzzy or missing) and
    THEIRS does, and THEIRS changed it relative to BASE, THEIRS' msgstr is
    used (gap fill);
  * when OURS translates it and THEIRS differs, THEIRS' msgstr is used only
    if OURS did not change it relative to BASE AND THEIRS' exact msgstr was
    introduced by one of the GENUINE commits per the provenance file PROV
    (poprov.py output); otherwise OURS is kept and ARTIFACT or CONFLICT is
    logged. Evidence: every other Morse msgstr change comes from regeneration
    commits whose values match upstream openwrt-23.05 (see port-step17 notes).
Obsolete (#~) entries of every input are ignored.
"""
import ast
import json
import os
import re
import sys

# Morse translation commits (not regenerations): Japanese translation work.
GENUINE = {'cbdc6b6395', '6a87f6a72b', 'a279d4983f'}

FIELD = re.compile(r'^(msgctxt|msgid_plural|msgid|msgstr(?:\[\d+\])?)\s+"(.*)"\s*$')
CONT = re.compile(r'^"(.*)"\s*$')


def parse(path):
    if path == '-':
        return None, {}, []
    text = open(path, encoding='utf-8').read()
    header = None
    entries = {}
    order = []
    for blk in re.split(r'\n[ \t]*\n', text.strip('\n')):
        lines = [l for l in blk.split('\n') if l.strip() != '']
        if not lines:
            continue
        if any(l.startswith('#~') for l in lines):
            continue  # obsolete entry
        e = {'comments': [], 'flags': [], 'fields': {}, 'order': []}
        cur = None
        for l in lines:
            if l.startswith('#,'):
                e['flags'] = [f.strip() for f in l[2:].split(',') if f.strip()]
                continue
            if l.startswith('#'):
                e['comments'].append(l)
                continue
            m = FIELD.match(l)
            if m:
                cur = m.group(1)
                if cur in e['fields']:
                    raise ValueError(f'{path}: duplicate {cur} in block: {blk[:200]!r}')
                e['fields'][cur] = m.group(2)
                e['order'].append(cur)
                continue
            m = CONT.match(l)
            if m and cur:
                e['fields'][cur] += m.group(1)
                continue
            raise ValueError(f'{path}: unparsed line {l!r}')
        if 'msgid' not in e['fields']:
            if all(l.startswith('#') for l in lines):
                continue  # stray comment block
            raise ValueError(f'{path}: block without msgid: {blk[:200]!r}')
        key = (e['fields'].get('msgctxt'), e['fields']['msgid'])
        if key == (None, ''):
            header = blk
            continue
        if key in entries:
            raise ValueError(f'{path}: duplicate key {key!r}')
        entries[key] = e
        order.append(key)
    return header, entries, order


def strs(e):
    if e is None:
        return None
    return tuple((k, v) for k, v in sorted(e['fields'].items()) if k.startswith('msgstr'))


def translated(e):
    return (e is not None and 'fuzzy' not in e['flags']
            and any(v != '' for k, v in strs(e)))


def write(path, header, entries, order):
    out = []
    if header is not None:
        out.append(header)
    for key in order:
        e = entries[key]
        lines = list(e['comments'])
        if e['flags']:
            lines.append('#, ' + ', '.join(e['flags']))
        for k in e['order']:
            lines.append(f'{k} "{e["fields"][k]}"')
        out.append('\n'.join(lines))
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(out) + '\n')


def main():
    base_p, ours_p, theirs_p, out_p, log_p = sys.argv[1:6]
    prov = {}
    if len(sys.argv) > 6 and os.path.exists(sys.argv[6]):
        prov = {ast.literal_eval(k): v for k, v in json.load(open(sys.argv[6])).items()}
    _, B, _ = parse(base_p)
    oh, O, oorder = parse(ours_p)
    th, T, torder = parse(theirs_p)
    header = oh if oh is not None else th
    R = dict(O)
    order = list(oorder)
    log = []
    stats = {'added': 0, 'taken': 0, 'conflict': 0, 'artifact': 0}
    for key in torder:
        m = T[key]
        b = B.get(key)
        u = O.get(key)
        if not translated(m):
            continue
        if u is None:
            R[key] = m
            order.append(key)
            stats['added'] += 1
            log.append(f'ADDED  {key!r}')
            continue
        ms, us, bs = strs(m), strs(u), strs(b)
        if ms == us:
            continue
        if b is not None and ms == bs:
            continue  # Morse did not change it
        genuine = set(prov.get(key, {}).get('intro', [])) & GENUINE
        if translated(u) and (b is not None and us == bs) and not genuine:
            stats['artifact'] += 1
            log.append(f'ARTIFACT(kept upstream) {key!r}: upstream={us!r} morse={ms!r} intro={prov.get(key, {}).get("intro")!r}')
            continue
        if (b is not None and us == bs) or not translated(u):
            n = dict(u)
            n['fields'] = dict(u['fields'])
            for k in list(n['fields']):
                if k.startswith('msgstr'):
                    del n['fields'][k]
            n['order'] = [k for k in u['order'] if not k.startswith('msgstr')]
            for k, v in ms:
                n['fields'][k] = v
                n['order'].append(k)
            n['flags'] = [f for f in u['flags'] if f != 'fuzzy']
            R[key] = n
            stats['taken'] += 1
            log.append(f'TAKEN  {key!r}: {us!r} -> {ms!r}')
            continue
        stats['conflict'] += 1
        log.append(f'CONFLICT(kept upstream) {key!r}: upstream={us!r} morse={ms!r} base={bs!r}')
    write(out_p, header, R, order)
    with open(log_p, 'a', encoding='utf-8') as f:
        f.write(f'## {out_p} added={stats["added"]} taken={stats["taken"]} conflict={stats["conflict"]} artifact={stats["artifact"]}\n')
        for l in log:
            f.write(l + '\n')
    print(f'{out_p}: added={stats["added"]} taken={stats["taken"]} conflict={stats["conflict"]} artifact={stats["artifact"]}')


if __name__ == '__main__':
    main()
