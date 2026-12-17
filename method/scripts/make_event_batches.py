"""Build input batches for three jobs on the merged evidence table. No AI involved.
  python -I make_event_batches.py <evidence-table.csv> <evidence_dir>
1. fix:       rows judged wrong or material by the second reading or the audit, with the Arabic and the checker's note.
2. events:    every in-scope and context row, sliced by caliph and theme (and province where events are province-bound)
              and sorted so that parallel reports sit together, for grouping into events.
3. officials: per province, the rows about appointments, removals and oversight, for building tenure lists.
Writes <evidence_dir>/{fix,events,officials}/in/*.jsonl and prints the batch ids as JSON.
"""
import sys, os, re, csv, json
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
table, ev = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(table, encoding="utf-8-sig")))
byid = {r["id"]: r for r in rows}
def S(v): return [x.strip() for x in (v or "").split(";") if x.strip()]

cache = {}
def arabic(r):
    stage = "stage1" if os.path.exists(os.path.join(ev, "stage1", "chunks", r["chunk"] + ".txt")) else "stage23"
    key = (stage, r["chunk"])
    if key not in cache:
        d = {}
        for line in open(os.path.join(ev, stage, "chunks", r["chunk"] + ".txt"), encoding="utf-8"):
            m = re.match(r"c?¶(\d+) \[[^\]]*\] (.*)", line.rstrip("\n"))
            if m: d[m.group(1)] = m.group(2)
        cache[key] = d
    return "\n".join(cache[key].get(p, "") for p in S(r["paras"]))

_cleared = set()
def dump(kind, name, items):
    d = os.path.join(ev, kind, "in"); os.makedirs(d, exist_ok=True); os.makedirs(os.path.join(ev, kind, "out"), exist_ok=True)
    if kind not in _cleared:            # regenerate from scratch: drop batch files this script wrote on an earlier run
        for f in os.listdir(d):
            if f.endswith(".jsonl"): os.remove(os.path.join(d, f))
        _cleared.add(kind)
    with open(os.path.join(d, name + ".jsonl"), "w", encoding="utf-8") as fh:
        for it in items: fh.write(json.dumps(it, ensure_ascii=False) + "\n")

def pack(items, budget, cap, size=lambda it: len(json.dumps(it, ensure_ascii=False))):
    out, cur, n = [], [], 0
    for it in items:
        s = size(it)
        if cur and (n + s > budget or len(cur) >= cap): out.append(cur); cur, n = [], 0
        cur.append(it); n += s
    if cur: out.append(cur)
    return out

# ---------------- 1. fix ----------------
notes = defaultdict(list)
p = os.path.join(ev, "check-disagreements.csv")
for d in csv.DictReader(open(p, encoding="utf-8-sig")):
    f = d["field"]
    if "paraphrase: wrong" in f or "severity: material" in f:
        notes[d["id"]].append("%s: %s" % (d["check"], d["note"]))
KEEP = ["caliph", "scope", "year_AH", "annal_year", "transmitter", "chain", "province", "persons", "instrument", "tendency", "contested (y/n)", "event", "flag"]
fix = [{"id": i, "source": byid[i]["source_key"], "arabic_text": arabic(byid[i])[:9000], "paraphrase": byid[i]["quote_or_paraphrase"],
        "recorded": {k: byid[i][k] for k in KEEP}, "checker_notes": n} for i, n in sorted(notes.items()) if i in byid]
fix_ids = []
for k, g in enumerate(pack(fix, 60000, 30), 1):
    fix_ids.append("F%02d" % k); dump("fix", "F%02d" % k, g)

# ---------------- 2. events ----------------
OFF = {"appointment", "appointment terms", "removal", "rotation", "inspection or envoy", "complaint heard", "summons to Madinah", "wealth recorded or audited",
       "confiscation or sharing of wealth", "letter of query or reprimand", "separation of military and fiscal posts", "Hajj accountability session"}
FIS = {"fiscal or legal ruling", "stipend or grant decision", "revenue target or remittance", "land grant or reserved pasture"}
def theme(r):
    ins, dom = set(S(r["instrument"])), set(S(r["domain"]))
    if ins & OFF: return "OFF"
    if "handling of a critic" in ins: return "DIS"
    if ins & FIS: return "FIS"
    if ins & {"consultation", "public address", "letter of instruction", "punishment"}: return "LEAD" if "6" not in dom else "DIS"
    if "6" in dom: return "DIS"
    if "5" in dom: return "FIS"
    if dom & {"3", "4"}: return "OFF"
    return "LEAD"
def yr(r):
    for v in (r["year_AH"], r["annal_year"]):
        m = re.search(r"\d+", v or "")
        if m: return int(m.group(0))
    return 99
elig = [r for r in rows if r["scope"] in ("in", "context")]
slices = defaultdict(list)
for r in elig:
    cal = r["caliph"] if r["caliph"] in ("Umar", "Uthman") else "Both"
    t = theme(r)
    prov = r["province"] if t in ("OFF", "DIS") else ""
    if prov in ("Jazirah",): prov = "Syria"
    if prov in ("Ifriqiya",): prov = "Egypt"
    if prov in ("Armenia-Adharbayjan",): prov = "Persia-Khurasan"
    if prov in ("Makkah", "Yemen", "Bahrain-Oman"): prov = "Arabia"
    if cal == "Both": t, prov = "ALL", ""
    slices[(cal, t, prov)].append(r)
ev_ids, n_rows = [], 0
for (cal, t, prov), rs in sorted(slices.items()):
    rs.sort(key=lambda r: ((S(r["persons"]) or ["~"])[0].lower(), yr(r), r["id"]))
    items = [{"id": r["id"], "scope": r["scope"], "source": r["source_key"], "transmitter": r["transmitter"], "year_AH": r["year_AH"], "annal_year": r["annal_year"],
              "province": r["province"], "persons": r["persons"], "instrument": r["instrument"], "tendency": r["tendency"], "flag": r["flag"],
              "label": r["event"], "paraphrase": r["quote_or_paraphrase"][:650]} for r in rs]
    for k, g in enumerate(pack(items, 95000, 160), 1):
        name = "EV-%s-%s%s-%02d" % (cal[:3].upper(), t, ("-" + prov.split("-")[0][:6]) if prov else "", k)
        ev_ids.append(name); n_rows += len(g)
        dump("events", name, [{"slice": "caliph %s; theme %s%s" % (cal, t, ("; province " + prov) if prov else "")}] + g)

# ---------------- 3. officials ----------------
of_ids = []
groups = {"Kufa": ["Kufa"], "Basra": ["Basra"], "Syria-Jazirah": ["Syria", "Jazirah"], "Egypt-Ifriqiya": ["Egypt", "Ifriqiya"],
          "Arabia": ["Makkah", "Yemen", "Bahrain-Oman"], "East": ["Persia-Khurasan", "Armenia-Adharbayjan"], "Madinah-general": ["Madinah", "general"]}
for gname, provs in groups.items():
    rs = [r for r in elig if r["province"] in provs and (set(S(r["instrument"])) & (OFF | {"punishment"}) or r["source_key"].startswith("Khalifah"))]
    if gname == "Madinah-general":
        rs = [r for r in rs if set(S(r["instrument"])) & {"appointment", "appointment terms", "removal", "rotation", "separation of military and fiscal posts"}]
    for cal in ("Umar", "Uthman"):
        part = sorted([r for r in rs if r["caliph"] in (cal, "both")], key=lambda r: (yr(r), r["id"]))
        items = [{"id": r["id"], "scope": r["scope"], "source": r["source_key"], "transmitter": r["transmitter"], "year_AH": r["year_AH"], "annal_year": r["annal_year"],
                  "province": r["province"], "persons": r["persons"], "instrument": r["instrument"], "flag": r["flag"], "paraphrase": r["quote_or_paraphrase"][:600]} for r in part]
        for k, g in enumerate(pack(items, 62000, 150), 1):
            name = "OF-%s-%s-%02d" % (gname, cal, k); of_ids.append(name)
            dump("officials", name, [{"slice": "provinces %s; caliph %s; part %d" % (", ".join(provs), cal, k)}] + g)
print("fix rows %d; event rows %d; batches:" % (len(fix), n_rows))
print(json.dumps({"fix": fix_ids, "events": ev_ids, "officials": of_ids}))
