"""Build the batches for the re-reading of reported checks on officials (module K).

Usage:  python -I make_control_batches.py <evidence_dir> <analysis_dir> [n_batches]

Selects every event of Umar or Uthman in which the caliph acts and which the first coding marked with
"letter of query or reprimand", "wealth recorded or audited" or "confiscation or sharing of wealth".
The reader is given the Arabic of each report, the event label and the first summary, and decides what
kind of act it is (see method/control-reading-instructions.md).
Writes <analysis_dir>/focal/in/K01.jsonl ... and prints the sizes.
"""
import csv
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ev, an = sys.argv[1], sys.argv[2]
NB = int(sys.argv[3]) if len(sys.argv) > 3 else 3
CODES = {"letter of query or reprimand", "wealth recorded or audited", "confiscation or sharing of wealth"}

rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(ev, "evidence-table.csv"), encoding="utf-8-sig"))}
E = list(csv.DictReader(open(os.path.join(ev, "events.csv"), encoding="utf-8-sig")))
P = {p["event_id"]: p for p in csv.DictReader(open(os.path.join(an, "periods.csv"), encoding="utf-8-sig"))}
cache = {}


def arabic(r):
    stage = "stage1" if os.path.exists(os.path.join(ev, "stage1", "chunks", r["chunk"] + ".txt")) else "stage23"
    k = (stage, r["chunk"])
    if k not in cache:
        d = {}
        for line in open(os.path.join(ev, stage, "chunks", r["chunk"] + ".txt"), encoding="utf-8"):
            m = re.match(r"c?¶(\d+) \[[^\]]*\] (.*)", line.rstrip("\n"))
            if m:
                d[m.group(1)] = m.group(2)
        cache[k] = d
    return "\n".join(cache[k].get(p.strip(), "") for p in r["paras"].split(";"))


def ins(e):
    return {x.strip() for x in e["instruments"].split(";") if x.strip()}


sel = [e for e in E if e["caliph"] in ("Umar", "Uthman") and e["caliph_acted"] == "true" and ins(e) & CODES]
sel.sort(key=lambda e: (e["caliph"], e["event_id"]))
items = []
for e in sel:
    reps = []
    for i in [x.strip() for x in e["row_ids"].split(";") if x.strip() in rows][:12]:
        r = rows[i]
        reps.append({"row_id": r["id"], "source": r["source_key"], "page": r["volume_page"], "transmitter": r["transmitter"], "arabic_text": arabic(r)[:5000]})
    p = P.get(e["event_id"], {})
    items.append({"event_id": e["event_id"], "caliph": e["caliph"], "label": e["label"], "machine_summary": e["summary"],
                  "first_codes": sorted(ins(e) & CODES), "period": p.get("period", ""), "dating": p.get("tier", ""), "reports": reps})
os.makedirs(os.path.join(an, "focal", "in"), exist_ok=True)
# deal the events into batches so that each batch has both caliphs
batches = [[] for _ in range(NB)]
for i, it in enumerate(items):
    batches[i % NB].append(it)
for b, lst in enumerate(batches, 1):
    path = os.path.join(an, "focal", "in", "K%02d.jsonl" % b)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for it in lst:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")
    print("K%02d" % b, len(lst), "events", sum(len(json.dumps(it, ensure_ascii=False)) for it in lst), "chars",
          {c: sum(1 for it in lst if it["caliph"] == c) for c in ("Umar", "Uthman")})
print("events selected:", len(items), {c: sum(1 for it in items if it["caliph"] == c) for c in ("Umar", "Uthman")})
