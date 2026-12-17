"""Objections in distinct acts, counted again without named acts (paper-E, 16 Dec 2026). No AI involved.

Usage:  python -I -X utf8 method/scripts/distinct_acts_variant.py <root> <out.md> <act> [<act> ...]

A reviewer of paper-D pointed out that Umar's two expulsions of whole communities (acts U-PUN-Hijaz and
U-PUN-Najran) are filed under "punishing a named person". This recount leaves the named acts out and changes
nothing else: it reads the same decisions (analysis/distinct-acts/decisions.csv), the same reactions
(analysis/paired-acts.csv) and the same rule of the three ways of counting as distinct_acts.py.
Made after the results were seen: exploratory.
"""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ways import weak_route  # noqa: E402
from distinct_acts import KINDS, OBJ, WAYS, WAY_LABEL, fisher, read  # noqa: E402

csv.field_size_limit(10 ** 9)


def main():
    root, out, drop = os.path.abspath(sys.argv[1]), sys.argv[2], set(sys.argv[3:])
    ev = {e["event_id"]: e for e in read(os.path.join(root, "evidence", "events.csv"))}
    reports = {r["id"]: r for r in read(os.path.join(root, "evidence", "evidence-table.csv"))}

    def ways(e):
        w = {"all"}
        if e["sayf_only"] != "true":
            w.add("no_sayf")
            if any(not weak_route(reports[i]) for i in re.split(r"[;|, ]+", e["row_ids"]) if i and i in reports):
                w.add("strict")
        return w

    want = {r["event_id"]: r for r in read(os.path.join(root, "analysis", "paired-acts.csv"))
            if r["act_type"] in KINDS and ev[r["event_id"]]["caliph"] in ("Umar", "Uthman")}
    dec = read(os.path.join(root, "analysis", "distinct-acts", "decisions.csv"))
    if {d["event_id"] for d in dec} != set(want):
        sys.exit("decisions do not match the paired acts")
    names = {d["act"] for d in dec}
    if drop - names:
        sys.exit("no such act: %s" % sorted(drop - names))
    acts = collections.defaultdict(list)
    for d in dec:
        acts[d["act"]].append(d)
    L = ["# Objections in distinct acts, without %s" % " and ".join(sorted(drop)), "",
         "Built by `method/scripts/distinct_acts_variant.py`. The same decisions and rule as `results.md`; only the named",
         "acts are left out (%d events). Made after the results were seen: exploratory. Fisher's exact test, two-sided."
         % sum(len(acts[a]) for a in drop), "",
         "| Way of counting | Umar: objection told | Uthman: objection told | p |", "|---|---|---|---|"]
    for w in WAYS:
        n = {"Umar": [0, 0], "Uthman": [0, 0]}
        for a, ds in acts.items():
            if a in drop:
                continue
            alive = [d for d in ds if w in ways(ev[d["event_id"]])]
            if not alive:
                continue
            c = alive[0]["caliph"]
            n[c][0] += 1
            n[c][1] += any(want[d["event_id"]]["reaction"] in OBJ for d in alive)
        (au, ao), (bu, bo) = n["Umar"], n["Uthman"]
        L.append("| %s | %d/%d (%.0f%%) | %d/%d (%.0f%%) | %.3f |" % (
            WAY_LABEL[w], ao, au, 100.0 * ao / au, bo, bu, 100.0 * bo / bu, fisher(ao, au - ao, bo, bu - bo)))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
