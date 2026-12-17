"""Build the input batches for the two machine checks of stage 1. No AI involved.
  python -I make_check_batches.py <evidence-table.csv> <chunks_dir> <audit-sample.csv> <evidence_dir>
1. recheck: a 25% random sample of rows with scope in/context. The checker sees only the Arabic text and the paraphrase,
   and codes the other fields again without seeing the first coding (blind second reading).
2. audit:   the 254-row audit sample. The checker sees the Arabic text and everything that was recorded, and verifies it.
Writes <evidence_dir>/recheck/in/Bxx.jsonl and <evidence_dir>/audit/in/Axx.jsonl and prints the batch ids.
"""
import sys, os, re, csv, json, random
sys.stdout.reconfigure(encoding="utf-8")
table, chunks_dir, audit_csv, ev = sys.argv[1:5]
rows = list(csv.DictReader(open(table, encoding="utf-8-sig")))
cache, ctx = {}, {}
def text_of(chunk, paras):
    if chunk not in cache:
        d = {}
        for line in open(os.path.join(chunks_dir, chunk + ".txt"), encoding="utf-8"):
            if line.startswith("CONTEXT:"): ctx[chunk] = line.split(":", 1)[1].strip().split(" Tier A")[0]
            m = re.match(r"c?¶(\d+) \[[^\]]*\] (.*)", line.rstrip("\n"))
            if m: d[m.group(1)] = m.group(2)
        cache[chunk] = d
    return "\n".join(cache[chunk].get(p.strip(), "") for p in paras.split(";"))

def batches(items, budget, cap):
    out, cur, size = [], [], 0
    for it in items:
        n = len(it["arabic_text"]) + len(it.get("paraphrase", ""))
        if cur and (size + n > budget or len(cur) >= cap):
            out.append(cur); cur, size = [], 0
        cur.append(it); size += n
    if cur: out.append(cur)
    return out

def dump(kind, prefix, groups):
    d = os.path.join(ev, kind, "in"); os.makedirs(d, exist_ok=True); os.makedirs(os.path.join(ev, kind, "out"), exist_ok=True)
    ids = []
    for i, g in enumerate(groups, 1):
        bid = "%s%02d" % (prefix, i); ids.append(bid)
        with open(os.path.join(d, bid + ".jsonl"), "w", encoding="utf-8") as fh:
            for it in g: fh.write(json.dumps(it, ensure_ascii=False) + "\n")
    return ids

elig = [r for r in rows if r["scope"] in ("in", "context")]
rng = random.Random(1447)
samp = sorted(rng.sample(elig, round(len(elig) * 0.25)), key=lambda r: r["id"])
re_items = [{"id": r["id"], "source": r["source_key"], "where": ctx.get(r["chunk"], "") or (text_of(r["chunk"], r["paras"]) and ctx.get(r["chunk"], "")),
             "annal_year": r["annal_year"], "arabic_text": text_of(r["chunk"], r["paras"])[:6000], "paraphrase": r["quote_or_paraphrase"]} for r in samp]
re_ids = dump("recheck", "B", batches(re_items, 42000, 75))

byid = {r["id"]: r for r in rows}
au_rows = [byid[a["id"]] for a in csv.DictReader(open(audit_csv, encoding="utf-8-sig"))]
keep = ["caliph", "scope", "year_AH", "annal_year", "transmitter", "chain", "province", "persons", "instrument", "tendency", "contested (y/n)", "event", "flag", "notes"]
au_items = [{"id": r["id"], "source": r["source_key"], "where": (text_of(r["chunk"], r["paras"]) and ctx.get(r["chunk"], "")),
             "arabic_text": text_of(r["chunk"], r["paras"])[:9000], "paraphrase": r["quote_or_paraphrase"], "recorded": {k: r[k] for k in keep}} for r in au_rows]
au_ids = dump("audit", "A", batches(au_items, 40000, 45))
print("recheck: %d rows in %d batches: %s" % (len(re_items), len(re_ids), json.dumps(re_ids)))
print("audit:   %d rows in %d batches: %s" % (len(au_items), len(au_ids), json.dumps(au_ids)))
