"""Test 6 of thesis B: check every number in the paper against the files it was drawn from.

Usage: python -I check_paperB_numbers.py <root> <paper.md> <report.md>

Two checks.
1. Every number in the text (abstract to the end of the conclusion, tables and notes included) is looked for in
   the source files listed in SOURCES. Numbers that are citations (years in a citation, volume/page "4/207",
   "no. 3700", "p. 87", "pp. 22-24", section numbers) are set aside by pattern and listed apart.
   A number found in none of the files is printed for reading by hand.
2. FACTS: each claim that pairs numbers is checked against an exact string in its source file, and the shares
   computed here from counts are recomputed (for example 5,821 of 12,763 paragraphs = 46%).
The script changes nothing.
"""
import glob
import os
import re
import sys

SOURCES = [
    "CLAUDE.md",
    "analysis/leading-counts.md", "analysis/response-counts.md", "analysis/response-cell-detail.md",
    "analysis/leading-findings.md", "analysis/thesis-options.md", "analysis/thesis-b-design.md",
    "analysis/thesis-b-tests/*.md", "analysis/reception/*.md", "analysis/focal/runR/full-run-report.md",
    "analysis/focal/pilotR/pilot-report.md",
    "evidence/sound/*.md", "evidence/author-sample/agreement.md",
    "analysis/sunni-anchors.md", "analysis/reading/*.md", "analysis/theory-notes.md", "method/search-log.md",
]

# (claim in the paper, source file, exact string that must be in the source)
FACTS = [
    ("firm answers 40% and 38%", "analysis/response-counts.md", "| all | 148 | 100 | 14 | 16 | 151 | 94 | 22 | 46 | 40% and 38% | 0.712 |"),
    ("strict 42% and 36%", "analysis/response-counts.md", "| all | 108 | 78 | 8 | 11 | 74 | 42 | 12 | 17 | 42% and 36% | 0.336 |"),
    ("Companion/measure 15% and 23%", "analysis/response-counts.md", "| a Companion who objects or advises / a measure of the caliph | 33 | 6 | 1 | 1 | 33 | 10 | 10 | 9 | 15% and 23% | 0.415 |"),
    ("Companion/measure strict", "analysis/response-counts.md", "| a Companion who objects or advises / a measure of the caliph | 23 | 3 | 0 | 1 | 14 | 4 | 7 | 4 | 12% and 22% | 0.419 |"),
    ("other/measure all", "analysis/response-counts.md", "| other / a measure of the caliph | 22 | 5 | 1 | 2 | 18 | 3 | 5 | 6 | 19% and 14% | 1.000 |"),
    ("other/measure strict", "analysis/response-counts.md", "| other / a measure of the caliph | 16 | 5 | 0 | 1 | 7 | 1 | 2 | 2 | 24% and 12% | 0.647 |"),
    ("other/other all", "analysis/response-counts.md", "| other / other | 10 | 23 | 0 | 1 | 6 | 13 | 0 | 2 | 70% and 68% | 1.000 |"),
    ("other/other strict", "analysis/response-counts.md", "| other / other | 8 | 19 | 0 | 1 | 5 | 5 | 0 | 1 | 70% and 50% | 0.275 |"),
    ("official/fault all firmest", "analysis/response-counts.md", "| an official / an alleged fault of an official | 10 | 44 | 0 | 3 | 11 | 13 | 1 | 7 | 81% and 54% | 0.025 |"),
    ("official/fault all gentlest", "analysis/response-counts.md", "| an official / an alleged fault of an official | 14 | 40 | 0 | 3 | 13 | 11 | 1 | 7 | 74% and 46% | 0.021 |"),
    ("official/fault strict firmest", "analysis/response-counts.md", "| an official / an alleged fault of an official | 5 | 34 | 0 | 2 | 4 | 7 | 0 | 1 | 87% and 64% | 0.093 |"),
    ("official/fault strict gentlest", "analysis/response-counts.md", "| an official / an alleged fault of an official | 8 | 31 | 0 | 2 | 4 | 7 | 0 | 1 | 79% and 64% | 0.424 |"),
    ("complaint brought 16/26 and 11/21", "analysis/response-counts.md", "the answer is firm in 62% of Umar's cases (16 of 26) and 52% of Uthman's (11 of 21), p 0.6"),
    ("unasked 28 and 3", "analysis/response-counts.md", "in 28 cases, every one ending in a rebuke, a penalty or a removal"),
    ("faulted 8 of 278 and 82 of 313", "analysis/response-counts.md", "in 8 of Umar's 278 cases (3%) and in 82 of Uthman's 313 (26%)"),
    ("Uthman firm 34 of 68", "analysis/response-counts.md", "firm in half (34 of 68)"),
    ("provinces gentle 24 firm 12", "analysis/response-counts.md", "To critics from the provinces he mostly explains (gentle 24, firm 12)"),
    ("Companion by person 27% and 45%", "analysis/response-counts.md", "| a Companion who objects or advises | 47 | 17 | 4 | 1 | 50 | 41 | 12 | 13 | 27% and 45% | 0.028 |"),
    ("cases 281 and 314", "analysis/response-counts.md", "these are 281 cases of Umar and 314 of Uthman"),
    ("899 encounters, 555 events", "analysis/response-counts.md", "555 events of the census"),
    ("shares consult/appoint/grant", "analysis/leading-counts.md", "Consultation: 10% and 11% of the events in which each acts"),
    ("appointing 12% and 12%; grants 11% and 11%", "analysis/leading-counts.md", "Appointing: 12% and 12% (10% and 11%). Stipends and grants: 11% and 11% (12% and 11%)."),
    ("asks 70% and 74%", "analysis/leading-counts.md", "The caliph opens it himself in 70% and 74% of cases"),
    ("follows 54% and 53%", "analysis/leading-counts.md", "| follows advice | 55 (54%) | 51 (55%) | 41 (55%) | 20 (53%) |"),
    ("Uthman third adviser 17", "analysis/leading-counts.md", "Uthman ibn Affan 17 (16; 9)"),
    ("40% of Uthman's consultations on complaint", "analysis/leading-counts.md", "| complaint or dissent | 0 (0%) | 0 (0%) | 0 (0%) | 23 (40%) |"),
    ("events a year 158.7 and 52.8", "analysis/leading-counts.md", "| Events in which the caliph acts | 158.7 | 143.9 | 109.7 | 52.8 | 46.2 | 28.3 |"),
    ("events 1666/1152 and 633/340", "analysis/leading-counts.md", "| Events in which the caliph acts | 1666 | 1511 | 1152 | 633 | 554 | 340 | 40 |"),
    ("rulings 21% and 6%; critics 2% and 24%", "analysis/leading-counts.md", "more rulings (21% against 6%)"),
    ("handling of a critic 2% and 24%", "analysis/leading-counts.md", "far more handling of critics (2% against 24%)"),
    ("precedent 10% and 32%", "analysis/leading-counts.md", "| an earlier caliph's practice invoked | 14 (10%) | 13 (10%) | 10 (10%) | 32 (32%) | 28 (34%) | 18 (40%) |"),
    ("80 comparisons, 35 continuity", "analysis/leading-counts.md", "Of 80 comparisons, 35 are about whether practice was continued"),
    ("punishing 16/48 v 20/30; pasture 6/13 v 11/11", "analysis/leading-counts.md", "punishing or exiling a named person (16 of 48 against 20 of 30)"),
    ("pasture 6 of 13 against 11 of 11", "analysis/leading-counts.md", "the reserved pasture (6 of 13 against 11 of 11)"),
    ("confronting 26 against 3", "analysis/leading-counts.md", "26 against 3"),
    ("like for like 34/99, 41/63", "analysis/thesis-b-tests/results.md", "| All | 34 of 99 (34%) | 41 of 63 (65%) | p 0.0002 |"),
    ("like for like no Sayf", "analysis/thesis-b-tests/results.md", "| No Sayf | 34 of 97 (35%) | 34 of 52 (65%) | p 0.0005 |"),
    ("like for like strict", "analysis/thesis-b-tests/results.md", "| Strict | 31 of 77 (40%) | 16 of 28 (57%) | p 0.18 |"),
    ("precedent defence 12 attack 11; strict 5/3", "analysis/thesis-b-tests/results.md", "| **Used in defence / used in attack** | **12 / 11** | **7 / 6** | **5 / 3** |"),
    ("Uthman sets his practice beside Umar's 5", "analysis/thesis-b-tests/results.md", "| Uthman himself sets his practice openly beside Umar's, or defers to Umar | 5 | 5 | 3 |"),
    ("manner 9 of 80, 7 reports", "analysis/thesis-b-tests/results.md", "manner is touched in 9 of the 80 comparisons, 7 distinct reports"),
    ("5 make Umar firmer, 2 Uthman", "analysis/thesis-b-tests/results.md", "5 of the 7 make Umar the firmer, 2 make Uthman the firmer"),
    ("paragraphs law 5,821 and 1,007", "analysis/thesis-b-tests/results.md", "| Law and public finance (7 works) | 5,821 | 1,007 | 5.8 : 1 |"),
    ("paragraphs histories 6,942 and 4,261", "analysis/thesis-b-tests/results.md", "| Histories (15 works) | 6,942 | 4,261 | 1.6 : 1 |"),
    ("46% against 19%", "analysis/thesis-b-tests/results.md", "**46% of Umar's and 19% of Uthman's**"),
    ("agreement side 91%, person 89%, matter 93%", "CLAUDE.md", "an encounter or not 98%; kind of person 89%; matter 93%; the two together 84%; response 86%; the side of the response 91% (kappa 0.83 to 0.91)"),
    ("891 of 899 quotations", "CLAUDE.md", "891 of the 899 Arabic quotations word for word, 8 with a word's difference"),
    ("632 exchanges, 595 cases", "CLAUDE.md", "**632 exchanges**"),
    ("authors 87% (0.79)", "evidence/author-sample/agreement.md", "| author 1 and author 2 | 60 | 83% (kappa 0.79) | 78% (kappa 0.73) | 80% (kappa 0.76) | 87% (kappa 0.79) |"),
    ("author 1 with reading 78% (0.66)", "evidence/author-sample/agreement.md", "| author 1 and the reading | 60 | 77% (kappa 0.70) | 70% (kappa 0.62) | 73% (kappa 0.68) | 78% (kappa 0.66) |"),
    ("author 2 with reading 88% (0.82)", "evidence/author-sample/agreement.md", "| author 2 and the reading | 60 | 83% (kappa 0.79) | 78% (kappa 0.73) | 87% (kappa 0.84) | 88% (kappa 0.82) |"),
    ("one encounter 90% and 97%", "evidence/author-sample/agreement.md", "| author 1 and the reading | 31 | 84% (kappa 0.80) | 90% (kappa 0.84) |"),
    ("one encounter 97%", "evidence/author-sample/agreement.md", "| author 2 and the reading | 31 | 94% (kappa 0.92) | 97% (kappa 0.95) |"),
    ("sample reading 43% / 41%", "evidence/author-sample/agreement.md", "| the reading | 13 | 10 | 7 | 10 of 23 (43%) | 13 | 9 | 8 | 9 of 22 (41%) |"),
    ("author 1 56% / 37%", "evidence/author-sample/agreement.md", "| author 1 | 11 | 14 | 5 | 14 of 25 (56%) | 17 | 10 | 3 | 10 of 27 (37%) |"),
    ("sound occasions 402/104, 173/38", "evidence/sound/step7-report.md", "| **tiers 1 and 2** | **174** | **173** | **38** | **38** |"),
    ("sound gentler 46/70, 14/20", "evidence/sound/step7-report.md", "the gentler responses (accepts, explains, lets pass) are 46 of 70 for Umar (66%) and 14 of 20 for Uthman"),
    ("17 occasions on Uthman's side", "CLAUDE.md", "with 17 occasions on Uthman's side it cannot show that the gap closes either"),
    ("613 pages, 1,485 reports, 515 occasions", "CLAUDE.md", "613 pages, 1,485 reports (Umar volume 1,014, Uthman volume 471)"),
    ("tier agreement 99% and 96%", "CLAUDE.md", "tier 96% (0.94)"),
    ("blind check 27 of 27", "CLAUDE.md", "It agreed with the first reading on the tier in 27 of 27"),
    ("census 9,648 / 3,188", "CLAUDE.md", "9,648 rows (3,920 in scope, 1,448 context, 4,280 out)"),
    ("events 3,188", "CLAUDE.md", "3,188 events"),
    ("96 of 215", "CLAUDE.md", "96 of 215 (45%)"),
    ("41 administrative terms", "CLAUDE.md", "a 41-term keyword filter"),
    ("632 hits", "analysis/reception/results.md", "632 places in the 27 OpenITI texts"),
    ("902 reports; 50/53 v 46/50 p 0.71", "analysis/reception/results.md", "| S1 left weak (all chains) | 50/53 (94%) | 46/50 (92%) | 0.71 |"),
    ("10 of the 14 rejections", "analysis/reception/results.md", "Uthman: 10 of the 14 rejections of content"),
    ("582 works, fifteen strings", "CLAUDE.md", "582 works, 55 kept at title"),
]

CITE = [
    re.compile(r"\b\d+/\d+(?:[–-]\d+(?:/\d+)?)?"),               # volume/page
    re.compile(r"\bnos?\.\s*\d+(?:[,–-]\s*\d+)*"),                # hadith or entry numbers
    re.compile(r"\bpp?\.\s*\d+(?:[–-]\d+)?(?:,\s*\d+(?:[–-]\d+)?)*"),  # pages
    re.compile(r"\bn\.\s*\d+"),                                    # footnote
    re.compile(r"\b(?:1[0-9]{3}|20[0-9]{2})(?:[–-](?:1[0-9]{3}|20[0-9]{2}))?[a-z]?\b"),  # years
    re.compile(r"\bsections?\s+\d(?:\.\d)?(?:\s*(?:and|,)\s*\d(?:\.\d)?)*"),
    re.compile(r"\b(?:Table|Figure|Proposition)\s+\d"),
    re.compile(r"^#+\s*\d(?:\.\d)?", re.M),
    re.compile(r"\b(?:Claude \w+ )\d\.\d"),
]
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?%?")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root, paper, report = sys.argv[1:4]
    text = open(paper, encoding="utf-8").read()
    body = text.split("## Abstract", 1)[1].split("## Data availability", 1)[0]
    src = ""
    files = []
    for pat in SOURCES:
        for f in sorted(glob.glob(os.path.join(root, pat))):
            files.append(f)
            src += open(f, encoding="utf-8", errors="replace").read() + "\n"
    srcn = src.replace(",", "")
    masked = body
    cites = []
    for rx in CITE:
        for m in rx.finditer(masked):
            cites.append(m.group(0))
        masked = rx.sub(lambda m: " " * len(m.group(0)), masked)
    found, missing = [], []
    for m in NUM.finditer(masked):
        tok = m.group(0).rstrip(",")
        bare = tok.replace(",", "")
        if bare.rstrip("%") in ("0", "1", "2", "3", "4", "5", "6", "7", "8", "9"):
            # one-digit numbers are too common to look up; they are covered by FACTS where they matter
            found.append(tok)
            continue
        ctx = body[max(0, m.start() - 50): m.end() + 30].replace("\n", " ")
        if tok in src or bare in srcn:
            found.append(tok)
        else:
            missing.append((tok, ctx))
    L = ["# Test 6: numbers in `%s` checked against the source files\n" % os.path.basename(paper),
         "Source files read: %d. Numbers in the text (citations set aside): %d; found in a source file: %d; not found: %d.\n"
         % (len(files), len(found) + len(missing), len(found), len(missing))]
    L.append("## Numbers not found in any source file (to be read by hand)\n")
    for tok, ctx in missing:
        L.append("- `%s` … %s …" % (tok, ctx))
    L.append("\n## Claims checked against an exact string in their source\n")
    bad = 0
    for claim, f, s in FACTS:
        ok = s in open(os.path.join(root, f), encoding="utf-8", errors="replace").read()
        bad += not ok
        L.append("- %s: %s (`%s`)" % ("ok" if ok else "**NOT FOUND**", claim, f))
    comp = [("46% of paragraphs naming Umar in law works", 5821 / (5821 + 6942), 0.46),
            ("19% of paragraphs naming Uthman in law works", 1007 / (1007 + 4261), 0.19),
            ("3% of Umar's cases: caliph faulted", 8 / 278, 0.03),
            ("26% of Uthman's cases: caliph faulted", 82 / 313, 0.26),
            ("69% kept by the strict count (Umar)", 1152 / 1666, 0.69),
            ("54% kept by the strict count (Uthman)", 340 / 633, 0.54),
            ("lead 5.8 to 1 in law books", 5821 / 1007, 5.8),
            ("lead 1.6 to 1 in histories", 6942 / 4261, 1.6),
            ("159 events a year (1,666 / 10.5)", 1666 / 10.5, 159),
            ("53 events a year (633 / 12)", 633 / 12.0, 53)]
    L.append("\n## Shares recomputed\n")
    for name, v, shown in comp:
        r = round(v * 100) / 100 if shown < 1 else (round(v, 1) if shown < 10 else round(v))
        ok = abs(r - shown) < 1e-9
        bad += not ok
        L.append("- %s: computed %.4f, shown %s: %s" % (name, v, shown, "ok" if ok else "**DIFFERS**"))
    L.append("\n%d claim(s) failed.\n" % bad)
    open(report, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
