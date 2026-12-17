"""Robustness checks asked for by the fourth review (18 Nov 2026).

Usage:  python -I robustness_checks.py <evidence_dir> <analysis_dir>

1. Confronting acts (summons or penalty, plus reckonings of wealth from module K) by period, and with
   occasions told only in legal or administrative collections removed, and with Ibn A'tham's reports removed;
   one-sided binomial tests against Uthman's share of the census (633 of 2,299).
2. Per-act tests for the five acts of oversight.
3. Shares of instruments in Uthman's late period (30-35 AH) with and without events of the year 35.
Prints everything and writes analysis/robustness.json.
"""
import csv
import json
import os
import sys
from math import comb

sys.stdout.reconfigure(encoding="utf-8")
ev, an = sys.argv[1], sys.argv[2]
P = 633.0 / 2299
LEGAL = ("Musannaf", "Amwal", "Kharaj", "Akhbar al-Qudat")


def binom_le(u, t):
    n = u + t
    return sum(comb(n, k) * P ** k * (1 - P) ** (n - k) for k in range(t + 1))


def binom_ge(u, t):
    n = u + t
    return sum(comb(n, k) * P ** k * (1 - P) ** (n - k) for k in range(t, n + 1))


E = {e["event_id"]: e for e in csv.DictReader(open(os.path.join(ev, "events.csv"), encoding="utf-8-sig"))}
PER = {p["event_id"]: p for p in csv.DictReader(open(os.path.join(an, "periods.csv"), encoding="utf-8-sig"))}
O = list(csv.DictReader(open(os.path.join(an, "oversight-occasions.csv"), encoding="utf-8-sig")))
K_EXTRA = {
    "Amr: property shared": ["EV-UMA-OFF-Egypt-01-E03"],
    "Khalid: house searched": ["EV-UMA-OFF-genera-01-E89"],
    "Abu Musa: sealed chest": ["EV-UMA-OFF-Persia-01-E12"],
    "officials in a poet's verses": ["EV-UMA-OFF-genera-01-E11", "EV-UMA-OFF-Basra-01-E02", "EV-UMA-OFF-genera-02-E30"],
    "Utbah ibn Abi Sufyan": ["EV-UMA-OFF-genera-02-E62"],
    "Mujashi' ibn Mas'ud": ["EV-UMA-OFF-Basra-01-E33"],
}
LEVEL_C = ("stated", "annal", "cue-firm", "cue-probable")


def works_of(ids):
    return sorted({w.strip() for i in ids for w in E[i]["sources"].split(";") if w.strip()})


def period_of(ids):
    ps = [PER.get(i, {}) for i in ids]
    ps = [p["period"] for p in ps if p.get("tier") in LEVEL_C and p.get("period") in ("U1", "U2", "T1", "T2")]
    return max(set(ps), key=ps.count) if ps else ""


items = []
for o in O:
    if o["class"] != "named":
        continue
    if "summoned to answer" in o["acts"] or "punished" in o["acts"]:
        items.append({"caliph": o["caliph"], "name": o["official"] + ": " + o["matter"], "works": o["works"].split("; "),
                      "period": o["period"], "kind": "summons/penalty"})
for k, ids in K_EXTRA.items():
    items.append({"caliph": "Umar", "name": k, "works": works_of(ids), "period": period_of(ids), "kind": "wealth"})

out = {"share_Uthman": round(P, 4)}


def test(label, sel):
    u = sum(1 for i in items if i["caliph"] == "Umar" and sel(i))
    t = sum(1 for i in items if i["caliph"] == "Uthman" and sel(i))
    r = {"Umar": u, "Uthman": t, "expected_Uthman": round((u + t) * P, 1), "p_one_sided": round(binom_le(u, t), 3)}
    out[label] = r
    print("%-55s Umar %2d  Uthman %2d  expected %4.1f  p %.3f" % (label, u, t, r["expected_Uthman"], r["p_one_sided"]))


legal_only = lambda i: all(any(k in w for k in LEGAL) for w in i["works"])
test("confronting, all", lambda i: True)
test("confronting, two or more works", lambda i: len(i["works"]) >= 2)
test("confronting, without legal-only", lambda i: not legal_only(i))
test("confronting, without legal-only and Ibn A'tham-only", lambda i: not legal_only(i) and i["works"] != ["Ibn A'tham al-Kufi, Kitab al-Futuh"])
test("confronting, without any occasion told by Ibn A'tham", lambda i: not any("A'tham" in w for w in i["works"]))
print("\nconfronting acts by period:")
bp = {}
for c in ("Umar", "Uthman"):
    for p in ("U1", "U2", "T1", "T2", ""):
        n = sum(1 for i in items if i["caliph"] == c and i["period"] == p)
        if n:
            bp["%s %s" % (c, p or "not placed")] = n
print(" ", bp)
out["confronting_by_period"] = bp
print("\nper act (named occasions):")
for act, key in (("complaint against him heard", "complaint"), ("inspector or envoy sent", "envoy"), ("summoned to answer", "summons"),
                 ("removed", "removed"), ("punished", "penalty")):
    u = sum(1 for o in O if o["class"] == "named" and o["caliph"] == "Umar" and act in o["acts"])
    t = sum(1 for o in O if o["class"] == "named" and o["caliph"] == "Uthman" and act in o["acts"])
    lo, hi = binom_le(u, t), binom_ge(u, t)
    out["act_" + key] = {"Umar": u, "Uthman": t, "expected_Uthman": round((u + t) * P, 1), "p_fewer": round(lo, 3), "p_more": round(hi, 3)}
    print("  %-30s Umar %2d Uthman %2d expected %4.1f  p(fewer) %.3f  p(more) %.3f" % (act, u, t, (u + t) * P, lo, hi))

# 3. late period with and without the year 35
print("\nUthman 30-35 AH, shares of placed events, with and without events of the year 35:")
ins = lambda e: {x.strip() for x in e["instruments"].split(";") if x.strip()}
T2 = [e for e in E.values() if e["caliph"] == "Uthman" and e["caliph_acted"] == "true"
      and PER.get(e["event_id"], {}).get("tier") in LEVEL_C and PER.get(e["event_id"], {}).get("period") == "T2"]


def only35(e):
    p = PER[e["event_id"]]
    return p.get("year_from") == "35" and (p.get("year_to") in ("", "35"))


T2x = [e for e in T2 if not only35(e)]
T1 = [e for e in E.values() if e["caliph"] == "Uthman" and e["caliph_acted"] == "true"
      and PER.get(e["event_id"], {}).get("tier") in LEVEL_C and PER.get(e["event_id"], {}).get("period") == "T1"]
CENTRE = ("Madinah", "Makkah", "Mecca", "Medina")
res = {}
for code in ("handling of a critic", "public address", "appointment", "consultation", "letter of instruction", "fiscal or legal ruling", "centre"):
    def cnt(lst):
        if code == "centre":
            return sum(1 for e in lst if any(c in e["province"] for c in CENTRE))
        return sum(1 for e in lst if code in ins(e))
    a, b, c = cnt(T1), cnt(T2), cnt(T2x)
    res[code] = {"T1": [a, len(T1)], "T2": [b, len(T2)], "T2_without_35": [c, len(T2x)]}
    print("  %-25s 24-29: %3d/%3d (%2.0f%%)   30-35: %3d/%3d (%2.0f%%)   30-35 without 35: %3d/%3d (%2.0f%%)" % (
        code, a, len(T1), 100.0 * a / len(T1), b, len(T2), 100.0 * b / len(T2), c, len(T2x), 100.0 * c / len(T2x)))
out["late_period_without_35"] = res
json.dump(out, open(os.path.join(an, "robustness.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("\nwritten analysis/robustness.json")
