"""Tables for the four-period comparison. No AI involved.
  python -I four_period_tables.py <evidence_dir> <analysis_dir>

Reads events.csv, periods.csv and, when present, the tables of the focal re-readings. Writes
<analysis_dir>/four-periods.md. Counts are of events as coded by machine; they describe what the sources report.
"""
import sys, os, re, csv, collections
sys.stdout.reconfigure(encoding="utf-8")
ev, an = sys.argv[1], sys.argv[2]
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig"))) if os.path.exists(p) else []
E = {e["event_id"]: e for e in rd(os.path.join(ev, "events.csv"))}
P = {p["event_id"]: p for p in rd(os.path.join(an, "periods.csv"))}
PERS = ["U1", "U2", "T1", "T2"]
NAME = {"U1": "Umar 13–17", "U2": "Umar 18–23", "T1": "Uthman 24–29", "T2": "Uthman 30–35"}
LEVELS = [("A", "year stated in a report", lambda t: t == "stated"),
          ("B", "A + filed in a narrative annal", lambda t: t in ("stated", "annal")),
          ("C", "B + placed by a firm or probable cue", lambda t: t in ("stated", "annal", "cue-firm", "cue-probable")),
          ("D", "C + placed by a weak cue", lambda t: t != "none")]
CENTRE = {"Madinah", "Makkah"}
def ins(e): return {x.strip() for x in e["instruments"].split(";") if x.strip() and x.strip() != "none"}
def acted(e): return e["caliph_acted"] == "true"
def sel(level, pred=lambda e: True):
    ok = dict((k, f) for k, _, f in LEVELS)[level]
    out = collections.defaultdict(list)
    for eid, p in P.items():
        e = E[eid]
        if p["period"] in PERS and ok(p["tier"]) and pred(e): out[p["period"]].append(e)
    return out
def row(label, d, denom=None):
    cells = []
    for k in PERS:
        n = len(d.get(k, []))
        cells.append("%d" % n if not denom else "%d (%.0f%%)" % (n, 100.0 * n / max(1, len(denom.get(k, [])))))
    return "| %s | %s |" % (label, " | ".join(cells))
HEAD = "| | " + " | ".join(NAME[k] for k in PERS) + " |\n| --- | --- | --- | --- | --- |"
L = ["# Four periods: what the dated events show", "",
     "Built by `method/scripts/four_period_tables.py` on the machine-coded census. An *event* is one reported happening, whatever the number of reports. Counts say what the sources report in each period; they do not measure what happened. Dating levels: " +
     "; ".join("**%s** %s" % (k, t) for k, t, _ in LEVELS) + ". Under each level an event whose span of years crosses the cut between two periods is left out.", ""]

L += ["## 1. How many events can be placed", "", "Events in which the caliph acts.", "", HEAD]
for k, t, _ in LEVELS: L.append(row("Level %s" % k, sel(k, acted)))
tot = collections.Counter(e["caliph"] for e in E.values() if acted(e))
L += ["", "All events in which the caliph acts: Umar %d, Uthman %d. Tier counts over all events: %s." % (tot["Umar"], tot["Uthman"], ", ".join("%s %d" % kv for kv in sorted(collections.Counter(p["tier"] for p in P.values()).items()))), ""]

INSTR = ["consultation", "public address", "letter of instruction", "appointment", "appointment terms", "removal", "inspection or envoy", "complaint heard", "summons to Madinah",
         "letter of query or reprimand", "wealth recorded or audited", "confiscation or sharing of wealth", "punishment", "handling of a critic", "fiscal or legal ruling",
         "stipend or grant decision", "land grant or reserved pasture"]
for lev in ("B", "C"):
    base = sel(lev, acted)
    L += ["## 2%s. What the caliph is reported doing, level %s" % ("a" if lev == "B" else "b", lev), "", "Events in which the caliph acts; share of the period's events in brackets. An event may carry several instruments.", "", HEAD, row("All events", base)]
    for i in INSTR: L.append(row(i.capitalize(), sel(lev, lambda e, i=i: acted(e) and i in ins(e)), base))
    L.append("")

for lev in ("B", "C"):
    base = sel(lev, acted)
    L += ["## 3%s. Where the caliph's reported acts are set, level %s" % ("a" if lev == "B" else "b", lev), "", HEAD,
          row("Madinah and Makkah", sel(lev, lambda e: acted(e) and e["province"] in CENTRE), base),
          row("A named province", sel(lev, lambda e: acted(e) and e["province"] not in CENTRE and e["province"] != "general"), base),
          row("Not tied to a place", sel(lev, lambda e: acted(e) and e["province"] == "general"), base), ""]

dis = lambda e: e["theme"] == "DIS" or "handling of a critic" in ins(e)
L += ["## 4. Dissent", "", "Events in the dissent theme or coded as the handling of a critic, whether or not the caliph acts.", "", HEAD]
for k, t, _ in LEVELS: L.append(row("Level %s" % k, sel(k, dis)))
L += ["", "By year, Uthman's reign (events whose span is a single year):", "", "| Level | " + " | ".join(str(y) for y in range(24, 36)) + " |", "| --- |" + " --- |" * 12]
for k, t, f in LEVELS:
    c = collections.Counter()
    for eid, p in P.items():
        if E[eid]["caliph"] == "Uthman" and f(p["tier"]) and p["year_from"] and p["year_from"] == p["year_to"] and dis(E[eid]): c[int(p["year_from"])] += 1
    L.append("| %s | " % k + " | ".join(str(c[y]) for y in range(24, 36)) + " |")
L.append("")

L += ["## 5. Checks on the pattern", "", "Level C, events in which the caliph acts.", "", HEAD,
      row("All", sel("C", acted)),
      row("Not resting on Sayf ibn Umar alone", sel("C", lambda e: acted(e) and e["sayf_only"] != "true")),
      row("In two or more sources", sel("C", lambda e: acted(e) and int(e["n_sources"] or 0) >= 2)),
      row("Handling of a critic, not Sayf alone", sel("C", lambda e: "handling of a critic" in ins(e) and e["sayf_only"] != "true")),
      row("Handling of a critic, two or more sources", sel("C", lambda e: "handling of a critic" in ins(e) and int(e["n_sources"] or 0) >= 2)), ""]

# ---- around the handover, and the yearly profile
def window(cal, lo, hi, level, pred=lambda e: True):
    ok = dict((k, f) for k, _, f in LEVELS)[level]; out = []
    for eid, p in P.items():
        e = E[eid]
        if e["caliph"] != cal or not ok(p["tier"]) or p["year_from"] == "" or not pred(e): continue
        a, b = int(p["year_from"]), int(p["year_to"])
        if cal == "Uthman": a, b = max(a, 24), max(b, 24)
        if lo <= a and b <= hi: out.append(e)
    return out
L += ["## 5b. Around the handover", "", "Events in which the caliph acts, in the three years before Umar's death and the three years after it. Share of the window's events in brackets. The numbers are small.", ""]
for lev in ("B", "D"):
    u, t = window("Umar", 21, 23, lev, acted), window("Uthman", 24, 26, lev, acted)
    L += ["Level %s:" % lev, "", "| | Umar 21–23 | Uthman 24–26 |", "| --- | --- | --- |", "| All events | %d | %d |" % (len(u), len(t))]
    cell = lambda S, f: "%d (%.0f%%)" % (sum(1 for e in S if f(e)), 100.0 * sum(1 for e in S if f(e)) / max(1, len(S)))
    for i in ("consultation", "public address", "letter of instruction", "appointment", "removal", "complaint heard", "inspection or envoy", "summons to Madinah", "handling of a critic", "stipend or grant decision"):
        L.append("| %s | %s | %s |" % (i.capitalize(), cell(u, lambda e, i=i: i in ins(e)), cell(t, lambda e, i=i: i in ins(e))))
    L += ["| Set in Madinah or Makkah | %s | %s |" % (cell(u, lambda e: e["province"] in CENTRE), cell(t, lambda e: e["province"] in CENTRE)), ""]
L += ["## 5c. Events per year", "", "Events whose span is a single year. A = events in which the caliph acts; D = dissent events (dissent theme or handling of a critic).", "",
      "| Year AH | " + " | ".join(str(y) for y in range(13, 36)) + " |", "| --- |" + " --- |" * 23]
for lab, lev, pred in (("A, level B", "B", acted), ("A, level D", "D", acted), ("D, level B", "B", dis), ("D, level D", "D", dis)):
    ok = dict((k, f) for k, _, f in LEVELS)[lev]; c = collections.Counter()
    for eid, p in P.items():
        if ok(p["tier"]) and p["year_from"] != "" and p["year_from"] == p["year_to"] and pred(E[eid]) and E[eid]["caliph"] in ("Umar", "Uthman"): c[int(p["year_from"])] += 1
    L.append("| %s | " % lab + " | ".join(str(c[y]) for y in range(13, 36)) + " |")
L.append("")

# ---- focal tables, when present
def per_of(eid, lev="D"):
    p = P.get(eid)
    ok = dict((k, f) for k, _, f in LEVELS)[lev]
    return p["period"] if p and p["period"] in PERS and ok(p["tier"]) else ""
def crosstab(recs, key, title, by="caliph", order=("Umar", "Uthman", "both"), top=None, note=""):
    vals = collections.Counter(r[key] for r in recs)
    cols = [c for c in order if any(r[by] == c for r in recs)]
    out = [title, ""] + ([note, ""] if note else []) + ["| | " + " | ".join(cols) + " |", "| --- |" + " --- |" * len(cols)]
    tot = {c: sum(1 for r in recs if r[by] == c) for c in cols}
    out.append("| All | " + " | ".join(str(tot[c]) for c in cols) + " |")
    for v, _ in (vals.most_common(top) if top else vals.most_common()):
        out.append("| %s | " % (v or "(blank)") + " | ".join("%d (%.0f%%)" % (n, 100.0 * n / max(1, tot[c])) for c in cols for n in [sum(1 for r in recs if r[by] == c and r[key] == v)]) + " |")
    return out + [""]

C = [r for r in rd(os.path.join(an, "consultation.csv")) if r["is_consultation"] == "True"]
A = rd(os.path.join(an, "consultation-advisers.csv"))
if C:
    L += ["## 6. Consultation", "", "Events re-read in Arabic and confirmed as consultations: %d (Umar %d, Uthman %d)." % (len(C), sum(1 for r in C if r["caliph"] == "Umar"), sum(1 for r in C if r["caliph"] == "Uthman")), ""]
    for key, title in (("initiated_by", "### How the consultation begins"), ("forum", "### Forum"), ("place", "### Place"), ("topic", "### Subject"), ("outcome", "### What became of the advice")):
        L += crosstab(C, key, title)
    for r in C: r["period"] = per_of(r["event_id"]) or "undated"
    L += ["### Consultations by period (level D)", "", "| " + " | ".join(NAME[k] for k in PERS) + " | Undated or crossing a cut |", "| --- | --- | --- | --- | --- |",
          "| " + " | ".join(str(sum(1 for r in C if r["period"] == k)) for k in PERS) + " | %d |" % sum(1 for r in C if r["period"] == "undated"), ""]
    cid = {r["event_id"] for r in C}
    A = [a for a in A if a["event_id"] in cid]
    L += ["### Who is consulted", "", "One count per person per event. Share is of the caliph's consultation events that name the person.", ""]
    for cal in ("Umar", "Uthman"):
        n_ev = sum(1 for r in C if r["caliph"] == cal)
        c = collections.Counter()
        for eid, name in {(a["event_id"], a["adviser"]) for a in A if a["caliph"] == cal}: c[name] += 1
        L += ["**%s** (%d events, %d persons named):" % (cal, n_ev, len(c)), "", "| Person | Events | Share |", "| --- | --- | --- |"]
        L += ["| %s | %d | %.0f%% |" % (nm, n, 100.0 * n / max(1, n_ev)) for nm, n in c.most_common(20)] + [""]
    look = {r["person"]: r for r in rd(os.path.join(os.path.dirname(an), "method", "persons-lookup.csv"))}
    if look:
        L += ["### Kinds of adviser", "", "Each person is classed in `method/persons-lookup.csv` (a person may fall in more than one class). *Official* means that the census records the person as governor, commander or deputy in a province under that caliph at some time, not necessarily at the moment of the consultation. Cells give the consultation events that name at least one adviser of the class, and their share of the column's events. Periods are at dating level D; many consultations cannot be placed.", ""]
        groups = [("Umar", None), ("Umar", "U1"), ("Umar", "U2"), ("Uthman", None), ("Uthman", "T1"), ("Uthman", "T2")]
        hdr = ["Umar, all", "Umar 13–17", "Umar 18–23", "Uthman, all", "Uthman 24–29", "Uthman 30–35"]
        evs = {g: [r for r in C if r["caliph"] == g[0] and (g[1] is None or r["period"] == g[1])] for g in groups}
        byev = collections.defaultdict(list)
        for a_ in A: byev[a_["event_id"]].append(a_["adviser"])
        COLLECTIVE = re.compile(r"the people|the muslims|companions|emigrants|ansar|quraysh|leading men|assembly|notables|men of badr|the army|delegation", re.I)
        def classes_of(name, cal):
            lk = look.get(name, {}); out = set()
            if lk.get("council_six"): out.add("six")
            if lk.get("banu_hashim"): out.add("hashim")
            if lk.get("kin_of_" + cal.lower()): out.add("kin")
            if lk.get("official_of_" + cal.lower()): out.add("official")
            return out or {"other"}
        def has(r, cl, cal):
            if cl == "group": return bool(COLLECTIVE.search(r["groups"]))
            if cl == "open": return r["forum"] == "open assembly" or bool(COLLECTIVE.search(r["groups"]))
            if cl == "named": return bool(byev.get(r["event_id"]))
            if cl == "only_kin_or_official":
                ns = byev.get(r["event_id"]) or []
                return bool(ns) and all(classes_of(n, cal) <= {"kin", "official"} for n in ns)
            return any(cl in classes_of(n, cal) for n in byev.get(r["event_id"], []))
        L += ["| | " + " | ".join(hdr) + " |", "| --- |" + " --- |" * 6, "| Consultation events | " + " | ".join(str(len(evs[g])) for g in groups) + " |"]
        for cl, lab in (("named", "Names at least one adviser"), ("group", "Consults a body of people without names (the people, the Muslims, the Companions, the Emigrants, the Ansar)"), ("six", "One of the six of the council"),
                        ("hashim", "One of Banu Hashim"), ("kin", "A kinsman of the caliph"), ("official", "An official of the caliph"),
                        ("only_kin_or_official", "Names only kinsmen or officials"), ("other", "Someone in none of these classes")):
            L.append("| %s | " % lab + " | ".join("%d (%.0f%%)" % (n, 100.0 * n / max(1, len(evs[g]))) for g in groups for n in [sum(1 for r in evs[g] if has(r, cl, g[0]))]) + " |")
        L.append("")
        L += ["Different persons named per caliph: " + "; ".join("%s %d in %d events" % (cal, len({n for r in C if r["caliph"] == cal for n in byev.get(r["event_id"], [])}), sum(1 for r in C if r["caliph"] == cal)) for cal in ("Umar", "Uthman")) + ".", ""]

X = [r for r in rd(os.path.join(an, "comparisons.csv")) if r["is_comparison"] == "True"]
if X:
    L += ["## 7. Where the sources themselves compare the two caliphs", "", "Events re-read in Arabic and confirmed as comparisons: %d." % len(X), ""]
    for r in X: r["all"] = "All"
    L += crosstab(X, "theme", "### Subject of the comparison", by="all", order=("All",))
    L += crosstab(X, "direction", "### Direction", by="speaker_side", order=("Uthman himself", "Umar himself", "critic of Uthman", "supporter of Uthman", "later narrator", "unclear"))
    L += crosstab(X, "when_said", "### When it is said", by="all", order=("All",))
    L += crosstab([r for r in X if r["precedent_invoked"] == "True"], "precedent_used_by", "### Who uses the predecessor's practice as the standard", by="all", order=("All",))

G = [r for r in rd(os.path.join(an, "growth-decisions.csv")) if r["is_expansion_decision"] == "True"]
if G:
    L += ["## 8. Decisions on the extent of the state", "", "Events re-read in Arabic and confirmed as such decisions: %d." % len(G), ""]
    L += crosstab(G, "decision", "### The decision") + crosstab(G, "reason_type", "### The reason the text gives") + crosstab(G, "consulted", "### Advice taken on it")

S = [r for r in rd(os.path.join(an, "succession.csv")) if r["relevant"] == "True"]
if S:
    L += ["## 9. Accession and the predecessor", "", "Events re-read in Arabic and confirmed as relevant: %d." % len(S), ""]
    L += crosstab(S, "aspect", "### Aspect") + crosstab(S, "continuity_or_change", "### Continuity or change")

PA = [r for r in rd(os.path.join(an, "paired-acts.csv")) if r["act_type"] != "none of these"]
if PA:
    L += ["## 10. Acts reported of both caliphs and how they were received", "", "Events re-read in Arabic and assigned to an act type: %d." % len(PA), ""]
    L += crosstab(PA, "act_type", "### Act types")
    L += ["### Reported reaction, by act type", "", "Events with any objection reported (at the time or later) over all events of the type.", "", "| Act type | Umar | Uthman |", "| --- | --- | --- |"]
    obj = lambda r: r["reaction"] in ("objection at the time", "objection later, among the charges", "both approval and objection")
    for t, _ in collections.Counter(r["act_type"] for r in PA).most_common():
        L.append("| %s | " % t + " | ".join("%d of %d" % (sum(1 for r in PA if r["act_type"] == t and r["caliph"] == c and obj(r)), sum(1 for r in PA if r["act_type"] == t and r["caliph"] == c)) for c in ("Umar", "Uthman")) + " |")
    L.append("")
    L += crosstab(PA, "reaction", "### Reported reaction, all act types") + crosstab(PA, "appeals_to_predecessor", "### An earlier caliph's practice is cited")

open(os.path.join(an, "four-periods.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("written four-periods.md (%d lines)" % len(L))
