"""Score the two authors' coding of the cases the reading left on neither side. No AI involved.

Usage:  python -I method/scripts/score_author_apart.py <root> <sheet 1> <sheet 2>

Written 1 Dec 2026, after the two sheets came back and before their codes were looked at.

The 98 cases are those of Table 2 of paper-C whose response, by the firmest telling, is "declines" or "no response
reported" (make_author_apart.py). 85 were coded on the new sheets; the other 13 were among the sixty, and the codes
each author gave them there are used (evidence/author-sample, the sheets as returned).

What is scored:
  1. where each author puts the 98: gentler, firmer, or on neither side (refuses, no answer, no exchange, a fixed
     penalty), by caliph;
  2. how far the two authors agree with each other (response; side in three);
  3. the firm share of each caliph in Table 2 of paper-C, recomputed with the reading's code kept for the 497 cases
     it put on a side and the 98 resolved: by author 1; by author 2; by the two together (only where both put a case
     on the same side); and the bounds (all 98 gentler; all firmer). Pooled, and for two situations: an official
     accused of a fault, and a criticism of the caliph himself. The situation of a case is the reading's.
No code of the reading is changed by this. Writes evidence/author-apart/agreement.md and agreement.json.
"""
import collections
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_occasions as RO                               # noqa: E402
from response_tables import occasions_of                      # noqa: E402
from score_response_second import agreement, group             # noqa: E402
from score_author_sample import read_sheet                     # noqa: E402
from paperC_stats import newcombe, fisher                       # noqa: E402

CALIPHS = ("Umar", "Uthman")
OFFICIAL = ("an official", "an alleged fault of an official")
FAULTED = "a criticism of the caliph himself"


def side_of(code):
    """An author's code -> gentler | firmer | apart | fixed."""
    if not code or not code.get("response"):
        return "apart"
    if code.get("fixed_penalty") == "yes":
        return "fixed"
    return group(code["response"])


def all_cases(root):
    """-> [(occasion id, caliph, situation, reading side)] for every case of Table 2 (fixed penalties left out)."""
    T, _, _, occ, _ = occasions_of(root)
    out = []
    for o in occ["case_first"]:
        c = RO.codes(o, T, "all", "firmest")
        if c is None:
            continue
        kept = [T[i] for i in o["tellings"] if "all" in T[i]["ways"]]
        if any(t["fixed_penalty"] == "yes" for t in kept):
            continue
        out.append((o["occasion"], o["caliph"], (c["person_kind"], c["matter"]), group(c["response"]), [t["id"] for t in kept]))
    return out


def shares(cases, resolve, keep=lambda s: True):
    """resolve: {occasion: side} for the 98. -> {caliph: [firm, firm + gentle]}"""
    n = {c: [0, 0] for c in CALIPHS}
    for oid, caliph, sit, side, _ in cases:
        if not keep(sit):
            continue
        s = resolve.get(oid, side)
        if s in ("gentler", "firmer"):
            n[caliph][1] += 1
            n[caliph][0] += s == "firmer"
    return n


def line(label, n):
    (a, b), (c, d) = n["Umar"], n["Uthman"]
    if not b or not d:
        return {"label": label, "umar": [a, b], "uthman": [c, d]}
    diff, lo, hi = newcombe(a, b, c, d)
    return {"label": label, "umar": [a, b], "uthman": [c, d], "diff": round(100 * diff, 1), "ci": [round(100 * lo, 1), round(100 * hi, 1)],
            "p": round(fisher(a, b - a, c, d - c), 3)}


def main():
    root, s1, s2 = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
    cases = all_cases(root)
    apart = {oid: (caliph, sit, tl) for oid, caliph, sit, side, tl in cases if side == "apart"}
    assert collections.Counter(v[0] for v in apart.values()) == {"Umar": 30, "Uthman": 68}, "the 98 have changed"
    with open(os.path.join(root, "evidence", "author-apart", "key", "apart-key.csv"), encoding="utf-8-sig", newline="") as fh:
        key = {r["case"]: r for r in csv.DictReader(fh)}
    new = [read_sheet(s1), read_sheet(s2)]
    sample = os.path.join(root, "evidence", "author-sample")
    old = [read_sheet(os.path.join(sample, "coding-sheet-author-1-completed.xlsx")), read_sheet(os.path.join(sample, "coding-sheet-author-2finished.xlsx"))]
    with open(os.path.join(sample, "key", "sample-key.csv"), encoding="utf-8-sig", newline="") as fh:
        sixty = {r["telling"]: r["case"] for r in csv.DictReader(fh)}
    codes = [{}, {}]                       # author -> {occasion: code}
    where = {}
    for case, r in key.items():
        for a in (0, 1):
            codes[a][r["occasion"]] = new[a][case]
        where[r["occasion"]] = "new sheet " + case
    for oid, (caliph, sit, tl) in apart.items():
        if oid in where:
            continue
        hit = [sixty[t] for t in tl if t in sixty]
        assert hit, oid
        for a in (0, 1):
            codes[a][oid] = old[a][hit[0]]
        where[oid] = "sixty " + hit[0]
    assert set(codes[0]) == set(apart), "not every case of the 98 is coded"
    side = [{oid: side_of(codes[a][oid]) for oid in apart} for a in (0, 1)]

    J = {"cases": len(apart), "by_author": {}, "agreement": {}, "shares": {}}
    L = ["# The cases on neither side: the two authors' coding", "",
         "Built by `method/scripts/score_author_apart.py` (rule at its head, written before the codes were looked at). "
         "98 cases (Umar 30, Uthman 68): 85 coded on the new sheets, 13 coded earlier among the sixty.", "",
         "## 1. Where each author puts the 98", "",
         "| Caliph | Author | gentler | firmer | refuses | no answer told | no exchange (blank) | fixed penalty |", "|---|---|---|---|---|---|---|---|"]
    for caliph in CALIPHS:
        for a in (0, 1):
            ids = [o for o in apart if apart[o][0] == caliph]
            cnt = collections.Counter()
            for o in ids:
                code, s = codes[a][o], side[a][o]
                cnt[s if s in ("gentler", "firmer", "fixed") else ("refuses" if code.get("response") == "declines" else "none" if code.get("response") else "blank")] += 1
            J["by_author"]["%s %d" % (caliph, a + 1)] = dict(cnt)
            L.append("| %s | %d | %d | %d | %d | %d | %d | %d |" % (caliph, a + 1, cnt["gentler"], cnt["firmer"], cnt["refuses"], cnt["none"], cnt["blank"], cnt["fixed"]))
    pairs_resp = [(codes[0][o].get("response") or "blank", codes[1][o].get("response") or "blank") for o in apart]
    pairs_side = [(side[0][o], side[1][o]) for o in apart]
    for name, pairs in (("response", pairs_resp), ("side (gentler / firmer / neither)", pairs_side)):
        po, k = agreement(pairs)
        J["agreement"][name] = [round(po, 3), None if k is None else round(k, 3)]
    both = {o: side[0][o] for o in apart if side[0][o] == side[1][o] and side[0][o] in ("gentler", "firmer")}
    moved = {a: sum(1 for o in apart if side[a][o] in ("gentler", "firmer")) for a in (0, 1)}
    L += ["", "## 2. The two authors with each other (98 cases)", "",
          "- Response alike: %.0f%% (kappa %s)." % (100 * J["agreement"]["response"][0], J["agreement"]["response"][1]),
          "- Side alike (gentler / firmer / neither): %.0f%% (kappa %s)." % (100 * J["agreement"]["side (gentler / firmer / neither)"][0], J["agreement"]["side (gentler / firmer / neither)"][1]),
          "- Cases an author put on a side: author 1 %d, author 2 %d; both on the same side: %d (Umar %d, Uthman %d)." % (
              moved[0], moved[1], len(both), sum(apart[o][0] == "Umar" for o in both), sum(apart[o][0] == "Uthman" for o in both)), ""]
    J["moved"] = {"author 1": moved[0], "author 2": moved[1], "both same side": len(both),
                  "both by caliph": {c: dict(collections.Counter(both[o] for o in both if apart[o][0] == c)) for c in CALIPHS}}
    variants = [("as in paper-C (the 98 left out)", {}), ("the 98 resolved by author 1", side[0]), ("the 98 resolved by author 2", side[1]),
                ("the 98 resolved where both authors agree", both),
                ("bound: all 98 gentler", {o: "gentler" for o in apart}), ("bound: all 98 firmer", {o: "firmer" for o in apart})]
    for title, keep in (("All situations", lambda s: True), ("An official accused of a fault", lambda s: s == OFFICIAL),
                        ("A criticism of the caliph himself", lambda s: s[1] == FAULTED)):
        L += ["## 3. Firm answers: %s" % title.lower(), "", "| Count | Umar firm | Uthman firm | difference (points) | 95% interval | Fisher p |", "|---|---|---|---|---|---|"]
        J["shares"][title] = []
        for name, resolve in variants:
            r = line(name, shares(cases, resolve, keep))
            J["shares"][title].append(r)
            u, t = r["umar"], r["uthman"]
            f = lambda x: "%d/%d (%.0f%%)" % (x[0], x[1], 100 * x[0] / x[1]) if x[1] else "%d/%d" % tuple(x)
            L.append("| %s | %s | %s | %s | %s | %s |" % (name, f(u), f(t), "%+.1f" % r["diff"] if "diff" in r else "--",
                                                       "%.1f to %.1f" % tuple(r["ci"]) if "ci" in r else "--", r.get("p", "--")))
        L.append("")
    L += ["## 4. Case by case", "", "| Case | Where coded | Caliph | Author 1 | Author 2 |", "|---|---|---|---|---|"]
    for o in sorted(apart):
        L.append("| %s | %s | %s | %s | %s |" % (o, where[o], apart[o][0], codes[0][o].get("response") or "(blank)", codes[1][o].get("response") or "(blank)"))
    out = os.path.join(root, "evidence", "author-apart")
    with open(os.path.join(out, "agreement.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    with open(os.path.join(out, "agreement.json"), "w", encoding="utf-8") as fh:
        json.dump(J, fh, ensure_ascii=False, indent=1)
    print("\n".join(L[:60]))


if __name__ == "__main__":
    main()
