"""Turn the checked outputs of the focal re-readings into tables. No AI involved.
  python -I build_focal_tables.py <evidence_dir> <analysis_dir> <method_dir>

Reads <analysis_dir>/focal/out/*.jsonl (each must pass validate_focal.py; a batch that does not is skipped and named).
Writes, in <analysis_dir>:
  cue-dates.csv             module D: the span of years each cue gives, computed here from the chronology card
  cue-calibration.md        module D: how cue-based placement fared on events whose annal year was withheld
  consultation.csv          module C: one line per event
  consultation-advisers.csv module C: one line per adviser per event, names brought to one spelling
  comparisons.csv, growth-decisions.csv, succession.csv, paired-acts.csv   modules X, G, S, P
Then run assign_periods.py again so that periods.csv takes in the cue dates.
"""
import sys, os, re, csv, json, subprocess, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assign_periods as AP
ev, an, md = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
CARD = json.load(open(os.path.join(md, "chronology-card.json"), encoding="utf-8"))
K = {c["id"]: c for c in CARD["landmarks"]}; B = {t["id"]: t for t in CARD["tenures"]}
E = {e["event_id"]: e for e in csv.DictReader(open(os.path.join(ev, "events.csv"), encoding="utf-8-sig"))}
MAN = json.load(open(os.path.join(an, "focal", "manifest.json"), encoding="utf-8"))
CAL = set(MAN["calibration_events"])
REIGN = {"Umar": (13, 23), "Uthman": (24, 35)}

out_dir, in_dir = os.path.join(an, "focal", "out"), os.path.join(an, "focal", "in")
data, skipped = collections.defaultdict(list), []
for b in MAN["batches"]:
    name = b["batch"]; p = os.path.join(out_dir, name + ".jsonl")
    if not os.path.exists(p): skipped.append(name + " (no output)"); continue
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "validate_focal.py"), os.path.join(in_dir, name + ".jsonl"), p], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0: skipped.append(name + " (fails the check)"); continue
    for line in open(p, encoding="utf-8-sig"):
        if line.strip():
            o = json.loads(line); o["_batch"] = name; data[name[0]].append(o)
print("batches read: %d of %d" % (len(MAN["batches"]) - len(skipped), len(MAN["batches"])))
if skipped: print("SKIPPED:", ", ".join(skipped))

def write(name, recs, cols):
    with open(os.path.join(an, name), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(recs)
    print("%-28s %d lines" % (name, len(recs)))
def base(o):
    e = E[o["event_id"]]
    return {"event_id": o["event_id"], "caliph": e["caliph"], "label": e["label"], "province": e["province"], "n_sources": e["n_sources"], "sources": e["sources"],
            "transmitters": e["transmitters"], "sayf_only": e["sayf_only"], "no_chain_only": e["no_chain_only"], "tendency": e["tendency"], "batch": o["_batch"]}
SH = ["summary", "machine_summary_ok", "key_quote_arabic", "key_quote_row", "key_quote_translation", "cautions"]
BASE = ["event_id", "caliph", "label", "province", "n_sources", "sources", "transmitters", "sayf_only", "no_chain_only", "tendency", "batch"]
J = lambda v: "; ".join(v) if isinstance(v, list) else v

# ---- D: spans of years from the card
def span(o, cal):
    pl, refs = o["placement"], o["refs"]; r0, r1 = REIGN[cal]
    if pl == "stated": return o["stated_year_from"], o["stated_year_to"], o["stated_year_from"], o["stated_year_to"]
    if pl == "at": k = K[refs[0]]; return k["year_from"], k["year_to"], k["wide_from"], k["wide_to"]
    if pl == "during": t = B[refs[0]]; return t["year_from"], t["year_to"], t["wide_from"], t["wide_to"]
    if pl == "between": a, b = K[refs[0]], K[refs[1]]; return a["year_from"], b["year_to"], a["wide_from"], b["wide_to"]
    if pl == "after": k = K[refs[0]]; return k["year_from"], max(r1, k["year_to"]), k["wide_from"], max(r1, k["wide_to"])
    if pl == "before": k = K[refs[0]]; return min(r0, k["year_from"]), k["year_to"], min(r0, k["wide_from"]), k["wide_to"]
    return "", "", "", ""
cue = []
for o in data["D"]:
    cal = E[o["event_id"]]["caliph"]
    a, b, wa, wb = span(o, cal)
    if a != "" and a > b: a, b = b, a
    cue.append({"event_id": o["event_id"], "caliph": cal, "calibration": "y" if o["event_id"] in CAL else "", "placement": o["placement"], "refs": J(o["refs"]),
                "year_from": a, "year_to": b, "wide_from": wa, "wide_to": wb, "confidence": o["confidence"],
                "cue_type": (o["placement"] + " " + J(o["refs"])).strip(), "cue_quote": o["cue_quote"], "cue_row": o["cue_row"], "cue_explained": o["cue_explained"], "batch": o["_batch"]})
write("cue-dates.csv", cue, ["event_id", "caliph", "calibration", "placement", "refs", "year_from", "year_to", "wide_from", "wide_to", "confidence", "cue_type", "cue_quote", "cue_row", "cue_explained", "batch"])

# ---- D: calibration against annal placement
PER = {p["event_id"]: p for p in csv.DictReader(open(os.path.join(an, "periods.csv"), encoding="utf-8-sig"))} if os.path.exists(os.path.join(an, "periods.csv")) else {}
L = ["# Cue-based placement: calibration", "",
     "Built by `method/scripts/build_focal_tables.py`. The reader of module D was given, mixed in with the undated events, a set of events that al-Tabari or Khalifah file under a year in a narrative section and whose reports do not state the year. The reader saw the Arabic only. The table compares the period its cue gives with the period of the annal. The annal is itself the compiler's placement, so this measures agreement with the compilers, not truth.", ""]
tab = collections.Counter(); byconf = collections.Counter(); total = collections.Counter()
for c in cue:
    if c["calibration"] != "y": continue
    truth = PER.get(c["event_id"], {}).get("period", "")
    total[c["caliph"]] += 1
    if c["placement"] == "none": tab[(c["caliph"], "no cue")] += 1; continue
    got, _ = AP.period(c["caliph"], int(c["year_from"]), int(c["year_to"]))
    res = "same period" if got == truth else ("straddles the cut" if got == "straddles" else "other period")
    tab[(c["caliph"], res)] += 1; byconf[(c["confidence"], res)] += 1
L += ["| Reign | Calibration events read | No cue | Same period as the annal | Other period | Span crosses the cut |", "| --- | --- | --- | --- | --- | --- |"]
for cal in ("Umar", "Uthman"):
    L.append("| %s | %d | %d | %d | %d | %d |" % (cal, total[cal], tab[(cal, "no cue")], tab[(cal, "same period")], tab[(cal, "other period")], tab[(cal, "straddles the cut")]))
L += ["", "| Confidence given by the reader | Same period | Other period | Crosses the cut |", "| --- | --- | --- | --- |"]
for cf in ("firm", "probable", "weak"):
    L.append("| %s | %d | %d | %d |" % (cf, byconf[(cf, "same period")], byconf[(cf, "other period")], byconf[(cf, "straddles the cut")]))
open(os.path.join(an, "cue-calibration.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("calibration:", dict(tab))

# ---- C
from names import canon, ALIAS
PER_NOW = PER
cons, adv = [], []
for o in data["C"]:
    r = base(o); r.update({k: J(o[k]) for k in ("is_consultation", "initiated_by", "forum", "place", "topic", "outcome")}); r["groups"] = J(o["groups"])
    names = []
    for a in (o["advisers"] if o["is_consultation"] else []):
        nm = ALIAS.get(canon(a["name"]), a["name"].strip())
        names.append(nm)
        adv.append({"event_id": o["event_id"], "caliph": r["caliph"], "adviser": nm, "name_as_given": a["name"], "name_arabic": a["name_arabic"], "row": a["row"], "how": a["how"],
                    "advice": a["advice"], "taken": a["taken"], "topic": o["topic"], "forum": o["forum"], "place": o["place"], "sayf_only": r["sayf_only"], "n_sources": r["n_sources"]})
    r["advisers"] = J(sorted(set(names))); r["n_advisers"] = len(set(names)); r.update({k: o[k] for k in SH})
    cons.append(r)
write("consultation.csv", cons, BASE + ["is_consultation", "initiated_by", "forum", "place", "topic", "n_advisers", "advisers", "groups", "outcome"] + SH)
write("consultation-advisers.csv", adv, ["event_id", "caliph", "adviser", "name_as_given", "name_arabic", "row", "how", "advice", "taken", "topic", "forum", "place", "sayf_only", "n_sources"])

# ---- X, G, S, P
def simple(mod, name, cols):
    recs = []
    for o in data[mod]:
        r = base(o); r.update({k: J(o[k]) for k in cols}); r.update({k: o[k] for k in SH}); recs.append(r)
    write(name, recs, BASE + cols + SH)
simple("X", "comparisons.csv", ["is_comparison", "speaker", "speaker_arabic", "speaker_side", "when_said", "theme", "about_umar", "about_uthman", "direction", "precedent_invoked", "precedent_used_by"])
simple("G", "growth-decisions.csv", ["is_expansion_decision", "proposer", "target", "decision", "reason_given", "reason_quote", "reason_type", "consulted"])
simple("S", "succession.csv", ["relevant", "aspect", "who", "what", "continuity_or_change"])
simple("P", "paired-acts.csv", ["act_type", "act", "target", "reaction", "objectors", "objection_grounds", "justification", "appeals_to_predecessor", "result"])
ok = collections.Counter((m, o.get("machine_summary_ok")) for m in "CXGSP" for o in data[m])
print("machine summaries judged:", dict(ok))
