"""Build batches for verifying key events against the Arabic. No AI involved.
  python -I make_verify_batches.py <evidence_dir> <analysis_dir>
Takes every event id named in section 7 ("To verify first") of the case memos, gathers the Arabic text of all its
reports, and writes <analysis_dir>/verify/in/Vxx.jsonl. Prints the batch ids as JSON.
"""
import sys, os, re, csv, json
sys.stdout.reconfigure(encoding="utf-8")
ev, an = sys.argv[1], sys.argv[2]
rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(ev, "evidence-table.csv"), encoding="utf-8-sig"))}
E = {e["event_id"]: e for e in csv.DictReader(open(os.path.join(ev, "events.csv"), encoding="utf-8-sig"))}
cache = {}
def arabic(r):
    stage = "stage1" if os.path.exists(os.path.join(ev, "stage1", "chunks", r["chunk"] + ".txt")) else "stage23"
    if (stage, r["chunk"]) not in cache:
        d = {}
        for line in open(os.path.join(ev, stage, "chunks", r["chunk"] + ".txt"), encoding="utf-8"):
            m = re.match(r"c?¶(\d+) \[[^\]]*\] (.*)", line.rstrip("\n"))
            if m: d[m.group(1)] = m.group(2)
        cache[(stage, r["chunk"])] = d
    return "\n".join(cache[(stage, r["chunk"])].get(p.strip(), "") for p in r["paras"].split(";"))
want, why = [], {}
md = os.path.join(an, "dossiers", "out")
for f in sorted(os.listdir(md)):
    t = open(os.path.join(md, f), encoding="utf-8").read()
    m = re.search(r"\n#+ *\**7\.?[^\n]*\n(.*)$", t, re.S)
    if not m: continue
    batch_hint = re.findall(r"EV-[A-Za-z]+-[A-Za-z]+(?:-[A-Za-z]+)?-\d+", t)
    for line in m.group(1).splitlines():
        for eid in re.findall(r"EV-[A-Za-z]+-[A-Za-z]+(?:-[A-Za-z]+)?-\d+-E\d+", line):
            if eid in E and eid not in why:
                want.append(eid); why[eid] = re.sub(r"\s+", " ", line).strip()[:300]
items = []
for eid in want:
    e = E[eid]
    rs = [rows[i.strip()] for i in e["row_ids"].split(";") if i.strip() in rows][:12]
    items.append({"event_id": eid, "label": e["label"], "caliph": e["caliph"], "machine_summary": e["summary"], "machine_differences": e["differences"],
                  "why_selected": why[eid],
                  "reports": [{"row_id": r["id"], "source": r["source_key"], "volume_page": r["volume_page"], "transmitter": r["transmitter"],
                               "paraphrase": r["quote_or_paraphrase"], "arabic_text": arabic(r)[:5000]} for r in rs]})
d = os.path.join(an, "verify", "in"); os.makedirs(d, exist_ok=True); os.makedirs(os.path.join(an, "verify", "out"), exist_ok=True)
for f in os.listdir(d):
    if f.endswith(".jsonl"): os.remove(os.path.join(d, f))
ids, cur, n = [], [], 0
def flush():
    global cur, n
    if cur:
        name = "V%02d" % (len(ids) + 1); ids.append(name)
        with open(os.path.join(d, name + ".jsonl"), "w", encoding="utf-8") as fh:
            for it in cur: fh.write(json.dumps(it, ensure_ascii=False) + "\n")
    cur, n = [], 0
for it in items:
    s = sum(len(r["arabic_text"]) + len(r["paraphrase"]) for r in it["reports"])
    if cur and (n + s > 45000 or len(cur) >= 14): flush()
    cur.append(it); n += s
flush()
print("events to verify: %d (reports %d) in %d batches" % (len(items), sum(len(i["reports"]) for i in items), len(ids)))
print(json.dumps(ids))
