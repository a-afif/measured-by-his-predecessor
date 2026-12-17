"""Objections in distinct acts (method/distinct-acts-rule.md). No AI involved.

Usage:  python -I method/scripts/distinct_acts.py <root>

Reads analysis/distinct-acts/decisions.csv (event -> act, with the reason, made by the main session under the rule),
analysis/paired-acts.csv (the reaction of each event), evidence/events.csv (the caliph and the ways of counting) and
evidence/evidence-table.csv (the reports, for the strict way). Checks that every paired act of the four like kinds
is assigned once and nothing else is, and that an act holds events of one caliph and one kind.
Writes analysis/distinct-acts/results.md and prints it. The recount was made after the counts by event were seen.
"""
import collections
import csv
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ways import NAME3, weak_route  # noqa: E402,F401

KINDS = {"exile, beating or confinement of a named person": "punish",
         "keeping or removing a governor under complaint": "governor",
         "land grant": "land",
         "reserved pasture": "pasture"}
LABEL = {"punish": "punishing a named person", "governor": "a governor under complaint", "land": "a land grant",
         "pasture": "the reserved pasture"}
OBJ = ("objection at the time", "both approval and objection", "objection later, among the charges")
AT_TIME = ("objection at the time", "both approval and objection")
WAYS = ("all", "no_sayf", "strict")
WAY_LABEL = {"all": "all", "no_sayf": "without Sayf", "strict": "strict"}
csv.field_size_limit(10 ** 9)


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def fisher(a, b, c, d):
    n1, n2, m1, n = a + b, c + d, a + c, a + b + c + d
    def p(x):
        return math.comb(n1, x) * math.comb(n2, m1 - x) / math.comb(n, m1)
    obs = p(a)
    lo, hi = max(0, m1 - n2), min(n1, m1)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= obs * (1 + 1e-9)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root = os.path.abspath(sys.argv[1])
    ev = {e["event_id"]: e for e in read(os.path.join(root, "evidence", "events.csv"))}
    reports = {r["id"]: r for r in read(os.path.join(root, "evidence", "evidence-table.csv"))}

    def ways(e):
        w = {"all"}
        if e["sayf_only"] != "true":
            w.add("no_sayf")
            if any(not weak_route(reports[i]) for i in re.split(r"[;|, ]+", e["row_ids"]) if i and i in reports):
                w.add("strict")
        return w

    paired = [r for r in read(os.path.join(root, "analysis", "paired-acts.csv"))
              if r["act_type"] in KINDS and ev[r["event_id"]]["caliph"] in ("Umar", "Uthman")]
    dec = read(os.path.join(root, "analysis", "distinct-acts", "decisions.csv"))
    by_event = {}
    for d in dec:
        if d["event_id"] in by_event:
            sys.exit("an event is assigned twice: " + d["event_id"])
        by_event[d["event_id"]] = d
    want = {r["event_id"]: r for r in paired}
    missing = sorted(set(want) - set(by_event))
    extra = sorted(set(by_event) - set(want))
    if missing or extra:
        sys.exit("decisions do not match the paired acts: missing %s; not a paired act of the four kinds %s" % (missing[:5], extra[:5]))
    acts = collections.defaultdict(list)
    for eid, d in by_event.items():
        r = want[eid]
        if d["caliph"] != ev[eid]["caliph"] or d["kind"] != KINDS[r["act_type"]]:
            sys.exit("caliph or kind of %s is not that of the data" % eid)
        acts[d["act"]].append(eid)
    for a, eids in acts.items():
        if len({by_event[e]["caliph"] for e in eids}) > 1 or len({by_event[e]["kind"] for e in eids}) > 1:
            sys.exit("act %s holds events of two caliphs or two kinds" % a)

    # tally: by way, caliph, kind -> [acts, objected, at the time]; and by events for comparison
    T = {w: {c: collections.defaultdict(lambda: [0, 0, 0]) for c in ("Umar", "Uthman")} for w in WAYS}
    E = {w: {c: collections.defaultdict(lambda: [0, 0]) for c in ("Umar", "Uthman")} for w in WAYS}
    for a, eids in acts.items():
        c, k = by_event[eids[0]]["caliph"], by_event[eids[0]]["kind"]
        for w in WAYS:
            alive = [e for e in eids if w in ways(ev[e])]
            if not alive:
                continue
            reac = [want[e]["reaction"] for e in alive]
            t = T[w][c][k]
            t[0] += 1
            t[1] += any(x in OBJ for x in reac)
            t[2] += any(x in AT_TIME for x in reac)
    for eid, r in want.items():
        c, k = by_event[eid]["caliph"], by_event[eid]["kind"]
        for w in ways(ev[eid]):
            E[w][c][k][0] += 1
            E[w][c][k][1] += r["reaction"] in OBJ

    def pooled(D, w, c, idx):
        return sum(v[idx] for v in D[w][c].values())

    L = ["# Objections in distinct acts: results", "",
         "Built by `method/scripts/distinct_acts.py` from `analysis/distinct-acts/decisions.csv` under `method/distinct-acts-rule.md`. "
         "**The recount was made after the counts by event were seen.** All counts are of what is told (ungraded). "
         "Fisher's exact test, two-sided, is a rough guide only.", "",
         "Events assigned: %d (Umar %d, Uthman %d). Distinct acts: %d (Umar %d, Uthman %d)." % (
             len(want), sum(1 for e in want if by_event[e]["caliph"] == "Umar"), sum(1 for e in want if by_event[e]["caliph"] == "Uthman"),
             len(acts), sum(1 for a in acts if by_event[acts[a][0]]["caliph"] == "Umar"),
             sum(1 for a in acts if by_event[acts[a][0]]["caliph"] == "Uthman")), "",
         "## The four kinds pooled", "",
         "| Way of counting | Unit | Umar: objection told | Uthman: objection told | p | Umar: at the time | Uthman: at the time | p |",
         "|---|---|---|---|---|---|---|---|"]
    for w in WAYS:
        eu, eo = pooled(E, w, "Umar", 0), pooled(E, w, "Umar", 1)
        tu, to_ = pooled(E, w, "Uthman", 0), pooled(E, w, "Uthman", 1)
        L.append("| %s | events | %d/%d (%.0f%%) | %d/%d (%.0f%%) | %.3f | | | |" % (
            WAY_LABEL[w], eo, eu, 100.0 * eo / eu, to_, tu, 100.0 * to_ / tu, fisher(eo, eu - eo, to_, tu - to_)))
        au, ao, aa = (pooled(T, w, "Umar", i) for i in (0, 1, 2))
        bu, bo, ba = (pooled(T, w, "Uthman", i) for i in (0, 1, 2))
        L.append("| %s | distinct acts | %d/%d (%.0f%%) | %d/%d (%.0f%%) | %.3f | %d/%d (%.0f%%) | %d/%d (%.0f%%) | %.3f |" % (
            WAY_LABEL[w], ao, au, 100.0 * ao / au, bo, bu, 100.0 * bo / bu, fisher(ao, au - ao, bo, bu - bo),
            aa, au, 100.0 * aa / au, ba, bu, 100.0 * ba / bu, fisher(aa, au - aa, ba, bu - ba)))
    L += ["", "## By kind (distinct acts; events in brackets)", "",
          "| Kind | Way | Umar: acts, objected, at the time | Uthman: acts, objected, at the time |", "|---|---|---|---|"]
    for k in ("punish", "governor", "land", "pasture"):
        for w in WAYS:
            u, t = T[w]["Umar"][k], T[w]["Uthman"][k]
            eu, et = E[w]["Umar"][k], E[w]["Uthman"][k]
            L.append("| %s | %s | %d, %d, %d (events %d, %d) | %d, %d, %d (events %d, %d) |" % (
                LABEL[k], WAY_LABEL[w], u[0], u[1], u[2], eu[0], eu[1], t[0], t[1], t[2], et[0], et[1]))
    L += ["", "## The acts", "", "| Act | Caliph | Kind | Events | Objection told | At the time |", "|---|---|---|---|---|---|"]
    for a in sorted(acts, key=lambda x: (by_event[acts[x][0]]["caliph"], by_event[acts[x][0]]["kind"], x)):
        eids = acts[a]
        reac = [want[e]["reaction"] for e in eids]
        L.append("| %s | %s | %s | %d | %s | %s |" % (a, by_event[eids[0]]["caliph"], by_event[eids[0]]["kind"], len(eids),
                                                     "yes" if any(x in OBJ for x in reac) else "", "yes" if any(x in AT_TIME for x in reac) else ""))
    out = os.path.join(root, "analysis", "distinct-acts", "results.md")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L[:40]))
    print("written:", out)


if __name__ == "__main__":
    main()
