"""Word count of a paper in Markdown against the Journal of Management History limit.

Usage: python -I paperB_wordcount.py <paper.md>

The journal counts all text, figures and tables, each figure or table as 280 words. This script counts:
- the abstract (from "## Abstract" to "## 1."), keywords and paper type included;
- the body by section (from "## 1." to "## References"), leaving out table rows, figure image lines and the
  "**Table n**"/"**Figure n**" labels and their italic titles; table and figure notes are counted as text;
- the reference list.
Then total = abstract + body + references + 280 x (tables + figures).
"""
import re
import sys

WORD = re.compile(r"[A-Za-z؀-ۿ0-9À-ɏ'’\-–]+")


def words(s):
    return len([w for w in WORD.findall(s) if re.search(r"[A-Za-z؀-ۿ0-9À-ɏ]", w)])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    text = open(sys.argv[1], encoding="utf-8").read()
    lines = text.splitlines()
    part, sec = "head", "head"
    counts, order = {}, []
    n_tab = n_fig = 0
    skip_title = False
    for ln in lines:
        if ln.startswith("## Abstract"):
            part, sec = "abstract", "Abstract"
        elif re.match(r"## \d", ln):
            part, sec = "body", ln[3:].strip()
        elif ln.startswith("## References"):
            part, sec = "refs", "References"
        elif ln.startswith("## "):
            part, sec = "body", ln[3:].strip()
        if ln.startswith("### "):
            sec = ln[4:].strip()
            if part == "body":
                pass
        if re.match(r"\*\*Table \d+\*\*", ln):
            n_tab += 1
            skip_title = True
            continue
        if re.match(r"\*\*Figure \d+\*\*", ln):
            n_fig += 1
            skip_title = True
            continue
        if skip_title and ln.startswith("*") and not ln.startswith("*Note"):
            skip_title = False
            continue
        skip_title = False
        if ln.startswith("|") or ln.startswith("!["):
            continue
        if ln.startswith("#"):
            w = words(ln.lstrip("#"))
        else:
            w = words(ln)
        key = (part, sec)
        if key not in counts:
            counts[key] = 0
            order.append(key)
        counts[key] += w
    tot = {"abstract": 0, "body": 0, "refs": 0}
    for k in order:
        if k[0] in tot:
            tot[k[0]] += counts[k]
            print("%-9s %-60s %6d" % (k[0], k[1][:60], counts[k]))
    print()
    print("abstract %d; body %d; references %d; tables %d, figures %d (x 280 = %d)" % (
        tot["abstract"], tot["body"], tot["refs"], n_tab, n_fig, 280 * (n_tab + n_fig)))
    print("TOTAL %d of 9,000" % (tot["abstract"] + tot["body"] + tot["refs"] + 280 * (n_tab + n_fig)))


if __name__ == "__main__":
    main()
