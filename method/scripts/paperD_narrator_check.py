"""The narrator check of Figure 2 (supplement S7), run again with the corrected name rule. No AI involved.

Usage:  python -I -X utf8 method/scripts/paperD_narrator_check.py <root>

Written 1 Dec 2026. paperB_narrator_check.py used the first name rule of thesis_b_test2.py, which tested only the last
letters of the word before a name. This runs the same check with the rule of paperC_boundary_check.py (the word before
the name checked whole), on the same paragraphs, with the same narrator marks.
"""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thesis_b_test2 as t2                                     # noqa: E402
import paperC_boundary_check as B                               # noqa: E402
from paperB_narrator_check import MARK, OTHER_UMAR, OTHER_UTHMAN   # noqa: E402


def hits(pat, p):
    """The occurrences of the name that the corrected rule counts."""
    out = []
    for m in pat.finditer(p):
        w = p[:m.start()].rstrip().split(" ")[-1] if p[:m.start()].strip() else ""
        w = re.sub("[^%s]" % B.L, "", w)
        if not ({w, B.PRO.sub("", w)} & B.NOT_AFTER):
            out.append(m)
    return out


def main():
    root = sys.argv[1]
    corpus = os.path.join(root, "sources", "corpus-openiti")
    file_kind = {}
    for r in csv.DictReader(open(os.path.join(root, "evidence", "evidence-table.csv"), encoding="utf-8-sig")):
        if r["corpus_file"]:
            file_kind[r["corpus_file"]] = "law" if r["source_key"] in t2.LEGAL else "histories"
    c = collections.Counter()
    for fname, kind in sorted(file_kind.items()):
        path = os.path.join(corpus, fname)
        if not os.path.exists(path):
            path = os.path.join(corpus, [n for n in os.listdir(corpus) if n.startswith(fname)][0])
        for p in t2.paragraphs(path):
            p = t2.clean(p)
            for name, rx, other in (("Umar", B.UMAR, OTHER_UMAR), ("Uthman", B.UTHMAN, OTHER_UTHMAN)):
                hs = hits(rx, p)
                if hs:
                    c[(kind, name, "all")] += 1
                    if any(MARK.search(p[m.end():m.end() + 80]) for m in hs):
                        c[(kind, name, "narrator")] += 1
                    if other.search(p):
                        c[(kind, name, "other man named too")] += 1
    for name in ("Umar", "Uthman"):
        for kind in ("law", "histories"):
            a, n, o = c[(kind, name, "all")], c[(kind, name, "narrator")], c[(kind, name, "other man named too")]
            print("%-7s %-9s paragraphs %6d | narrator-marked %5d (%4.1f%%) | other man of the name also named %4d (%4.1f%%)"
                  % (name, kind, a, n, 100.0 * n / a, o, 100.0 * o / a))
    for label, drop in (("as in Figure 2", ()), ("without narrator-marked paragraphs", ("narrator",)),
                        ("without paragraphs naming the other man too", ("other man named too",))):
        res = {}
        for name in ("Umar", "Uthman"):
            res[name] = tuple(c[(k, name, "all")] - sum(c[(k, name, d)] for d in drop) for k in ("law", "histories"))
        (lu, hu), (lt, ht) = res["Umar"], res["Uthman"]
        print("%-46s Umar law %5d (%4.1f%%) | Uthman law %5d (%4.1f%%) | lead law %.2f : 1, histories %.2f : 1"
              % (label, lu, 100.0 * lu / (lu + hu), lt, 100.0 * lt / (lt + ht), lu / float(lt), hu / float(ht)))


if __name__ == "__main__":
    main()
