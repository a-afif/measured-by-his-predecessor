"""Recount of leading from the data already held (round 4, design step 2; plan task 2).

Usage:  python -I method/scripts/leading_tables.py <evidence_dir> <analysis_dir>

Reads   <evidence_dir>/events.csv, evidence-table.csv
        <analysis_dir>/consultation.csv, consultation-advisers.csv, comparisons.csv, growth-decisions.csv,
        succession.csv, paired-acts.csv, oversight-occasions.csv, oversight-checks.csv, control-checks.csv
Writes  <analysis_dir>/leading-counts.json   {table: {way: {caliph: {category: count}}}}
        <analysis_dir>/leading-counts.md     the same as tables; the hand-written reading at its head
                                             (between the two "reading" markers) is kept on a rebuild

Every count describes what the tradition tells. Nothing here is weighed by its chain.

The caliph of an event is the `caliph` field of events.csv (not the prefix of the event id).

Three ways of counting (design, section 8):
  all      every event
  no_sayf  without the events told by Sayf ibn Umar alone (events.csv, sayf_only)
  strict   an event is kept only if at least one of its reports names a transmitter, and neither that name
           nor the chain recorded for that report names Sayf ibn Umar, al-Waqidi or Abu Mikhnaf
The strict way sorts by the names recorded in the first coding. It is not a grading of any report: a report
that reached its compiler through one of the three under another name is kept, and a sound report is not
marked as sound.

An occasion of oversight is kept in a way if at least one of its events is.

The script stops if a fixed total of the census differs (FIXED below), so that a count cannot change
unnoticed when the tables are rebuilt.
"""
import collections
import csv
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
csv.field_size_limit(10 ** 9)

WAYS = ("all", "no_sayf", "strict")
WAY_LABEL = {"all": "all", "no_sayf": "no Sayf", "strict": "strict"}
CALIPHS = ("Umar", "Uthman", "both")
YEARS = {"Umar": 10.5, "Uthman": 12.0}
SMALL = 8  # fewer acts than this for either caliph: too few to compare (plan, task 4, step 6)

FIXED = {
    "events in which the caliph acts": {"Umar": 1666, "Uthman": 633, "both": 40},
    "consultations confirmed": 198,
    "comparisons confirmed": 80,
    "expansion decisions": 36,
    "accession reports": 53,
    "paired acts read": 292,
    "paired acts of the eleven kinds": 233,
    "oversight occasions": 89,
    "oversight occasions with an act": {"Umar": 53, "Uthman": 19},
    "confronting occasions (summons or penalty)": {"Umar": 20, "Uthman": 3},
    "confronting occasions with the wealth reckonings": {"Umar": 26, "Uthman": 3},
    "occasions with an act, with the wealth reckonings": {"Umar": 58, "Uthman": 19},
}

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ways import NAME3, weak_route  # noqa: E402  (the rule of the strict way; one definition for every script)

OBJECTION =("objection at the time", "both approval and objection", "objection later, among the charges")
ACTS = ("complaint against him heard", "inspector or envoy sent", "summoned to answer", "removed", "punished")

# Reckonings with an official's wealth (analysis/control-checks.csv, kind "wealth of a named official") that are
# not already inside an occasion with a summons or a penalty. Events that tell one happening are joined.
RECKONINGS = {
    "Amr ibn al-As: property shared by Ibn Maslamah": ["EV-UMA-OFF-Egypt-01-E03"],
    "Khalid ibn al-Walid: house searched": ["EV-UMA-OFF-genera-01-E89"],
    "Abu Musa al-Ash'ari: sealed chest kept back": ["EV-UMA-OFF-Persia-01-E12"],
    "officials named in a poet's verses: half their wealth taken": ["EV-UMA-OFF-genera-01-E11", "EV-UMA-OFF-Basra-01-E02", "EV-UMA-OFF-genera-02-E30"],
    "Utbah ibn Abi Sufyan: trading gain taken": ["EV-UMA-OFF-genera-02-E62"],
    "Mujashi' ibn Mas'ud: winnings taken": ["EV-UMA-OFF-Basra-01-E33"],
}


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def split(s):
    return [x.strip() for x in re.split(r"[;|]", s) if x.strip()]


def way_of(event):
    """The ways of counting in which an event survives."""
    ways = {"all"}
    if event["sayf_only"] != "true":
        ways.add("no_sayf")
        if any(not weak_route(REPORTS[i]) for i in re.split(r"[;|, ]+", event["row_ids"]) if i):
            ways.add("strict")
    return ways


def tally(records, cats):
    """records: (ways, caliph, record); cats(record) -> category names. -> {way: {caliph: {category: n}}}"""
    out = {w: {c: collections.Counter() for c in CALIPHS + ("total",)} for w in WAYS}
    for ways, cal, rec in records:
        for cat in cats(rec):
            for w in ways:
                out[w][cal][cat] += 1
                out[w]["total"][cat] += 1
    return out


def by_event(rows):
    return [(WAY[r["event_id"]], EV[r["event_id"]]["caliph"], r) for r in rows]


def stop(msg):
    sys.exit("FIXED TOTAL DIFFERS: " + msg)


def check(name, got):
    want = FIXED[name]
    if isinstance(want, dict):
        got = {k: got.get(k, 0) for k in want}
    if got != want:
        stop("%s: expected %s, found %s" % (name, want, got))


# ------------------------------------------------------------------ inputs
ev_dir, an_dir = sys.argv[1], sys.argv[2]
A = lambda name: os.path.join(an_dir, name)
EVENTS = read(os.path.join(ev_dir, "events.csv"))
EV = {e["event_id"]: e for e in EVENTS}
REPORTS = {r["id"]: r for r in read(os.path.join(ev_dir, "evidence-table.csv"))}
WAY = {e["event_id"]: way_of(e) for e in EVENTS}

T = {}

# ------------------------------------------------------------------ 1. the record
T["record"] = tally([(WAY[e["event_id"]], e["caliph"], e) for e in EVENTS],
                    lambda e: ["events"] + (["caliph acts"] if e["caliph_acted"] == "true" else []))
check("events in which the caliph acts", {c: T["record"]["all"][c]["caliph acts"] for c in CALIPHS})
ACTED = [e for e in EVENTS if e["caliph_acted"] == "true"]

# ------------------------------------------------------------------ 2. instruments (events in which the caliph acts)
T["instruments"] = tally([(WAY[e["event_id"]], e["caliph"], e) for e in ACTED],
                         lambda e: ["_n"] + sorted({x for x in split(e["instruments"]) if x != "none"}))

# ------------------------------------------------------------------ 3. consultation
CONS = [r for r in read(A("consultation.csv")) if r["is_consultation"] == "True"]
check("consultations confirmed", len(CONS))
for field, name in (("initiated_by", "consultation_initiated"), ("forum", "consultation_forum"),
                    ("topic", "consultation_topic"), ("outcome", "consultation_outcome")):
    T[name] = tally(by_event(CONS), lambda r, f=field: ["_n", r[f]])
T["consultation_decided"] = tally(by_event([r for r in CONS if r["outcome"] != "no decision reported"]),
                                  lambda r: ["_n", r["outcome"]])
ADV = [r for r in read(A("consultation-advisers.csv")) if r["event_id"] in {c["event_id"] for c in CONS}]
T["consultation_advisers"] = tally(by_event(ADV), lambda r: ["adviser named", "how: " + r["how"], "advice taken: " + r["taken"]])
PERSONS = {w: {c: set() for c in CALIPHS + ("total",)} for w in WAYS}
MENTIONS = {w: {c: collections.Counter() for c in CALIPHS} for w in WAYS}
for ways, cal, r in by_event(ADV):
    for w in ways:
        PERSONS[w][cal].add(r["adviser"])
        PERSONS[w]["total"].add(r["adviser"])
        MENTIONS[w][cal][r["adviser"]] += 1
for w in WAYS:
    for c in CALIPHS + ("total",):
        T["consultation_advisers"][w][c]["persons named"] = len(PERSONS[w][c])

# ------------------------------------------------------------------ 4. paired acts
PAIRED_ALL = read(A("paired-acts.csv"))
check("paired acts read", len(PAIRED_ALL))
PAIRED = [r for r in PAIRED_ALL if r["act_type"] != "none of these"]
check("paired acts of the eleven kinds", len(PAIRED))
if any(not r["reaction"].strip() for r in PAIRED):
    stop("a paired act of the eleven kinds has no reaction coded")
objected = lambda r: r["reaction"] in OBJECTION
T["paired_reaction"] = tally(by_event(PAIRED), lambda r: ["_n", r["reaction"]] + (["objection reported"] if objected(r) else []))
T["paired_precedent"] = tally(by_event(PAIRED), lambda r: ["_n"] + (["an earlier caliph's practice invoked"] if r["appeals_to_predecessor"] == "True" else []))
T["paired_result"] = tally(by_event(PAIRED), lambda r: ["_n", r["result"]])
T["paired_by_type"] = tally(by_event(PAIRED), lambda r: [r["act_type"] + " | acts"] + ([r["act_type"] + " | objection reported"] if objected(r) else []))
TYPES = sorted({r["act_type"] for r in PAIRED}, key=lambda t: (-T["paired_by_type"]["all"]["total"][t + " | acts"], t))

# ------------------------------------------------------------------ 5. explicit comparisons of the two caliphs
COMP = [r for r in read(A("comparisons.csv")) if r["is_comparison"] == "True"]
check("comparisons confirmed", len(COMP))
for field, name in (("theme", "comparisons_theme"), ("direction", "comparisons_direction"),
                    ("speaker_side", "comparisons_speaker"), ("when_said", "comparisons_when")):
    T[name] = tally(by_event(COMP), lambda r, f=field: ["_n", r[f]])
T["comparisons_precedent"] = tally(by_event(COMP), lambda r: ["_n"] + (["precedent invoked", "invoked by: " + r["precedent_used_by"]] if r["precedent_invoked"] == "True" else []))

# ------------------------------------------------------------------ 6. decisions on expansion
GROW = [r for r in read(A("growth-decisions.csv")) if r["is_expansion_decision"] == "True"]
check("expansion decisions", len(GROW))
GROUP = {"refuses": "refuses or halts", "orders a halt or withdrawal": "refuses or halts", "authorises": "permits",
         "authorises with conditions": "permits", "orders the advance himself": "orders the advance himself"}
T["expansion_decision"] = tally(by_event(GROW), lambda r: ["_n", r["decision"], "group: " + GROUP[r["decision"]]])
T["expansion_reason"] = tally(by_event(GROW), lambda r: ["_n", r["reason_type"]] + (["consulted"] if r["consulted"] == "True" else []))

# ------------------------------------------------------------------ 7. the accession
SUCC = [r for r in read(A("succession.csv")) if r["relevant"] == "True"]
check("accession reports", len(SUCC))
T["accession_aspect"] = tally(by_event(SUCC), lambda r: ["_n", r["aspect"]])
T["accession_continuity"] = tally(by_event(SUCC), lambda r: ["_n", r["continuity_or_change"]])

# ------------------------------------------------------------------ 8. oversight of officials (occasions)
OCC = read(A("oversight-occasions.csv"))
check("oversight occasions", len(OCC))
CHECKS = read(A("oversight-checks.csv"))
KIND = {r["event_id"]: r["kind"] for r in read(A("control-checks.csv"))}
first_acts = collections.defaultdict(set)   # the acts without the four recodings made after a review
used_acts = collections.defaultdict(set)
for r in CHECKS:
    if r["occasion_key"]:
        used_acts[r["occasion_key"]] |= set(split(r["acts"]))
        first_acts[r["occasion_key"]] |= set(split(r["reader_acts"] if r["override"].startswith("after review") else r["acts"]))
RECODED = sorted(r["event_id"] for r in CHECKS if r["override"].startswith("after review"))
if len(RECODED) != 4:
    stop("recodings marked 'after review': expected 4, found %d" % len(RECODED))
for o in OCC:
    if set(split(o["acts"])) != used_acts[o["occasion"]]:
        stop("occasion %s: its acts differ between oversight-occasions.csv and oversight-checks.csv" % o["occasion"])
for name, ids in RECKONINGS.items():
    for i in ids:
        if KIND.get(i) != "wealth of a named official":
            stop("reckoning %s: event %s is not coded as a reckoning of wealth" % (name, i))


def occ_ways(ids):
    ways = set()
    for i in ids:
        ways |= WAY[i]
    return ways


def oversight(acts_of):
    confronting = lambda acts: "summoned to answer" in acts or "punished" in acts
    recs, in_act, in_conf = [], set(), set()
    for o in OCC:
        acts = acts_of(o)
        cats = ["_occasions", "class: " + o["class"]]
        if acts:
            cats += ["_n", "_n with reckonings"] + sorted(acts)
            in_act |= set(split(o["events"]))
            if o["kin_of_uthman"] == "yes":
                cats.append("the official is a kinsman of Uthman")
        if confronting(acts):
            cats += ["confronting: summons or penalty", "confronting, with the wealth reckonings"]
            in_conf |= set(split(o["events"]))
        recs.append((occ_ways(split(o["events"])), o["caliph"], cats))
    for name, ids in RECKONINGS.items():
        if in_conf & set(ids):
            stop("reckoning %s is already inside a confronting occasion" % name)
        cats = ["reckoning with an official's wealth", "confronting, with the wealth reckonings"]
        if not in_act & set(ids):
            cats.append("_n with reckonings")
        recs.append((occ_ways(ids), "Umar", cats))
    return tally(recs, lambda cats: cats)


T["oversight"] = oversight(lambda o: set(split(o["acts"])))
T["oversight_first_reading"] = oversight(lambda o: first_acts[o["occasion"]])
O = T["oversight"]["all"]
check("oversight occasions with an act", {c: O[c]["_n"] for c in CALIPHS})
check("confronting occasions (summons or penalty)", {c: O[c]["confronting: summons or penalty"] for c in CALIPHS})
check("confronting occasions with the wealth reckonings", {c: O[c]["confronting, with the wealth reckonings"] for c in CALIPHS})
check("occasions with an act, with the wealth reckonings", {c: O[c]["_n with reckonings"] for c in CALIPHS})
print("all fixed totals hold")

# ------------------------------------------------------------------ output: json
n_chain = sum(1 for e in EVENTS if e["sayf_only"] != "true" and "strict" not in WAY[e["event_id"]]
              and e["no_chain_only"] != "true" and not all(NAME3.search(t) for t in split(e["transmitters"])))
meta = {
    "what": "counts of what the tradition tells about leading; not weighed by chains",
    "ways": {"all": "every event", "no_sayf": "without events told by Sayf ibn Umar alone",
             "strict": "kept only if one report names a transmitter and neither that name nor its recorded chain names Sayf ibn Umar, al-Waqidi or Abu Mikhnaf"},
    "caliph": "the caliph field of events.csv; 'total' adds Umar, Uthman and both",
    "years_of_rule": YEARS, "fixed_totals": FIXED,
    "events_set_aside_in_strict_by_the_chain_text_only": n_chain,
    "recodings_after_review": RECODED,
}
out = {"_meta": meta}
for name, tab in T.items():
    out[name] = {w: {c: dict(sorted(tab[w][c].items())) for c in CALIPHS + ("total",)} for w in WAYS}
with open(A("leading-counts.json"), "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

# ------------------------------------------------------------------ output: markdown
START, END = "<!-- reading:start -->", "<!-- reading:end -->"
md_path = A("leading-counts.md")
reading = "_To be written after the run._"
if os.path.exists(md_path):
    old = open(md_path, encoding="utf-8").read()
    if START in old and END in old:
        reading = old.split(START, 1)[1].split(END, 1)[0].strip()


def cell(n, base):
    if base is None:
        return str(n)
    return "%d (%d%%)" % (n, int(100.0 * n / base + 0.5)) if base else "0"


def table(name, cats, base="_n", base_label="Base", both=True, labels=None):
    """One row per category; Umar and Uthman in the three ways; 'both' in full only."""
    tab = T[name]
    head = ["", "Umar: all", "no Sayf", "strict", "Uthman: all", "no Sayf", "strict"] + (["both: all"] if both else [])
    lines = ["| " + " | ".join(head) + " |", "|---|" + "---:|" * (len(head) - 1)]
    cols = [(c, w) for c in ("Umar", "Uthman") for w in WAYS] + ([("both", "all")] if both else [])
    if base:
        lines.append("| *%s* | " % base_label + " | ".join(str(tab[w][c][base]) for c, w in cols) + " |")
    for cat in cats:
        lab = (labels or {}).get(cat, cat)
        lines.append("| %s | " % lab + " | ".join(cell(tab[w][c][cat], tab[w][c][base] if base else None) for c, w in cols) + " |")
    return "\n".join(lines)


def total_table(name, cats, base="_n", base_label="Base"):
    """For tables where the caliph of the event is not the point: the total in the three ways."""
    tab = T[name]
    lines = ["| | all | no Sayf | strict |", "|---|---:|---:|---:|"]
    lines.append("| *%s* | " % base_label + " | ".join(str(tab[w]["total"][base]) for w in WAYS) + " |")
    for cat in cats:
        lines.append("| %s | " % cat + " | ".join(cell(tab[w]["total"][cat], tab[w]["total"][base]) for w in WAYS) + " |")
    return "\n".join(lines)


def ordered(name, skip=()):
    tot = T[name]["all"]["total"]
    return [c for c, _ in sorted(tot.items(), key=lambda kv: (-kv[1], kv[0])) if not c.startswith("_") and c not in skip and c.strip()]


def per_year(label, getter):
    cells = []
    for c in ("Umar", "Uthman"):
        for w in WAYS:
            cells.append("%.1f" % (getter(w, c) / YEARS[c]))
    return "| %s | " % label + " | ".join(cells) + " |"


def type_table():
    head = ["Kind of act", "Umar: all", "no Sayf", "strict", "Uthman: all", "no Sayf", "strict", "Enough to compare (all)"]
    lines = ["| " + " | ".join(head) + " |", "|---|" + "---:|" * 6 + "---|"]
    tab = T["paired_by_type"]
    for t in TYPES:
        cells = []
        for c in ("Umar", "Uthman"):
            for w in WAYS:
                cells.append("%d of %d" % (tab[w][c][t + " | objection reported"], tab[w][c][t + " | acts"]))
        ok = min(tab["all"][c][t + " | acts"] for c in ("Umar", "Uthman")) >= SMALL
        lines.append("| %s | " % t + " | ".join(cells) + " | %s |" % ("yes" if ok else "too few"))
    like = [t for t in TYPES if min(tab["all"][c][t + " | acts"] for c in ("Umar", "Uthman")) >= SMALL]
    cells = []
    for c in ("Umar", "Uthman"):
        for w in WAYS:
            a = sum(tab[w][c][t + " | acts"] for t in like)
            o = sum(tab[w][c][t + " | objection reported"] for t in like)
            cells.append("%d of %d (%d%%)" % (o, a, int(100.0 * o / a + 0.5)) if a else "0 of 0")
    lines.append("| **The kinds with enough for both, together** | " + " | ".join(cells) + " | |")
    return "\n".join(lines), like


def advisers_list(cal, k=10):
    rows = []
    for name, n in MENTIONS["all"][cal].most_common(k):
        rows.append("%s %d (%d; %d)" % (name, n, MENTIONS["no_sayf"][cal][name], MENTIONS["strict"][cal][name]))
    return "; ".join(rows)


R = T["record"]
type_md, LIKE = type_table()
parts = []
P = parts.append
P("# Leading under Umar and Uthman: the recount of what is told")
P("")
P("Built by `python -I method/scripts/leading_tables.py evidence analysis` from the census and its Arabic re-readings. "
  "Do not edit the tables by hand: run the script. The numbers are also in `analysis/leading-counts.json`.")
P("")
P("**Every number here counts what the tradition tells. None is weighed by its chain, and none is a finding about how the two caliphs governed until the established layer (design step 3) is set beside it.**")
P("")
P("## Reading of the output (written by hand; kept when the tables are rebuilt)")
P("")
P(START)
P(reading)
P(END)
P("")
P("## How to read the tables")
P("")
P("- **The caliph** of an event is the `caliph` field of the census. Events of both caliphs are a third group and are not added to either.")
P("- **Three ways of counting.** *All*: every event. *No Sayf*: without the events told by Sayf ibn Umar alone. "
  "*Strict*: an event is kept only if at least one of its reports names a transmitter, and neither that name nor the chain recorded "
  "for the report names Sayf ibn Umar, al-Waqidi or Abu Mikhnaf. The strict way is a sort by names, not a grading: "
  "it cannot tell a sound report from a weak one, and a report that passed through one of the three under another name is kept. "
  "In %d events the chain text alone, not the transmitter's name, set the event aside." % n_chain)
P("- **Shares** are of the base in the first row of each table, in the same way of counting.")
P("- **Years of rule** for the rates: Umar %.1f, Uthman %.1f." % (YEARS["Umar"], YEARS["Uthman"]))
P("")
P("## 1. The record")
P("")
P(table("record", ["events", "caliph acts"], base=None, labels={"events": "Events", "caliph acts": "Events in which the caliph acts"}))
P("")
P("Per year of rule:")
P("")
P("| | Umar: all | no Sayf | strict | Uthman: all | no Sayf | strict |")
P("|---|---:|---:|---:|---:|---:|---:|")
P(per_year("Events in which the caliph acts", lambda w, c: R[w][c]["caliph acts"]))
P(per_year("Consultations", lambda w, c: T["consultation_outcome"][w][c]["_n"]))
P(per_year("Acts of the eleven kinds", lambda w, c: T["paired_reaction"][w][c]["_n"]))
P(per_year("of them with an objection reported", lambda w, c: T["paired_reaction"][w][c]["objection reported"]))
P(per_year("Occasions of oversight with an act", lambda w, c: T["oversight"][w][c]["_n"]))
P(per_year("Confronting occasions, with the wealth reckonings", lambda w, c: T["oversight"][w][c]["confronting, with the wealth reckonings"]))
P("")
P("## 2. What the caliph is shown doing (events in which he acts)")
P("")
P("An event can carry more than one kind of act.")
P("")
P(table("instruments", ordered("instruments"), base_label="Events in which the caliph acts"))
P("")
P("## 3. Consultation (events re-read in Arabic and confirmed)")
P("")
P("### 3.1 Who opens it")
P("")
P(table("consultation_initiated", ordered("consultation_initiated"), base_label="Consultations"))
P("")
P("### 3.2 What the caliph does with the advice")
P("")
P(table("consultation_outcome", ordered("consultation_outcome"), base_label="Consultations"))
P("")
P("Only where a decision is reported:")
P("")
P(table("consultation_decided", ordered("consultation_decided"), base_label="Consultations with a decision reported"))
P("")
P("### 3.3 Where")
P("")
P(table("consultation_forum", ordered("consultation_forum"), base_label="Consultations"))
P("")
P("### 3.4 About what")
P("")
P(table("consultation_topic", ordered("consultation_topic"), base_label="Consultations"))
P("")
P("### 3.5 Who is named as giving advice")
P("")
P(table("consultation_advisers", ["persons named", "adviser named"] + [c for c in ordered("consultation_advisers") if c.startswith(("how:", "advice taken:"))],
        base=None, labels={"persons named": "Different persons named", "adviser named": "Times a person is named"}))
P("")
P("Most often named, all (no Sayf; strict):")
P("")
P("- Umar: " + advisers_list("Umar") + ".")
P("- Uthman: " + advisers_list("Uthman") + ".")
P("")
P("## 4. Acts of the same kind under both caliphs, and whether an objection is reported")
P("")
P("The eleven kinds of act read in pairs (module P). An act counts as objected to when the report has an objection at the time, "
  "both approval and objection, or an objection made later among the charges.")
P("")
P("### 4.1 Kind by kind (objections of acts)")
P("")
P(type_md)
P("")
P("A kind is compared only where each caliph has at least %d acts in the full count. Kinds with enough for both: %s." % (SMALL, "; ".join(LIKE)))
P("")
P("### 4.2 All eleven kinds together")
P("")
P(table("paired_reaction", ["objection reported"] + [c for c in ordered("paired_reaction") if c != "objection reported"], base_label="Acts of the eleven kinds", both=False))
P("")
P(table("paired_precedent", ordered("paired_precedent"), base_label="Acts of the eleven kinds", both=False))
P("")
P(table("paired_result", ordered("paired_result"), base_label="Acts of the eleven kinds", both=False))
P("")
P("## 5. Explicit comparisons of the two caliphs")
P("")
P("These are sayings that set the two side by side, whoever's event they stand in, so the total is shown.")
P("")
P("### 5.1 About what")
P("")
P(total_table("comparisons_theme", ordered("comparisons_theme"), base_label="Comparisons"))
P("")
P("### 5.2 Which way they lean")
P("")
P(total_table("comparisons_direction", ordered("comparisons_direction"), base_label="Comparisons"))
P("")
P("### 5.3 Who speaks, and when")
P("")
P(total_table("comparisons_speaker", ordered("comparisons_speaker"), base_label="Comparisons"))
P("")
P(total_table("comparisons_when", ordered("comparisons_when"), base_label="Comparisons"))
P("")
P("### 5.4 Whether a predecessor's practice is invoked, and by whom")
P("")
P(total_table("comparisons_precedent", ordered("comparisons_precedent"), base_label="Comparisons"))
P("")
P("## 6. Decisions on expansion")
P("")
P(table("expansion_decision", [c for c in ordered("expansion_decision") if c.startswith("group:")] + [c for c in ordered("expansion_decision") if not c.startswith("group:")],
        base_label="Decisions", both=False))
P("")
P(table("expansion_reason", ["consulted"] + [c for c in ordered("expansion_reason") if c != "consulted"], base_label="Decisions", both=False))
P("")
P("## 7. The accession")
P("")
P(table("accession_aspect", ordered("accession_aspect"), base_label="Reports that bear on the accession"))
P("")
P(table("accession_continuity", ordered("accession_continuity"), base_label="Reports that bear on the accession"))
P("")
P("## 8. Oversight of officials, as one sign of manner (occasions, not events)")
P("")
P("All three classes of occasion are counted for both caliphs: an official named, an official not named, and the governors dealt with as a body. "
  "A confronting occasion shows a summons to answer or a penalty; the reckonings with an official's wealth are added in the last rows. "
  "Shares are of the occasions with an act of oversight.")
P("")
OV = ["complaint against him heard", "inspector or envoy sent", "summoned to answer", "removed", "punished",
      "confronting: summons or penalty", "the official is a kinsman of Uthman"]
OVX = ["reckoning with an official's wealth", "confronting, with the wealth reckonings", "_n with reckonings",
       "_occasions", "class: named", "class: unnamed", "class: collective"]
LAB = {"_n with reckonings": "Occasions with an act, with the reckonings", "_occasions": "All occasions listed", "confronting: summons or penalty": "**Confronting: summons or penalty**",
       "confronting, with the wealth reckonings": "**Confronting, with the wealth reckonings**"}
P("### 8.1 As coded")
P("")
P(table("oversight", OV, base_label="Occasions with an act of oversight", both=False, labels=LAB))
P("")
P(table("oversight", OVX, base=None, both=False, labels=LAB))
P("")
P("### 8.2 Without the four recodings made after a review had seen the counts")
P("")
P("Events recoded: " + ", ".join("`%s`" % x for x in RECODED) + ". Here each keeps the reader's first record.")
P("")
P(table("oversight_first_reading", OV, base_label="Occasions with an act of oversight", both=False, labels=LAB))
P("")
P(table("oversight_first_reading", OVX[:3], base=None, both=False, labels=LAB))
P("")
with open(md_path, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(parts))
print("written:", A("leading-counts.json"), "and", md_path)
for name in FIXED:
    print("  ", name, FIXED[name])
