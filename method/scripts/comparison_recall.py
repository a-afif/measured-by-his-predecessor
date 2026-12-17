# -*- coding: utf-8 -*-
"""Recall check on the comparison reading (module X).

Module X read 138 events chosen by the first coding, of which 80 set the two
caliphs side by side. A report in which Umar's practice is held up to Uthman
(Ibn Shabba 3/1032, the word of Abd al-Rahman ibn Awf) was found on 16 Dec 2026
in the census but outside those 138. This tool looks for others: it searches
the Arabic of every event of Uthman's reign that module X did not read for
words that hold an earlier caliph's practice up to him.

Usage:
  python -I -X utf8 method/scripts/comparison_recall.py <root> list <out.tsv>
  python -I -X utf8 method/scripts/comparison_recall.py <root> show <event id> [<chars>]

It reads only; the list goes to the file named.
"""
import csv
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import response_common as rc  # noqa: E402

DIAC = re.compile(u"[ً-ٰٟـ]")


def norm(s):
    s = DIAC.sub(u"", s)
    s = re.sub(u"[إأآٱ]", u"ا", s)
    return u" ".join(s.split())


# words that hold an earlier caliph's practice up as the measure
PATTERNS = [
    (u"sunnah/sirah of Umar", u"(سنة|سيرة|سنن|هدي|طريقة|فعل) عمر"),
    (u"sunnah/sirah of the two", u"(سنة|سيرة|سنن|هدي|فعل) (ابي بكر|الشيخين|صاحبيك|صاحبيه|الخليفتين|من كان قبلك|من قبلك)"),
    (u"your two companions", u"صاحبيك|صاحباك|صاحبيه|الشيخين|الخليفتين من قبل|اللذين من قبلك|اللذين كانا قبلك"),
    (u"as Umar did", u"(كما|مثل ما|ما) (فعل|صنع|كان يفعل|كان يصنع) عمر"),
    (u"Umar did not", u"(لم يفعله|لم يفعل|لم يصنعه|ما فعله|ما صنعه|لم يكن) عمر"),
    (u"Umar used to", u"(كان|وكان|قد كان) عمر (لا|لم|يفعل|يصنع|يقول)"),
    (u"before you", u"من كان قبلك|من قبلك من|الذين قبلك|خالفت|خالف (سنة|سيرة|من)"),
    (u"bear what Umar bore", u"يطيق|اطيق|نطيق|استطيع"),
]
PATS = [(n, re.compile(p)) for n, p in PATTERNS]
UMAR = re.compile(u"عمر|ابي بكر|ابا بكر|ابو بكر|صاحبي|الشيخين|قبلك")


def load(root):
    ev = {r["event_id"]: r for r in csv.DictReader(open(os.path.join(root, "evidence", "events.csv"), encoding="utf-8-sig"))}
    rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(root, "evidence", "evidence-table.csv"), encoding="utf-8-sig"))}
    read = set()
    for f in glob.glob(os.path.join(root, "analysis", "focal", "in", "X*.jsonl")):
        for line in open(f, encoding="utf-8"):
            line = line.strip()
            if line:
                d = json.loads(line)
                read.add(d.get("event_id") or d.get("event"))
    return ev, rows, read


def texts(root, e, rows):
    out = []
    seen = set()
    for rid in [x.strip() for x in e["row_ids"].replace(",", ";").split(";") if x.strip()]:
        r = rows.get(rid)
        if not r or r["scope"] == "out":
            continue
        t = u" ".join(rc.arabic(os.path.join(root, "evidence"), r).split())
        if t in seen:
            continue
        seen.add(t)
        out.append((rid, r, t))
    return out


def hit_events(root, ev, rows, read):
    """The events of Uthman's reign, or of both, outside module X, in which a pattern is found."""
    out = {}
    n_ev = n_unread = 0
    for eid, e in sorted(ev.items()):
        if e["caliph"] not in ("Uthman", "both"):
            continue
        n_ev += 1
        if eid in read:
            continue
        n_unread += 1
        for rid, r, t in texts(root, e, rows):
            nt = norm(t)
            for name, pat in PATS:
                for m in pat.finditer(nt):
                    win = nt[max(0, m.start() - 110): m.end() + 110]
                    if name in (u"bear what Umar bore", u"before you") and not UMAR.search(win):
                        continue
                    out.setdefault(eid, set()).add(rid)
    return out, n_ev, n_unread


def results(root, ev, rows, read, decisions, out):
    """Join the hand decisions to the hits and write the note. Stops if a hit has no decision or the reverse."""
    import collections
    from ways import ways
    hits, n_ev, n_unread = hit_events(root, ev, rows, read)
    dec = list(csv.DictReader(open(decisions, encoding="utf-8-sig")))
    if {d["event_id"] for d in dec} != set(hits):
        sys.exit("decisions do not match the hits: missing %s, extra %s"
                 % (sorted(set(hits) - {d["event_id"] for d in dec}), sorted({d["event_id"] for d in dec} - set(hits))))
    L = ["# Recall check on the comparison reading (16 Dec 2026)", "",
         "Made by `method/scripts/comparison_recall.py . results`. Found after the paper's counts were made: exploratory,",
         "and reported as such. The search uses fixed word patterns, so what it finds is itself a floor.", "",
         "- Events of Uthman's reign or of both caliphs: %d. Read by the comparison reading (module X): %d. Not read: %d."
         % (n_ev, n_ev - n_unread, n_unread),
         "- Events not read in which a pattern is found: %d." % len(hits)]
    kinds = collections.Counter(d["decision"] for d in dec)
    L.append("- Decisions: " + "; ".join("%s %d" % (k, v) for k, v in sorted(kinds.items())) + ".")
    added = [d for d in dec if d["decision"] == "added"]
    strict = {}
    for d in dec:
        e = ev[d["event_id"]]
        # the strict way is taken on the reports that carry the words, not on the event's other reports
        reps = [rows[i] for i in sorted(hits[d["event_id"]])]
        strict[d["event_id"]] = "yes" if "strict" in ways(reps) else "no"
    by = collections.Counter(d["invoked_by"] for d in added)
    by_s = collections.Counter(d["invoked_by"] for d in added if strict[d["event_id"]] == "yes")
    L.append("- Added events by who holds the earlier practice up: " + "; ".join(
        "%s %d (strict %d)" % (k, v, by_s.get(k, 0)) for k, v in sorted(by.items(), key=lambda x: -x[1])) + ".")
    L.append("- Of the added events, %d touch manner." % sum(1 for d in added if d["manner"] == "yes"))
    L += ["", "The strict count is taken on the reports that carry the words.", "",
          "| Event | Decision | Held up by | Strict count | Report with the words | Note |", "|---|---|---|---|---|---|"]
    for d in dec:
        e = ev[d["event_id"]]
        src = sorted({rows[i]["source_key"].split(",")[0] + " (" + (rows[i]["transmitter"] or "none")[:28] + ")"
                      for i in hits[d["event_id"]]})
        L.append("| %s | %s | %s | %s | %s | %s |" % (d["event_id"], d["decision"], d["invoked_by"] or "-", strict[d["event_id"]],
                                                    "; ".join(src)[:160], d["note"]))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L[:12]))


def main():
    root, cmd = sys.argv[1], sys.argv[2]
    ev, rows, read = load(root)
    if cmd == "show":
        e = ev[sys.argv[3]]
        limit = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
        print(e["event_id"], "|", e["caliph"], "|", e.get("label", ""))
        for rid, r, t in texts(root, e, rows):
            print("\n--- %s | %s %s | %s" % (rid, r["source_key"], r["volume_page"], r["transmitter"][:70]))
            print(t[:limit] + (" [...]" if len(t) > limit else ""))
        return
    if cmd == "results":
        results(root, ev, rows, read, sys.argv[3], sys.argv[4])
        return
    out = sys.argv[3]
    n_ev = n_unread = 0
    hits = []
    for eid, e in sorted(ev.items()):
        if e["caliph"] not in ("Uthman", "both"):
            continue
        n_ev += 1
        if eid in read:
            continue
        n_unread += 1
        for rid, r, t in texts(root, e, rows):
            nt = norm(t)
            for name, pat in PATS:
                for m in pat.finditer(nt):
                    win = nt[max(0, m.start() - 110): m.end() + 110]
                    if name == u"bear what Umar bore" and not UMAR.search(win):
                        continue
                    if name == u"before you" and not UMAR.search(win):
                        continue
                    hits.append((eid, rid, r["source_key"], r["volume_page"], r["transmitter"][:40], name, win, e.get("label", "")[:90]))
    with open(out, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["event_id", "row", "source", "page", "transmitter", "pattern", "window", "label"])
        w.writerows(hits)
    evs = sorted({h[0] for h in hits})
    print("events of Uthman or of both: %d; not read by module X: %d" % (n_ev, n_unread))
    print("hits: %d in %d events -> %s" % (len(hits), len(evs), out))
    by = {}
    for h in hits:
        by.setdefault(h[5], set()).add(h[0])
    for k, v in by.items():
        print("  %-26s %d events" % (k, len(v)))


if __name__ == "__main__":
    main()
