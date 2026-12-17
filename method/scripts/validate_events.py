"""Check an events output file against its input batch. No AI involved.
  python -I validate_events.py <in.jsonl> <out.jsonl>
Every input row id must appear in exactly one event's row_ids; no unknown ids; required fields present.
"""
import sys, json
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
ids = [json.loads(l)["id"] for l in open(sys.argv[1], encoding="utf-8") if l.strip() and '"id"' in l]
evs, bad = [], 0
for i, l in enumerate(open(sys.argv[2], encoding="utf-8"), 1):
    l = l.strip()
    if not l: continue
    try: evs.append(json.loads(l))
    except Exception as e:
        bad += 1; print("line %d: invalid JSON (%s)" % (i, str(e)[:60]))
need = ["event_id", "label", "caliph", "province", "year_AH", "year_basis", "caliph_acted", "instruments", "persons", "row_ids", "versions", "differences", "summary"]
missing_fields = sum(1 for e in evs if any(k not in e for k in need))
c = Counter(r for e in evs for r in (e.get("row_ids") or []))
unassigned = [i for i in ids if c[i] == 0]; twice = [i for i in ids if c[i] > 1]; unknown = [i for i in c if i not in set(ids)]
dup_ids = [k for k, v in Counter(e.get("event_id") for e in evs).items() if v > 1]
print("input rows: %d | events: %d | invalid JSON lines: %d | events missing a field: %d" % (len(ids), len(evs), bad, missing_fields))
print("rows not assigned: %d %s" % (len(unassigned), unassigned[:15]))
print("rows in more than one event: %d %s" % (len(twice), twice[:15]))
print("unknown row ids: %d %s | duplicate event ids: %d" % (len(unknown), unknown[:10], len(dup_ids)))
print("RESULT:", "clean" if not (bad or missing_fields or unassigned or twice or unknown or dup_ids) else "PROBLEMS")
