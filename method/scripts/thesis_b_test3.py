"""Thesis B, test 3 (fixed in analysis/thesis-b-design.md section 5 before it was run):
like for like without the unlike kind "wealth to the caliph's kin or himself".

Usage:  python -I method/scripts/thesis_b_test3.py <project root>

Reads analysis/leading-counts.json (built by leading_tables.py) and pools the kinds of paired act
that have at least eight acts for each caliph, leaving out "wealth to kin or self" (Umar's acts of
that kind are nearly all refusals, Uthman's gifts), in each of the three ways of counting. A Fisher
exact test (two-sided) is given as a rough guide.
Rule fixed in advance: if Uthman's objection share is not above Umar's in the strict count,
part 2 of the thesis loses its main figure. Read only; prints its result.
"""
import json
import math
import os
import sys

SMALL = 8


def fisher(a, b, c, d):
    """Two-sided Fisher exact p for [[a, b], [c, d]]."""
    n1, n2, m1, n = a + b, c + d, a + c, a + b + c + d
    def p(x):
        return math.comb(n1, x) * math.comb(n2, m1 - x) / math.comb(n, m1)
    obs = p(a)
    lo, hi = max(0, m1 - n2), min(n1, m1)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= obs * (1 + 1e-9)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root = sys.argv[1]
    j = json.load(open(os.path.join(root, "analysis", "leading-counts.json"), encoding="utf-8"))
    tab = j["paired_by_type"]
    types = sorted({k.split(" | ")[0] for k in tab["all"]["Umar"]})
    like = [t for t in types if min(tab["all"][c].get(t + " | acts", 0) for c in ("Umar", "Uthman")) >= SMALL]
    print("Kinds with at least eight acts for each caliph:", like)
    keep = [t for t in like if "kin" not in t.lower()]
    print("Kept (wealth to kin or self left out):", keep)
    print()
    for t in like:
        print("  %-50s" % t[:50], " | ".join("%s %d/%d" % (c, tab["strict"][c].get(t + " | objection reported", 0), tab["strict"][c].get(t + " | acts", 0)) for c in ("Umar", "Uthman")), "(strict)")
    print()
    verdict = None
    for w in ("all", "no_sayf", "strict"):
        cells = {}
        for c in ("Umar", "Uthman"):
            a = sum(tab[w][c].get(t + " | acts", 0) for t in keep)
            o = sum(tab[w][c].get(t + " | objection reported", 0) for t in keep)
            cells[c] = (o, a)
        (ou, au), (ot, at) = cells["Umar"], cells["Uthman"]
        p = fisher(ou, au - ou, ot, at - ot)
        print("%-8s Umar %d of %d (%.0f%%)  Uthman %d of %d (%.0f%%)  Fisher two-sided p %.4f" % (w, ou, au, 100.0 * ou / au, ot, at, 100.0 * ot / at, p))
        if w == "strict":
            verdict = ot / float(at) > ou / float(au)
    print("\nRULE (fixed in advance): Uthman's objection share above Umar's in the strict count ->", "HOLDS" if verdict else "FAILS")


if __name__ == "__main__":
    main()
