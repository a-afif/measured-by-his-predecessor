"""Check extraction rows against their chunk. No AI involved.
  python -I validate_rows.py <chunk.txt> <rows.jsonl> [--sample N]
Checks: valid JSON; cited paragraphs exist in the chunk; arabic_snippet occurs verbatim in a cited paragraph
(exact, then with vowel marks ignored); volume_page agrees with the chunk; fields use the controlled lists;
every non-heading paragraph is covered by exactly one row.  --sample N prints N random in-scope rows with their text.
"""
import sys, os, re, json, random
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus as C

PROV = {"Madinah", "Makkah", "Kufa", "Basra", "Syria", "Egypt", "Jazirah", "Yemen", "Bahrain-Oman", "Persia-Khurasan", "Armenia-Adharbayjan", "Ifriqiya", "general"}
INSTR = {"fiscal or legal ruling", "appointment terms", "consultation", "letter of instruction", "letter of query or reprimand", "inspection or envoy", "complaint heard",
         "summons to Madinah", "Hajj accountability session", "wealth recorded or audited", "confiscation or sharing of wealth", "removal", "punishment",
         "rotation", "separation of military and fiscal posts", "revenue target or remittance", "stipend or grant decision",
         "land grant or reserved pasture", "public address", "handling of a critic", "appointment", "none"}
LENS = {"shura", "amanah", "adl", "hisbah-muhasabah", "maslahah", "none"}

chunk, rows_path = sys.argv[1], sys.argv[2]
sample = int(sys.argv[sys.argv.index("--sample") + 1]) if "--sample" in sys.argv else 0
paras = {}
for line in open(chunk, encoding="utf-8"):
    m = re.match(r"(c?)¶(\d+) \[([^\]]*)\] (.*)", line.rstrip("\n"))
    if m:
        paras[int(m.group(2))] = {"page": m.group(3), "text": m.group(4), "head": m.group(4).startswith("## ") or m.group(1) == "c"}
rows, bad_json = [], 0
for i, line in enumerate(open(rows_path, encoding="utf-8"), 1):
    line = line.strip()
    if not line: continue
    try: rows.append(json.loads(line))
    except Exception as e:
        bad_json += 1; print("line %d: invalid JSON (%s)" % (i, str(e)[:60]))
problems = {"para missing": 0, "snippet not found": 0, "snippet only matches without vowel marks": 0, "snippet length": 0,
            "page mismatch": 0, "bad province": 0, "bad instrument": 0, "bad lens": 0, "bad caliph": 0, "bad domain": 0, "missing field": 0}
covered = {}
detail = []
for k, r in enumerate(rows, 1):
    ps = r.get("paras") or []
    if not ps or any(p not in paras for p in ps):
        problems["para missing"] += 1; detail.append("row %d: paras %s not in chunk" % (k, ps)); continue
    for p in ps: covered[p] = covered.get(p, 0) + 1
    sn = (r.get("arabic_snippet") or "").strip()
    texts = [paras[p]["text"] for p in ps]
    if not any(sn and sn in t for t in texts):
        if sn and any(C.norm(sn) in C.norm(t) for t in texts):
            problems["snippet only matches without vowel marks"] += 1
        else:
            problems["snippet not found"] += 1; detail.append("row %d ¶%s: snippet not found: %s" % (k, ps, sn[:70]))
    if not 6 <= len(sn.split()) <= 24: problems["snippet length"] += 1
    vp = str(r.get("volume_page", ""))
    first = paras[ps[0]]["page"].split("-")[0]
    if first not in ("?", "0/0") and first not in vp: problems["page mismatch"] += 1; detail.append("row %d: volume_page %r vs chunk %r" % (k, vp, first))
    if r.get("scope") in ("in", "context"):
        need = ["caliph", "domain", "event", "year_AH", "transmitter", "paraphrase", "contested", "province", "instrument", "tendency"]
        if any(f not in r for f in need): problems["missing field"] += 1
        if r.get("province") not in PROV: problems["bad province"] += 1
        if any(x not in INSTR for x in (r.get("instrument") or [])): problems["bad instrument"] += 1
        if r.get("caliph") not in ("Umar", "Uthman", "both"): problems["bad caliph"] += 1
        if not all(isinstance(d, int) and 1 <= d <= 6 for d in (r.get("domain") or [0])): problems["bad domain"] += 1
body = [n for n, p in paras.items() if not p["head"]]
unc = [n for n in body if n not in covered]; dup = [n for n, c in covered.items() if c > 1]
ins = [r for r in rows if r.get("scope") == "in"]
ctx = [r for r in rows if r.get("scope") == "context"]
print("rows: %d (in scope %d, context %d, out of scope %d) | invalid JSON lines: %d" % (len(rows), len(ins), len(ctx), len(rows) - len(ins) - len(ctx), bad_json))
print("paragraph coverage: %d of %d body paragraphs covered; uncovered %d %s; in more than one row %d %s" % (len(body) - len(unc), len(body), len(unc), unc[:12], len(dup), dup[:12]))
print("problems:", {k: v for k, v in problems.items() if v} or "none")
for d in detail[:15]: print("  ", d)
if ins:
    from collections import Counter
    print("in-scope by caliph:", dict(Counter(r.get("caliph") for r in ins)), "| transmitters:", dict(Counter(r.get("transmitter") for r in ins).most_common(8)))
    print("instruments:", dict(Counter(x for r in ins for x in (r.get("instrument") or [])).most_common(10)))
    print("bears_on:", dict(Counter("%s %s" % (b.get("code"), b.get("direction")) for r in ins for b in (r.get("bears_on") or []))))
if sample and ins:
    random.seed(7)
    for r in random.sample(ins, min(sample, len(ins))):
        print("\n--- SAMPLE row ¶%s [%s] %s | %s | dom %s | %s | %s | instr %s | tend %s | lens %s%s | contested %s | flags %s"
              % (r["paras"], r.get("volume_page"), r.get("caliph"), r.get("year_AH"), r.get("domain"), r.get("province"), r.get("transmitter"),
                 r.get("instrument"), r.get("tendency"), r.get("lens"), "(in source)" if r.get("lens_in_source") else "", r.get("contested"), r.get("flag")))
        print("EVENT:", r.get("event")); print("PARAPHRASE:", r.get("paraphrase")); print("BEARS ON:", r.get("bears_on")); print("NOTES:", r.get("notes"))
        print("CHAIN:", r.get("chain")); print("TEXT:", " ".join(paras[p]["text"] for p in r["paras"])[:1500])
