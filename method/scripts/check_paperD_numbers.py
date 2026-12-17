"""Check every number in paper-D against the files it was drawn from (copied from check_paperC_numbers.py, 1 Dec 2026;
the facts paper-D no longer uses are dropped and those of the revision added).

Usage: python -I method/scripts/check_paperD_numbers.py <root> <paper.md> <report.md>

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
                       "analysis/focal/maskR/manifest.json", "analysis/review-paperB.md", "analysis/review-round3.md",
                       "analysis/unasked/*.md", "analysis/unasked/recall-count.txt", "analysis/paperD/*.md",
                       "evidence/author-apart/agreement.md", "analysis/paperC/narrator-check-corrected-rule.txt"]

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
DROPPED_D = {"patrol by share 8.5", "patrol by years 16.5", "unasked strict 21 and none", "unasked Uthman 3 cases, 2 firm",
             "brought by another 16/26 and 11/21, p 0.57", "narrator check 2.8% and 4.2%, 5.78 to 5.86", "narrator check 5.77",
             "narrator share 2.8% and 4.2%"}
NEW_D = [
    ("28 and 3 cases with brought_by empty, 3 of Uthman 2 firm", "analysis/response-cell-detail.md", "| not brought by someone else | 0 | 28 | 0 | 0 | 1 | 2 | 0 | 0 | 100% and 67% | 0.097 |"),
    ("no complainant named 25 v 2; 7.4, p 0.010; 14.4, p < 0.0001", "analysis/unasked/results.md", "| answers 1 and 2 | 25 | 2 | 7.4 | 0.010 | 14.4 | < 0.0001 |"),
    ("seen himself 15 v 1; p 0.041 and 0.0001", "analysis/unasked/results.md", "| answer 1 | 15 | 1 | 4.4 | 0.041 | 8.5 | 0.0001 |"),
    ("borderline moved: p 0.070", "analysis/unasked/results.md", "| answer 1, the two borderline cases moved to 2 | 13 | 1 | 3.9 | 0.070 | 7.5 | 0.0004 |"),
    ("10 and 1 reached, 3 and 1 named", "analysis/unasked/results.md", "| 2. It reached him, no one named | 10 | 1 |"),
    ("6 saw himself", "analysis/unasked/results.md", "| of which: he saw it or went to the official himself | 6 | 1 |"),
    ("8 brought by the official", "analysis/unasked/results.md", "| of which: the official or his messenger brought it before him himself | 8 | 0 |"),
    ("strict 18 and none", "analysis/unasked/results.md", "no complainant named, **Umar 18, Uthman 0**"),
    ("complaint row 19/29 v 11/22", "analysis/unasked/results.md", "**Umar 19/29 (66%), Uthman 11/22 (50%)**; difference +15.5 points, Newcombe 95% interval -11.0 to +39.7; Fisher two-sided p 0.389"),
    ("Holm 0.15", "analysis/unasked/results.md", "the official row's p 0.025 becomes 0.15"),
    ("with Ibn Amir 25 v 3, p 0.030", "analysis/unasked/recall-check.md", "(expected 7.7 of 28), one-sided p 0.030"),
    ("18 events outside the 555", "analysis/unasked/recall-count.txt", "of which coded with an instrument of oversight or penalty 18"),
    ("neither side Umar 14 and 16", "analysis/paperD/neither-side.md", "Umar: 30 cases on neither side: refusals (declines) 14, no answer told 16"),
    ("neither side Uthman 22 and 46, 14 faulted", "analysis/paperD/neither-side.md", "Uthman: 68 cases on neither side: refusals (declines) 22, no answer told 46; of them, cases in which the caliph himself is faulted: 14."),
    ("authors' side agreement 74%, kappa 0.42", "evidence/author-apart/agreement.md", "Side alike (gentler / firmer / neither): 74% (kappa 0.424)"),
    ("authors put 32 and 27, 16 alike", "evidence/author-apart/agreement.md", "author 1 32, author 2 27; both on the same side: 16"),
    ("author 1: Umar 5+4, Uthman 19+4", "evidence/author-apart/agreement.md", "| Umar | 1 | 5 | 4 | 8 | 11 | 1 | 1 |"),
    ("author 2: Umar 7+3", "evidence/author-apart/agreement.md", "| Umar | 2 | 7 | 3 | 7 | 13 | 0 | 0 |"),
    ("author 1: Uthman 19+4", "evidence/author-apart/agreement.md", "| Uthman | 1 | 19 | 4 | 11 | 32 | 2 | 0 |"),
    ("author 2: Uthman 15+2", "evidence/author-apart/agreement.md", "| Uthman | 2 | 15 | 2 | 15 | 33 | 3 | 0 |"),
    ("pooled, author 1", "evidence/author-apart/agreement.md", "| the 98 resolved by author 1 | 104/257 (40%) | 98/268 (37%) | +3.9 | -4.4 to 12.1 | 0.371 |"),
    ("pooled, author 2", "evidence/author-apart/agreement.md", "| the 98 resolved by author 2 | 103/258 (40%) | 96/262 (37%) | +3.3 | -5.0 to 11.5 | 0.471 |"),
    ("pooled, all gentle", "evidence/author-apart/agreement.md", "| bound: all 98 gentler | 100/278 (36%) | 94/313 (30%) | +5.9 | -1.6 to 13.5 | 0.136 |"),
    ("pooled, all firm", "evidence/author-apart/agreement.md", "| bound: all 98 firmer | 130/278 (47%) | 162/313 (52%) | -5.0 | -13.0 to 3.1 | 0.249 |"),
    ("official, author 1", "evidence/author-apart/agreement.md", "| the 98 resolved by author 1 | 44/54 (81%) | 13/25 (52%) | +29.5 | 7.7 to 49.7 | 0.014 |"),
    ("official, author 2", "evidence/author-apart/agreement.md", "| the 98 resolved by author 2 | 45/55 (82%) | 13/25 (52%) | +29.8 | 8.1 to 50.0 | 0.013 |"),
    ("narrator corrected: 4.1%", "analysis/paperC/narrator-check-corrected-rule.txt", "narrator-marked    42 ( 4.1%)"),
    ("narrator corrected: 2.8%", "analysis/paperC/narrator-check-corrected-rule.txt", "narrator-marked   162 ( 2.8%)"),
    ("narrator corrected: 5.77 to 5.85", "analysis/paperC/narrator-check-corrected-rule.txt", "lead law 5.85 : 1"),
    ("narrator corrected: 5.76", "analysis/paperC/narrator-check-corrected-rule.txt", "lead law 5.76 : 1"),
    ("narrator corrected: 5.77 as in Figure 2", "analysis/paperC/narrator-check-corrected-rule.txt", "lead law 5.77 : 1"),
    ("85 cases coded on the new sheets", "evidence/author-apart/agreement.md", "98 cases (Umar 30, Uthman 68): 85 coded on the new sheets"),
]
FACTS = ([f for f in B.FACTS if f[0] not in DROPPED] + [f for f in NEW if f[0] not in DROPPED_D] + NEW_D
         + [("masking", "analysis/focal/maskR/masking-results.md", x) for x in sys.argv[4:]])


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
            ("distinct acts Uthman 67%", 18 / 27, 0.67),
            ("author 1 places 9 of Umar's on a side", 5 + 4, 9),
            ("author 1 places 23 of Uthman's on a side", 19 + 4, 23),
            ("author 2 places 10 of Umar's on a side", 7 + 3, 10),
            ("author 2 places 17 of Uthman's on a side", 15 + 2, 17),
            ("Uthman's share of events 27.5%", 633 / 2299, 0.275),
            ("official row = complaint 19 + unnamed 25 (Umar 44 of 54)", (19 + 25) / (29 + 25), 44 / 54),
            ("official row = complaint 11 + unnamed 2 (Uthman 13 of 24)", (11 + 2) / (22 + 2), 13 / 24),
            ("Holm: 0.025 x 6 = 0.15", 0.025 * 6, 0.15),
            ("authors coded 145 cases (60 + 85)", 60 + 85, 145)]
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
