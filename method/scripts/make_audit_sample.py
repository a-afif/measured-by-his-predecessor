"""Draw the human audit sample from the evidence table. No AI involved.
  python -I make_audit_sample.py <evidence-table.csv> <chunks_dir> <out.csv> [n=250] [seed=2026]
Rows with scope 'in' or 'context' are sampled at random within each source, in proportion to the source's share
(at least 5 per source). The output has the full Arabic text of the cited paragraphs beside what was recorded,
and empty columns for the checker.
"""
import sys, os, re, csv, random
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")

table, chunks_dir, out = sys.argv[1], sys.argv[2], sys.argv[3]
n = int(sys.argv[4]) if len(sys.argv) > 4 else 250
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 2026
rows = [r for r in csv.DictReader(open(table, encoding="utf-8-sig")) if r["scope"] in ("in", "context")]
by = defaultdict(list)
for r in rows: by[r["source_key"]].append(r)
rng = random.Random(seed)
picked = []
for src, rs in sorted(by.items()):
    k = max(5, round(n * len(rs) / len(rows)))
    picked += rng.sample(rs, min(k, len(rs)))
picked.sort(key=lambda r: r["id"])
cache = {}
def text_of(chunk, paras):
    if chunk not in cache:
        d = {}
        for line in open(os.path.join(chunks_dir, chunk + ".txt"), encoding="utf-8"):
            m = re.match(r"c?¶(\d+) \[[^\]]*\] (.*)", line.rstrip("\n"))
            if m: d[m.group(1)] = m.group(2)
        cache[chunk] = d
    return "\n".join(cache[chunk].get(p.strip(), "") for p in paras.split(";"))
cols = ["id", "source_key", "volume_page", "arabic_text_of_cited_paragraphs", "quote_or_paraphrase", "caliph", "scope", "year_AH", "transmitter", "chain",
        "province", "persons", "instrument", "tendency", "contested (y/n)", "event",
        "CHECK paraphrase faithful? (y/n)", "CHECK caliph right? (y/n)", "CHECK transmitter right? (y/n)", "CHECK instrument right? (y/n)",
        "CHECK scope right? (y/n)", "CHECK comment", "checked_by"]
with open(out, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader()
    for r in picked:
        w.writerow({**{c: r.get(c, "") for c in cols if c in r}, "arabic_text_of_cited_paragraphs": text_of(r["chunk"], r["paras"]),
                    "CHECK paraphrase faithful? (y/n)": "", "CHECK caliph right? (y/n)": "", "CHECK transmitter right? (y/n)": "",
                    "CHECK instrument right? (y/n)": "", "CHECK scope right? (y/n)": "", "CHECK comment": "", "checked_by": ""})
print("audit sample:", len(picked), "rows of", len(rows), "eligible; by source:", {s: sum(1 for r in picked if r["source_key"] == s) for s in sorted(by)})
