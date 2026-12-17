# -*- coding: utf-8 -*-
"""Officials' cases with no complainant named, counted by case, report, story and official,
and set against each baseline (paper-E, 16 Dec 2026; exploratory).

Rule: method/oversight-units-rule.md. Decisions: analysis/unasked/units.csv and
analysis/unasked/official-row-officials.csv. Answers of the reading: analysis/unasked/decisions.csv.

Usage: python -I -X utf8 method/scripts/paperE_oversight_units.py <root>
Writes analysis/unasked/units-results.md and prints it.
"""
import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import response_occasions as RO                      # noqa: E402
from response_tables import occasions_of, side       # noqa: E402
from paperC_stats import fisher, newcombe            # noqa: E402

OFFICIAL = ("an official", "an alleged fault of an official")
EVENTS = {"Umar": 1666, "Uthman": 633}               # events in which the caliph acts
YEARS = {"Umar": 10.5, "Uthman": 12.0}


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))


def binom_le(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, k + 1))


def official_cases(root):
    T, _, _, occ, _ = occasions_of(root)
    out = {}
    for o in occ["case_first"]:
        c = RO.codes(o, T, "all", "firmest")
        if c is None or (c["person_kind"], c["matter"]) != OFFICIAL:
            continue
        kept = [T[i] for i in o["tellings"] if "all" in T[i]["ways"]]
        out[o["occasion"]] = {
            "caliph": o["caliph"],
            "side": side(c["response"]),
            "fixed": any(t["fixed_penalty"] == "yes" for t in kept),
            "brought": any(t["brought_by"] for t in kept),
        }
    return out


def fmt_p(p):
    return "< 0.0001" if p < 0.0001 else ("%.4f" % p if p < 0.001 else "%.3f" % p)


def main():
    root = sys.argv[1]
    un = os.path.join(root, "analysis", "unasked")
    cases = official_cases(root)
    answers = {r["occasion"]: r for r in read(os.path.join(un, "decisions.csv"))}
    units = {r["occasion"]: r for r in read(os.path.join(un, "units.csv"))}
    offs = {r["occasion"]: r for r in read(os.path.join(un, "official-row-officials.csv"))}

    # every case of the row must have its official, and the reverse
    missing = sorted(set(cases) - set(offs))
    extra = sorted(set(offs) - set(cases))
    if missing or extra:
        sys.exit("official-row-officials.csv does not match the row: missing %s, extra %s" % (missing, extra))

    L = []
    w = L.append
    w("# Officials' cases with no complainant named: by case, report and official (16 Dec 2026)")
    w("")
    w("Made by `method/scripts/paperE_oversight_units.py` under `method/oversight-units-rule.md`, which was written")
    w("after the counts by case had been seen. Exploratory. No code of the reading is changed.")
    w("")

    # 1. the row
    on_side = {c: [k for k, v in cases.items() if v["caliph"] == c and v["side"] in ("firmer", "gentler") and not v["fixed"]] for c in EVENTS}
    all_row = {c: [k for k, v in cases.items() if v["caliph"] == c] for c in EVENTS}
    w("## 1. The row")
    w("")
    w("| | Umar | Uthman |")
    w("| --- | --- | --- |")
    w("| Cases of an official accused of a fault | %d | %d |" % (len(all_row["Umar"]), len(all_row["Uthman"])))
    w("| of which on a side (firm or gentle), no fixed penalty | %d | %d |" % (len(on_side["Umar"]), len(on_side["Uthman"])))
    for c in EVENTS:
        firm = sum(1 for k in on_side[c] if cases[k]["side"] == "firmer")
        w("| firm, %s | %d of %d |  |" % (c, firm, len(on_side[c])) if c == "Umar" else "| firm, %s |  | %d of %d |" % (c, firm, len(on_side[c])))
    off_n = {c: len({offs[k]["official"] for k in on_side[c]}) for c in EVENTS}
    w("| Officials those cases concern | %d | %d |" % (off_n["Umar"], off_n["Uthman"]))
    w("")

    # 2. the no-complainant cases in each unit
    def pick(ans):
        return {c: [k for k, r in answers.items() if r["caliph"] == c and r["answer"] in ans] for c in EVENTS}

    w("## 2. Cases with no complainant named, in each unit")
    w("")
    w("| Count | Umar | Uthman | Uthman with Ibn Amir |")
    w("| --- | --- | --- | --- |")
    table = {}
    for label, ans, drop_border in (("No complainant named (answers 1 and 2)", ("1", "2"), False),
                                    ("Seen or asked by the caliph himself (answer 1)", ("1",), False),
                                    ("The same without the two borderline cases", ("1",), True)):
        p = pick(ans)
        if drop_border:
            p = {c: [k for k in v if answers[k]["borderline"] != "yes"] for c, v in p.items()}
        for unit, key in (("cases", None), ("reports", "report"), ("stories", "story"), ("officials", "official")):
            n = {}
            for c in EVENTS:
                ks = p[c]
                for k in ks:
                    if k not in units:
                        sys.exit("units.csv has no line for %s" % k)
                n[c] = len(ks) if key is None else len({units[k][key] for k in ks})
            table[(label, unit)] = (n["Umar"], n["Uthman"])
            # Ibn Amir: answer 4 (not said), so he joins only the first count
            plus = n["Uthman"] + (1 if ans == ("1", "2") else 0)
            w("| %s, %s | %d | %d | %s |" % (label, unit, n["Umar"], n["Uthman"], plus if ans == ("1", "2") else "(not in this count)"))
    w("")
    w("Three of Umar's cases stand in one report (the night visits, row R01986) and two tell one story of two")
    w("commanders (the casket of jewels). The case of Ibn Amir stands outside the 555 events of the reading; the")
    w("passage does not say how the matter reached Uthman (answer 4), so it joins the first count only.")
    w("")

    # 3. baselines
    ps = EVENTS["Uthman"] / float(sum(EVENTS.values()))
    py = YEARS["Uthman"] / sum(YEARS.values())
    w("## 3. Against each baseline")
    w("")
    w("Baselines: (a) Uthman's share of the events in which a caliph acts, %.1f%%; (b) his share of the years of rule," % (100 * ps))
    w("%.1f%%; (c) inside the row itself, the share of each caliph's cases (or officials) with no complainant named." % (100 * py))
    w("(a) and (b) are one-sided binomial tests; (c) is Fisher's exact test, two-sided.")
    w("")
    w("| Count | Umar : Uthman | (a) share of events | (b) years of rule |")
    w("| --- | --- | --- | --- |")
    lab = "No complainant named (answers 1 and 2)"
    lines = []
    for unit in ("cases", "reports", "stories", "officials"):
        a, b = table[(lab, unit)]
        lines.append(("%s" % unit, a, b))
        lines.append(("%s, with Ibn Amir" % unit, a, b + 1))
        if unit == "cases":
            lines.append(("cases, with Ibn Amir and the gift to Ali", a, b + 2))
    a1, b1 = table[("Seen or asked by the caliph himself (answer 1)", "cases")]
    lines.append(("seen or asked himself, cases", a1, b1))
    a1r, b1r = table[("Seen or asked by the caliph himself (answer 1)", "reports")]
    lines.append(("seen or asked himself, reports", a1r, b1r))
    a1o, b1o = table[("Seen or asked by the caliph himself (answer 1)", "officials")]
    lines.append(("seen or asked himself, officials", a1o, b1o))
    for name, a, b in lines:
        n = a + b
        w("| %s | %d : %d | expected %.1f, p %s | expected %.1f, p %s |"
          % (name, a, b, n * ps, fmt_p(binom_le(b, n, ps)), n * py, fmt_p(binom_le(b, n, py))))
    w("")
    w("| (c) inside the row | Umar | Uthman | difference, points (95%) | Fisher p |")
    w("| --- | --- | --- | --- | --- |")
    nU, nT = len(on_side["Umar"]), len(on_side["Uthman"])
    a, b = table[(lab, "cases")]

    def row(name, x1, n1, x2, n2):
        d, lo, hi = newcombe(x1, n1, x2, n2)
        w("| %s | %d of %d (%.0f%%) | %d of %d (%.0f%%) | %+.0f (%+.0f to %+.0f) | %s |"
          % (name, x1, n1, 100.0 * x1 / n1, x2, n2, 100.0 * x2 / n2, 100 * d, 100 * lo, 100 * hi, fmt_p(fisher(x1, n1 - x1, x2, n2 - x2))))

    row("by case", a, nU, b, nT)
    row("by case, with Ibn Amir as a further case", a, nU, b + 1, nT + 1)
    ao, bo = table[(lab, "officials")]
    row("by official", ao, off_n["Umar"], bo, off_n["Uthman"])
    row("by official, with Ibn Amir (already among Uthman's officials)", ao, off_n["Umar"], bo + 1, off_n["Uthman"])
    w("")
    w("## 4. What each baseline assumes")
    w("")
    w("- (a) assumes that oversight is told in proportion to everything else told of a caliph. It is the principle of")
    w("  section 4.1 of the paper (each comparison against the caliph's own record).")
    w("- (b) assumes that the two records are equally full for each year, which section 4.1 shows to be false: the")
    w("  tradition tells a third as much of Uthman for each year. It is given for description only.")
    cT, cU = nT - b, nU - a
    n_c = cT + cU
    p_up = 1 - binom_le(cT - 1, n_c, ps)
    w("- (c) assumes that the other cases of the row, those someone brought, are told at a like rate for the two. They")
    w("  are not. Of the %d cases on a side that someone brought, %d are Uthman's (%.0f%%), where his share of the record"
      % (n_c, cT, 100.0 * cT / n_c))
    w("  would give %.1f (one-sided p %s for so many or more). The record of the dispute of his last years holds many"
      % (n_c * ps, fmt_p(p_up)))
    w("  complaints against his governors, and that lowers his share with no complainant named even if nothing else")
    w("  differed. So the row holds two streams that lean opposite ways against the record as a whole: cases someone")
    w("  brought, %d and %d (more of Uthman's than his share); cases with no complainant named, %d and %d (fewer)."
      % (cU, cT, a, b))
    w("- No baseline is clean. The counts by report and by official are the more cautious, because cases in one")
    w("  report are not independent.")
    out = os.path.join(un, "units-results.md")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
