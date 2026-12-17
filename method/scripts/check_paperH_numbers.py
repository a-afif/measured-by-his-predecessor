"""Check every number in paper-H against the files it was drawn from (17 Dec 2026). No AI involved.

Usage: python -I -X utf8 method/scripts/check_paperH_numbers.py <root> <paper.md> <report.md> [<masking string> ...]

The checks are those of check_paperG_numbers.py, with two changes.
1. The claims of the two authors' own reading of the 59 matters of oversight are added. Each is checked against
   `evidence/author-oversight/agreement.md`, which `score_author_oversight.py` writes from the two filled sheets
   and the key.
2. No note of the working conversation is among the sources any more. Up to paper-G two notes that weigh reviews of
   earlier drafts were read as sources, and three claims were checked against one of them. Those notes are not in
   the public repository. The three claims are now checked against the data: one against the recount of the
   census, two by counting the data files themselves (counted_h below).
The masking strings are passed on to the paper-D checker, as before. The script changes nothing but its report.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_paperG_numbers as G  # noqa: E402  (the claims of papers E, F and G, on public files only)
import check_paperE_numbers as E  # noqa: E402

AG = "evidence/author-oversight/agreement.md"
NOTES = {"analysis/review-paperB.md", "analysis/review-round3.md"}
ON_NOTES = {"confronting 23 v 2 and 27 v 3", "27 v 3 without recodings",
            "sound acts other than answers: 2 of 17 and 10 of 95"}
assert {c for c, f, n in E.FACTS if f in NOTES} == ON_NOTES, "the claims that rest on a working note have changed"
E.SOURCES = [s for s in E.SOURCES if s not in NOTES] + [AG, "analysis/robustness.json"]
E.FACTS = [f for f in E.FACTS if f[1] not in NOTES] + [
    ("confronting acts: 26 v 3, and 27 v 3 without the four recodings", "analysis/leading-counts.md",
     "26 against 3 (strict: 22 against 3; without the four recodings made after a review: 27 against 3)"),

    ("authors' reading: both sheets filled, 59 of 59", AG, "| Matters filled | 59 of 59 | 59 of 59 |"),
    ("authors' reading: how it came, 95%, 88% and 82% (kappa 0.91, 0.82, 0.72)", AG,
     "| How it came (four answers) | 54 of 57 (95%), kappa 0.91 | 46 of 52 (88%), kappa 0.82 | 42 of 51 (82%), kappa 0.72 |"),
    ("authors' reading: the class, 71%, 69% and 63% (kappa 0.42, 0.33, 0.31)", AG,
     "| Class (yes / doubtful / no) | 42 of 59 (71%), kappa 0.42 | 41 of 59 (69%), kappa 0.33 | 37 of 59 (63%), kappa 0.31 |"),
    ("authors' reading: clear cases 25 v 2 (0.010), 29 v 5 (0.063), both 21 v 2 (0.028)", AG,
     "| cases, clear cases only | 30 : 3 (0.009) | 25 : 2 (0.010) | 29 : 5 (0.063) | 21 : 2 (0.028) | 33 : 5 (0.030) |"),
    ("authors' reading: with every doubtful matter 43 v 7 (0.019), 36 v 7 (0.064), both 35 v 6 (0.041)", AG,
     "| cases, with the borderline and the doubtful | 44 : 7 (0.016) | 43 : 7 (0.019) | 36 : 7 (0.064) | 35 : 6 (0.041) | 44 : 8 (0.030) |"),
    ("authors' reading: least favourable line within chance on every coding", AG,
     "| cases, least favourable | 30 : 7 (0.161) | 25 : 7 (0.310) | 29 : 7 (0.186) | 21 : 6 (0.354) | 33 : 8 (0.165) |"),
    ("authors' reading: by official, clear cases only", AG,
     "| officials, clear cases only | 21 : 3 (0.071) | 19 : 2 (0.045) | 21 : 4 (0.141) | 16 : 2 (0.091) | 22 : 4 (0.118) |"),
    ("authors' reading: by official, with the borderline and the doubtful", AG,
     "| officials, with the borderline and the doubtful | 28 : 6 (0.134) | 28 : 6 (0.134) | 26 : 6 (0.182) | 25 : 5 (0.127) | 28 : 7 (0.212) |"),
    ("authors' reading: by official, least favourable", AG,
     "| officials, least favourable | 21 : 6 (0.354) | 19 : 6 (0.445) | 21 : 6 (0.354) | 16 : 5 (0.460) | 22 : 7 (0.432) |"),
]
E.COMP = E.COMP + [
    ("matters on the authors' sheets: 59 (31 + 17 + 11)", 31 + 17 + 11, 59),
]



def counted_h(root):
    """Six figures counted from the data: the confronting acts on named officials, and the sound acts of leading
    other than answers to a person (tiers 1 and 2), with those for which an objection is recorded."""
    import csv
    import json
    with open(os.path.join(root, "analysis", "robustness.json"), encoding="utf-8") as fh:
        named = json.load(fh)["confronting, all"]
    with open(os.path.join(root, "evidence", "sound-occasions.csv"), encoding="utf-8-sig", newline="") as fh:
        occasions = list(csv.DictReader(fh))

    def other(caliph):
        rows = [r for r in occasions if r["caliph"] == caliph and r["tier"] in ("1", "2")
                and r["act"] not in ("responding to a person", "an objection made away from the caliph")]
        return len(rows), sum(r["objection"] == "yes" for r in rows)

    (umar, umar_obj), (uthman, uthman_obj) = other("Umar"), other("Uthman")
    return [
        ("confronting acts on named officials, Umar: 23 (analysis/robustness.json)", named["Umar"], 23),
        ("confronting acts on named officials, Uthman: 2 (analysis/robustness.json)", named["Uthman"], 2),
        ("sound acts other than answers, Uthman: 17 (evidence/sound-occasions.csv, tiers 1 and 2)", uthman, 17),
        ("of them with an objection recorded: 2", uthman_obj, 2),
        ("sound acts other than answers, Umar: 95 (evidence/sound-occasions.csv, tiers 1 and 2)", umar, 95),
        ("of them with an objection recorded: 10", umar_obj, 10),
    ]


if __name__ == "__main__":
    E.COMP = E.COMP + G.counted(sys.argv[1]) + counted_h(sys.argv[1])
    E.main()
