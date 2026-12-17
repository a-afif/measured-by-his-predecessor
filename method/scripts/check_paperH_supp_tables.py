"""Check Tables S14, S14b and S14c of the supplement cell by cell against the scored sheets. No AI involved.

Usage: python -I -X utf8 method/scripts/check_paperH_supp_tables.py <root> <supplement.md>

The value cells of the three tables were copied from `evidence/author-oversight/agreement.md`, which
`score_author_oversight.py` writes. This script reads both files and compares, row by row, every cell after the
first (the row labels are worded for the supplement). Table S14b leaves out the last column of the scored tables
("not filled"), which must hold 0 / 0 in every row. It also checks the two counts of the note under Table S14.
The script changes nothing.
"""
import io
import os
import sys


def tables(text):
    """-> list of tables, each a list of rows, each a list of cells; the header and rule lines are dropped."""
    out, cur = [], None
    for line in text.replace("\r\n", "\n").split("\n"):
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cur is None:
                cur = []
                out.append(cur)
            cur.append(cells)
        else:
            cur = None
    return [[r for r in t[1:] if not set("".join(r)) <= set("-: ")] for t in out]


def section(text, start, end=None):
    i = text.index(start)
    j = text.index(end, i + len(start)) if end else len(text)
    return text[i:j]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root, supp = sys.argv[1:3]
    scored = io.open(os.path.join(root, "evidence", "author-oversight", "agreement.md"), encoding="utf-8").read()
    built = io.open(supp, encoding="utf-8").read()
    s14 = section(built, "## S14.", "## Works cited in this supplement")
    mine = tables(s14)
    if len(mine) != 3:
        sys.exit("S14 holds %d tables, not 3" % len(mine))
    agree = tables(section(scored, "## 2. Agreement", "## 3."))[0]
    where = tables(section(scored, "## 3. Where each author", "## 4."))
    lines = tables(section(scored, "## 4. The three lines", "## 5."))
    bad = n = 0

    def same(name, got, want):
        nonlocal bad, n
        if len(got) != len(want):
            sys.exit("%s: %d rows in the supplement, %d in the scored file" % (name, len(got), len(want)))
        for g, w in zip(got, want):
            for a, b in zip(g[1:], w[1:]):
                n += 1
                if a != b:
                    bad += 1
                    print("DIFFERS %s | %s | supplement %r | scored %r" % (name, g[0], a, b))
            if len(g) != len(w):
                sys.exit("%s: row %r has %d cells, the scored row %d" % (name, g[0], len(g), len(w)))

    same("Table S14", mine[0], agree)
    for t in where:
        for r in t:
            if r[-1] != "0 / 0":
                sys.exit("a matter was left unfilled (%r): Table S14b cannot leave the column out" % r)
    same("Table S14b", mine[1], [r[:-1] for t in where for r in t])
    picked = [r for t in lines for r in t if r[0].startswith(("cases,", "officials,"))]
    same("Table S14c", mine[2], picked)
    filled = tables(section(scored, "## 1. How far", "## 2."))[0]
    marks = {r[0]: r[1:] for r in filled}
    note = "Author 1 marked %s matters as a clear case, %s as doubtful and %s as not a case, with a note on every matter; " \
           "author 2 marked %s, %s and %s, with a note on %s." % (
               marks["marked yes"][0], marks["marked doubtful"][0], marks["marked no"][0],
               marks["marked yes"][1], marks["marked doubtful"][1], marks["marked no"][1], marks["With a note"][1])
    n += 1
    if note not in s14 or marks["With a note"][0] != "59":
        bad += 1
        print("DIFFERS the note under Table S14: expected %r" % note)
    print("%d cells and counts compared; %d differ" % (n, bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
