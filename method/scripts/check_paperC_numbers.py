"""Check every number in paper-C against the files it was drawn from (copied from check_paperB_numbers.py).

Usage: python -I method/scripts/check_paperC_numbers.py <root> <paper.md> <report.md>

1. Every number in the text (abstract to the end of the conclusion, tables and notes included) is looked for in the
   source files of SOURCES; citations (volume/page, hadith numbers, pages, years, sections) are set aside by pattern.
2. FACTS: each claim that pairs numbers is checked against an exact string in its source file; the facts of paper-B
   that paper-C still uses are kept, those it no longer uses are dropped, and the new ones are added.
3. Shares computed from counts are recomputed.
The script changes nothing.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_paperB_numbers as B  # noqa: E402

SOURCES = B.SOURCES + ["analysis/paperC/*.md", "analysis/distinct-acts/*.md", "analysis/focal/maskR/*.md",
                       "analysis/focal/maskR/manifest.json", "analysis/review-paperB.md", "analysis/review-round3.md"]

DROPPED = {"punishing 16/48 v 20/30; pasture 6/13 v 11/11", "pasture 6 of 13 against 11 of 11", "Companion by person 27% and 45%",
           "paragraphs law 5,821 and 1,007", "paragraphs histories 6,942 and 4,261", "46% against 19%", "sound gentler 46/70, 14/20",
           "other/measure all", "other/measure strict", "other/other all", "other/other strict"}
NEW = [
    ("pooled interval", "analysis/paperC/stats.md", "| pooled (all, firmest) | 100/248 (40.3%) | 94/245 (38.4%) | +2.0 | -6.6 to +10.5 | 0.712 |"),
    ("without the faulted", "analysis/paperC/stats.md", "| without the caliph faulted (all, firmest) | 100/241 (41.5%) | 60/177 (33.9%) | +7.6 | -1.8 to +16.7 | 0.127 |"),
    ("without the faulted and the officials", "analysis/paperC/stats.md", "| without the caliph faulted and the officials (all, firmest) | 56/187 (29.9%) | 47/153 (30.7%) | -0.8 | -10.6 to +8.9 | 0.906 |"),
    ("Companion interval", "analysis/paperC/stats.md", "| Companion / measure (all, firmest) | 6/39 (15.4%) | 10/43 (23.3%) | -7.9 | -24.5 to +9.7 | 0.415 |"),
    ("official interval", "analysis/paperC/stats.md", "| official / fault (all, firmest) | 44/54 (81.5%) | 13/24 (54.2%) | +27.3 | +5.6 to +48.1 | 0.025 |"),
    ("steps Umar", "analysis/paperC/stats.md", "| all | Umar | 47 (19%) | 37 (15%) | 16 (6%) | 248 |"),
    ("steps Uthman", "analysis/paperC/stats.md", "| all | Uthman | 52 (21%) | 33 (13%) | 9 (4%) | 245 |"),
    ("cases less fixed penalties, Umar", "analysis/paperC/stats.md", "all, Umar: 281 cases; 278 in the counts of manner (the 3 ending in a fixed penalty are left out)"),
    ("cases less fixed penalties, Uthman", "analysis/paperC/stats.md", "all, Uthman: 314 cases; 313 in the counts of manner (the 1 ending in a fixed penalty are left out)"),
    ("patrol by share 8.5", "analysis/paperC/stats.md", "expected for Uthman by that share: 8.5"),
    ("patrol by years 16.5", "analysis/paperC/stats.md", "Expected for Uthman by years of rule (10.5 and 12): 16.5"),
    ("unasked strict 21 and none", "analysis/response-counts.md", "By the strict way: 21 and none."),
    ("unasked Uthman 3 cases, 2 firm", "analysis/response-cell-detail.md", "| not brought by someone else | 0 | 28 | 0 | 0 | 1 | 2 | 0 | 0 | 100% and 67% | 0.097 |"),
    ("brought by another 16/26 and 11/21, p 0.57", "analysis/response-cell-detail.md", "| brought by someone else | 10 | 16 | 0 | 3 | 10 | 11 | 1 | 7 | 62% and 52% | 0.566 |"),
    ("confronting 23 v 2 and 27 v 3", "analysis/review-paperB.md", "**23 v 2 became 26 v 3**"),
    ("27 v 3 without recodings", "analysis/review-paperB.md", "the count is 27 v 3"),
    ("distinct acts pooled all", "analysis/distinct-acts/results.md", "| all | distinct acts | 30/59 (51%) | 18/27 (67%) | 0.242 |"),
    ("distinct acts pooled strict", "analysis/distinct-acts/results.md", "| strict | distinct acts | 27/51 (53%) | 9/17 (53%) | 1.000 |"),
    ("distinct acts: 59 and 27", "analysis/distinct-acts/results.md", "Distinct acts: 86 (Umar 59, Uthman 27)."),
    ("pasture acts: Umar 4, 3 objected; Uthman 2 acts in 11 events", "analysis/distinct-acts/results.md", "| the reserved pasture | all | 4, 3, 3 (events 13, 6) | 2, 2, 1 (events 11, 11) |"),
    ("objected events 34 and 41", "analysis/distinct-acts/results.md", "| all | events | 34/99 (34%) | 41/63 (65%) | 0.000 |"),
    ("sound acts other than answers: 2 of 17 and 10 of 95", "analysis/review-paperB.md", "an objection is recorded for 2 of them, against 10 of Umar's 95"),
    ("paragraphs words checked whole", "analysis/paperC/figure2-boundary.md", "law: Umar  5847 Uthman  1013 (5.77 : 1) | histories: Umar  7022 Uthman  4317 (1.63 : 1) | Umar in law 45%, Uthman 19%"),
    ("narrator check 2.8% and 4.2%, 5.78 to 5.86", "analysis/review-paperB.md", "moves Umar's lead in the law books from 5.78 to 5.86"),
    ("narrator check 5.77", "analysis/review-paperB.md", "gives 5.77"),
    ("narrator share 2.8% and 4.2%", "analysis/review-paperB.md", "Paragraphs where the caliph narrates from the Prophet are 2.8% of Umar's law paragraphs and 4.2% of Uthman's"),
    ("authors' sample author 2 50% and 48%", "evidence/author-sample/agreement.md", "| author 2 | 12 | 12 | 6 | 12 of 24 (50%) | 13 | 12 | 5 | 12 of 25 (48%) |"),
    ("validation 86 events, 134 paired", "analysis/focal/runR/full-run-report.md", "five batches the sheet had never seen (86 events, 134 paired encounters)"),
    ("masking: 158 events", "analysis/focal/maskR/masking-results.md", "; 158 events."),
    ("sound gentler 46 of 70, 14 of 20", "CLAUDE.md", "Gentler responses 46 of 70 and 14 of 20"),
]
FACTS = [f for f in B.FACTS if f[0] not in DROPPED] + NEW + [("masking", "analysis/focal/maskR/masking-results.md", x) for x in sys.argv[4:]]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root, paper, report = sys.argv[1:4]
    text = open(paper, encoding="utf-8").read()
    body = text.split("## Abstract", 1)[1].split("## Data availability", 1)[0]
    src, files = "", []
    for pat in SOURCES:
        for f in sorted(glob.glob(os.path.join(root, pat))):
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
        (found if (tok in src or bare in srcn) else missing).append(tok if (tok in src or bare in srcn) else (tok, ctx))
    L = ["# Numbers in `%s` checked against the source files\n" % os.path.basename(paper),
         "Source files read: %d. Numbers in the text (citations set aside): %d; found in a source file: %d; not found: %d.\n"
         % (len(files), len(found) + len(missing), len(found), len(missing)), "## Numbers not found in any source file (to be read by hand)\n"]
    for tok, ctx in missing:
        L.append("- `%s` … %s …" % (tok, ctx))
    L.append("\n## Claims checked against an exact string in their source\n")
    bad = 0
    for claim, f, s in FACTS:
        path = os.path.join(root, f)
        ok = os.path.exists(path) and s in open(path, encoding="utf-8", errors="replace").read()
        bad += not ok
        L.append("- %s: %s (`%s`)" % ("ok" if ok else "**NOT FOUND**", claim, f))
    comp = [("45% of paragraphs naming Umar in law works", 5847 / (5847 + 7022), 0.45),
            ("19% of paragraphs naming Uthman in law works", 1013 / (1013 + 4317), 0.19),
            ("lead 5.8 to 1 in law books", 5847 / 1013, 5.8),
            ("lead 1.6 to 1 in histories", 7022 / 4317, 1.6),
            ("change of the name rule at most 1.3% (Uthman, histories)", max(5847 / 5821, 7022 / 6942, 1013 / 1007, 4317 / 4261) - 1, 0.013),
            ("3% of Umar's cases: caliph faulted", 8 / 278, 0.03),
            ("26% of Uthman's cases: caliph faulted", 82 / 313, 0.26),
            ("69% kept by the strict count (Umar)", 1152 / 1666, 0.69),
            ("54% kept by the strict count (Uthman)", 340 / 633, 0.54),
            ("159 events a year (1,666 / 10.5)", 1666 / 10.5, 159),
            ("53 events a year (633 / 12)", 633 / 12.0, 53),
            ("distinct acts Umar 51%", 30 / 59, 0.51),
            ("distinct acts Uthman 67%", 18 / 27, 0.67)]
    L.append("\n## Shares recomputed\n")
    for name, v, shown in comp:
        places = len(repr(shown).split(".")[1]) if "." in repr(shown) and shown < 10 else 0
        r = round(v, places) if places else round(v)
        ok = abs(r - shown) < 1e-9
        bad += not ok
        L.append("- %s: computed %.4f, shown %s: %s" % (name, v, shown, "ok" if ok else "**DIFFERS**"))
    L.append("\n%d claim(s) failed.\n" % bad)
    open(report, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:3]))
    print("\n".join(x for x in L if x.startswith("- `") or "NOT FOUND" in x or "DIFFERS" in x))
    print(L[-1])


if __name__ == "__main__":
    main()
