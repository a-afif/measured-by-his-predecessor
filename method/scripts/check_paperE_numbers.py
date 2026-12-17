"""Check every number in paper-E against the files it was drawn from (16 Dec 2026). No AI involved.

Usage: python -I -X utf8 method/scripts/check_paperE_numbers.py <root> <paper.md> <report.md> [<masking string> ...]

The checks are those of check_paperD_numbers.py, with the facts paper-E no longer states dropped and those of the
revision added (the counts by report and by official, the recount without the two expulsions, the word search for
comparisons). The masking strings are passed on to the paper-D checker, as before.
1. Every number in the text (abstract to the end of the conclusion, tables and notes included) is looked for in the
   source files; citations are set aside by pattern.
2. Each claim that pairs numbers is checked against an exact string in its source file.
3. Shares and sums computed from counts are recomputed.
The script changes nothing but its report.
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_paperD_numbers as D  # noqa: E402

B = D.B
SOURCES = D.SOURCES + ["analysis/thesis-b-tests/comparison-recall.md", "analysis/thesis-b-tests/*.md",
                       "analysis/distinct-acts/without-expulsions.md", "analysis/paperE/*.md"]

# claims of paper-D that paper-E no longer states in this form
DROPPED_E = {"seen himself 15 v 1; p 0.041 and 0.0001", "18 events outside the 555"}

U = "analysis/unasked/units-results.md"
R = "analysis/thesis-b-tests/comparison-recall.md"
NEW_E = [
    ("the official row: 58 and 33 cases", U, "| Cases of an official accused of a fault | 58 | 33 |"),
    ("the row's officials: 35 and 14", U, "| Officials those cases concern | 35 | 14 |"),
    ("23 reports against 2", U, "| No complainant named (answers 1 and 2), reports | 23 | 2 | 3 |"),
    ("18 officials against 2", U, "| No complainant named (answers 1 and 2), officials | 18 | 2 | 3 |"),
    ("seen or asked himself: 13 reports", U, "| Seen or asked by the caliph himself (answer 1), reports | 13 | 1 | (not in this count) |"),
    ("cases 25 v 2: 7.4, p 0.010", U, "| cases | 25 : 2 | expected 7.4, p 0.010 | expected 14.4, p < 0.0001 |"),
    ("cases 25 v 3: p 0.030", U, "| cases, with Ibn Amir | 25 : 3 | expected 7.7, p 0.030 | expected 14.9, p < 0.0001 |"),
    ("cases 25 v 4: p 0.067", U, "| cases, with Ibn Amir and the gift to Ali | 25 : 4 | expected 8.0, p 0.067 | expected 15.5, p < 0.0001 |"),
    ("officials 18 v 2: 5.5, p 0.057", U, "| officials | 18 : 2 | expected 5.5, p 0.057 | expected 10.7, p < 0.0001 |"),
    ("officials 18 v 3: p 0.130", U, "| officials, with Ibn Amir | 18 : 3 | expected 5.8, p 0.130 | expected 11.2, p 0.0003 |"),
    ("seen himself 15 v 1 by case: p 0.041", U, "| seen or asked himself, cases | 15 : 1 | expected 4.4, p 0.041 | expected 8.5, p < 0.0001 |"),
    ("seen himself 13 v 1 by report: p 0.070", U, "| seen or asked himself, reports | 13 : 1 | expected 3.9, p 0.070 | expected 7.5, p 0.0004 |"),
    ("inside the row by case: p 0.002", U, "| by case | 25 of 54 (46%) | 2 of 24 (8%) | +38 (+16 to +52) | 0.002 |"),
    ("inside the row by official: p 0.024", U, "| by official | 18 of 35 (51%) | 2 of 14 (14%) | +37 (+7 to +56) | 0.024 |"),
    ("brought cases: 22 of 51 are Uthman's, 14.0 expected", U, "would give 14.0 (one-sided p 0.012 for so many or more)"),
    ("18 candidates outside the 555, saved tool", "analysis/unasked/recall-check.md", "It gives the same 18 candidates for Uthman."),
    ("all 18 read", "analysis/unasked/recall-check.md", "**All 18 candidates were read in Arabic**"),
    ("without the two expulsions: 49% and 67%, p 0.16", "analysis/distinct-acts/without-expulsions.md", "| all | 28/57 (49%) | 18/27 (67%) | 0.162 |"),
    ("word search: 1,036 events not read", R, "- Events of Uthman's reign or of both caliphs: 1157. Read by the comparison reading (module X): 121. Not read: 1036."),
    ("word search: nine added", R, "- Decisions: added 9; not a comparison 5; pledge 1; repeat 2."),
    ("word search: four by critics, one by Uthman", R, "critic 4 (strict 2); counsel 2 (strict 1); Uthman 1 (strict 1); after his death 1 (strict 1); narrator 1 (strict 0)."),
]
FACTS = [f for f in D.FACTS if f[0] not in DROPPED_E] + NEW_E

COMP = [("45% of paragraphs naming Umar in law works", 5847 / (5847 + 7022), 0.45),
        ("19% of paragraphs naming Uthman in law works", 1013 / (1013 + 4317), 0.19),
        ("lead 5.8 to 1 in law books", 5847 / 1013, 5.8),
        ("lead 1.6 to 1 in histories", 7022 / 4317, 1.6),
        ("change of the name rule at most 1.3%", max(5847 / 5821, 7022 / 6942, 1013 / 1007, 4317 / 4261) - 1, 0.013),
        ("3% of Umar's cases: caliph faulted", 8 / 278, 0.03),
        ("26% of Uthman's cases: caliph faulted", 82 / 313, 0.26),
        ("69% kept by the strict count (Umar)", 1152 / 1666, 0.69),
        ("54% kept by the strict count (Uthman)", 340 / 633, 0.54),
        ("159 events a year (1,666 / 10.5)", 1666 / 10.5, 159),
        ("53 events a year (633 / 12)", 633 / 12.0, 53),
        ("distinct acts Umar 51%", 30 / 59, 0.51),
        ("distinct acts Uthman 67%", 18 / 27, 0.67),
        ("without the expulsions, Umar 49%", 28 / 57, 0.49),
        ("author 1 places 9 of Umar's on a side", 5 + 4, 9),
        ("author 1 places 23 of Uthman's on a side", 19 + 4, 23),
        ("author 2 places 10 of Umar's on a side", 7 + 3, 10),
        ("author 2 places 17 of Uthman's on a side", 15 + 2, 17),
        ("Uthman's share of events 27.5%", 633 / 2299, 0.275),
        ("official row = complaint 19 + unnamed 25 (Umar 44 of 54)", (19 + 25) / (29 + 25), 44 / 54),
        ("official row = complaint 11 + unnamed 2 (Uthman 13 of 24)", (11 + 2) / (22 + 2), 13 / 24),
        ("Holm: 0.025 x 6 = 0.15", 0.025 * 6, 0.15),
        ("authors coded 145 cases (60 + 85)", 60 + 85, 145),
        ("27 cases with no complainant named (25 + 2)", 25 + 2, 27),
        ("the caliph sees or asks in 16 (15 + 1)", 15 + 1, 16),
        ("the matter 'reached' him in 11 (10 + 1)", 10 + 1, 11),
        ("16 + 11 = 27", 16 + 11, 27),
        ("Umar's 15 = 6 + 8 + 1", 6 + 8 + 1, 15),
        ("7.4 of 27 cases expected for Uthman", 27 * 633 / 2299, 7.4),
        ("5.5 of 20 officials expected for Uthman", 20 * 633 / 2299, 5.5),
        ("brought cases on a side: 51 (29 + 22)", 29 + 22, 51),
        ("14 of the 51 expected for Uthman", 51 * 633 / 2299, 14),
        ("uses for Uthman with the word search: 13 (12 + 1)", 12 + 1, 13),
        ("uses against him with the word search: 15 (11 + 4)", 11 + 4, 15),
        ("strict, for him: 6 (5 + 1)", 5 + 1, 6),
        ("strict, against him: 5 (3 + 2)", 3 + 2, 5),
        ("events not read by the comparison reading: 1,036 (1,157 - 121)", 1157 - 121, 1036),
        ("seven manner reports: 3 + 2 + 1 + 1", 3 + 2 + 1 + 1, 7)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root, paper, report = sys.argv[1:4]
    text = open(paper, encoding="utf-8").read()
    body = text.split("## Abstract", 1)[1].split("## Data availability", 1)[0]
    src, files = "", []
    for pat in SOURCES:
        for f in sorted(glob.glob(os.path.join(root, pat))):
            if f in files:
                continue
            files.append(f)
            src += open(f, encoding="utf-8", errors="replace").read() + "\n"
    srcn = src.replace(",", "")
    masked = body
    for rx in B.CITE:
        masked = rx.sub(lambda m: " " * len(m.group(0)), masked)
    found, missing = [], []
    for m in B.NUM.finditer(masked):
        tok = m.group(0).rstrip(",")
        bare = tok.replace(",", "")
        if bare.rstrip("%") in [str(i) for i in range(10)]:
            found.append(tok)
            continue
        ctx = body[max(0, m.start() - 50): m.end() + 30].replace("\n", " ")
        if tok in src or bare in srcn:
            found.append(tok)
        else:
            missing.append((tok, ctx))
    L = ["# Numbers in `%s` checked against the source files\n" % os.path.basename(paper),
         "Source files read: %d. Numbers in the text (citations set aside): %d; found in a source file: %d; not found: %d.\n"
         % (len(files), len(found) + len(missing), len(found), len(missing)),
         "## Numbers not found in any source file (to be read by hand)\n"]
    for tok, ctx in missing:
        L.append("- `%s` … %s …" % (tok, ctx))
    L.append("\n## Claims checked against an exact string in their source\n")
    bad = 0
    for claim, f, s in FACTS:
        path = os.path.join(root, f)
        ok = os.path.exists(path) and s in open(path, encoding="utf-8", errors="replace").read()
        bad += not ok
        L.append("- %s: %s (`%s`)" % ("ok" if ok else "**NOT FOUND**", claim, f))
    L.append("\n## Shares and sums recomputed\n")
    for name, v, shown in COMP:
        places = len(repr(shown).split(".")[1]) if "." in repr(shown) and shown < 10 else 0
        r = round(v, places) if places else round(v)
        ok = abs(r - shown) < 1e-9
        bad += not ok
        L.append("- %s: computed %.4f, shown %s: %s" % (name, v, shown, "ok" if ok else "**DIFFERS**"))
    L.append("\n%d claim(s) failed.\n" % bad)
    os.makedirs(os.path.dirname(os.path.abspath(report)), exist_ok=True)
    open(report, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:3]))
    print("\n".join(x for x in L if x.startswith("- `") or "NOT FOUND" in x or "DIFFERS" in x))
    print(L[-1])


if __name__ == "__main__":
    main()
