"""Validate every rows file against its chunk and merge the valid rows into one table. No AI involved.
  python -I merge_rows.py <chunks_dir> <rows_dir> <out_csv>
A row is kept only if its paragraphs exist in the chunk and its Arabic snippet is found verbatim in a cited paragraph
(vowel marks may differ). Rejected rows are listed in <out_csv>.rejected.jsonl. Prints per-chunk and overall statistics.
"""
import sys, os, re, json, csv
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus as C

SOURCE = {"TAB": "al-Tabari, Tarikh", "SHB": "Ibn Shabba, Tarikh al-Madinah", "ANS": "al-Baladhuri, Ansab al-Ashraf", "ISD": "Ibn Sa'd, al-Tabaqat",
          "KHA": "Khalifah, Tarikh", "IAH": "Ibn Abd al-Hakam, Futuh Misr", "KIN": "al-Kindi, al-Wulat", "YAQ": "al-Ya'qubi, Tarikh", "SAY": "Sayf ibn Umar, al-Fitnah"}
COLS = ["id", "caliph", "domain", "event", "year_AH", "source_key", "volume_page", "transmitter", "quote_or_paraphrase", "contested (y/n)",
        "opposing_view_source", "lens", "our_inference", "checked_by",
        "scope", "annal_year", "chain", "arabic_snippet", "province", "persons", "instrument", "chain_group", "parallel_group", "tendency",
        "grade_hadith", "bears_on", "flag", "notes", "chunk", "paras", "corpus_file"]

if len(sys.argv) >= 4 and os.path.isdir(sys.argv[1]) and os.path.isdir(sys.argv[2]):
    out_csv, stages = sys.argv[3], [(sys.argv[1], sys.argv[2])]          # old form: <chunks_dir> <rows_dir> <out_csv>
else:
    # new form: <out_csv> <stage_dir> [<stage_dir> ...], each holding chunks/ and rows/. Order fixes the row ids.
    out_csv, stages = sys.argv[1], [(os.path.join(d, "chunks"), os.path.join(d, "rows")) for d in sys.argv[2:]]
manifest = []
for cd, rd in stages:
    for m in json.load(open(os.path.join(cd, "manifest.json"), encoding="utf-8")):
        manifest.append({**m, "_chunks": cd, "_rows": rd})

def J(x):
    return "; ".join(str(v) for v in x) if isinstance(x, list) else ("" if x is None else str(x))

kept, rejected, missing, stats = [], [], [], []
for m in manifest:
    cid = m["id"]
    chunks_dir, rows_dir = m["_chunks"], m["_rows"]
    rp = os.path.join(rows_dir, cid + ".jsonl")
    if not os.path.exists(rp):
        missing.append(cid); continue
    paras, corpus_file = {}, ""
    for line in open(os.path.join(chunks_dir, cid + ".txt"), encoding="utf-8"):
        if line.startswith("CORPUS FILE:"): corpus_file = line.split(":", 1)[1].strip()
        mm = re.match(r"(c?)¶(\d+) \[([^\]]*)\] (.*)", line.rstrip("\n"))
        if mm: paras[int(mm.group(2))] = {"page": mm.group(3), "text": mm.group(4), "head": mm.group(4).startswith("## ") or mm.group(1) == "c"}
    n_ok = n_bad = 0; covered = set(); scopes = Counter()
    for ln, line in enumerate(open(rp, encoding="utf-8"), 1):
        line = line.strip()
        if not line: continue
        try: r = json.loads(line)
        except Exception:
            rejected.append({"chunk": cid, "line": ln, "why": "invalid JSON"}); n_bad += 1; continue
        ps = r.get("paras") or []
        sn = (r.get("arabic_snippet") or "").strip()
        if not ps or any(p not in paras for p in ps):
            rejected.append({"chunk": cid, "line": ln, "why": "paragraph not in chunk", "row": r}); n_bad += 1; continue
        if not sn or not any(C.norm(sn) in C.norm(paras[p]["text"]) for p in ps):
            rejected.append({"chunk": cid, "line": ln, "why": "snippet not found", "row": r}); n_bad += 1; continue
        covered.update(ps); n_ok += 1; scopes[r.get("scope", "?")] += 1
        code = cid.split("-")[0]
        kept.append({"caliph": r.get("caliph", ""), "domain": J(r.get("domain", "")), "event": r.get("event", ""), "year_AH": r.get("year_AH", ""),
                     "source_key": m.get("source", "").split(":")[0].split(" (the caliphate")[0] or SOURCE.get(code, code), "volume_page": r.get("volume_page", "") + " (corpus)", "transmitter": r.get("transmitter", ""),
                     "quote_or_paraphrase": r.get("paraphrase", ""), "contested (y/n)": r.get("contested", ""), "opposing_view_source": "", "lens": "",
                     "our_inference": "", "checked_by": "unchecked", "scope": r.get("scope", ""), "annal_year": r.get("annal_year", ""),
                     "chain": r.get("chain", ""), "arabic_snippet": sn, "province": r.get("province", ""), "persons": J(r.get("persons", "")),
                     "instrument": J(r.get("instrument", "")), "chain_group": r.get("chain_group", ""), "parallel_group": "", "tendency": r.get("tendency", ""),
                     "grade_hadith": "", "bears_on": "", "flag": J(r.get("flag", "")), "notes": r.get("notes", ""), "chunk": cid, "paras": J(ps),
                     "corpus_file": corpus_file})
    body = [n for n, p in paras.items() if not p["head"]]
    stats.append((cid, n_ok, n_bad, scopes["in"], scopes["context"], scopes["out"], len([n for n in body if n not in covered]), len(body)))

for i, r in enumerate(kept, 1):
    r["id"] = "R%05d" % i
with open(out_csv, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS); w.writeheader(); w.writerows(kept)
with open(out_csv + ".rejected.jsonl", "w", encoding="utf-8") as fh:
    for r in rejected: fh.write(json.dumps(r, ensure_ascii=False) + "\n")

print("%-9s %5s %4s %5s %5s %5s  uncovered" % ("chunk", "kept", "bad", "in", "ctx", "out"))
for s in stats:
    flag = "  <-- check" if s[2] or s[6] else ""
    print("%-9s %5d %4d %5d %5d %5d  %d of %d%s" % (s + (flag,)))
print("missing rows files:", missing or "none")
tot = Counter(r["scope"] for r in kept)
print("TOTAL kept %d (in %d, context %d, out %d) | rejected %d | chunks %d of %d" % (len(kept), tot["in"], tot["context"], tot["out"], len(rejected), len(stats), len(manifest)))
ins = [r for r in kept if r["scope"] == "in"]
print("in scope by caliph:", dict(Counter(r["caliph"] for r in ins)))
print("in scope by source:", dict(Counter(r["source_key"] for r in ins)))
print("in scope, top transmitters:", dict(Counter(r["transmitter"] for r in ins).most_common(12)))
