"""Module R: a closer look at chosen situations. No AI involved.

Usage:  python -I method/scripts/response_cell_detail.py <root> <out.md>

EXPLORATORY: written on 29 Nov 2026 AFTER the tables by caliph had been seen (analysis/response-counts.md). Nothing
here was fixed beforehand, and the paper must say so wherever it uses it.

For the situations named in CELLS, in the count by case (the first joining reading, then the first case reading),
in the full and the strict way, by the firmest telling:
  - the responses one by one;
  - the same split by how the matter reached the caliph: brought by someone else (a telling kept names who complained
    of the person or reported him) or not (the person himself came, or the caliph took the matter up himself);
  - the cases listed, for reading.
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_occasions as RO                               # noqa: E402
from response_tables import CALIPHS, fisher, occasions_of, side   # noqa: E402
from sound_common import RESPONSE                             # noqa: E402

CELLS = [("an official", "an alleged fault of an official"), ("a Companion who objects or advises", "a measure of the caliph"),
         ("a Companion who objects or advises", "a criticism of the caliph himself"), ("a critic from the provinces", "a criticism of the caliph himself")]
JOINING = "case_first"


def main():
    root, out = os.path.abspath(sys.argv[1]), sys.argv[2]
    T, entries, man, occ, agree = occasions_of(root)
    L = ["# Module R: a closer look at four situations (exploratory)", "",
         "Built by `method/scripts/response_cell_detail.py` **after the tables by caliph had been seen**. Nothing here was fixed beforehand. "
         "Count: by case (the first joining reading, then the first case reading), by the firmest telling.", ""]
    for kind, matter in CELLS:
        L += ["## %s / %s" % (kind, matter), ""]
        for way in ("all", "strict"):
            rows = {c: [] for c in CALIPHS}
            for o in occ[JOINING]:
                c = RO.codes(o, T, way, "firmest")
                if c is None or (c["person_kind"], c["matter"]) != (kind, matter):
                    continue
                kept = [T[i] for i in o["tellings"] if way in T[i]["ways"]]
                if any(t["fixed_penalty"] == "yes" for t in kept):
                    continue
                rows[o["caliph"]].append((o, c, any(t["brought_by"] for t in kept)))
            L += ["### Way of counting: %s" % way, "", "| Response | Umar | Uthman |", "|---|---|---|"]
            for r in RESPONSE:
                n = [sum(1 for _, c, _ in rows[k] if c["response"] == r) for k in CALIPHS]
                if any(n):
                    L.append("| %s | %d | %d |" % (r, n[0], n[1]))
            L += ["", "| How the matter reached the caliph | Umar: gentler | firmer | refuses | none told | Uthman: gentler | firmer | refuses | none told | firmer share of the two sides | Fisher p |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
            for name, flag in (("brought by someone else", True), ("not brought by someone else", False)):
                cnt = {k: collections.Counter(side(c["response"]) for _, c, b in rows[k] if b == flag) for k in CALIPHS}
                sh = lambda k: "--" if not cnt[k]["gentler"] + cnt[k]["firmer"] else "%.0f%%" % (100 * cnt[k]["firmer"] / (cnt[k]["gentler"] + cnt[k]["firmer"]))
                p = fisher(cnt["Umar"]["firmer"], cnt["Umar"]["gentler"], cnt["Uthman"]["firmer"], cnt["Uthman"]["gentler"])
                L.append("| %s | %s | %s and %s | %s |" % (name, " | ".join(str(cnt[k][s]) for k in CALIPHS for s in ("gentler", "firmer", "declines", "none")),
                                                         sh("Umar"), sh("Uthman"), "n/a" if p is None else "%.3f" % p))
            L.append("")
            if way == "all":
                for k in CALIPHS:
                    L += ["**%s: the cases (%d)**" % (k, len(rows[k])), ""]
                    for o, c, b in rows[k]:
                        t = T[c["telling"]]
                        L.append("- %s | %s | %s%s | %d telling(s)%s | %s" % (o["occasion"], t["person"], c["response"], " (brought by: %s)" % t["brought_by"] if t["brought_by"] else "",
                                                                         len(o["tellings"]), "" if "strict" in set(w for i in o["tellings"] for w in T[i]["ways"]) else " | not in the strict way", t["summary"]))
                    L.append("")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    print("written: " + out)


if __name__ == "__main__":
    main()
