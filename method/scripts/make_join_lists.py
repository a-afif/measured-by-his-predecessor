"""Module J: make the lists the joining readers are given. No AI involved.

Usage:  python -I method/scripts/make_join_lists.py <root> [--partial] [--out <folder>]

Reads the first reading of module R (analysis/focal/out/Rnn.jsonl, every batch of the manifest), keeps the
encounters that are counted (response_occasions.tellings), joins the tellings inside one event (step 1 of
method/response-occasions-rule.md) and writes, in analysis/focal/join/ (or the folder named):

  tellings.jsonl        one line per telling, with its id, its entry and its ways of counting
  entries.json          the entries: id, caliph, event, tellings
  left-out.csv          the encounters that are not counted, each with its reason
  J-umar.partK.txt      what a joining reader is given for Umar: every entry, sorted by the person's name
  J-uthman.partK.txt    the same for Uthman
  manifest-J.json       the number of entries and the ids in each part

--partial makes the lists from the batches read so far (for trying the tool out; not for the count).
It prints no count by caliph beyond the number of entries in each list.
"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_join as RJ         # noqa: E402
import response_occasions as RO    # noqa: E402

PART_SIZE = 40000
NAMES = {"Umar": "Umar ibn al-Khattab", "Uthman": "Uthman ibn Affan"}


def main():
    args = sys.argv[1:]
    partial = "--partial" in args
    out = None
    if "--out" in args:
        out = os.path.abspath(args[args.index("--out") + 1])
        del args[args.index("--out"):args.index("--out") + 2]
    root = os.path.abspath([a for a in args if not a.startswith("--")][0])
    out = out or os.path.join(root, "analysis", "focal", "join")
    os.makedirs(out, exist_ok=True)
    lines, rows, settled = RO.load(root, partial)
    tl = RO.tellings(lines, rows, settled)
    entries = RO.within_event(tl)
    T = {t["id"]: t for t in tl}
    entry_of = {i: e["entry"] for e in entries for i in e["tellings"]}
    with open(os.path.join(out, "tellings.jsonl"), "w", encoding="utf-8", newline="\n") as fh:
        for t in tl:
            fh.write(json.dumps(dict(t, entry=entry_of[t["id"]]), ensure_ascii=False) + "\n")
    with open(os.path.join(out, "entries.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(entries, fh, ensure_ascii=False, indent=1)
    gone = RO.left_out(lines, settled)
    with open(os.path.join(out, "left-out.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, ["item", "event_id", "k", "caliph", "person", "reason", "summary"])
        w.writeheader()
        w.writerows(gone)
    manifest = {"events_read": len(lines), "encounters": sum(len(o["encounters"]) for o in lines), "left_out": len(gone), "tellings": len(tl),
                "entries": len(entries), "partial": partial, "lists": {}}
    for caliph, full in NAMES.items():
        mine = sorted((e for e in entries if e["caliph"] == caliph),
                      key=lambda e: (RJ.sort_key(T[e["tellings"][0]]["person"]), T[e["tellings"][0]]["occasion_key"], e["entry"]))
        cut = RJ.parts([RJ.entry_text(e, T) for e in mine], PART_SIZE)
        ids, n = [], 0
        for k, blocks in enumerate(cut, 1):
            head = "Caliph: %s. Part %d of %d of the list. Entries in this part: %d.\n\n" % (full, k, len(cut), len(blocks))
            with open(os.path.join(out, "J-%s.part%d.txt" % (caliph.lower(), k)), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(head + "\n\n".join(blocks) + "\n")
            ids.append([e["entry"] for e in mine[n:n + len(blocks)]])
            n += len(blocks)
        manifest["lists"][caliph.lower()] = {"entries": len(mine), "parts": len(cut), "ids": ids}
    with open(os.path.join(out, "manifest-J.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=1)
    print("events read %d | encounters %d | left out %d | tellings %d | entries %d | lists: %s%s" % (
        len(lines), manifest["encounters"], len(gone), len(tl), len(entries),
        ", ".join("%s %d in %d part(s)" % (c, v["entries"], v["parts"]) for c, v in manifest["lists"].items()),
        " | PARTIAL" if partial else ""))


if __name__ == "__main__":
    main()
