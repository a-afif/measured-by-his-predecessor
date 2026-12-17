"""Tally the re-reading of the instruments of oversight (module M).

Usage:  python -I build_oversight_table.py <evidence_dir> <analysis_dir> list
        python -I build_oversight_table.py <evidence_dir> <analysis_dir>

Reads analysis/focal/out/M*.jsonl (each must pass validate_oversight.py).

"list" prints, for each caliph and official, the events that concern an official, with the reader's
wording of the occasion, the acts, the years and the works. It is the working sheet from which the
occasions are merged by hand into analysis/oversight-occasions.json:

    {"overrides": {"EV-...": {"concerns_official": "yes"|"no", "acts": [...], "why": "..."}},
     "occasions": {"<key>": {"caliph": "Umar", "class": "named"|"unnamed"|"collective",
                             "official": "...", "matter": "...", "events": ["EV-...", ...]}}}

The same happening is told by several works and was grouped into several events in different batches of the
census; an occasion joins them. An override corrects a reader's record where two batches coded the same
happening differently. Without "list" the script reads that file, checks that every event concerning an
official is in exactly one occasion, and writes

    analysis/oversight-checks.csv       one row per event re-read (reader's record and the record used)
    analysis/oversight-occasions.csv    one row per occasion
    "oversight" in analysis/figures/figure-extra.json

and prints the counts, with the agreement between the first and second readings where
analysis/focal/out2/M*.jsonl exist (agreement is measured on the readers' own records, before overrides).
"""
import collections
import csv
import glob
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ev, an = sys.argv[1], sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else ""
ACTS = ["complaint against him heard", "inspector or envoy sent", "summoned to answer", "removed", "punished"]
SHORT = {"complaint against him heard": "complaint", "inspector or envoy sent": "envoy", "summoned to answer": "summons",
         "removed": "removed", "punished": "punished"}
LEVEL_C = ("stated", "annal", "cue-firm", "cue-probable")
YEARS = {"Umar": 10.5, "Uthman": 12.0}
CAL = ("Umar", "Uthman")

E = {e["event_id"]: e for e in csv.DictReader(open(os.path.join(ev, "events.csv"), encoding="utf-8-sig"))}
P = {p["event_id"]: p for p in csv.DictReader(open(os.path.join(an, "periods.csv"), encoding="utf-8-sig"))}
CALIPH = {}
for f in sorted(glob.glob(os.path.join(an, "focal", "in", "M*.jsonl"))):
    for line in open(f, encoding="utf-8"):
        if line.strip():
            o = json.loads(line)
            CALIPH[o["event_id"]] = o["caliph"]


def load(folder):
    d = {}
    for f in sorted(glob.glob(os.path.join(an, "focal", folder, "M*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            if line.strip():
                o = json.loads(line)
                o["batch"] = os.path.basename(f)[:3]
                d[o["event_id"]] = o
    return d


R = load("out")
rows = list(R.values())
for r in rows:
    e, p = E[r["event_id"]], P.get(r["event_id"], {})
    r["caliph"] = CALIPH[r["event_id"]]
    r["period"] = p.get("period", "") if p.get("tier") in LEVEL_C and p.get("period") in ("U1", "U2", "T1", "T2") else ""
    r["years"] = (p.get("year_from", "") + ("-" + p["year_to"] if p.get("year_to") and p.get("year_to") != p.get("year_from") else "")) if p.get("tier") in LEVEL_C else ""
    r["sayf_only"], r["n_sources"], r["sources"] = e["sayf_only"], e["n_sources"], e["sources"]
    r["reader_concerns_official"], r["reader_acts"] = r["concerns_official"], list(r["acts"])


def norm_name(s):
    s = s.lower().replace("'", "").replace("`", "").replace("-", " ").replace("’", "").replace("‘", "")
    s = s.replace("hurayrah", "hurayra").replace("mughira ", "mughirah ").replace(" bin ", " ibn ")
    return " ".join(s.split())


if MODE == "list":
    yes = [r for r in rows if r["concerns_official"] == "yes"]
    groups = collections.defaultdict(list)
    for r in yes:
        groups[(r["caliph"], norm_name(r["official"]))].append(r)
    for (cal, name) in sorted(groups):
        print("\n## %s | %s (%d)" % (cal, name, len(groups[(cal, name)])))
        for r in sorted(groups[(cal, name)], key=lambda x: x["years"] or "99"):
            print("  %s | %s | %s | y=%s | %s | %s" % (r["event_id"], r["occasion"].split(":", 1)[-1].strip()[:60],
                                                      ",".join(SHORT[a] for a in r["acts"]) or "-", r["years"] or "?",
                                                      r["sources"][:48], r["chain_first_names"][:30]))
    print("\nevents re-read:", len(rows), "| concerning an official:", len(yes))
    sys.exit(0)

# ---------- the readers' own records
print("EVENTS RE-READ:", len(rows), dict(collections.Counter(r["caliph"] for r in rows)))
reader = {}
for c in CAL:
    n = sum(1 for r in rows if r["caliph"] == c)
    y = sum(1 for r in rows if r["caliph"] == c and r["concerns_official"] == "yes")
    reader[c] = {"re_read": n, "official": y}
    print("%s, as the readers recorded: concerns an official %d of %d (%.0f%%)" % (c, y, n, 100.0 * y / n))
print("first summary judged wrong:", sum(1 for r in rows if r["machine_summary_ok"] is False), "of", len(rows))

# ---------- agreement with the second reading (before overrides)
R2 = load("out2")
agreement = {}
if R2:
    both = [(R[k], R2[k]) for k in R2 if k in R]
    n = len(both)
    same_co = sum(1 for a, b in both if a["concerns_official"] == b["concerns_official"])
    yy = [(a, b) for a, b in both if a["concerns_official"] == "yes" and b["concerns_official"] == "yes"]
    same_set = sum(1 for a, b in yy if set(a["acts"]) == set(b["acts"]))
    po = same_co / float(n)
    p1 = sum(1 for a, b in both if a["concerns_official"] == "yes") / float(n)
    p2 = sum(1 for a, b in both if b["concerns_official"] == "yes") / float(n)
    pe = p1 * p2 + (1 - p1) * (1 - p2)
    kappa = (po - pe) / (1 - pe)
    print("\nSECOND READING: %d events; same decision on 'concerns an official' %d (%.0f%%), Cohen's kappa %.2f" % (n, same_co, 100.0 * same_co / n, kappa))
    print("   first reading yes %d, second reading yes %d, both yes %d" % (round(p1 * n), round(p2 * n), len(yy)))
    print("   where both say yes: same set of acts %d of %d (%.0f%%)" % (same_set, len(yy), 100.0 * same_set / max(1, len(yy))))
    per_act = {}
    for a in ACTS:
        agree = sum(1 for x, y in both if ((a in x["acts"]) == (a in y["acts"])))
        f1, f2 = sum(1 for x, y in both if a in x["acts"]), sum(1 for x, y in both if a in y["acts"])
        per_act[SHORT[a]] = {"first": f1, "second": f2, "same": agree}
        print("   %-30s first %3d  second %3d  same decision %d of %d" % (a, f1, f2, agree, n))
    agreement = {"n": n, "same_concerns": same_co, "kappa": round(kappa, 2), "first_yes": int(round(p1 * n)), "second_yes": int(round(p2 * n)),
                 "both_yes": len(yy), "same_acts": same_set, "per_act": per_act}
    print("   disagreements on 'concerns an official':")
    for a, b in both:
        if a["concerns_official"] != b["concerns_official"]:
            print("     %s  first %s / second %s | %s" % (a["event_id"], a["concerns_official"], b["concerns_official"], (a["official"] or b["official"])[:50]))

# ---------- overrides and occasions
occ_path = os.path.join(an, "oversight-occasions.json")
if not os.path.exists(occ_path):
    print("\nno oversight-occasions.json yet: run with 'list' and merge the occasions")
    sys.exit(0)
J = json.load(open(occ_path, encoding="utf-8"))
for eid, o in J.get("overrides", {}).items():
    r = R[eid]
    r["concerns_official"] = o["concerns_official"]
    r["acts"] = list(o.get("acts", []))
    r["official"] = o.get("official", r["official"] if o["concerns_official"] == "yes" else "")
    r["if_not_official"] = o.get("if_not_official", "") if o["concerns_official"] == "no" else ""
    r["complaint_from"] = o.get("complaint_from", "") if "complaint against him heard" in r["acts"] else ""
    r["removal_ground"] = o.get("removal_ground", "") if "removed" in r["acts"] else ""
    r["override"] = o["why"]
print("\noverrides applied:", len(J.get("overrides", {})))
yes = [r for r in rows if r["concerns_official"] == "yes"]
OCC = J["occasions"]
seen = collections.Counter()
for k, o in OCC.items():
    for eid in o["events"]:
        seen[eid] += 1
        if eid not in R:
            print("!! %s: event %s was not re-read" % (k, eid))
        elif R[eid]["concerns_official"] != "yes":
            print("!! %s: event %s does not concern an official" % (k, eid))
        elif R[eid]["caliph"] != o["caliph"]:
            print("!! %s: event %s belongs to %s" % (k, eid, R[eid]["caliph"]))
for r in yes:
    if seen[r["event_id"]] != 1:
        print("!! event %s is in %d occasions (%s)" % (r["event_id"], seen[r["event_id"]], r["occasion"]))

KIN = set(o.lower() for o in ["al-Walid ibn Uqbah", "Sa'id ibn al-As", "Abd Allah ibn Amir", "Abd Allah ibn Sa'd ibn Abi Sarh",
                              "Mu'awiyah ibn Abi Sufyan", "Marwan ibn al-Hakam", "al-Harith ibn al-Hakam"])
GROUND_ORDER = ["complaint or fault alleged", "he asked to be relieved", "no fault stated: policy, transfer or another man preferred", "not stated"]
occ_rows = []
for k, o in OCC.items():
    evs = [R[e] for e in o["events"] if e in R]
    acts = [a for a in ACTS if any(a in r["acts"] for r in evs)]
    grounds = {r["removal_ground"] for r in evs if r["removal_ground"]}
    ground = next((g for g in GROUND_ORDER if g in grounds), "")
    froms = {r["complaint_from"] for r in evs if r["complaint_from"]}
    cfrom = next((g for g in ["people of his province", "another official or a Companion", "not stated"] if g in froms), "")
    per = collections.Counter(r["period"] for r in evs if r["period"]).most_common(1)
    works = sorted({w.strip() for r in evs for w in r["sources"].split(";") if w.strip()})
    occ_rows.append({"occasion": k, "caliph": o["caliph"], "class": o["class"], "official": o["official"], "matter": o["matter"],
                     "acts": "; ".join(acts), "removal_ground": ground if "removed" in acts else "",
                     "grounds_differ": "yes" if len(grounds - {"not stated"}) > 1 else "",
                     "complaint_from": cfrom if "complaint against him heard" in acts else "", "period": per[0][0] if per else "",
                     "n_events": len(evs), "n_works": len(works), "works": "; ".join(works),
                     "sayf_only": "true" if evs and all(r["sayf_only"] == "true" for r in evs) else "false",
                     "kin_of_uthman": "yes" if o["caliph"] == "Uthman" and o["official"].lower() in KIN else "",
                     "standing": o.get("standing", ""), "events": "; ".join(o["events"])})

with open(os.path.join(an, "oversight-occasions.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(occ_rows[0].keys()))
    w.writeheader()
    w.writerows(occ_rows)
key_of = {e: k for k, o in OCC.items() for e in o["events"]}
with open(os.path.join(an, "oversight-checks.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    cols = ["event_id", "caliph", "period", "years", "reader_concerns_official", "reader_acts", "concerns_official", "official", "post",
            "kinship_stated", "acts", "removal_ground", "complaint_from", "if_not_official", "occasion", "occasion_key", "override",
            "chain_first_names", "key_quote_row", "key_quote_arabic", "key_quote_translation", "machine_summary_ok", "cautions",
            "sayf_only", "n_sources", "sources", "batch"]
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    for r in rows:
        d = {c: r.get(c, "") for c in cols}
        d["acts"], d["reader_acts"] = "; ".join(r["acts"]), "; ".join(r["reader_acts"])
        d["occasion_key"] = key_of.get(r["event_id"], "")
        w.writerow(d)

print("\nEVENTS after the overrides")
ev_counts = {}
for c in CAL:
    n = sum(1 for r in rows if r["caliph"] == c)
    y = sum(1 for r in yes if r["caliph"] == c)
    ev_counts[c] = {"re_read": n, "official": y}
    print("%s: concerns an official %d of %d (%.0f%%)" % (c, y, n, 100.0 * y / n))
    print("   not an official:", dict(collections.Counter(r["if_not_official"] for r in rows if r["caliph"] == c and r["concerns_official"] == "no")))
first_code = {"complaint against him heard": "complaint heard", "inspector or envoy sent": "inspection or envoy",
              "summoned to answer": "summons to Madinah", "removed": "removal", "punished": "punishment"}
INP = {}
for f in sorted(glob.glob(os.path.join(an, "focal", "in", "M*.jsonl"))):
    for line in open(f, encoding="utf-8"):
        if line.strip():
            o = json.loads(line)
            INP[o["event_id"]] = o
print("\nFIRST CODE against the re-reading (events first coded so -> events where the act is done to an official)")
by_code = {}
for a in ACTS:
    by_code[SHORT[a]] = {}
    for c in CAL:
        coded = [r for r in rows if r["caliph"] == c and first_code[a] in INP[r["event_id"]]["first_codes"]]
        held = [r for r in coded if r["concerns_official"] == "yes" and a in r["acts"]]
        allact = [r for r in yes if r["caliph"] == c and a in r["acts"]]
        by_code[SHORT[a]][c] = {"first_coded": len(coded), "confirmed": len(held), "events_with_act": len(allact)}
    print("  %-30s Umar %3d -> %3d (act found in %3d events)   Uthman %3d -> %3d (act found in %3d events)" % (
        a, by_code[SHORT[a]]["Umar"]["first_coded"], by_code[SHORT[a]]["Umar"]["confirmed"], by_code[SHORT[a]]["Umar"]["events_with_act"],
        by_code[SHORT[a]]["Uthman"]["first_coded"], by_code[SHORT[a]]["Uthman"]["confirmed"], by_code[SHORT[a]]["Uthman"]["events_with_act"]))


def tab(sel, title):
    print("\n" + title)
    res = {}
    for c in CAL:
        s = [o for o in occ_rows if o["caliph"] == c and sel(o)]
        res[c] = {"occasions": len(s), "officials": len({o["official"] for o in s})}
        for a in ACTS:
            res[c][SHORT[a]] = sum(1 for o in s if a in o["acts"].split("; "))
        res[c]["any_act"] = sum(1 for o in s if o["acts"])
        res[c]["no_act"] = sum(1 for o in s if not o["acts"])
    print("  %-30s %8s %8s   per year %6s %6s" % ("", "Umar", "Uthman", "Umar", "Uthman"))
    for key, lab in [("occasions", "occasions"), ("any_act", "with one of the five acts"), ("no_act", "with none of the five")] + [(SHORT[a], a) for a in ACTS]:
        print("  %-30s %8d %8d   %12.1f %6.1f" % (lab, res["Umar"][key], res["Uthman"][key], res["Umar"][key] / YEARS["Umar"], res["Uthman"][key] / YEARS["Uthman"]))
    return res


out = {"events_reader": reader, "events": ev_counts, "by_first_code": by_code,
       "not_official": {c: dict(collections.Counter(r["if_not_official"] for r in rows if r["caliph"] == c and r["concerns_official"] == "no")) for c in CAL},
       "summary_wrong": sum(1 for r in rows if r["machine_summary_ok"] is False), "agreement": agreement, "overrides": len(J.get("overrides", {}))}
named = lambda o: o["class"] == "named"
out["occasions"] = tab(named, "DISTINCT OCCASIONS, named officials")
out["occasions_not_sayf_alone"] = tab(lambda o: named(o) and o["sayf_only"] != "true", "DISTINCT OCCASIONS, named, without those resting on Sayf alone")
out["occasions_two_works"] = tab(lambda o: named(o) and o["n_works"] >= 2, "DISTINCT OCCASIONS, named, told by two or more works")
out["collective"] = tab(lambda o: o["class"] == "collective", "COLLECTIVE (the governors as a body)")
out["unnamed"] = tab(lambda o: o["class"] == "unnamed", "OFFICIAL NOT NAMED")
print("\nBY PERIOD (named occasions placed)")
out["by_period"] = {}
for per in ("U1", "U2", "T1", "T2", ""):
    s = [o for o in occ_rows if named(o) and o["period"] == per and o["acts"]]
    out["by_period"][per or "not placed"] = {"occasions": len(s)}
    for a in ACTS:
        out["by_period"][per or "not placed"][SHORT[a]] = sum(1 for o in s if a in o["acts"].split("; "))
    print("  %s: %s" % (per or "not placed", out["by_period"][per or "not placed"]))
print("\nREMOVALS by ground (named occasions)")
out["removal_ground"] = {}
for c in CAL:
    cnt = collections.Counter(o["removal_ground"] for o in occ_rows if named(o) and o["caliph"] == c and "removed" in o["acts"].split("; "))
    out["removal_ground"][c] = dict(cnt)
    print("  %s: %s" % (c, dict(cnt)))
print("\nCOMPLAINTS by origin (named occasions)")
out["complaint_from"] = {}
for c in CAL:
    cnt = collections.Counter(o["complaint_from"] for o in occ_rows if named(o) and o["caliph"] == c and "complaint against him heard" in o["acts"].split("; "))
    out["complaint_from"][c] = dict(cnt)
    print("  %s: %s" % (c, dict(cnt)))
kin = [o for o in occ_rows if o["kin_of_uthman"] == "yes" and o["acts"]]
out["uthman_kin"] = {"occasions": len(kin), "of": sum(1 for o in occ_rows if named(o) and o["caliph"] == "Uthman" and o["acts"])}
for a in ACTS:
    out["uthman_kin"][SHORT[a]] = sum(1 for o in kin if a in o["acts"].split("; "))
print("\nUTHMAN, occasions (with an act) concerning a relative he appointed:", out["uthman_kin"])
print("\nOFFICIALS concerned (named occasions with an act)")
for c in CAL:
    cnt = collections.Counter(o["official"] for o in occ_rows if named(o) and o["caliph"] == c and o["acts"])
    print("  %s (%d officials): %s" % (c, len(cnt), cnt.most_common(8)))
    out["occasions"][c]["officials_with_act"] = len(cnt)
multi = [o for o in occ_rows if o["n_events"] > 1]
print("\noccasions told in more than one event: %d of %d; largest %d events (%s)" % (
    len(multi), len(occ_rows), max(o["n_events"] for o in occ_rows), max(occ_rows, key=lambda o: o["n_events"])["occasion"]))
out["merged"] = {"occasions": len(occ_rows), "multi_event": len(multi), "largest": max(o["n_events"] for o in occ_rows)}
out["list"] = [{k: o[k] for k in ("occasion", "caliph", "class", "official", "matter", "acts", "removal_ground", "period", "n_events", "n_works", "sayf_only", "kin_of_uthman", "standing")} for o in occ_rows]
fx = os.path.join(an, "figures", "figure-extra.json")
d = json.load(open(fx, encoding="utf-8"))
d["oversight"] = out
json.dump(d, open(fx, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("\nfigure-extra.json: oversight written")
