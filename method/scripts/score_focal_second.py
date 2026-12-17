"""Compare the first readings with the blind second readings. No AI involved.
  python -I score_focal_second.py <evidence_dir> <analysis_dir> <method_dir>

For each batch present in both <analysis_dir>/focal/out and <analysis_dir>/focal/out2 (and passing the check in
both), compares the fields that the tables use. The first reading was by the mid-tier model, the second by the
top-tier model, which did not see the first. Writes <analysis_dir>/focal-agreement.md.
"""
import sys, os, json, csv, subprocess, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assign_periods as AP
from names import one_spelling
ev, an, md = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
CARD = json.load(open(os.path.join(md, "chronology-card.json"), encoding="utf-8"))
K = {c["id"]: c for c in CARD["landmarks"]}; B = {t["id"]: t for t in CARD["tenures"]}
E = {e["event_id"]: e for e in csv.DictReader(open(os.path.join(ev, "events.csv"), encoding="utf-8-sig"))}
REIGN = {"Umar": (13, 23), "Uthman": (24, 35)}
def load(d, b):
    p = os.path.join(an, "focal", d, b + ".jsonl")
    if not os.path.exists(p): return None
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "validate_focal.py"), os.path.join(an, "focal", "in", b + ".jsonl"), p], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0: return None
    return {o["event_id"]: o for o in (json.loads(l) for l in open(p, encoding="utf-8-sig") if l.strip())}
def period_of(o):
    cal = E[o["event_id"]]["caliph"]; pl, refs = o["placement"], o["refs"]
    if pl == "none" or cal not in REIGN: return "no cue"
    r0, r1 = REIGN[cal]
    if pl == "stated": a, b = o["stated_year_from"], o["stated_year_to"]
    elif pl == "at": a, b = K[refs[0]]["year_from"], K[refs[0]]["year_to"]
    elif pl == "during": a, b = B[refs[0]]["year_from"], B[refs[0]]["year_to"]
    elif pl == "between": a, b = K[refs[0]]["year_from"], K[refs[1]]["year_to"]
    elif pl == "after": a, b = K[refs[0]]["year_from"], max(r1, K[refs[0]]["year_to"])
    else: a, b = min(r0, K[refs[0]]["year_from"]), K[refs[0]]["year_to"]
    if a > b: a, b = b, a
    p, _ = AP.period(cal, a, b)
    return p or "outside the reign"
pct = lambda a, n: "%d of %d (%.0f%%)" % (a, n, 100.0 * a / n) if n else "0 of 0"
L = ["# Agreement between the first and the blind second reading", "",
     "Built by `method/scripts/score_focal_second.py`. The first reading of modules D, C and P was by the mid-tier model; a sample of batches was read again by the top-tier model, which did not see the first reading. Agreement is the share of events on which the two give the same value. It measures consistency between two machine readers, not accuracy against a human reader: no person read these reports.", ""]
batches = sorted(f[:-6] for f in os.listdir(os.path.join(an, "focal", "out2")) if f.endswith(".jsonl"))
for mod, title in (("D", "Module D: placing events in time"), ("C", "Module C: consultation"), ("P", "Module P: acts and their reception")):
    pairs = []
    for b in [x for x in batches if x[0] == mod]:
        o1, o2 = load("out", b), load("out2", b)
        if o1 is None or o2 is None: L.append("Batch %s: missing or failing the check in one reading; left out." % b); continue
        pairs += [(o1[k], o2[k]) for k in o1 if k in o2]
    if not pairs: continue
    n = len(pairs)
    L += ["## " + title, "", "Batches: %s. Events read twice: %d." % (", ".join(x for x in batches if x[0] == mod), n), ""]
    if mod == "D":
        cue = sum(1 for a, b in pairs if (a["placement"] == "none") == (b["placement"] == "none"))
        both = [(a, b) for a, b in pairs if a["placement"] != "none" and b["placement"] != "none"]
        same_p = sum(1 for a, b in both if period_of(a) == period_of(b))
        same_all = sum(1 for a, b in pairs if period_of(a) == period_of(b))
        L += ["| Measure | Agreement |", "| --- | --- |",
              "| Both find a cue, or both find none | %s |" % pct(cue, n),
              "| Where both find a cue: same period | %s |" % pct(same_p, len(both)),
              "| Same result overall (period, or no cue) | %s |" % pct(same_all, n), ""]
        conf = collections.Counter((period_of(a), period_of(b)) for a, b in pairs if period_of(a) != period_of(b))
        L += ["Disagreements (first reading → second reading): " + "; ".join("%s → %s: %d" % (x, y, c) for (x, y), c in conf.most_common()) + ".", ""]
    if mod == "C":
        isc = sum(1 for a, b in pairs if a["is_consultation"] == b["is_consultation"])
        both = [(a, b) for a, b in pairs if a["is_consultation"] and b["is_consultation"]]
        def names(o): return {one_spelling(x["name"]) for x in o["advisers"]}
        tp = sum(len(names(a) & names(b)) for a, b in both); n1 = sum(len(names(a)) for a, b in both); n2 = sum(len(names(b)) for a, b in both)
        exact = sum(1 for a, b in both if names(a) == names(b))
        L += ["| Measure | Agreement |", "| --- | --- |", "| Is it a consultation | %s |" % pct(isc, n),
              "| Same set of advisers, event by event | %s |" % pct(exact, len(both)),
              "| Advisers named by the first reading that the second also names | %s |" % pct(tp, n1),
              "| Advisers named by the second reading that the first also names | %s |" % pct(tp, n2)]
        for f in ("initiated_by", "forum", "place", "topic", "outcome"):
            L.append("| %s | %s |" % (f.replace("_", " ").capitalize(), pct(sum(1 for a, b in both if a[f] == b[f]), len(both))))
        L.append("")
    if mod == "P":
        obj = lambda o: o["reaction"] in ("objection at the time", "objection later, among the charges", "both approval and objection")
        typed = lambda o: o["act_type"] != "none of these"
        both = [(a, b) for a, b in pairs if typed(a) and typed(b)]
        L += ["| Measure | Agreement |", "| --- | --- |",
              "| Belongs to one of the act types, or to none | %s |" % pct(sum(1 for a, b in pairs if typed(a) == typed(b)), n),
              "| Same act type (all events) | %s |" % pct(sum(1 for a, b in pairs if a["act_type"] == b["act_type"]), n),
              "| Where both assign a type: same reaction | %s |" % pct(sum(1 for a, b in both if a["reaction"] == b["reaction"]), len(both)),
              "| Where both assign a type: objection reported, yes or no | %s |" % pct(sum(1 for a, b in both if obj(a) == obj(b)), len(both)),
              "| Where both assign a type: an earlier caliph cited, yes or no | %s |" % pct(sum(1 for a, b in both if a["appeals_to_predecessor"] == b["appeals_to_predecessor"]), len(both)), ""]
open(os.path.join(an, "focal-agreement.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L[3:]))
