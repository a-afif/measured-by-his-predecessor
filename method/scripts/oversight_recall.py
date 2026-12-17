# -*- coding: utf-8 -*-
"""Recall check on the reading of the officials' cases (the '555' of module R).

Lists the events in which a caliph acts, outside the 555 events read in
module R, that name one of his own officials (officials.csv) and carry an
instrument of oversight or penalty in the first coding. For Uthman these are
the candidates in which a case 'with no complainant named' could have been
missed. The count was first made on 1 Dec 2026 without a saved tool; this
script reproduces it and prints the Arabic so that every candidate is read.

Usage:
  python -I -X utf8 method/scripts/oversight_recall.py <root> count
  python -I -X utf8 method/scripts/oversight_recall.py <root> list <Uthman|Umar> <out.tsv>
  python -I -X utf8 method/scripts/oversight_recall.py <root> show <event id> [<chars>]

It reads only.
"""
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import response_common as rc  # noqa: E402

OVERSIGHT = {"inspection or envoy", "punishment", "confiscation or sharing of wealth",
             "summons to Madinah", "removal", "letter of query or reprimand",
             "wealth recorded or audited", "Hajj accountability session"}


def split(s):
    return [x.strip() for x in re.split(r"[;,]", s or "") if x.strip()]


def load(root):
    ev = list(csv.DictReader(open(os.path.join(root, "evidence", "events.csv"), encoding="utf-8-sig")))
    rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(root, "evidence", "evidence-table.csv"), encoding="utf-8-sig"))}
    sel = {r["event_id"] for r in csv.DictReader(open(os.path.join(root, "analysis", "focal", "response-selection.csv"), encoding="utf-8-sig"))}
    off = {"Umar": set(), "Uthman": set()}
    for r in csv.DictReader(open(os.path.join(root, "evidence", "officials.csv"), encoding="utf-8-sig")):
        if r["caliph"] in off:
            off[r["caliph"]].add(r["person"].strip().lower())
    return ev, rows, sel, off


def candidates(ev, sel, off, caliph):
    acts = [e for e in ev if e["caliph"] == caliph and e["caliph_acted"] == "true"]
    outside = [e for e in acts if e["event_id"] not in sel]
    named = [e for e in outside if {p.lower() for p in split(e["persons"])} & off[caliph]]
    cand = [e for e in named if set(split(e["instruments"])) & OVERSIGHT]
    return acts, outside, named, cand


def arabic(root, e, rows, limit):
    out, seen = [], set()
    for rid in split(e["row_ids"]):
        r = rows.get(rid)
        if not r or r["scope"] == "out":
            continue
        t = u" ".join(rc.arabic(os.path.join(root, "evidence"), r).split())
        if t in seen:
            continue
        seen.add(t)
        out.append((rid, r["source_key"], r["volume_page"], r["transmitter"], t[:limit] + (u" [...]" if len(t) > limit else u"")))
    return out


def main():
    root, cmd = sys.argv[1], sys.argv[2]
    ev, rows, sel, off = load(root)
    if cmd == "count":
        for c in ("Uthman", "Umar"):
            acts, outside, named, cand = candidates(ev, sel, off, c)
            print("%s: events in which he acts %d | in the 555 %d | outside %d | outside and naming one of his officials %d | "
                  "of which coded with an instrument of oversight or penalty %d"
                  % (c, len(acts), len(acts) - len(outside), len(outside), len(named), len(cand)))
        return
    if cmd == "show":
        e = [x for x in ev if x["event_id"] == sys.argv[3]][0]
        limit = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
        print(e["event_id"], "|", e["label"], "|", e["instruments"], "|", e["persons"][:120])
        for rid, src, pg, tr, t in arabic(root, e, rows, limit):
            print("\n--- %s | %s %s | %s" % (rid, src, pg, tr[:70]))
            print(t)
        return
    caliph, out = sys.argv[3], sys.argv[4]
    acts, outside, named, cand = candidates(ev, sel, off, caliph)
    with open(out, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["event_id", "label", "instruments", "officials_named", "row", "source", "page", "transmitter", "arabic"])
        for e in cand:
            who = sorted({p for p in split(e["persons"]) if p.lower() in off[caliph]})
            for rid, src, pg, tr, t in arabic(root, e, rows, 1200):
                w.writerow([e["event_id"], e["label"], e["instruments"], "; ".join(who), rid, src, pg, tr[:60], t])
    print("%s: %d candidate events -> %s" % (caliph, len(cand), out))


if __name__ == "__main__":
    main()
