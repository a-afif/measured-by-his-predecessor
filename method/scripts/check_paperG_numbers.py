"""Check every number in paper-G against the files it was drawn from (16 Dec 2026, latest). No AI involved.

Usage: python -I -X utf8 method/scripts/check_paperG_numbers.py <root> <paper.md> <report.md> [<masking string> ...]

The checks are those of check_paperF_numbers.py, with the claims paper-G no longer states dropped (the counts with
the first net alone, the wider net's sample row, the one-sided bound and the estimate scaled from the sample) and
those of the wider net read whole added: the rates over all of Umar's 252 events, the three lines with both nets
on both sides, and where the cases found outside the selection fall. The masking strings are passed on to the
paper-D checker, as before.
The script changes nothing but its report.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_paperF_numbers as F  # noqa: E402,F401  (drops and adds the claims of paper-F in E.FACTS and E.COMP)
import check_paperE_numbers as E  # noqa: E402

# claims of paper-F that paper-G no longer states in the article
DROPPED_G = {
    "cases 29 v 3: 8.8 expected, p 0.012",
    "cases 32 v 4: p 0.016",
    "officials 20 v 3: p 0.087",
    "officials 21 v 4: p 0.141",
    "the caliph himself sees or asks, with the cases found: 19 v 2",
    "wider net: 60 read in a sample, 40 read whole",
    "wider net: clear cases 1 and 0",
    "wider net: doubtful 3 and 3",
    "wider net: clear and doubtful 4 of 60 and 3 of 40",
    "one-sided bound 29 v 7: p 0.186",
    "scaled estimate: about 17 clear and doubtful",
    "scaled estimate: interval 5 to 41",
}
DROPPED_COMP_G = {
    "events of Umar's wider net not read: 192 (252 - 60)",
    "cases with the found ones, Umar: 29 (25 + 4)",
    "with the borderline ones, Umar: 32 (29 + 3)",
    "with the borderline ones, Uthman: 4 (3 + 1)",
    "Uthman's side of the one-sided bound: 7 (2 + 2 + 3)",
    "8.8 of 32 cases expected for Uthman",
}

RU = "analysis/unasked/recall-umar-results.md"
LEAST = "least favourable: Umar's clear cases only, Uthman's with every borderline and doubtful one"
MID = "with the borderline and the doubtful on both sides"
NEW_G = [
    ("wider net read whole: 60, 192, 252 and 40 events", RU, "| Events read in Arabic | 60 | 192 | 252 | 40 |"),
    ("wider net read whole: one clear case, Umar's", RU,
     "| a clear case of an official's conduct taken up, no complainant named | 1 | 0 | 1 | 0 |"),
    ("clear and doubtful events: 13 of 252 (5.2%) and 3 of 40", RU,
     "Clear and doubtful events together: Umar 13 of 252 (5.2%), Uthman 3 of 40"),
    ("clear and doubtful events: 7.5%, p 0.467", RU, "(7.5%); p = 0.467."),
    ("the two records yield such events alike (fixed beforehand)", RU,
     "events alike in the wider net, as the sample showed."),
    ("cases, clear only, both nets: 30 v 3, p 0.009", RU, "| cases, clear cases only | 30 : 3 | 9.1 | 0.009 |"),
    ("cases, borderline and doubtful on both sides: 44 v 7, p 0.016", RU, "| cases, %s | 44 : 7 | 14.0 | 0.016 |" % MID),
    ("cases, least favourable: 30 v 7, p 0.161", RU, "| cases, %s | 30 : 7 | 10.2 | 0.161 |" % LEAST),
    ("officials, clear only, both nets: 21 v 3, p 0.071", RU, "| officials, clear cases only | 21 : 3 | 6.6 | 0.071 |"),
    ("officials, borderline and doubtful on both sides: 28 v 6, p 0.134", RU, "| officials, %s | 28 : 6 | 9.4 | 0.134 |" % MID),
    ("officials, least favourable: 21 v 6, p 0.354", RU, "| officials, %s | 21 : 6 | 7.4 | 0.354 |" % LEAST),
    ("the caliph himself sees or asks, clear cases, both nets: 19 v 2", RU, "| cases, clear cases only | 19 : 2 | 5.8 | 0.045 |"),
    ("the caliph himself sees or asks, least favourable: 19 v 3, p 0.107", RU, "| cases, %s | 19 : 3 | 6.1 | 0.107 |" % LEAST),
    ("found outside the selection: 19 matters and 5", RU,
     "the two nets found 19 matters of Umar and 5 of Uthman outside the selection"),
    ("Uthman's share of the events outside the selection: 347 of 1,746, 20%", RU, "1,746, 20%; 4.8 expected"),
]
E.FACTS = [f for f in E.FACTS if f[0] not in DROPPED_G] + NEW_G

# ---- Public sources only (16 Dec 2026, when the copy for a public repository was made and this check was run in it).
# Up to paper-F thirteen claims were checked against the project's working notes, and a number counted as found if
# it stood in those notes, in the record of a revision or in the report of an earlier check. None of these is in the
# public repository. From here on each claim is checked against a data or method file, four of them by counting the
# data itself (COUNTED below), and a number must stand in a data, result or method file.
NOT_DATA = {"CLAUDE.md", "analysis/leading-findings.md", "analysis/thesis-options.md", "analysis/paperC/*.md",
            "analysis/paperD/*.md", "analysis/paperE/*.md"}
E.SOURCES = [s for s in E.SOURCES if s not in NOT_DATA] + [
    "analysis/paperC/stats.md", "analysis/paperC/figure2-boundary.md", "analysis/paperD/neither-side.md",
    "evidence/counts.md", "evidence/check-results.md"]
RUN_R = "analysis/focal/runR/full-run-report.md"
REPOINT = {
    "agreement side 91%, person 89%, matter 93%": ("analysis/response-counts.md",
        "agree on the side of the response in 91% of the encounters, on the kind of person in 89% and on the matter in 93%"),
    "891 of 899 quotations": (RUN_R, "Of their 899 Arabic quotations, 891 stand word for word in the passage, 8 differ by a word"),
    "632 exchanges, 595 cases": (RUN_R,
        "632 exchanges after two blind joining readings, 595 cases after two blind case readings: Umar 281, Uthman 314"),
    "17 occasions on Uthman's side": ("evidence/sound/step7-report.md", "with 17 occasions on"),
    "613 pages, 1,485 reports, 515 occasions": ("evidence/sound/stage2-report.md",
        "613 pages; **1,485 reports** (Umar volume 1,014, Uthman volume 471)"),
    "tier agreement 99% and 96%": ("evidence/sound/agreement-stage1.md",
        "| tier (by rule from what each copied) | 88 | 87 | 99% | 0.98 |"),
    "blind check 27 of 27": ("evidence/sound/stage1-report.md", "tier 27 of 27"),
    "events 3,188": ("evidence/counts.md", "Events: 3188 (rows eligible 5368; assigned to an event 5368; assigned twice 0)"),
    "582 works, fifteen strings": ("method/search-log.md", "582 different works"),
    "sound gentler 46 of 70, 14 of 20": ("evidence/sound/step7-report.md",
        "the gentler responses (accepts, explains, lets pass) are 46 of 70 for Umar (66%) and 14 of 20 for Uthman"),
}
COUNTED = {"census 9,648 / 3,188", "96 of 215", "41 administrative terms"}      # counted from the data: see counted()
E.FACTS = [(c,) + REPOINT[c] if c in REPOINT else (c, f, n) for c, f, n in E.FACTS if c not in COUNTED] + [
    ("515 occasions of the sound reports", "evidence/sound/stage2-report.md", "**515 occasions: 506 acts of leading"),
    ("tier agreement in the second stage: 96%", "evidence/sound/agreement-stage2.md",
     "| tier (by rule from what each copied) | 52 | 50 | 96% | 0.94 |"),
]
assert not [f for f in E.FACTS if f[1] in NOT_DATA], "a claim still rests on a file that is not public"


def counted(root):
    """Four figures counted from the data itself: the census, its events, the terms of the keyword filter and the
    events with a critical report that rest on a weak route alone."""
    import csv
    import json
    import re
    csv.field_size_limit(1 << 30)

    def lines(rel):
        with open(os.path.join(root, *rel.split("/")), encoding="utf-8-sig", newline="") as fh:
            return sum(1 for _ in csv.reader(fh)) - 1

    with open(os.path.join(root, "method", "scripts", "make_chunk.py"), encoding="utf-8") as fh:
        src = fh.read()
    adm = src[src.index("ADM = ("):]
    adm = "".join(re.findall(r'r"([^"]*)"', adm[:adm.index(")\")") + 3]))
    terms = adm.strip("()").split("|")
    with open(os.path.join(root, "analysis", "figures", "figure-data.json"), encoding="utf-8") as fh:
        crit = json.load(fh)["critical"]
    return [
        ("reports in the census: 9,648 (lines of evidence/evidence-table.csv)", lines("evidence/evidence-table.csv"), 9648),
        ("events: 3,188 (lines of evidence/events.csv)", lines("evidence/events.csv"), 3188),
        ("terms of the keyword filter: 41 (ADM in method/scripts/make_chunk.py)", len(terms), 41),
        ("events with a critical report about Uthman: 215 (analysis/figures/figure-data.json)", crit["total"], 215),
        ("of them on al-Waqidi, Abu Mikhnaf or no chain alone: 96 (45 + 51)",
         crit["waqidi_or_abu_mikhnaf_only"] + crit["no_chain"], 96),
    ]

E.COMP = [c for c in E.COMP if c[0] not in DROPPED_COMP_G] + [
    ("the rest of Umar's wider net: 192 (252 - 60)", 252 - 60, 192),
    ("13 of 252 as a share: 5.2%", 100 * 13 / 252, 5.2),
    ("3 of 40 as a share: 7.5%", 100 * 3 / 40, 7.5),
    ("p 0.467 shown as 0.47", 0.467, 0.47),
    ("p 0.161 shown as 0.16", 0.161, 0.16),
    ("p 0.134 shown as 0.13", 0.134, 0.13),
    ("p 0.354 shown as 0.35", 0.354, 0.35),
    ("p 0.107 shown as 0.11", 0.107, 0.11),
    ("clear cases, both nets, Umar: 30 (25 + 4 + 1)", 25 + 4 + 1, 30),
    ("with every borderline and doubtful one, Umar: 44 (30 + 3 + 11)", 30 + 3 + 11, 44),
    ("with every borderline and doubtful one, Uthman: 7 (3 + 1 + 3)", 3 + 1 + 3, 7),
    ("found outside the selection, Umar: 19 (4 + 3 + 1 + 11)", 4 + 3 + 1 + 11, 19),
    ("found outside the selection, Uthman: 5 (1 + 1 + 3)", 1 + 1 + 3, 5),
    ("Uthman's share of the events outside the selection: 20% (347 of 1,746)", 100 * 347 / 1746, 20),
    ("the caliph sees or asks, least favourable, Uthman: 3 (1 + 1 + 1)", 1 + 1 + 1, 3),
]

if __name__ == "__main__":
    E.COMP = E.COMP + counted(sys.argv[1])
    E.main()
