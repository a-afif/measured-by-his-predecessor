"""Score the two machine checks of the census. No AI involved.
  python -I score_checks.py <evidence-table.csv> <evidence_dir>
Second reading: agreement between the first coding and the blind second coding, field by field, and the share of
paraphrases the second reader judged faithful / minor / wrong.
Audit: share of rows by severity, share of each field judged right, and the list of material errors.
Writes <evidence_dir>/check-results.md and <evidence_dir>/check-disagreements.csv.
"""
import sys, os, json, csv
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
table, ev = sys.argv[1], sys.argv[2]
rows = {r["id"]: r for r in csv.DictReader(open(table, encoding="utf-8-sig"))}

def load(kind):
    d = os.path.join(ev, kind, "out"); out, bad = [], 0
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        for line in open(os.path.join(d, f), encoding="utf-8"):
            line = line.strip()
            if not line: continue
            try: out.append(json.loads(line))
            except Exception: bad += 1
    return out, bad

def setof(v):
    if isinstance(v, list): return {str(x).strip() for x in v if str(x).strip()}
    return {x.strip() for x in str(v or "").split(";") if x.strip()}

L = []
re_rows, re_bad = load("recheck")
n = 0; agree = Counter(); para = Counter(); dis = []
for c in re_rows:
    r = rows.get(c.get("id"))
    if not r: continue
    n += 1
    para[c.get("paraphrase_check", "?")] += 1
    same = {"scope": r["scope"] == c.get("scope"), "caliph": r["caliph"] == c.get("caliph"),
            "transmitter": r["transmitter"].strip().lower() == str(c.get("transmitter", "")).strip().lower(),
            "province": r["province"] == c.get("province"), "tendency": r["tendency"] == c.get("tendency"),
            "instrument (identical set)": setof(r["instrument"]) == setof(c.get("instrument")),
            "instrument (at least one shared)": bool(setof(r["instrument"]) & setof(c.get("instrument")))}
    for k, v in same.items():
        agree[k] += v
        if not v and k != "instrument (at least one shared)":
            dis.append({"check": "second reading", "id": r["id"], "source": r["source_key"], "field": k.split(" (")[0],
                        "first": r.get(k.split(" (")[0], ""), "second": json.dumps(c.get(k.split(" (")[0]), ensure_ascii=False), "note": ""})
    if c.get("paraphrase_check") in ("minor", "wrong"):
        dis.append({"check": "second reading", "id": r["id"], "source": r["source_key"], "field": "paraphrase: " + c["paraphrase_check"],
                    "first": r["quote_or_paraphrase"], "second": "", "note": c.get("problem", "")})
L.append("# Results of the machine checks\n")
L.append("No human took part in these checks.\n")
L.append("## Second reading (blind re-coding by a second mid-tier run)\n")
L.append("Rows re-coded: %d (unparseable lines: %d).\n" % (n, re_bad))
if n:
    L.append("| Field | Agreement with the first coding |\n| --- | --- |")
    for k in ("scope", "caliph", "transmitter", "province", "tendency", "instrument (identical set)", "instrument (at least one shared)"):
        L.append("| %s | %d of %d (%.1f%%) |" % (k, agree[k], n, 100 * agree[k] / n))
    L.append("\nParaphrase as judged by the second reader: " + ", ".join("%s %d (%.1f%%)" % (k, v, 100 * v / n) for k, v in para.most_common()) + ".\n")

au_rows, au_bad = load("audit")
m = 0; sev = Counter(); par = Counter(); ok = Counter(); material = []
FIELDS = ["caliph_ok", "scope_ok", "transmitter_ok", "instrument_ok", "province_ok", "tendency_ok", "year_ok", "persons_ok"]
for c in au_rows:
    r = rows.get(c.get("id"))
    if not r: continue
    m += 1; sev[c.get("severity", "?")] += 1; par[c.get("paraphrase", "?")] += 1
    for f in FIELDS: ok[f] += bool(c.get(f, True))
    if c.get("severity") in ("minor", "material") or c.get("paraphrase") in ("minor", "wrong"):
        dis.append({"check": "audit", "id": r["id"], "source": r["source_key"], "field": "severity: %s; paraphrase: %s" % (c.get("severity"), c.get("paraphrase")),
                    "first": r["quote_or_paraphrase"], "second": ", ".join(f[:-3] for f in FIELDS if not c.get(f, True)), "note": c.get("errors", "")})
    if c.get("severity") == "material": material.append((r["id"], r["source_key"], r["volume_page"], c.get("errors", "")))
L.append("## Audit (open verification by a top-tier model)\n")
L.append("Rows audited: %d (unparseable lines: %d).\n" % (m, au_bad))
if m:
    L.append("| Result | Rows |\n| --- | --- |")
    for k in ("none", "minor", "material"): L.append("| Severity: %s | %d (%.1f%%) |" % (k, sev[k], 100 * sev[k] / m))
    for k in ("faithful", "minor", "wrong"): L.append("| Paraphrase: %s | %d (%.1f%%) |" % (k, par[k], 100 * par[k] / m))
    L.append("\n| Field | Judged right |\n| --- | --- |")
    for f in FIELDS: L.append("| %s | %d of %d (%.1f%%) |" % (f[:-3], ok[f], m, 100 * ok[f] / m))
    L.append("\n### Material errors\n")
    for i, s, vp, e in material: L.append("- **%s** (%s, %s): %s" % (i, s, vp, e))
    if not material: L.append("None.")
open(os.path.join(ev, "check-results.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
with open(os.path.join(ev, "check-disagreements.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["check", "id", "source", "field", "first", "second", "note"]); w.writeheader(); w.writerows(dis)
print("\n".join(L))
