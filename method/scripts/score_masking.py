"""Score the masking test of module R by the decision rule of method/masking-test-rule.md, section 5. No AI involved.

Usage:  python -I method/scripts/score_masking.py <root>

Reads the masked readings (analysis/focal/maskR/out/Rnn.jsonl, caliph taken back from the draw), the first readings
(analysis/focal/out/Rnn.jsonl) and, for the five batches read twice, the second readings (analysis/focal/out2/Rnn.jsonl).
Encounters marked while_caliph = no are left out; the tellings of one exchange are joined inside an event
(score_response_second.collapse); encounters are paired across readings by score_response_second.align.
Writes analysis/focal/maskR/masking-results.md and masking-results.json and prints the first.
"""
import collections
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score_response_second as SR  # noqa: E402

DOUBLE = ["R05", "R06", "R14", "R22", "R31"]
SEED = 20261130
BOOT = 2000


def load(path):
    return {o["item"]: o for o in (json.loads(x) for x in open(path, encoding="utf-8") if x.strip())}


def prep(encs):
    return SR.collapse([e for e in encs if e.get("while_caliph") != "no"])


def side(e):
    return SR.group(e["response"])


def pairs_of(a, b):
    p, _, _ = SR.align(a, b)
    return p


def binom_two_sided(k, n):
    if n == 0:
        return 1.0
    pk = lambda i: math.comb(n, i) / 2 ** n
    obs = pk(k)
    return min(1.0, sum(pk(i) for i in range(n + 1) if pk(i) <= obs * (1 + 1e-9)))


def firm_share(events, which):
    """events: [(caliph of event, {reading: encounters})] -> {caliph: (firm, on a side)}"""
    c = {"Umar": [0, 0], "Uthman": [0, 0]}
    for _, r in events:
        for e in r[which]:
            g = side(e)
            if e["caliph"] in c and g in ("gentler", "firmer"):
                c[e["caliph"]][1] += 1
                c[e["caliph"]][0] += g == "firmer"
    return c


def gap(c):
    sh = {k: (v[0] / v[1] if v[1] else float("nan")) for k, v in c.items()}
    return sh["Umar"] - sh["Uthman"], sh


def direction(pairs_list):
    """[(caliph, side 1, side 2)] -> (stereotype, reverse)"""
    st = rv = 0
    for cal, s1, s2 in pairs_list:
        if {s1, s2} != {"gentler", "firmer"}:
            continue
        if (cal == "Umar" and s1 == "firmer") or (cal == "Uthman" and s1 == "gentler"):
            st += 1
        else:
            rv += 1
    return st, rv


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root = os.path.abspath(sys.argv[1])
    focal = os.path.join(root, "analysis", "focal")
    man = json.load(open(os.path.join(focal, "maskR", "manifest.json"), encoding="utf-8"))
    batches = [m["batch"] for m in man["batches"]]
    missing = [b for b in batches if not os.path.exists(os.path.join(focal, "maskR", "out", b + ".jsonl"))]
    if missing:
        sys.exit("masked readings missing: " + ", ".join(missing))
    events = []          # (batch, item, caliph of event, {read1, mask, read2?})
    for b in batches:
        r1 = load(os.path.join(focal, "out", b + ".jsonl"))
        mk = load(os.path.join(focal, "maskR", "out", b + ".jsonl"))
        r2 = load(os.path.join(focal, "out2", b + ".jsonl")) if b in DOUBLE else {}
        ins = {o["item"]: o for o in (json.loads(x) for x in open(os.path.join(focal, "maskR", "in", b + ".jsonl"), encoding="utf-8"))}
        for item in mk:
            d = {"read1": prep(r1[item]["encounters"]), "mask": prep(mk[item]["encounters"])}
            if b in DOUBLE:
                d["read2"] = prep(r2[item]["encounters"])
            events.append((b, item, ins[item]["caliph"], d))

    # 1. agreement on the side, five batches
    agree = {}
    for x, y in (("read1", "read2"), ("read1", "mask"), ("read2", "mask")):
        P = []
        for b, item, cal, d in events:
            if b not in DOUBLE:
                continue
            for i, j in pairs_of(d[x], d[y]):
                P.append((side(d[x][i]), side(d[y][j])))
        po, k = SR.agreement(P)
        agree[x + " / " + y] = {"pairs": len(P), "alike": sum(a == c for a, c in P), "share": po, "kappa": k}
    # the same first-reading encounters, paired in both comparisons
    common = {"read2": 0, "mask": 0, "n": 0}
    for b, item, cal, d in events:
        if b not in DOUBLE:
            continue
        p2 = dict(pairs_of(d["read1"], d["read2"]))
        pm = dict(pairs_of(d["read1"], d["mask"]))
        for i in set(p2) & set(pm):
            common["n"] += 1
            common["read2"] += side(d["read1"][i]) == side(d["read2"][p2[i]])
            common["mask"] += side(d["read1"][i]) == side(d["mask"][pm[i]])
    base, test = agree["read1 / read2"]["share"], agree["read1 / mask"]["share"]
    rule1 = "no sign that the names sway the side" if test >= base - 0.05 else "the names may sway the side"

    # descriptives on the paired encounters, five batches and nine
    desc = {}
    for scope, bl in (("five", DOUBLE), ("nine", batches)):
        F = collections.defaultdict(list)
        n1 = nm = 0
        for b, item, cal, d in events:
            if b not in bl:
                continue
            n1 += len(d["read1"])
            nm += len(d["mask"])
            for i, j in pairs_of(d["read1"], d["mask"]):
                for f in ("person_kind", "matter", "response"):
                    F[f].append((d["read1"][i][f], d["mask"][j][f]))
                F["side"].append((side(d["read1"][i]), side(d["mask"][j])))
        desc[scope] = {"encounters_read1": n1, "encounters_mask": nm, "paired": len(F["side"]),
                       **{f: {"share": SR.agreement(v)[0], "kappa": SR.agreement(v)[1]} for f, v in F.items()}}

    # 2. the gap, nine batches, bootstrap over events
    E = [(cal, d) for b, item, cal, d in events]
    c1, cm = firm_share(E, "read1"), firm_share(E, "mask")
    g1, s1 = gap(c1)
    gm, sm = gap(cm)
    change = gm - g1
    rng = random.Random(SEED)
    boots = []
    for _ in range(BOOT):
        S = [E[rng.randrange(len(E))] for _ in range(len(E))]
        a, b2 = gap(firm_share(S, "read1"))[0], gap(firm_share(S, "mask"))[0]
        if not (math.isnan(a) or math.isnan(b2)):
            boots.append(b2 - a)
    boots.sort()
    lo, hi = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]
    rule2 = ("the names move the comparison: the gap is %s once masked" % ("wider" if change > 0 else "narrower")) if (lo > 0 or hi < 0) \
        else "the interval includes zero: no sign that the names move the comparison"
    # the same on paired encounters only
    pc1, pcm = {"Umar": [0, 0], "Uthman": [0, 0]}, {"Umar": [0, 0], "Uthman": [0, 0]}
    for cal, d in E:
        for i, j in pairs_of(d["read1"], d["mask"]):
            a, m = side(d["read1"][i]), side(d["mask"][j])
            who = d["read1"][i]["caliph"]
            if who in pc1 and a in ("gentler", "firmer") and m in ("gentler", "firmer"):
                pc1[who][1] += 1
                pc1[who][0] += a == "firmer"
                pcm[who][1] += 1
                pcm[who][0] += m == "firmer"

    # 3. direction
    D = []
    for cal, d in E:
        for i, j in pairs_of(d["read1"], d["mask"]):
            D.append((d["read1"][i]["caliph"], side(d["read1"][i]), side(d["mask"][j])))
    st, rv = direction(D)
    D2 = []
    for b, item, cal, d in events:
        if b in DOUBLE:
            for i, j in pairs_of(d["read1"], d["read2"]):
                D2.append((d["read1"][i]["caliph"], side(d["read1"][i]), side(d["read2"][j])))
    st2, rv2 = direction(D2)
    p3, p3b = binom_two_sided(st, st + rv), binom_two_sided(st2, st2 + rv2)
    rule3 = ("the changes lean %s (p = %.3f)" % ("towards the stereotype" if st > rv else "against the stereotype", p3)) if p3 < 0.05 \
        else "no lean in either direction (p = %.2f)" % p3

    res = {"batches": batches, "events": len(events), "agreement": agree, "common": common, "rule1": rule1,
           "descriptives": desc, "firm": {"read1": c1, "mask": cm}, "gap": {"read1": g1, "mask": gm, "change": change, "ci": [lo, hi]},
           "paired_firm": {"read1": pc1, "mask": pcm}, "rule2": rule2,
           "direction": {"stereotype": st, "reverse": rv, "p": p3, "baseline_stereotype": st2, "baseline_reverse": rv2, "baseline_p": p3b},
           "rule3": rule3}
    with open(os.path.join(focal, "maskR", "masking-results.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    pct = lambda x: "%.0f%%" % (100 * x)
    L = ["# The masking test of module R: results", "",
         "Built by `method/scripts/score_masking.py` under `method/masking-test-rule.md` (frozen). Batches: %s; %d events. "
         "Encounters marked not while caliph are left out; tellings of one exchange are joined inside an event." % (", ".join(batches), len(events)), "",
         "## 1. Agreement on the side of the answer (the five batches read twice unmasked)", "",
         "| Readings compared | Paired encounters | Side alike | Kappa |", "|---|---|---|---|"]
    for k, v in agree.items():
        L.append("| %s | %d | %d (%s) | %s |" % (k, v["pairs"], v["alike"], pct(v["share"]), "%.2f" % v["kappa"] if v["kappa"] is not None else "-"))
    L += ["", "On the %d first-reading encounters paired in both comparisons: side alike with the second reading %d (%s), with the masked reading %d (%s)." % (
        common["n"], common["read2"], pct(common["read2"] / max(1, common["n"])), common["mask"], pct(common["mask"] / max(1, common["n"]))),
          "", "**Rule 1:** masked agreement %s against %s unmasked: %s." % (pct(test), pct(base), rule1), "",
          "## 2. The gap between the caliphs (all nine batches)", "",
          "| Reading | Umar firm | Uthman firm | Gap (points) |", "|---|---|---|---|",
          "| first (unmasked) | %d/%d (%s) | %d/%d (%s) | %+.1f |" % (c1["Umar"][0], c1["Umar"][1], pct(s1["Umar"]), c1["Uthman"][0], c1["Uthman"][1], pct(s1["Uthman"]), 100 * g1),
          "| masked | %d/%d (%s) | %d/%d (%s) | %+.1f |" % (cm["Umar"][0], cm["Umar"][1], pct(sm["Umar"]), cm["Uthman"][0], cm["Uthman"][1], pct(sm["Uthman"]), 100 * gm),
          "", "Change in the gap (masked minus first): %+.1f points; bootstrap 95%% interval over events %+.1f to %+.1f (%d resamples, seed %d)." % (
              100 * change, 100 * lo, 100 * hi, len(boots), SEED),
          "", "On paired encounters with a side in both readings: Umar firm %d/%d first, %d/%d masked; Uthman firm %d/%d first, %d/%d masked." % (
              pc1["Umar"][0], pc1["Umar"][1], pcm["Umar"][0], pcm["Umar"][1], pc1["Uthman"][0], pc1["Uthman"][1], pcm["Uthman"][0], pcm["Uthman"][1]),
          "", "**Rule 2:** %s." % rule2, "",
          "## 3. Direction of the changes (paired encounters whose side changes between gentler and firmer)", "",
          "- First reading against masked reading, nine batches: in the stereotype's direction once masked (Umar firmer to gentler, Uthman gentler to firmer) %d; the reverse %d; sign test two-sided p = %.3f." % (st, rv, p3),
          "- The noise to expect, first against second unmasked reading, five batches: %d and %d; p = %.3f." % (st2, rv2, p3b),
          "", "**Rule 3:** %s." % rule3, "",
          "## Description", "",
          "| Scope | Encounters: first, masked | Paired | Kind of person | Matter | Response | Side |", "|---|---|---|---|---|---|---|"]
    for scope, v in desc.items():
        L.append("| %s batches | %d, %d | %d | %s | %s | %s | %s |" % (scope, v["encounters_read1"], v["encounters_mask"], v["paired"],
                                                                 pct(v["person_kind"]["share"]), pct(v["matter"]["share"]), pct(v["response"]["share"]), pct(v["side"]["share"])))
    with open(os.path.join(focal, "maskR", "masking-results.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
