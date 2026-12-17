"""Check that quotations in the paper attributed to the theory and literature sources stand in the logged,
page-checked quotations of analysis/reading/*.quotes.jsonl.

Usage: python -I check_paper_quotes.py <paper.md> <author word> [<author word> ...]
For every paragraph that names one of the authors, each double-quoted passage of five words or more is looked
for (normalised) in the logged quotations. Prints those not found, for checking by hand.
"""
import glob
import json
import re
import sys
import unicodedata

sys.stdout.reconfigure(encoding="utf-8")


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("ʿ", "'")
    s = re.sub(r"[^a-z0-9' ]+", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


logged = []
for f in glob.glob("analysis/reading/*.quotes.jsonl"):
    for line in open(f, encoding="utf-8"):
        if line.strip():
            logged.append(norm(json.loads(line)["quote"]))
big = " || ".join(logged)
paper = open(sys.argv[1], encoding="utf-8").read().split("## References")[0]
authors = sys.argv[2:]
n = bad = 0
for para in paper.split("\n\n"):
    if not any(a in para for a in authors):
        continue
    for q in re.findall(r"\"([^\"]+)\"", para):
        if len(q.split()) < 5:
            continue
        n += 1
        if norm(q) not in big:
            bad += 1
            print("NOT IN LOG:", q[:120])
print(n, "quotations checked;", bad, "not found in the logged quotations")
