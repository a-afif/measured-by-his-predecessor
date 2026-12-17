"""Check every number in paper-F against the files it was drawn from (16 Dec 2026, later). No AI involved.

Usage: python -I -X utf8 method/scripts/check_paperF_numbers.py <root> <paper.md> <report.md> [<masking string> ...]

The checks are those of check_paperE_numbers.py, with the claims paper-F no longer states dropped (the counts with
Ibn Amir alone) and those of the searches outside the selection added, for both caliphs: the first net, the cases
found, the counts with them, the wider net, its one-sided bound and the estimate scaled from the sample. The
masking strings are passed on to the paper-D checker, as before.
The script changes nothing but its report.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_paperE_numbers as E  # noqa: E402

# claims of paper-E that paper-F no longer states
DROPPED_F = {"cases 25 v 3: p 0.030", "cases 25 v 4: p 0.067", "officials 18 v 3: p 0.130"}

RU = "analysis/unasked/recall-umar-results.md"
NEW_F = [
    ("first net: 82 and 18 events read", RU, "| of these, coded with an instrument of oversight or a penalty: read in Arabic | 82 | 18 |"),
    ("first net: 4 cases and 1", RU, "| a case of an official's conduct taken up, no complainant named | 4 | 1 |"),
    ("first net: 3 borderline and 1", RU, "| a borderline case of that kind | 3 | 1 |"),
    ("five for each hundred events read (Umar)", RU, "found for each hundred events read, 5 (9 with the borderline cases)."),
    ("six for each hundred events read (Uthman)", RU, "found for each hundred events read, 6 (11 with the borderline cases)."),
    ("the two rates cannot be told apart", RU, "p = 1.000 for the cases, 0.663 with the"),
    ("cases 29 v 3: 8.8 expected, p 0.012", RU, "| cases, with the cases found outside | 29 : 3 | 8.8 | 0.012 |"),
    ("cases 32 v 4: p 0.016", RU, "| cases, with the borderline cases too | 32 : 4 | 9.9 | 0.016 |"),
    ("officials 20 v 3: p 0.087", RU, "| officials, with the cases found outside | 20 : 3 | 6.3 | 0.087 |"),
    ("officials 21 v 4: p 0.141", RU, "| officials, with the borderline cases too | 21 : 4 | 6.9 | 0.141 |"),
    ("the caliph himself sees or asks, with the cases found: 19 v 2", RU, "| cases, with the cases found outside | 19 : 2 | 5.8 | 0.045 |"),
    ("wider net: 252 and 40 events", RU, "| of these, coded with a letter of instruction: the wider net | 252 | 40 |"),
    ("wider net: 60 read in a sample, 40 read whole", RU, "| read in Arabic | 60 (a random sample) | 40 (all) |"),
    ("wider net: clear cases 1 and 0", RU, "| a clear case of an official's conduct taken up, no complainant named | 1 | 0 |"),
    ("wider net: doubtful 3 and 3", RU, "| a doubtful one (Uthman's side: counted as borderline; Umar's side: left out) | 3 | 3 |"),
    ("wider net: clear and doubtful 4 of 60 and 3 of 40", RU, "Clear and doubtful together: Umar 4 of 60 (6.7%), Uthman 3 of 40 (7.5%); p = 1.000."),
    ("one-sided bound 29 v 7: p 0.186", RU, "| cases: Umar's selected and found, without his borderline ones; Uthman's all, with the wider net | 29 : 7 | 9.9 | 0.186 |"),
    ("scaled estimate: about 17 clear and doubtful", RU, "all 252, the sample points to about 4 clear cases (95% interval 0 to 23) and about 17 clear and doubtful"),
    ("scaled estimate: interval 5 to 41", RU, "together (5 to 41)."),
]
E.FACTS = [f for f in E.FACTS if f[0] not in DROPPED_F] + NEW_F

E.COMP = E.COMP + [
    ("events of Umar's wider net not read: 192 (252 - 60)", 252 - 60, 192),
    ("cases with the found ones, Umar: 29 (25 + 4)", 25 + 4, 29),
    ("cases with the found ones, Uthman: 3 (2 + 1)", 2 + 1, 3),
    ("with the borderline ones, Umar: 32 (29 + 3)", 29 + 3, 32),
    ("with the borderline ones, Uthman: 4 (3 + 1)", 3 + 1, 4),
    ("Uthman's side of the one-sided bound: 7 (2 + 2 + 3)", 2 + 2 + 3, 7),
    ("the caliph sees or asks, with the found cases, Umar: 19 (15 + 4)", 15 + 4, 19),
    ("the caliph sees or asks, with the found cases, Uthman: 2 (1 + 1)", 1 + 1, 2),
    ("five for each hundred events read: 4 of 82", 100 * 4 / 82, 5),
    ("six for each hundred events read: 1 of 18", 100 * 1 / 18, 6),
    ("8.8 of 32 cases expected for Uthman", 32 * 633 / 2299, 8.8),
]

if __name__ == "__main__":
    E.main()
