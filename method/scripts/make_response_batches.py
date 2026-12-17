"""Build the batches of module R: the events in which a person puts something to the caliph. No AI involved.

Usage:  python -I method/scripts/make_response_batches.py <root> [--count]

Which events are read, and in what order, is fixed in response_common.py (rules dated 29 Nov 2026).
Every report of an event is given whole (no cap on rows or on length). A reader gets the Arabic and the row ids
only: no event id, no label, no machine summary, no source, no transmitter, no word on which caliph or why chosen.

Writes  <root>/analysis/focal/in/Rnn.jsonl          one line per event: item code, part, event id, caliph, the sources
                                                    that marked it, its reports (row id, Arabic)
        <root>/analysis/focal/in/Rnn.partK.txt      the text a reader is given for part K of the batch
        <root>/analysis/focal/response-selection.csv  one line per event read
        <root>/analysis/focal/manifest-R.json
With --count, prints the sizes and writes nothing.
"""
import collections
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_common as RC  # noqa: E402


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root = os.path.abspath(sys.argv[1])
    count_only = "--count" in sys.argv
    ev, an = os.path.join(root, "evidence"), os.path.join(root, "analysis")
    events = RC.read_csv(os.path.join(ev, "events.csv"))
    EV = {e["event_id"]: e for e in events}
    rows = {r["id"]: r for r in RC.read_csv(os.path.join(ev, "evidence-table.csv"))}
    sel = RC.selection(events,
                       RC.read_csv(os.path.join(an, "paired-acts.csv")),
                       RC.read_csv(os.path.join(an, "oversight-occasions.csv")),
                       RC.read_csv(os.path.join(an, "oversight-checks.csv")),
                       RC.read_csv(os.path.join(an, "consultation.csv")),
                       RC.read_csv(os.path.join(an, "consultation-advisers.csv")),
                       RC.read_csv(os.path.join(an, "growth-decisions.csv")))
    items, empty = [], 0
    for eid in RC.ordered(sel):
        e = EV[eid]
        reps = []
        for i in RC.split(e["row_ids"]):
            if i not in rows:
                continue
            t = RC.arabic(ev, rows[i])
            if not t.strip():
                empty += 1
                continue
            reps.append({"row_id": i, "arabic_text": t})
        if not reps:
            sys.exit("event %s has no Arabic text" % eid)
        items.append({"event_id": eid, "caliph": e["caliph"], "selected_by": sel[eid], "reports": reps})
    sizes = [sum(len(t) for _, t in RC.passages(it)) for it in items]
    parts = RC.group(sizes, RC.PART_EVENTS, RC.PART_CHARS)
    batches = [parts[k:k + RC.BATCH_PARTS] for k in range(0, len(parts), RC.BATCH_PARTS)]

    by_source = collections.defaultdict(collections.Counter)
    for it in items:
        for s in it["selected_by"]:
            by_source[s][it["caliph"]] += 1
    cal = collections.Counter(it["caliph"] for it in items)
    print("events read: %d (Umar %d, Uthman %d, both %d) | Arabic characters %d | parts %d | batches %d | rows without text left out %d" % (
        len(items), cal["Umar"], cal["Uthman"], cal["both"], sum(sizes), len(parts), len(batches), empty))
    print("marked by (an event may be marked by several):")
    for s in RC.SOURCES:
        c = by_source[s]
        print("  %-42s %4d  Umar %3d  Uthman %3d  both %d" % (s, sum(c.values()), c["Umar"], c["Uthman"], c["both"]))
    one = collections.Counter(it["selected_by"][0] for it in items if len(it["selected_by"]) == 1)
    print("marked by one source only: %d %s" % (sum(one.values()), dict(one)))
    print("largest events (characters):", sorted(sizes, reverse=True)[:6], "| largest part:", max(sum(sizes[i] for i in p) for p in parts))
    if count_only:
        return

    d = os.path.join(an, "focal", "in")
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.startswith("R") and (f.endswith(".jsonl") or f.endswith(".txt")):
            os.remove(os.path.join(d, f))
    manifest, table = [], []
    for b, bparts in enumerate(batches, 1):
        name = "R%02d" % b
        serial, lines = 0, []
        for k, part in enumerate(bparts, 1):
            pitems = []
            for i in part:
                serial += 1
                it = dict(items[i], item="%s-%02d" % (name, serial), part=k)
                pitems.append(it)
                lines.append({"item": it["item"], "part": k, "event_id": it["event_id"], "caliph": it["caliph"],
                              "selected_by": it["selected_by"], "reports": it["reports"]})
                table.append({"batch": name, "part": k, "item": it["item"], "event_id": it["event_id"], "caliph": it["caliph"],
                              "selected_by": "; ".join(it["selected_by"]), "passages": len(RC.passages(it)), "characters": sizes[i]})
            text = RC.render(name, k, pitems)
            for it in pitems:                      # the reader's text must hold every row and no event id
                if it["event_id"] in text or any(r["row_id"] not in text for r in it["reports"]):
                    sys.exit("the text of %s part %d is not as it should be (%s)" % (name, k, it["item"]))
            with open(os.path.join(d, "%s.part%d.txt" % (name, k)), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        with open(os.path.join(d, name + ".jsonl"), "w", encoding="utf-8", newline="\n") as fh:
            for o in lines:
                fh.write(json.dumps(o, ensure_ascii=False) + "\n")
        manifest.append({"batch": name, "parts": [len(p) for p in bparts], "events": len(lines),
                         "characters": sum(sizes[i] for p in bparts for i in p),
                         "caliphs": dict(collections.Counter(o["caliph"] for o in lines))})
    if len({t["event_id"] for t in table}) != len(items) or len(table) != len(items):
        sys.exit("an event is missing from the batches or stands twice")
    with open(os.path.join(an, "focal", "response-selection.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)
    with open(os.path.join(an, "focal", "manifest-R.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"rules": "response_common.py, 29 Nov 2026", "events": len(items), "batches": manifest}, fh, indent=1)
    print("written: %d batches in %s; response-selection.csv; manifest-R.json" % (len(batches), d))


if __name__ == "__main__":
    main()
