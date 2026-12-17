"""The cases of Table 2 that fall on neither side, split by response and by situation. No AI involved.

Usage:  python -I -X utf8 method/scripts/paperD_neither_side.py <root>

Writes analysis/paperD/neither-side.md. Written 1 Dec 2026 for paper-D (Table 2 rows "on neither side").
Uses the case table of score_author_apart.py (first joining, first case reading, all reports, firmest telling,
fixed penalties left out).
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_occasions as RO                                  # noqa: E402
from response_tables import occasions_of                         # noqa: E402

FAULTED = "a criticism of the caliph himself"


def main():
    root = sys.argv[1]
    T, _, _, occ, _ = occasions_of(root)
    by = collections.Counter()
    faulted = collections.Counter()
    for o in occ["case_first"]:
        c = RO.codes(o, T, "all", "firmest")
        if c is None:
            continue
        kept = [T[i] for i in o["tellings"] if "all" in T[i]["ways"]]
        if any(t["fixed_penalty"] == "yes" for t in kept):
            continue
        r = c["response"]
        if r in ("declines", "no response reported"):
            by[(o["caliph"], r)] += 1
            if c["matter"] == FAULTED:
                faulted[o["caliph"]] += 1
    L = ["# Cases on neither side of Table 2 (built by `method/scripts/paperD_neither_side.py`)", ""]
    for cal in ("Umar", "Uthman"):
        d, n = by[(cal, "declines")], by[(cal, "no response reported")]
        L.append("- %s: %d cases on neither side: refusals (declines) %d, no answer told %d; of them, cases in which "
                 "the caliph himself is faulted: %d." % (cal, d + n, d, n, faulted[cal]))
    os.makedirs(os.path.join(root, "analysis", "paperD"), exist_ok=True)
    open(os.path.join(root, "analysis", "paperD", "neither-side.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
