"""Check a Markdown paper's references against its in-text citations, both ways.

Usage: python -I ref_check.py <paper.md>
Lists references whose first author and year are not found together in the body, and author-year citations
in the body with no reference. Also prints the abstract and body word counts.
"""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
t = open(sys.argv[1], encoding="utf-8").read()
body, refs = t.split("## References", 1)
entries = [e for e in refs.strip().split("\n\n") if e.strip()]
keys = []
for e in entries:
    m = re.match(r"(?:al-)?(.+?)(?:,|\.)\s", e.strip())
    name = m.group(1) if m else e[:20]
    ym = re.search(r"\((\d{4}(?:–\d{4})?|n\.d\.)\)", e)
    year = ym.group(1) if ym else ""
    if name.startswith(("Ibn ", "Muslim", "Khalifah", "Open ", "Natural")):
        short = " ".join(name.split()[:2]).replace("Muslim ibn", "Muslim").replace("Khalifah ibn", "Khalifah ibn Khayyat")
    else:
        short = name.split()[-1] if " " in name and not name.startswith("Van") else name
    keys.append((short, year))
    hit = any(year and year in body[m.start(): m.start() + 200] for m in re.finditer(re.escape(short), body))
    if not hit:
        print("REFERENCE NOT CITED?", short, year, "|", e[:80])
for m in re.finditer(r"([A-Z][A-Za-z'\-]+)(?: et al\.)?(?: \([^)]*\))?,? \(?(\d{4})\b", body):
    name, year = m.group(1), m.group(2)
    if name in ("Table", "Figure", "AH", "CE"):
        continue
    if not any(k[1].startswith(year) and (name in k[0] or k[0].endswith(name)) for k in keys):
        print("CITATION WITHOUT REFERENCE?", name, year, "|", body[max(0, m.start() - 30): m.end() + 10].replace("\n", " "))
ab = t.split("## Abstract")[1].split("**Keywords")[0]
print("abstract words", len(re.findall(r"[A-Za-z0-9'’]+", ab)))
