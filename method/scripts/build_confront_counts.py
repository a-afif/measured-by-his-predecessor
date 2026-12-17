"""Pool the occasions on which the caliph confronts a named official himself (module M and module K).

Usage:  python -I build_confront_counts.py <evidence_dir> <analysis_dir>

"Confronts" = an occasion of module M showing a summons to answer or a penalty, or a reckoning with the
official's wealth found by module K that is not already such an occasion. The K occasions are listed below
by event id (read from analysis/control-checks.csv, kind "wealth of a named official"); events that tell the
same happening are joined, and those already inside an M occasion with a summons or penalty are dropped.
Writes "confront" into analysis/figures/figure-extra.json and prints the counts with the number expected for
Uthman if the occasions were told in proportion to the two caliphs' records of acts.
"""
import csv
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ev, an = sys.argv[1], sys.argv[2]
E = {e["event_id"]: e for e in csv.DictReader(open(os.path.join(ev, "events.csv"), encoding="utf-8-sig"))}
O = list(csv.DictReader(open(os.path.join(an, "oversight-occasions.csv"), encoding="utf-8-sig")))
K = {r["event_id"]: r for r in csv.DictReader(open(os.path.join(an, "control-checks.csv"), encoding="utf-8-sig"))}

# reckonings of wealth (module K) not already inside an M occasion with a summons or penalty
K_EXTRA = {
    "Amr ibn al-As: property shared by Ibn Maslamah": ["EV-UMA-OFF-Egypt-01-E03"],
    "Khalid ibn al-Walid: house searched": ["EV-UMA-OFF-genera-01-E89"],
    "Abu Musa al-Ash'ari: sealed chest kept back": ["EV-UMA-OFF-Persia-01-E12"],
    "officials named in a poet's verses: half their wealth taken": ["EV-UMA-OFF-genera-01-E11", "EV-UMA-OFF-Basra-01-E02", "EV-UMA-OFF-genera-02-E30"],
    "Utbah ibn Abi Sufyan: trading gain taken": ["EV-UMA-OFF-genera-02-E62"],
    "Mujashi' ibn Mas'ud: winnings taken": ["EV-UMA-OFF-Basra-01-E33"],
}
for k, ids in K_EXTRA.items():
    for i in ids:
        assert K[i]["kind"] == "wealth of a named official", (k, i)


def works(ids):
    return {w.strip() for i in ids for w in E[i]["sources"].split(";") if w.strip()}


SHARE_T = 633.0 / (1666 + 633)
out = {}
for basis in ("all", "two_works"):
    res = {}
    for cal in ("Umar", "Uthman"):
        sp = [o for o in O if o["caliph"] == cal and o["class"] == "named"
              and ("summoned to answer" in o["acts"] or "punished" in o["acts"])
              and (basis == "all" or int(o["n_works"]) >= 2)]
        extra = [k for k, ids in K_EXTRA.items() if cal == "Umar" and (basis == "all" or len(works(ids)) >= 2)]
        res[cal] = {"summons_or_penalty": len(sp), "wealth_only": len(extra), "total": len(sp) + len(extra)}
    tot = res["Umar"]["total"] + res["Uthman"]["total"]
    res["expected_Uthman"] = round(tot * SHARE_T, 1)
    out[basis] = res
    print(basis, res)
fx = os.path.join(an, "figures", "figure-extra.json")
d = json.load(open(fx, encoding="utf-8"))
d["confront"] = out
d["confront"]["share_Uthman"] = round(SHARE_T, 4)
json.dump(d, open(fx, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("figure-extra.json: confront written; Uthman's share of the two records %.3f" % SHARE_T)
