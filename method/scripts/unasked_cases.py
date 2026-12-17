"""The cases of an official accused of a fault with no complainant named, for method/unasked-reading-rule.md. No AI.

Usage:  python -I method/scripts/unasked_cases.py <root> list            the 31 cases, with the length of their Arabic
        python -I method/scripts/unasked_cases.py <root> show <occasion>  the Arabic of every telling kept of one case
        python -I method/scripts/unasked_cases.py <root> tally            count the decisions in analysis/unasked/decisions.csv

The selection is that of response_cell_detail.py: cases (the first joining reading, then the first case reading), all
reports, the firmest telling, the situation "an official / an alleged fault of an official", no fixed penalty, and no
telling kept with a `brought_by`.
"""
import collections
import csv
import hashlib
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_occasions as RO                              # noqa: E402
from response_tables import occasions_of                     # noqa: E402
from make_author_apart import texts_of                        # noqa: E402

OFFICIAL = ("an official", "an alleged fault of an official")
ANSWERS = {"1": "seen or asked by the caliph himself", "2": "reached him, no one named", "3": "someone named or described told him", "4": "not said"}
UTHMAN_SHARE = 633 / (1666 + 633)          # paper-C: Uthman's share of the events in which a caliph acts
UTHMAN_YEARS = 12 / (10.5 + 12)            # paper-C: his share of the years of rule (expected 16.5 of 31)


def cases(root):
    T, _, _, occ, _ = occasions_of(root)
    out = []
    for o in occ["case_first"]:
        c = RO.codes(o, T, "all", "firmest")
        if c is None or (c["person_kind"], c["matter"]) != OFFICIAL:
            continue
        kept = [T[i] for i in o["tellings"] if "all" in T[i]["ways"]]
        if any(t["fixed_penalty"] == "yes" for t in kept) or any(t["brought_by"] for t in kept):
            continue
        out.append((o, c, kept))
    return T, out


def binom_le(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def main():
    root, cmd = os.path.abspath(sys.argv[1]), sys.argv[2]
    rule = os.path.join(root, "method", "unasked-reading-rule.md")
    with open(rule, "rb") as fh, open(rule.replace(".md", ".frozen"), encoding="utf-8") as fz:
        if hashlib.sha256(fh.read()).hexdigest() != fz.read().split()[0]:
            sys.exit("the rule has changed since it was frozen")
    T, cs = cases(root)
    if cmd == "list":
        texts = texts_of(root)
        print("cases: %d (%s)" % (len(cs), dict(collections.Counter(o["caliph"] for o, _, _ in cs))))
        for o, c, kept in cs:
            rows = list(dict.fromkeys(r for t in kept for r in t["rows"]))
            print("%s | %s | %s | %s | %d tellings | %d chars" % (o["occasion"], o["caliph"], T[c["telling"]]["person"][:50], c["response"], len(kept),
                                                              sum(len(texts.get(r, "")) for r in rows)))
    elif cmd == "show":
        texts = texts_of(root)
        for o, c, kept in cs:
            if o["occasion"] == sys.argv[3]:
                for t in kept:
                    print("== %s | %s | %s" % (t["id"], t["person"], t["summary"]))
                for r in dict.fromkeys(r for t in kept for r in t["rows"]):
                    print("[%s] %s" % (r, texts.get(r, "")))
    elif cmd == "tally":
        with open(os.path.join(root, "analysis", "unasked", "decisions.csv"), encoding="utf-8-sig", newline="") as fh:
            d = {r["occasion"]: r for r in csv.DictReader(fh)}
        ids = {o["occasion"]: o["caliph"] for o, _, _ in cs}
        assert set(d) == set(ids), "decisions do not cover the 31 cases exactly"
        n = collections.Counter((ids[k], r["answer"]) for k, r in d.items())
        for c in ("Umar", "Uthman"):
            print(c, {ANSWERS[a]: n[(c, a)] for a in "1234"})
        for label, keep in (("answer 1", "1"), ("answers 1 and 2", "12")):
            u, t = sum(n[("Umar", a)] for a in keep), sum(n[("Uthman", a)] for a in keep)
            tot = u + t
            print("%s: Umar %d, Uthman %d | expected for Uthman by share of events %.1f, one-sided p %.3f | by years %.1f, one-sided p %.4f"
                  % (label, u, t, tot * UTHMAN_SHARE, binom_le(t, tot, UTHMAN_SHARE), tot * UTHMAN_YEARS, binom_le(t, tot, UTHMAN_YEARS)))


if __name__ == "__main__":
    main()
