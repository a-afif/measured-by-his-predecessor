# -*- coding: utf-8 -*-
"""The events outside the selection, for both caliphs: check the decisions and tally them
(16 Dec 2026; exploratory).

Two nets, each with its rule frozen before its events were read in Arabic:

  1. The candidates (an instrument of oversight or a penalty): method/oversight-recall-umar-rule.md
       analysis/unasked/recall-umar-decisions.csv           82 events
       analysis/unasked/recall-uthman-decisions.csv         18 events, read again under the same questions
  2. The wider net (coded only as a letter of instruction): method/oversight-recall-wider-rule.md
       analysis/unasked/recall-uthman-wider-decisions.csv   40 events, all of them
       analysis/unasked/recall-umar-wider-decisions.csv     60 events, a random sample of 252 (seed 20261216)
       analysis/unasked/recall-umar-wider-sample.csv        the sample as drawn
  3. The rest of Umar's wider net, read after the sample: method/oversight-recall-wider-amendment-1.md
       analysis/unasked/recall-umar-wider-rest-decisions.csv   192 events, the ones the seed did not draw
       analysis/unasked/recall-umar-wider-doubt-units.csv      the units of the sample's three doubtful events

The selected cases and their units: analysis/unasked/decisions.csv and units.csv (the earlier reading).

Usage: python -I -X utf8 method/scripts/oversight_recall_umar.py <root>
Writes analysis/unasked/recall-umar-results.md and recall-umar-results.json, and prints the first.
It stops if a rule has changed since it was frozen, if a decisions file does not cover exactly the events its net
gives (for the sample: the events the seed draws), or if an Arabic quotation is not found word for word in the
census passage of its row.
"""
import collections
import hashlib
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oversight_recall as R                          # noqa: E402
import oversight_recall_wider as W                    # noqa: E402
import response_common as rc                          # noqa: E402
from ways import ways as ways_of                      # noqa: E402
from paperE_oversight_units import binom_le, fmt_p, read, EVENTS, official_cases   # noqa: E402
from response_tables import occasions_of, fisher      # noqa: E402
from paperC_stats import newcombe                     # noqa: E402

TELLING = "a telling of a case found outside"
DECISIONS = ("not a case", "already in the reading", "new case", "borderline", "new case with a named teller", TELLING)
ORDER_D = ["accepts and changes", "explains or persuades", "lets pass or pardons", "declines", "rebukes",
           "penalises or exiles", "removes from office", "no response reported"]
SIDE = {"accepts and changes": "gentler", "explains or persuades": "gentler", "lets pass or pardons": "gentler",
        "declines": "neither", "rebukes": "firmer", "penalises or exiles": "firmer", "removes from office": "firmer",
        "no response reported": "neither"}
FILES = (("Umar", "recall-umar-decisions.csv"), ("Uthman", "recall-uthman-decisions.csv"))
WIDER_FILES = (("Umar", "recall-umar-wider-decisions.csv"), ("Uthman", "recall-uthman-wider-decisions.csv"))
SEED, SAMPLE, THRESHOLD = 20261216, 60, 3

TITLE = {
    "NU1": "the alms of his district sent on to Madinah",
    "NU2": "a force sent by sea",
    "NU3": "food promised by sea in the year of the famine: his letter of excuse",
    "NU4": "the slow land tax of Egypt",
    "BU1": "a worn-out man left behind on the march",
    "BU2": "an error of language in the governor's letter",
    "BU3": "the wealth he brought from Yemen",
    "TU1": "a verse against him and two of those close to him",
    "TU2": "al-Muthanna's letter against him",
    "TU3": "the spoils taken from Zuhrah",
    "NT1": "he comes ahead of the troops Uthman had asked for",
    "BT1": "entering the pilgrim state in Khurasan",
    "TT1": "a covenant he was told to keep secret",
    "NUW1": "a seat on a height that people reach only with hardship",
    "BW1": "the gifts he gave in Madinah",
    "BW2": "his request for leave to punish Ammar",
    "BW3": "pressing the raids beyond al-Bab",
}
HOW = {"1": "seen or asked by the caliph himself", "2": "reached him, no one named",
       "3": "someone named told him", "4": "not said"}
REST_FILE = "recall-umar-wider-rest-decisions.csv"
DOUBT_UNITS = "recall-umar-wider-doubt-units.csv"
# The doubtful events of Umar's wider net (amendment 1). They are in no count of cases; they are counted only in
# the line that takes the borderline and the doubtful on both sides.
DOUBT_TITLE = {
    "DUW1": "grown captives brought to Madinah against what he had said",
    "DUW2": "the army settled with water between it and the caliph",
    "DUW3": "the people settled in scattered places",
    "DUW4": "forces sent on into the lands held by the Roman king",
    "DUW5": "the withdrawal from Homs to Damascus",
    "DUW6": "the Qur'an taught in the dialect of Hudhayl",
    "DUW7": "he brings the news himself and does not send it",
    "DUW8": "captives taken from villages under covenant",
    "DUW9": "the curtains of his wife's house",
    "DUW10": "the fast broken on a new moon seen late in the day",
    "DUW11": "months at his post without a raid; another man is sent over it",
}


def norm(s):
    return u" ".join(s.split())


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def frozen_hash(root, name):
    """The hash a rule was frozen with; stop if the rule has changed since."""
    rule = os.path.join(root, "method", name + ".md")
    frozen = open(os.path.join(root, "method", name + ".frozen"), encoding="utf-8").read().split()[0]
    if sha(rule) != frozen:
        sys.exit("%s has changed since it was frozen: %s, frozen %s" % (name, sha(rule), frozen))
    return frozen


def cp_interval(k, n, level=0.95):
    """Clopper-Pearson interval for a share, by bisection on the binomial tail."""
    a = (1.0 - level) / 2.0

    def solve(f):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2.0
            if f(mid):
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2.0
    low = 0.0 if k == 0 else solve(lambda p: 1.0 - binom_le(k - 1, n, p) < a)
    high = 1.0 if k == n else solve(lambda p: binom_le(k, n, p) > a)
    return low, high


def load_side(root, caliph, fname, cands, rows, offs, found=()):
    """Check one caliph's decisions against the census and return them with the cases they hold.

    cands: the events the net gives, by id. found: the ids of cases found by an earlier reading, which a line
    may be a telling of.
    """
    un = os.path.join(root, "analysis", "unasked")
    dec = read(os.path.join(un, fname))
    ids = [d["event_id"] for d in dec]
    if len(ids) != len(set(ids)) or set(ids) != set(cands):
        sys.exit("%s, %s: the decisions do not cover exactly the events: missing %s, extra %s"
                 % (caliph, fname, sorted(set(cands) - set(ids)), sorted(set(ids) - set(cands))))
    cases = collections.OrderedDict()
    for d in dec:
        if d["decision"] not in DECISIONS:
            sys.exit("%s: unknown decision %r" % (d["event_id"], d["decision"]))
        e = cands[d["event_id"]]
        if d["words"]:                       # any quotation given is checked, whatever the decision
            if d["row"] not in R.split(e["row_ids"]):
                sys.exit("%s: row %s is not a row of the event" % (d["event_id"], d["row"]))
            text = norm(rc.arabic(os.path.join(root, "evidence"), rows[d["row"]]))
            if norm(d["words"]) not in text:
                sys.exit("%s: the quotation is not found word for word in row %s" % (d["event_id"], d["row"]))
        if d["decision"] == "already in the reading":
            if d["in_reading"] not in offs or offs[d["in_reading"]]["caliph"] != caliph:
                sys.exit("%s: %r is not a case of %s's official row" % (d["event_id"], d["in_reading"], caliph))
            continue
        if d["decision"] == "not a case":
            if not d["kind"]:
                sys.exit("%s: a line that is not a case needs its kind" % d["event_id"])
            continue
        if d["decision"] == TELLING:
            if d["case_id"] not in found or not d["words"]:
                sys.exit("%s: %r is not a case found by the earlier reading of %s's side, or no words are given"
                         % (d["event_id"], d["case_id"], caliph))
            continue
        if not d["words"]:
            sys.exit("%s: a case needs its Arabic words" % d["event_id"])
        if d["answer"] not in HOW or d["response"] not in SIDE or SIDE[d["response"]] != d["side"]:
            sys.exit("%s: answer, response or side is not well formed" % d["event_id"])
        if (d["decision"] == "new case with a named teller") != (d["answer"] == "3"):
            sys.exit("%s: a named teller is answer 3 and nothing else is" % d["event_id"])
        c = cases.setdefault(d["case_id"], {"id": d["case_id"], "kind": d["decision"], "official": d["official"],
                                            "answer": d["answer"], "lines": [], "report": d["report_unit"],
                                            "story": d["story_unit"], "official_unit": d["official_unit"]})
        for k, v in (("kind", d["decision"]), ("official", d["official"]), ("answer", d["answer"]),
                     ("report", d["report_unit"]), ("story", d["story_unit"]), ("official_unit", d["official_unit"])):
            if c[k] != v:
                sys.exit("case %s: its lines differ in %s" % (d["case_id"], k))
        c["lines"].append(d)
    for cid, c in cases.items():
        if cid not in TITLE:
            sys.exit("case %s has no title" % cid)
        c["response"] = max((x["response"] for x in c["lines"]), key=ORDER_D.index)   # the later in list D
        c["side"] = SIDE[c["response"]]
        c["rows"] = [x["row"] for x in c["lines"]]
        w = ways_of([rows[r] for r in c["rows"]])
        c["strict"], c["no_sayf"] = "strict" in w, "no_sayf" in w
    by_dec = collections.Counter(d["decision"] for d in dec)
    return {
        "caliph": caliph, "dec": dec, "cases": cases, "by_dec": by_dec,
        "new": [c for c in cases.values() if c["kind"] == "new case"],
        "border": [c for c in cases.values() if c["kind"] == "borderline"],
        "teller": [c for c in cases.values() if c["kind"] == "new case with a named teller"],
        "already": sorted({d["in_reading"] for d in dec if d["decision"] == "already in the reading"}),
        "tellings": [d for d in dec if d["decision"] == TELLING],
        "kinds": collections.Counter(d["kind"] for d in dec if d["decision"] == "not a case"),
        "doubt": [d for d in dec if d["decision"] == "not a case" and d["doubt"] == "yes"],
        "checks": [d for d in dec if d["kind"] == "a check that found nothing amiss"],
    }


def doubtful_cases(root, sample_side, rest_side, rows, events):
    """The doubtful events of Umar's wider net as units (amendment 1).

    The lines of the rest carry their fields; the three of the sample take them from the file the amendment names.
    Lines with one id are one matter told in more than one event: they must agree in their units, and they count
    once in every unit.
    """
    un = os.path.join(root, "analysis", "unasked")
    supplied = {r["event_id"]: r for r in read(os.path.join(un, DOUBT_UNITS))}
    if set(supplied) != {d["event_id"] for d in sample_side["doubt"]}:
        sys.exit("%s does not cover exactly the doubtful events of the sample" % DOUBT_UNITS)
    lines = []
    for d in sample_side["doubt"]:
        s = supplied[d["event_id"]]
        if s["row"] != d["row"] or norm(s["words"]) != norm(d["words"]):
            sys.exit("%s: %s does not repeat the row and the words of the sample's line" % (d["event_id"], DOUBT_UNITS))
        lines.append(dict(s, kind=d["kind"], where="sample"))
    for d in rest_side["doubt"]:
        lines.append(dict({k: d[k] for k in ("case_id", "event_id", "official", "answer", "row", "words", "response",
                                             "side", "report_unit", "story_unit", "official_unit", "kind", "note")},
                          where="rest"))
    cases = collections.OrderedDict()
    for x in lines:
        if not re.match(r"DUW\d+$", x["case_id"]) or x["case_id"] not in DOUBT_TITLE:
            sys.exit("%s: a doubtful event needs an id DUW<n> that has a title, not %r" % (x["event_id"], x["case_id"]))
        if not x["words"] or x["answer"] not in HOW or x["response"] not in SIDE or SIDE[x["response"]] != x["side"]:
            sys.exit("%s: words, answer, response or side of the doubtful event is not well formed" % x["event_id"])
        if x["answer"] == "3":
            sys.exit("%s: by the amendment a doubt with a named teller is a case with a named teller" % x["event_id"])
        if not (x["report_unit"] and x["story_unit"] and x["official_unit"]):
            sys.exit("%s: a doubtful event needs its report, story and official units" % x["event_id"])
        if x["row"] not in R.split(events[x["event_id"]]["row_ids"]):
            sys.exit("%s: row %s is not a row of the event" % (x["event_id"], x["row"]))
        if norm(x["words"]) not in norm(rc.arabic(os.path.join(root, "evidence"), rows[x["row"]])):
            sys.exit("%s: the quotation is not found word for word in row %s" % (x["event_id"], x["row"]))
        c = cases.setdefault(x["case_id"], {"id": x["case_id"], "official": x["official"], "answer": x["answer"],
                                            "lines": [], "report": x["report_unit"], "story": x["story_unit"],
                                            "official_unit": x["official_unit"]})
        for k, v in (("official", x["official"]), ("answer", x["answer"]), ("report", x["report_unit"]),
                     ("story", x["story_unit"]), ("official_unit", x["official_unit"])):
            if c[k] != v:
                sys.exit("doubtful event %s: its lines differ in %s" % (x["case_id"], k))
        c["lines"].append(x)
    for c in cases.values():
        c["response"] = max((x["response"] for x in c["lines"]), key=ORDER_D.index)   # the later in list D
        c["side"] = SIDE[c["response"]]
        c["rows"] = [x["row"] for x in c["lines"]]
        c["events"] = [x["event_id"] for x in c["lines"]]
        c["kind"] = c["lines"][0]["kind"]
        ws = ways_of([rows[r] for r in c["rows"]])
        c["strict"], c["no_sayf"] = "strict" in ws, "no_sayf" in ws
    return cases


def case_rows(w, sides, rows):
    """The table of cases found, one line a case."""
    w("| Case | Caliph | Official | Matter | How it came before him | Response | Census row | Strict count |")
    w("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for s in sides:
        for cid in sorted(s["cases"], key=lambda k: ("NBT".index(k[0]), k)):
            c = s["cases"][cid]
            r0 = rows[c["rows"][0]]
            src = r0["source_key"] + ("" if r0["volume_page"].strip() in ("", "?") else " " + r0["volume_page"])
            more = "" if len(c["rows"]) == 1 else " and %d more" % (len(c["rows"]) - 1)
            w("| %s | %s | %s | %s | %s (answer %s) | %s (%s) | %s: %s%s | %s |"
              % (cid, s["caliph"], c["official"], TITLE[cid], HOW[c["answer"]], c["answer"], c["response"], c["side"],
                 c["rows"][0], src, more,
                 "yes" if c["strict"] else ("no (Sayf only)" if not c["no_sayf"] else "no")))


def main():
    root = sys.argv[1]
    un = os.path.join(root, "analysis", "unasked")

    # 1. the rules are the ones that were frozen
    frozen = frozen_hash(root, "oversight-recall-umar-rule")
    frozen_w = frozen_hash(root, "oversight-recall-wider-rule")

    # 2. both sides of the candidates, checked the same way
    ev, rows, sel, off = R.load(root)
    offs = {r["occasion"]: r for r in read(os.path.join(un, "official-row-officials.csv"))}
    S, counts = {}, {}
    for c, f in FILES:
        acts, outside, named, cand = R.candidates(ev, sel, off, c)
        counts[c] = (len(acts), len(outside), len(named), len(cand))
        S[c] = load_side(root, c, f, {e["event_id"]: e for e in cand}, rows, offs)
        S[c]["counts"] = counts[c]
    U, T_ = S["Umar"], S["Uthman"]

    # 3. the wider net: all of Uthman's, the sample of Umar's that the seed draws
    WN, wsize, full_net = {}, {}, {}
    for c, f in WIDER_FILES:
        net, rest = W.wider(ev, sel, off, c)
        wsize[c] = (len(rest), len(net))
        full_net[c] = list(net)
        if c == "Umar":
            pick = sorted(random.Random(SEED).sample(net, SAMPLE), key=lambda e: e["event_id"])
            stored = [r["event_id"] for r in read(os.path.join(un, "recall-umar-wider-sample.csv"))]
            if stored != [e["event_id"] for e in pick]:
                sys.exit("the stored sample is not the one the seed draws from Umar's wider net")
            net = pick
        WN[c] = load_side(root, c, f, {e["event_id"]: e for e in net}, rows, offs, found=set(S[c]["cases"]))
    WU, WT = WN["Umar"], WN["Uthman"]
    if set(WU["cases"]) & set(U["cases"]) or set(WT["cases"]) & set(T_["cases"]):
        sys.exit("a case id of the wider net repeats one of the candidates")

    # 3b. the rest of Umar's wider net (amendment 1): the events the seed did not draw
    frozen_a = frozen_hash(root, "oversight-recall-wider-amendment-1")
    drawn = {d["event_id"] for d in WU["dec"]}
    rest_events = {e["event_id"]: e for e in full_net["Umar"] if e["event_id"] not in drawn}
    WR = load_side(root, "Umar", REST_FILE, rest_events, rows, offs, found=set(U["cases"]) | set(WU["cases"]))
    if WR["border"]:
        sys.exit("the rest of Umar's wider net: doubt is a flag on Umar's side, not 'borderline', by the rule")
    if set(WR["cases"]) & (set(U["cases"]) | set(WU["cases"])):
        sys.exit("a case id of the rest repeats one found before")
    DU = doubtful_cases(root, WU, WR, rows, {e["event_id"]: e for e in full_net["Umar"]})

    # 4. the selected cases with no complainant named, and their units (the earlier reading)
    answers = {r["occasion"]: r for r in read(os.path.join(un, "decisions.csv"))}
    units = {r["occasion"]: r for r in read(os.path.join(un, "units.csv"))}
    T, _, _, occ, _ = occasions_of(root)
    strict_of = {o["occasion"]: any("strict" in T[i]["ways"] for i in o["tellings"]) for o in occ["case_first"]}

    def selected(caliph, ans):
        return [k for k, r in answers.items() if r["caliph"] == caliph and r["answer"] in ans]

    def unit_sets(keys):
        return {"cases": set(keys), "reports": {units[k]["report"] for k in keys},
                "stories": {units[k]["story"] for k in keys}, "officials": {units[k]["official"] for k in keys}}

    def add(base, extra):
        """The units of a set of cases with further cases added; a unit already there is not counted again."""
        out = {u: set(v) for u, v in base.items()}
        for c in extra:
            out["cases"].add(c["id"])
            out["reports"].add(c["report"])
            out["stories"].add(c["story"])
            out["officials"].add(c["official_unit"])
        return out

    ps = EVENTS["Uthman"] / float(sum(EVENTS.values()))
    J = {"lines": [], "sides": {}}
    L = []
    w = L.append
    w("# The events outside the selection, read in Arabic for both caliphs (16 Dec 2026)")
    w("")
    w("Two nets were read. The first takes the events coded with an instrument of oversight or a penalty (sections 1")
    w("to 4): rule `method/oversight-recall-umar-rule.md`, written and frozen before any of Umar's events was read in")
    w("Arabic (SHA-256 `%s`); decisions, one line for each event, in `recall-umar-decisions.csv` and" % frozen)
    w("`recall-uthman-decisions.csv`. The second, wider net takes the events coded only as a letter of instruction")
    w("(section 5): rule `method/oversight-recall-wider-rule.md`, frozen before any of its events was read (SHA-256")
    w("`%s`); decisions in `recall-uthman-wider-decisions.csv` and `recall-umar-wider-decisions.csv`." % frozen_w)
    w("Made by `method/scripts/oversight_recall_umar.py`, which checks that each file covers exactly the events its")
    w("net gives and that each Arabic quotation stands word for word in the census passage of its row.")
    w("")
    w("The rest of Umar's wider net, the 192 events that the sample did not draw, was read afterwards (section 6):")
    w("`method/oversight-recall-wider-amendment-1.md`, written and frozen after the sample's result had been seen and")
    w("before any of the 192 or its label was seen (SHA-256 `%s`); decisions in" % frozen_a)
    w("`recall-umar-wider-rest-decisions.csv`.")
    w("")
    w("- **Not blind.** Every event was read by the main analysing session, which knows the argument of the paper.")
    w("- **Uthman's 18 were gone through three times.** On 1 December by their labels, with the Arabic of two, and")
    w("  on 16 December in Arabic throughout, both times with no written rule; only Ibn Amir's case was kept.")
    w("  After Umar's 82 had been read under the frozen rule, and a first tally had been")
    w("  seen (29 cases against 2), the 18 were read again under the same questions, and one case that had been passed")
    w("  over was found (case NT1 below). The counts here use that third reading.")
    w("- **Doubt is settled against a difference on both sides:** on Umar's side a doubtful event is not counted; on")
    w("  Uthman's side it is.")
    w("")
    w("## 1. What the search took and what the reading found")
    w("")
    w("| | Umar | Uthman |")
    w("| --- | --- | --- |")
    lab = ("Events in which the caliph acts", "outside the 555 events of the exchange reading",
           "of these, naming one of his officials",
           "of these, coded with an instrument of oversight or a penalty: read in Arabic")
    for i, name in enumerate(lab):
        w("| %s | %d | %d |" % (name, U["counts"][i], T_["counts"][i]))
    w("| a case of an official's conduct taken up, no complainant named | %d | %d |" % (len(U["new"]), len(T_["new"])))
    w("| a borderline case of that kind | %d | %d |" % (len(U["border"]), len(T_["border"])))
    w("| a case in which a teller is named (enters no count) | %d | %d |" % (len(U["teller"]), len(T_["teller"])))
    w("| events that retell a case the reading already holds | %d (%d cases) | %d |"
      % (U["by_dec"]["already in the reading"], len(U["already"]), T_["by_dec"]["already in the reading"]))
    w("| events in which the caliph checks or asks and no fault is found | %d | %d |" % (len(U["checks"]), len(T_["checks"])))
    w("| other events that hold no such case | %d | %d |"
      % (U["by_dec"]["not a case"] - len(U["checks"]), T_["by_dec"]["not a case"] - len(T_["checks"])))
    w("")
    for s in (U, T_):
        n = len(s["dec"])
        w("%s: cases with no complainant named %d (in %d events), borderline %d (in %d), with a named teller %d (in %d);"
          % (s["caliph"], len(s["new"]), s["by_dec"]["new case"], len(s["border"]), s["by_dec"]["borderline"],
             len(s["teller"]), s["by_dec"]["new case with a named teller"]))
        w("found for each hundred events read, %.0f (%.0f with the borderline cases)."
          % (100.0 * len(s["new"]) / n, 100.0 * (len(s["new"]) + len(s["border"])) / n))
        J["sides"][s["caliph"]] = {"read": n, "new": len(s["new"]), "borderline": len(s["border"]),
                                   "named teller": len(s["teller"]), "already events": s["by_dec"]["already in the reading"],
                                   "already cases": len(s["already"]), "checks": len(s["checks"]),
                                   "not a case": s["by_dec"]["not a case"], "doubt": len(s["doubt"]),
                                   "counts": list(s["counts"])}
    nu, nt = len(U["dec"]), len(T_["dec"])
    f1 = fisher(len(U["new"]), nu - len(U["new"]), len(T_["new"]), nt - len(T_["new"]))
    a2, b2 = len(U["new"]) + len(U["border"]), len(T_["new"]) + len(T_["border"])
    f2 = fisher(a2, nu - a2, b2, nt - b2)
    w("The two rates cannot be told apart (Fisher's exact test, two-sided: p = %s for the cases, %s with the"
      % (fmt_p(f1), fmt_p(f2)))
    w("borderline ones).")
    J["rates"] = {"clear": [len(U["new"]), nu, len(T_["new"]), nt, f1], "with borderline": [a2, nu, b2, nt, f2]}
    w("")
    act_u, out_u, nam_u = U["counts"][0], U["counts"][1], U["counts"][2]
    act_t, out_t, nam_t = T_["counts"][0], T_["counts"][1], T_["counts"][2]
    w("**The net against what lay outside the selection.** The selection took %d of Umar's %d events (%.0f%%) and %d of"
      % (act_u - out_u, act_u, 100.0 * (act_u - out_u) / act_u, act_t - out_t))
    w("Uthman's %d (%.0f%%), so of the %d events left outside it %.0f%% are Umar's. The candidates are a like share of"
      % (act_t, 100.0 * (act_t - out_t) / act_t, out_u + out_t, 100.0 * out_u / (out_u + out_t)))
    w("what lay outside for each: %d of %d (%.1f%%) for Umar and %d of %d (%.1f%%) for Uthman; of the events there that"
      % (nu, out_u, 100.0 * nu / out_u, nt, out_t, 100.0 * nt / out_t))
    w("name one of his officials, %d of %d (%.1f%%) and %d of %d (%.1f%%). The cases found follow the same proportion:"
      % (nu, nam_u, 100.0 * nu / nam_u, nt, nam_t, 100.0 * nt / nam_t))
    w("%d of the %d are Umar's, and %d of the %d with the borderline ones. They are too few to show whether the cases"
      % (len(U["new"]), len(U["new"]) + len(T_["new"]), a2, a2 + b2))
    w("the selection missed lean to one caliph as the selected ones do.")
    J["outside"] = {"selected": [act_u - out_u, act_t - out_t], "outside": [out_u, out_t], "naming": [nam_u, nam_t],
                    "candidates": [nu, nt]}
    w("")
    w("## 2. The cases found")
    w("")
    case_rows(w, (U, T_), rows)
    w("")
    w("N: a case with no complainant named. B: a borderline case. T: a case with a named teller. The second letter is")
    w("the caliph (U Umar, T Uthman). The page marks are those of the census text and are not confirmed on a printed")
    w("page; a mark given as \"corpus\" is never cited.")
    w("")
    w("- BU1 is taken as a second telling of the story already counted as OU039 (the next report in the same work, the")
    w("  same steps, a man of whom the text does not say that he was the commander): it adds a case and a report, and")
    w("  neither a story nor an official. Kept apart it would add one of each.")
    w("- BU2 stands in three events and three census rows; it is one case, one report and one official.")
    w("- BU3: the wealth was gained before Umar's rule, and the telling names no office under him at the time.")
    w("- BT1 concerns a rite, not conduct in office; its passage does not say how the matter reached Uthman, and it is")
    w("  counted with the cases in which no complainant is named.")
    w("- NT1 is told without a chain; the words of the reproach are not quoted anywhere in the paper.")
    w("- Cases the events of Umar retell, already in the reading: %s." % ", ".join(
        "%s (%s)" % (k, "a named teller there" if answers.get(k, {}).get("answer") == "3" else
                     ("among the 25" if answers.get(k, {}).get("answer") in ("1", "2") else "not among the 25"))
        for k in U["already"]))
    w("")

    # the counts
    w("## 3. The counts with the cases found outside the selection, in each unit")
    w("")
    w("One-sided binomial test against Uthman's share of the events in which a caliph acts (%.1f%%): the chance of"
      % (100.0 * ps))
    w("so few cases of Uthman, or fewer. The selected counts are the headline; the lines below them add what the")
    w("reading of the candidates found on both sides. The last line of each unit is the least favourable to a")
    w("difference that this two-sided reading allows: Umar's borderline cases left out, Uthman's kept. The wider net")
    w("is not in this section (section 5).")
    w("")

    def line(group, name, a, b):
        n = a + b
        p = binom_le(b, n, ps)
        J["lines"].append({"group": group, "line": name, "umar": a, "uthman": b, "expected": round(n * ps, 1), "p": p})
        w("| %s | %d : %d | %.1f | %s |" % (name, a, b, n * ps, fmt_p(p)))

    base = {}
    for label, ans in (("No complainant named", ("1", "2", "4")), ("Seen or asked by the caliph himself", ("1",))):
        sel_ans = tuple(a for a in ans if a != "4")
        bu, bt = unit_sets(selected("Umar", sel_ans)), unit_sets(selected("Uthman", sel_ans))
        pick = lambda s, k: [c for c in s[k] if c["answer"] in ans]       # noqa: E731
        u_new, t_new = add(bu, pick(U, "new")), add(bt, pick(T_, "new"))
        u_all, t_all = add(u_new, pick(U, "border")), add(t_new, pick(T_, "border"))
        base[label] = (ans, u_new, u_all, t_all)
        w("**%s**" % label)
        w("")
        w("| Count | Umar : Uthman | Expected for Uthman | One-sided p |")
        w("| --- | --- | --- | --- |")
        for unit in ("cases", "reports", "stories", "officials"):
            line(label, "%s, selected" % unit, len(bu[unit]), len(bt[unit]))
            line(label, "%s, with the cases found outside" % unit, len(u_new[unit]), len(t_new[unit]))
            line(label, "%s, with the borderline cases too" % unit, len(u_all[unit]), len(t_all[unit]))
            line(label, "%s, least favourable: Umar's without his borderline cases, Uthman's with his" % unit,
                 len(u_new[unit]), len(t_all[unit]))
        w("")
    w("Ibn Amir's case (BT1) does not say how the matter reached Uthman, so it joins only the first table.")
    w("")
    su = [k for k in selected("Umar", ("1", "2")) if strict_of[k]]
    st = [k for k in selected("Uthman", ("1", "2")) if strict_of[k]]
    sn = {s["caliph"]: (sum(1 for c in s["new"] if c["strict"]), sum(1 for c in s["border"] if c["strict"])) for s in (U, T_)}
    J["strict"] = {"selected": [len(su), len(st)],
                   "with found": [len(su) + sn["Umar"][0], len(st) + sn["Uthman"][0]],
                   "with borderline": [len(su) + sum(sn["Umar"]), len(st) + sum(sn["Uthman"])]}
    w("**In the strict count** (a case is kept only if one of its reports names a transmitter, and neither that name")
    w("nor its chain names Sayf ibn Umar, al-Waqidi or Abu Mikhnaf): selected, Umar %d and Uthman %d; with the cases"
      % tuple(J["strict"]["selected"]))
    w("found outside, %d and %d; with the borderline cases too, %d and %d. The census rows of Uthman's two cases"
      % tuple(J["strict"]["with found"] + J["strict"]["with borderline"]))
    w("outside the selection name no transmitter.")
    w("")

    # inside the row itself: the share of each caliph's cases (or officials) on a side with no complainant named
    row_cases = official_cases(root)
    on_side = {c: [k for k, v in row_cases.items() if v["caliph"] == c and v["side"] in ("firmer", "gentler") and not v["fixed"]]
               for c in EVENTS}
    off_on = {c: {offs[k]["official"] for k in on_side[c]} for c in EVENTS}
    ans, u_new, u_all, t_all = base["No complainant named"]
    bu, bt = unit_sets(selected("Umar", ("1", "2"))), unit_sets(selected("Uthman", ("1", "2")))
    t_new = add(bt, [c for c in T_["new"] if c["answer"] in ans])

    def sided(cs):
        return [c for c in cs if c["side"] in ("firmer", "gentler")]

    def denom(caliph, extra):
        """Cases on a side and the officials they concern, with further cases added."""
        return len(on_side[caliph]) + len(sided(extra)), len(off_on[caliph] | {c["official_unit"] for c in sided(extra)})

    J["row"] = []

    def rowline(name, x1, n1, x2, n2):
        d, lo, hi = newcombe(x1, n1, x2, n2)
        p = fisher(x1, n1 - x1, x2, n2 - x2)
        J["row"].append({"line": name, "umar": [x1, n1], "uthman": [x2, n2], "difference": [100 * d, 100 * lo, 100 * hi], "p": p})
        w("| %s | %d of %d (%.0f%%) | %d of %d (%.0f%%) | %+.0f (%+.0f to %+.0f) | %s |"
          % (name, x1, n1, 100.0 * x1 / n1, x2, n2, 100.0 * x2 / n2, 100 * d, 100 * lo, 100 * hi, fmt_p(p)))

    w("**Inside the row itself** (the share of each caliph's cases, or officials, on a side that have no complainant")
    w("named; Fisher's exact test, two-sided). The cases found outside join both the count and its base; a case with")
    w("a named teller joins the base only.")
    w("")
    w("| Inside the row | Umar | Uthman | difference, points (95%) | Fisher p |")
    w("| --- | --- | --- | --- | --- |")
    eu1, et1 = U["new"] + U["teller"], T_["new"] + T_["teller"]
    eu2, et2 = eu1 + U["border"], et1 + T_["border"]
    rowline("by case, selected", len(bu["cases"]), denom("Umar", [])[0], len(bt["cases"]), denom("Uthman", [])[0])
    rowline("by case, with the cases found outside", len(u_new["cases"]), denom("Umar", eu1)[0],
            len(t_new["cases"]), denom("Uthman", et1)[0])
    rowline("by case, with the borderline cases too", len(u_all["cases"]), denom("Umar", eu2)[0],
            len(t_all["cases"]), denom("Uthman", et2)[0])
    rowline("by official, selected", len(bu["officials"]), denom("Umar", [])[1], len(bt["officials"]), denom("Uthman", [])[1])
    rowline("by official, with the cases found outside", len(u_new["officials"]), denom("Umar", eu1)[1],
            len(t_new["officials"]), denom("Uthman", et1)[1])
    rowline("by official, with the borderline cases too", len(u_all["officials"]), denom("Umar", eu2)[1],
            len(t_all["officials"]), denom("Uthman", et2)[1])
    row_mark = len(L)          # the one-sided lines of the wider net are put here once it is loaded
    w("")
    w("The dispute of Uthman's last years fills his side of the row with complaints that others brought, which lowers")
    w("his share with no complainant named even if nothing else differed (`units-results.md`, section 4).")
    w("")

    w("## 4. Events of the first net that hold no case")
    w("")
    kinds = sorted(set(U["kinds"]) | set(T_["kinds"]), key=lambda k: (-(U["kinds"][k] + T_["kinds"][k]), k))
    w("| What the event tells | Umar | Uthman |")
    w("| --- | --- | --- |")
    for k in kinds:
        w("| %s | %d | %d |" % (k, U["kinds"][k], T_["kinds"][k]))
    w("| all | %d | %d |" % (sum(U["kinds"].values()), sum(T_["kinds"].values())))
    J["kinds"] = {k: [U["kinds"][k], T_["kinds"][k]] for k in kinds}
    w("")
    w("**Left out in doubt on Umar's side (%d events).** By the rule, where it is doubtful whether an event of Umar" % len(U["doubt"]))
    w("holds a case, it is not counted. They are listed so that the choice can be seen:")
    w("")
    for d in U["doubt"]:
        w("- %s: %s" % (d["event_id"], d["note"]))
    w("")
    w("**The caliph checks or asks and no fault is found (Umar %d events, Uthman %d).** They tell of the caliph"
      % (len(U["checks"]), len(T_["checks"])))
    w("looking; no fault is found, so they are not cases of an official accused of a fault:")
    w("")
    for s in (U, T_):
        for d in s["checks"]:
            w("- %s: %s" % (d["event_id"], d["note"]))
    w("")

    # 5. the wider net
    nwu, nwt = len(WU["dec"]), len(WT["dec"])
    cu, ct = len(WU["new"]), len(WT["new"])
    du, dt = len(WU["doubt"]), len(WT["border"])
    if len(WU["border"]) or len(WT["doubt"]):
        sys.exit("the wider net: doubt is 'borderline' on Uthman's side and a flag on Umar's, by the rule")
    reached = len(WT["new"]) + len(WT["border"]) >= THRESHOLD
    w("## 5. A wider net: events coded only as a letter of instruction")
    w("")
    w("**Why.** The first net takes an event only if the first coding gave it an instrument of oversight or a penalty.")
    w("Two things showed a hole in it: case NT1 was found only on a third reading, and an event of Umar met by chance,")
    w("his letter to Mujashi' ibn Mas'ud about the curtains of his wife's house (Ibn Shabba; row R01965, event")
    w("EV-UMA-LEAD-04-E39), is coded only as a letter of instruction. The seed did not draw that event for the sample")
    w("below; it was read with the rest of Umar's wider net (section 6), where it is a doubtful matter (DUW9).")
    w("")
    w("**What was read.** Every event of Uthman outside the 555 that names one of his officials, is coded with a letter")
    w("of instruction and is not among his 18 candidates: %d events, all read. The rule set a threshold beforehand: if" % nwt)
    w("these yielded %d or more cases with no complainant named, borderline ones included, a random sample of %d of"
      % (THRESHOLD, SAMPLE))
    w("Umar's such events was to be drawn with seed %d and read under the same questions. They yielded %d, all"
      % (SEED, len(WT["new"]) + len(WT["border"])))
    w("borderline, so the sample was drawn and read (`recall-umar-wider-sample.csv`).")
    if not reached:
        sys.exit("the wider net of Uthman's side did not reach the threshold, yet a sample of Umar's side is on file")
    w("")
    w("| | Umar | Uthman |")
    w("| --- | --- | --- |")
    w("| Events outside the 555 that name one of his officials and are not candidates | %d | %d |" % (wsize["Umar"][0], wsize["Uthman"][0]))
    w("| of these, coded with a letter of instruction: the wider net | %d | %d |" % (wsize["Umar"][1], wsize["Uthman"][1]))
    w("| read in Arabic | %d (a random sample) | %d (all) |" % (nwu, nwt))
    w("| a clear case of an official's conduct taken up, no complainant named | %d | %d |" % (cu, ct))
    w("| a doubtful one (Uthman's side: counted as borderline; Umar's side: left out) | %d | %d |" % (du, dt))
    w("| a case in which a teller is named | %d | %d |" % (len(WU["teller"]), len(WT["teller"])))
    w("| events that retell a case found by the reading of sections 1 to 4 | %d | %d |" % (len(WU["tellings"]), len(WT["tellings"])))
    w("| events that retell a case the reading of the 555 already holds | %d | %d |"
      % (WU["by_dec"]["already in the reading"], WT["by_dec"]["already in the reading"]))
    w("| other events that hold no such case | %d | %d |"
      % (WU["by_dec"]["not a case"] - du, WT["by_dec"]["not a case"]))
    w("")
    g0 = fisher(wsize["Umar"][1], wsize["Umar"][0] - wsize["Umar"][1], wsize["Uthman"][1], wsize["Uthman"][0] - wsize["Uthman"][1])
    w("Events coded only as a letter of instruction are a larger share of Umar's such events than of Uthman's: %d of %d"
      % (wsize["Umar"][1], wsize["Umar"][0]))
    w("(%.0f%%) against %d of %d (%.0f%%); Fisher's exact test, two-sided, p = %s. The census holds many more letters of"
      % (100.0 * wsize["Umar"][1] / wsize["Umar"][0], wsize["Uthman"][1], wsize["Uthman"][0],
         100.0 * wsize["Uthman"][1] / wsize["Uthman"][0], fmt_p(g0)))
    w("Umar to his officials than of Uthman to his.")
    w("")
    g1 = fisher(cu, nwu - cu, ct, nwt - ct)
    g2 = fisher(cu + du, nwu - cu - du, ct + dt, nwt - ct - dt)
    w("**Three classes, applied alike to both sides.** A clear case: of an official's conduct in office the caliph")
    w("uses words of blame or warning, or penalises or removes him for it. A doubtful one: the caliph undoes, forbids")
    w("for the future or queries something the official himself chose to do in his office, with no word that a fault")
    w("was done; or he blames a proposal and not an act; or the conduct is doubtfully conduct in office; or the")
    w("reproach is to many. Not a case: orders, rulings on points of law or of shares that the official referred,")
    w("appointments, questions answered, letters to the people. By the rule a doubtful event is counted on Uthman's")
    w("side (as borderline) and left out on Umar's; here both are shown.")
    w("")
    w("**Rates for each event read.** Clear cases: Umar %d of %d, Uthman %d of %d (Fisher's exact test, two-sided,"
      % (cu, nwu, ct, nwt))
    w("p = %s). Clear and doubtful together: Umar %d of %d (%.1f%%), Uthman %d of %d (%.1f%%); p = %s. The two"
      % (fmt_p(g1), cu + du, nwu, 100.0 * (cu + du) / nwu, ct + dt, nwt, 100.0 * (ct + dt) / nwt, fmt_p(g2)))
    w("sides cannot be told apart.")
    w("")
    w("**The cases and the doubtful events of the wider net**")
    w("")
    case_rows(w, (WU, WT), rows)
    w("")
    w("W marks the wider net. None of the four is in the strict count.")
    w("")
    w("- BW1 is the \"further matter of Ibn Amir\" of the earlier drafts. It is in the census (row R05144) and was only")
    w("  outside the first net, since its event carries no instrument of oversight. It is a second report and a second")
    w("  story of an official already counted with BT1.")
    w("- BW2: what is blamed is a proposal, not an act. The like event on Umar's side (EV-UMA-OFF-Egypt-01-E12, a view")
    w("  rejected) was left out in doubt in the first net.")
    w("- BW3: a restraint with a reason given and no word that a fault was done; the passage does not say how the")
    w("  matter came to Uthman, and it is counted with the cases in which no complainant is named.")
    w("- Doubtful events in the sample of Umar's side, left out by the rule:")
    for d in WU["doubt"]:
        w("  - %s (%s): %s" % (d["event_id"], d["kind"], d["note"]))
    w("- Events of the wider net that retell a case found in sections 1 to 4: %s. They add nothing in any unit."
      % "; ".join("%s (%s)" % (d["event_id"], d["case_id"]) for s in (WU, WT) for d in s["tellings"]))
    w("- Events of Uthman's wider net that retell a case the reading of the 555 holds: %s."
      % ", ".join("%s (%s)" % (d["event_id"], d["in_reading"]) for d in WT["dec"] if d["decision"] == "already in the reading"))
    w("")
    kindsw = sorted(set(WU["kinds"]) | set(WT["kinds"]), key=lambda k: (-(WU["kinds"][k] + WT["kinds"][k]), k))
    w("| What the other events tell | Umar (sample) | Uthman |")
    w("| --- | --- | --- |")
    for k in kindsw:
        w("| %s | %d | %d |" % (k, WU["kinds"][k], WT["kinds"][k]))
    w("| all | %d | %d |" % (sum(WU["kinds"].values()), sum(WT["kinds"].values())))
    w("")
    w("**A bound against the difference, one-sided by its making (as reported before the rest of Umar's side was")
    w("read; section 6 takes its place).** Uthman's wider net was read whole and Umar's only")
    w("in a sample, so the two cannot be added as counts. The lines below add to Uthman's side every case and every")
    w("doubtful one found anywhere, and to Umar's side nothing from the wider net. By the rule no conclusion is drawn")
    w("from them alone.")
    w("")
    w("| Count, no complainant named | Umar : Uthman | Expected for Uthman | One-sided p |")
    w("| --- | --- | --- | --- |")
    ans, u_new, u_all, t_all = base["No complainant named"]
    t_wide = add(t_all, [c for c in WT["new"] + WT["border"] if c["answer"] in ans])
    for unit in ("cases", "reports", "stories", "officials"):
        line("Wider net, one-sided", "%s: Umar's selected and found, without his borderline ones; Uthman's all, with the wider net" % unit,
             len(u_new[unit]), len(t_wide[unit]))
        line("Wider net, one-sided", "%s: the same with Umar's borderline cases of the first net" % unit,
             len(u_all[unit]), len(t_wide[unit]))
    w("")
    et3 = et2 + WT["new"] + WT["border"] + WT["teller"]
    keep, L_tail = L[:row_mark], L[row_mark:]
    del L[row_mark:]
    rowline("by case: Umar's selected and found; Uthman's all, with the wider net (one-sided)",
            len(u_new["cases"]), denom("Umar", eu1)[0], len(t_wide["cases"]), denom("Uthman", et3)[0])
    rowline("by official: Umar's selected and found; Uthman's all, with the wider net (one-sided)",
            len(u_new["officials"]), denom("Umar", eu1)[1], len(t_wide["officials"]), denom("Uthman", et3)[1])
    L.extend(L_tail)
    ans1, u1_new, u1_all, t1_all = base["Seen or asked by the caliph himself"]
    t1_wide = add(t1_all, [c for c in WT["new"] + WT["border"] if c["answer"] in ans1])
    w("| Count, seen or asked by the caliph himself | Umar : Uthman | Expected for Uthman | One-sided p |")
    w("| --- | --- | --- | --- |")
    for unit in ("cases", "officials"):
        line("Wider net, one-sided, narrower", "%s: Umar's selected and found, without his borderline ones; Uthman's all, with the wider net" % unit,
             len(u1_new[unit]), len(t1_wide[unit]))
    w("")
    k_all = cu + du
    lo1, hi1 = cp_interval(cu, nwu)
    lo2, hi2 = cp_interval(k_all, nwu)
    N = wsize["Umar"][1]
    est1, est2 = N * cu / float(nwu), N * k_all / float(nwu)
    w("**What the sample implied for Umar's side, as an estimate and not a count (as reported before the rest was")
    w("read; the count is in section 6).** Scaled from the %d events read to" % nwu)
    w("all %d, the sample points to about %.0f clear cases (95%% interval %.0f to %.0f) and about %.0f clear and doubtful"
      % (N, est1, N * lo1, N * hi1, est2))
    w("together (%.0f to %.0f). With the doubtful ones of both sides counted everywhere, that would be about %.0f"
      % (N * lo2, N * hi2, len(u_all["cases"]) + est2))
    w("for Umar (%.0f to %.0f) against %d for Uthman: a share for Uthman of about %.0f%% (%.0f%% to %.0f%%), against"
      % (len(u_all["cases"]) + N * lo2, len(u_all["cases"]) + N * hi2, len(t_wide["cases"]),
         100.0 * len(t_wide["cases"]) / (len(t_wide["cases"]) + len(u_all["cases"]) + est2),
         100.0 * len(t_wide["cases"]) / (len(t_wide["cases"]) + len(u_all["cases"]) + N * hi2),
         100.0 * len(t_wide["cases"]) / (len(t_wide["cases"]) + len(u_all["cases"]) + N * lo2)))
    w("%.1f%% of the events in which a caliph acts. The interval is Clopper and Pearson's for the sample share, carried" % (100.0 * ps))
    w("to the %d events; it is wide, since it rests on %d events of the sample." % (N, k_all))
    w("")
    J["wider"] = {
        "net": {"Umar": list(wsize["Umar"]), "Uthman": list(wsize["Uthman"])},
        "read": [nwu, nwt], "clear": [cu, ct], "doubtful": [du, dt],
        "tellings": [len(WU["tellings"]), len(WT["tellings"])],
        "already": [WU["by_dec"]["already in the reading"], WT["by_dec"]["already in the reading"]],
        "not a case": [WU["by_dec"]["not a case"] - du, WT["by_dec"]["not a case"]],
        "fisher clear": g1, "fisher clear and doubtful": g2,
        "scaled clear": [est1, N * lo1, N * hi1], "scaled clear and doubtful": [est2, N * lo2, N * hi2],
        "seed": SEED, "sample": SAMPLE, "threshold": THRESHOLD,
        "cases": {cid: {"caliph": s["caliph"], "official": c["official"], "answer": c["answer"], "response": c["response"],
                        "strict": c["strict"], "no_sayf": c["no_sayf"]}
                  for s in (WU, WT) for cid, c in s["cases"].items()},
    }

    # 6. Umar's wider net read whole (amendment 1)
    nr = len(WR["dec"])
    if nwu + nr != N:
        sys.exit("the sample and the rest do not make up Umar's wider net: %d + %d, not %d" % (nwu, nr, N))
    cr, dr = len(WR["new"]), len(WR["doubt"])
    c_all, d_events = cu + cr, du + dr
    w("## 6. Umar's wider net read whole (amendment 1)")
    w("")
    w("**Why and how.** The frozen rule of the wider net had %d of Umar's %d events read as a random sample and left" % (nwu, N))
    w("the other %d unread, so that section 5 could give only an estimate for his side and a one-sided bound. On" % nr)
    w("16 December 2026 the rest was read as well, under `method/oversight-recall-wider-amendment-1.md`, written and")
    w("frozen after the sample's result had been seen and before any of the %d or its label was seen. The questions" % nr)
    w("are those of the sample, and the three classes of section 5 were fixed in their words before the reading. The")
    w("amendment also fixed beforehand how the result would be used: the three lines below, and what would be said of")
    w("the two rates whichever way they came out. The reading is not blind. For each doubtful event the official, the")
    w("way the matter came before the caliph, the response and the units were recorded; for the three doubtful events")
    w("of the sample they are supplied in `%s`, from the notes written at the time." % DOUBT_UNITS)
    w("")
    w("| | Umar: the sample | Umar: the rest | Umar: all | Uthman: all |")
    w("| --- | --- | --- | --- | --- |")

    def trow(name, a, b, t):
        w("| %s | %d | %d | %d | %d |" % (name, a, b, a + b, t))

    trow("Events read in Arabic", nwu, nr, nwt)
    trow("a clear case of an official's conduct taken up, no complainant named", cu, cr, ct)
    trow("a doubtful event (Uthman's side: counted as borderline; Umar's side: in no count of cases)", du, dr, dt)
    trow("a case in which a teller is named", len(WU["teller"]), len(WR["teller"]), len(WT["teller"]))
    trow("events that retell a case found by the reading of sections 1 to 4",
         len(WU["tellings"]), len(WR["tellings"]), len(WT["tellings"]))
    trow("events that retell a case the reading of the 555 already holds",
         WU["by_dec"]["already in the reading"], WR["by_dec"]["already in the reading"], WT["by_dec"]["already in the reading"])
    trow("events in which the caliph checks or asks and no fault is found", len(WU["checks"]), len(WR["checks"]), len(WT["checks"]))
    trow("other events that hold no such case", WU["by_dec"]["not a case"] - du - len(WU["checks"]),
         WR["by_dec"]["not a case"] - dr - len(WR["checks"]), WT["by_dec"]["not a case"] - len(WT["checks"]))
    w("")
    rep = ["%s (%s)" % (x["event_id"], c["id"]) for c in DU.values() for x in c["lines"][1:]]
    w("The %d doubtful events of Umar's side are %d matters%s" % (
        d_events, len(DU), "." if not rep else ": %s tells again a matter already recorded, and adds nothing in any unit."
        % ", ".join(rep)))
    w("")
    k_u, k_m, k_t = c_all + d_events, c_all + len(DU), ct + dt
    h1 = fisher(c_all, N - c_all, ct, nwt - ct)
    h2 = fisher(k_u, N - k_u, k_t, nwt - k_t)
    h3 = fisher(k_m, N - k_m, k_t, nwt - k_t)
    w("**Rates for each event read, with both sides read whole.** Clear cases: Umar %d of %d, Uthman %d of %d (Fisher's"
      % (c_all, N, ct, nwt))
    w("exact test, two-sided, p = %s). Clear and doubtful events together: Umar %d of %d (%.1f%%), Uthman %d of %d"
      % (fmt_p(h1), k_u, N, 100.0 * k_u / N, k_t, nwt))
    w("(%.1f%%); p = %s. By distinct matters Umar's side has %d of %d (%.1f%%); p = %s. The sample had given %d of %d"
      % (100.0 * k_t / nwt, fmt_p(h2), k_m, N, 100.0 * k_m / N, fmt_p(h3), cu + du, nwu))
    w("(%.1f%%) against the same %d of %d." % (100.0 * (cu + du) / nwu, k_t, nwt))
    alike = h2 > 0.05
    if alike:
        w("By the amendment (point 6) what is said of this outcome was fixed beforehand: the two records yield such")
        w("events alike in the wider net, as the sample showed.")
    else:
        w("By the amendment (point 6) what is said of this outcome was fixed beforehand: the two rates can be told")
        w("apart, and %s record yields more such events in the wider net."
          % ("Umar's" if k_u / float(N) > k_t / float(nwt) else "Uthman's"))
    w("")
    w("**The estimate beside the count.** From the sample, Umar's %d events were expected to hold about %.0f clear" % (N, est1))
    w("cases (95%% interval %.0f to %.0f) and about %.0f clear and doubtful events (%.0f to %.0f). Read whole they hold"
      % (N * lo1, N * hi1, est2, N * lo2, N * hi2))
    w("%d and %d." % (c_all, k_u))
    w("")
    w("**The doubtful matters of Umar's wider net.** By the rule they are in no count of cases; they are counted only")
    w("in the second of the three lines below, with the borderline cases of both sides.")
    w("")
    w("| Matter | Official | What it concerns | Why doubtful | How it came before him | Response | Census row | Strict count |")
    w("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for cid in sorted(DU, key=lambda k: int(k[3:])):
        c = DU[cid]
        r0 = rows[c["rows"][0]]
        src = r0["source_key"] + ("" if r0["volume_page"].strip() in ("", "?") else " " + r0["volume_page"])
        more = "" if len(c["rows"]) == 1 else " and %d more" % (len(c["rows"]) - 1)
        w("| %s | %s | %s | %s | %s (answer %s) | %s (%s) | %s: %s%s | %s |"
          % (cid, c["official"], DOUBT_TITLE[cid], c["kind"], HOW[c["answer"]], c["answer"], c["response"], c["side"],
             c["rows"][0], src, more, "yes" if c["strict"] else ("no (Sayf only)" if not c["no_sayf"] else "no")))
    w("")
    w("The page marks are those of the census text and are not confirmed on a printed page; a mark given as \"corpus\"")
    w("is never cited. The notes written for each:")
    w("")
    for c in DU.values():
        for x in c["lines"]:
            w("- %s, %s (the %s): %s" % (c["id"], x["event_id"], x["where"], x["note"]))
    w("")
    w("**Other events of the rest that bear on the count**")
    w("")
    w("- Retell a case the reading of the 555 already holds: %s."
      % ", ".join("%s (%s)" % (d["event_id"], d["in_reading"]) for d in WR["dec"] if d["decision"] == "already in the reading"))
    w("- Retell a case found in sections 1 to 4: %s. They add nothing in any unit."
      % ("; ".join("%s (%s)" % (d["event_id"], d["case_id"]) for d in WR["tellings"]) or "none"))
    w("- The caliph checks or asks and no fault is found (not cases of an official accused of a fault):")
    for d in WR["checks"]:
        w("  - %s: %s" % (d["event_id"], d["note"]))
    w("")
    kr = sorted(set(WU["kinds"]) | set(WR["kinds"]) | set(WT["kinds"]),
                key=lambda k: (-(WU["kinds"][k] + WR["kinds"][k] + WT["kinds"][k]), k))
    w("| What the events that hold no case tell | Umar: the sample | Umar: the rest | Uthman |")
    w("| --- | --- | --- | --- |")
    for k in kr:
        w("| %s | %d | %d | %d |" % (k, WU["kinds"][k], WR["kinds"][k], WT["kinds"][k]))
    w("| all | %d | %d | %d |" % (sum(WU["kinds"].values()), sum(WR["kinds"].values()), sum(WT["kinds"].values())))
    w("")
    w("On Umar's side this table holds his doubtful events too, under the ground of the doubt; on Uthman's side the")
    w("doubtful events are counted as borderline cases and are not in it.")
    w("")
    w("**Three lines with both nets read on both sides** (amendment, point 4). One-sided binomial test against Uthman's")
    w("share of the events in which a caliph acts (%.1f%%). *Clear cases only:* each caliph's selected cases, the cases" % (100.0 * ps))
    w("found in the first net and the clear cases of his wider net. *With the borderline and the doubtful on both")
    w("sides:* the same, with each caliph's borderline cases of the first net and the doubtful events of his wider net")
    w("(a doubtful matter counts as one). *Least favourable to a difference:* Umar's clear cases only, Uthman's with")
    w("every borderline and doubtful one.")
    w("")
    MID = "with the borderline and the doubtful on both sides"
    LEAST = "least favourable: Umar's clear cases only, Uthman's with every borderline and doubtful one"
    both = {}
    for label, ans in (("No complainant named", ("1", "2", "4")), ("Seen or asked by the caliph himself", ("1",))):
        sel_ans = tuple(a for a in ans if a != "4")
        ku, kt = selected("Umar", sel_ans), selected("Uthman", sel_ans)
        bu, bt = unit_sets(ku), unit_sets(kt)
        take = lambda cs: [c for c in cs if c["answer"] in ans]            # noqa: E731
        eu_c, et_c = take(U["new"] + WU["new"] + WR["new"]), take(T_["new"] + WT["new"])
        eu_m, et_m = eu_c + take(U["border"] + list(DU.values())), et_c + take(T_["border"] + WT["border"])
        u_clear, t_clear, u_mid, t_mid = add(bu, eu_c), add(bt, et_c), add(bu, eu_m), add(bt, et_m)
        both[label] = (ku, kt, eu_c, et_c, eu_m, et_m)
        group = "Both nets, " + label[0].lower() + label[1:]
        w("**%s**" % label)
        w("")
        w("| Count | Umar : Uthman | Expected for Uthman | One-sided p |")
        w("| --- | --- | --- | --- |")
        for unit in ("cases", "reports", "stories", "officials"):
            line(group, "%s, selected" % unit, len(bu[unit]), len(bt[unit]))
            line(group, "%s, clear cases only" % unit, len(u_clear[unit]), len(t_clear[unit]))
            line(group, "%s, %s" % (unit, MID), len(u_mid[unit]), len(t_mid[unit]))
            line(group, "%s, %s" % (unit, LEAST), len(u_clear[unit]), len(t_mid[unit]))
        w("")

    def n_strict(cs):
        return sum(1 for c in cs if c["strict"])

    ku, kt, eu_c, et_c, eu_m, et_m = both["No complainant named"]
    s_clear = [len(su) + n_strict(eu_c), len(st) + n_strict(et_c)]
    s_mid = [len(su) + n_strict(eu_m), len(st) + n_strict(et_m)]
    w("**In the strict count:** clear cases only, Umar %d and Uthman %d; with the borderline and the doubtful on both"
      % tuple(s_clear))
    w("sides, %d and %d." % tuple(s_mid))
    w("")

    def inrow(caliph, keys, added, base_only):
        """Cases, and officials, on a side with no complainant named, of all those on a side."""
        if not set(keys) <= set(on_side[caliph]):
            sys.exit("a selected case with no complainant named is not on a side: %s" % sorted(set(keys) - set(on_side[caliph])))
        add_s, base_s = sided(added), sided(added + base_only)
        return (len(keys) + len(add_s), len(on_side[caliph]) + len(base_s),
                len({units[k]["official"] for k in keys} | {c["official_unit"] for c in add_s}),
                len(off_on[caliph] | {c["official_unit"] for c in base_s}))

    tu, tt = U["teller"] + WU["teller"] + WR["teller"], T_["teller"] + WT["teller"]
    ru_c, rt_c = inrow("Umar", ku, eu_c, tu), inrow("Uthman", kt, et_c, tt)
    ru_m, rt_m = inrow("Umar", ku, eu_m, tu), inrow("Uthman", kt, et_m, tt)
    w("**Inside the row itself, both nets** (the share of each caliph's cases, or officials, on a side that have no")
    w("complainant named; Fisher's exact test, two-sided). A case or a doubtful matter joins the count and its base")
    w("only if its response is on a side; a case with a named teller joins the base only.")
    w("")
    w("| Inside the row | Umar | Uthman | difference, points (95%) | Fisher p |")
    w("| --- | --- | --- | --- | --- |")
    rowline("by case, clear cases only, both nets", ru_c[0], ru_c[1], rt_c[0], rt_c[1])
    rowline("by case, %s" % MID, ru_m[0], ru_m[1], rt_m[0], rt_m[1])
    rowline("by case, least favourable, both nets", ru_c[0], ru_c[1], rt_m[0], rt_m[1])
    rowline("by official, clear cases only, both nets", ru_c[2], ru_c[3], rt_c[2], rt_c[3])
    rowline("by official, %s" % MID, ru_m[2], ru_m[3], rt_m[2], rt_m[3])
    rowline("by official, least favourable, both nets", ru_c[2], ru_c[3], rt_m[2], rt_m[3])
    w("")
    J["wider_full"] = {
        "amendment": frozen_a, "read": {"sample": nwu, "rest": nr, "all": N, "Uthman": nwt},
        "clear": {"sample": cu, "rest": cr, "all": c_all, "Uthman": ct},
        "doubtful events": {"sample": du, "rest": dr, "all": d_events, "Uthman": dt},
        "doubtful matters": len(DU),
        "tellings": [len(WU["tellings"]), len(WR["tellings"]), len(WT["tellings"])],
        "already": [WU["by_dec"]["already in the reading"], WR["by_dec"]["already in the reading"],
                    WT["by_dec"]["already in the reading"]],
        "checks": [len(WU["checks"]), len(WR["checks"]), len(WT["checks"])],
        "fisher clear": h1, "fisher clear and doubtful events": h2, "fisher clear and doubtful matters": h3,
        "alike": alike, "estimate": {"clear": [est1, N * lo1, N * hi1], "clear and doubtful": [est2, N * lo2, N * hi2]},
        "count": {"clear": c_all, "clear and doubtful events": k_u, "clear and doubtful matters": k_m},
        "strict": {"clear": s_clear, "with borderline and doubtful": s_mid},
        "matters": {cid: {"official": c["official"], "official_unit": c["official_unit"], "title": DOUBT_TITLE[cid],
                          "kind": c["kind"], "answer": c["answer"], "response": c["response"], "side": c["side"],
                          "events": c["events"], "rows": c["rows"], "strict": c["strict"], "no_sayf": c["no_sayf"]}
                    for cid, c in DU.items()},
    }

    w("## 7. What this means")
    w("")
    g = [x for x in J["lines"] if x["group"] == "No complainant named"]
    by = {x["line"]: x for x in g}
    c0, c1, c2 = by["cases, selected"], by["cases, with the cases found outside"], by["cases, with the borderline cases too"]
    c3 = by["cases, least favourable: Umar's without his borderline cases, Uthman's with his"]
    o0, o1, o2 = by["officials, selected"], by["officials, with the cases found outside"], by["officials, with the borderline cases too"]
    o3 = by["officials, least favourable: Umar's without his borderline cases, Uthman's with his"]
    wb = {x["line"]: x for x in J["lines"] if x["group"] == "Wider net, one-sided"}
    wc = wb["cases: Umar's selected and found, without his borderline ones; Uthman's all, with the wider net"]
    wo = wb["officials: Umar's selected and found, without his borderline ones; Uthman's all, with the wider net"]
    w("- The reading of the first net adds cases on both sides: %d and %d borderline for Umar, %d and %d borderline for"
      % (len(U["new"]), len(U["border"]), len(T_["new"]), len(T_["border"])))
    w("  Uthman. By case the asymmetry is about where it was: %d against %d selected (p = %s); %d against %d with the"
      % (c0["umar"], c0["uthman"], fmt_p(c0["p"]), c1["umar"], c1["uthman"]))
    w("  cases found outside (p = %s); %d against %d with the borderline ones (p = %s); %d against %d at the least"
      % (fmt_p(c1["p"]), c2["umar"], c2["uthman"], fmt_p(c2["p"]), c3["umar"], c3["uthman"]))
    w("  favourable (p = %s)." % fmt_p(c3["p"]))
    w("- By official it is within chance, and the reading does not strengthen it: %d against %d selected (p = %s);"
      % (o0["umar"], o0["uthman"], fmt_p(o0["p"])))
    w("  %d against %d (p = %s); %d against %d (p = %s); %d against %d at the least favourable (p = %s). Two of the four"
      % (o1["umar"], o1["uthman"], fmt_p(o1["p"]), o2["umar"], o2["uthman"], fmt_p(o2["p"]),
         o3["umar"], o3["uthman"], fmt_p(o3["p"])))
    w("  cases found for Umar are of a man already counted (Amr ibn al-As); the two found for Uthman in the first net")
    w("  are both of men not counted before.")
    b3 = {x["line"]: x for x in J["lines"] if x["group"] == "Both nets, no complainant named"}
    n3 = {x["line"]: x for x in J["lines"] if x["group"] == "Both nets, seen or asked by the caliph himself"}
    fc, fm, fl = b3["cases, clear cases only"], b3["cases, " + MID], b3["cases, " + LEAST]
    gc, gm, gl = b3["officials, clear cases only"], b3["officials, " + MID], b3["officials, " + LEAST]
    hc, hm, hl = n3["cases, clear cases only"], n3["cases, " + MID], n3["cases, " + LEAST]
    if alike:
        w("- Outside the selection the record yields such cases at rates that cannot be told apart for the two caliphs,")
        w("  in the first net (%d and %d of each hundred events read) and in the wider one, now read whole on both sides"
          % (round(100.0 * len(U["new"]) / nu), round(100.0 * len(T_["new"]) / nt)))
        w("  (clear and doubtful events together, %d of %d and %d of %d; p = %s). So far as these readings can see, the"
          % (k_u, N, k_t, nwt, fmt_p(h2)))
        w("  selection did not leave Uthman's cases outside more than Umar's: outside it the two records yield such")
        w("  cases alike, event for event. Umar's record holds more such events (%d and %d against %d and %d): the"
          % (U["counts"][3], wsize["Umar"][1], T_["counts"][3], wsize["Uthman"][1]))
        w("  candidates in proportion to what the selection left outside (%.0f%% of it is Umar's), the letters of"
          % (100.0 * out_u / (out_u + out_t)))
        w("  instruction beyond that proportion.")
    else:
        w("- Outside the selection the two records yield such cases at rates that cannot be told apart in the first net")
        w("  (%d and %d of each hundred events read), and at rates that differ in the wider one, now read whole on both"
          % (round(100.0 * len(U["new"]) / nu), round(100.0 * len(T_["new"]) / nt)))
        w("  sides (clear and doubtful events together, %d of %d and %d of %d; p = %s)." % (k_u, N, k_t, nwt, fmt_p(h2)))
    w("- The clear cases found outside are too few to say whether what the selection missed leans as the selected")
    w("  cases do: %d of %d are Umar's in the first net and %d of %d with the wider one, where the selected cases have"
      % (len(U["new"]), len(U["new"]) + len(T_["new"]), len(U["new"]) + c_all, len(U["new"]) + c_all + len(T_["new"]) + ct))
    w("  %d of %d." % (c0["umar"], c0["umar"] + c0["uthman"]))
    # Added 16 Dec 2026 after the result of the full reading was seen; not among the uses fixed in amendment 1.
    f_u = len(U["new"]) + len(U["border"]) + c_all + len(DU)
    f_t = len(T_["new"]) + len(T_["border"]) + ct + dt
    fc_u, fc_t = len(U["new"]) + c_all, len(T_["new"]) + ct
    sh_out = out_t / float(out_u + out_t)
    read_u, read_t = nu + N, nt + nwt
    p_out, p_all = binom_le(f_t, f_u + f_t, sh_out), binom_le(f_t, f_u + f_t, ps)
    w("- Added after the result was seen, and not among the uses fixed in the amendment. With every borderline case")
    w("  and doubtful matter the two nets found %d matters of Umar and %d of Uthman outside the selection (clear cases"
      % (f_u, f_t))
    w("  alone: %d and %d). Uthman's %d of %d (%.0f%%) is about his share of the events outside the selection (%d of"
      % (fc_u, fc_t, f_t, f_u + f_t, 100.0 * f_t / (f_u + f_t), out_t))
    w("  %s, %.0f%%; %.1f expected, one-sided p = %s) and above his share of the events that the two nets read (%d of"
      % ("{:,}".format(out_u + out_t), 100.0 * sh_out, (f_u + f_t) * sh_out, fmt_p(p_out), read_t))
    w("  %d, %.0f%%). Against his share of all the events in which a caliph acts (%.1f%%) %.1f would be expected"
      % (read_u + read_t, 100.0 * read_t / (read_u + read_t), 100.0 * ps, (f_u + f_t) * ps))
    w("  (one-sided p = %s). So what the nets found outside the selection is in proportion to the events there, and" % fmt_p(p_all))
    w("  the asymmetry of the three lines is that of the selected set (%d against %d), lowered by what was found"
      % (c0["umar"], c0["uthman"]))
    w("  outside. The selected set holds the events that the earlier codings had marked, among them the occasions of")
    w("  oversight: it is where such cases were looked for first, on both sides.")
    J["outside"] = {"umar": f_u, "uthman": f_t, "clear": [fc_u, fc_t], "share of events outside": sh_out,
                    "events outside": [out_u, out_t], "events read": [read_u, read_t],
                    "p against share outside": p_out, "p against share of all events": p_all}
    w("- With both nets read whole on both sides, the cases with no complainant named are %d against %d where only"
      % (fc["umar"], fc["uthman"]))
    w("  clear cases are counted (p = %s), %d against %d with every borderline case and doubtful matter of both sides"
      % (fmt_p(fc["p"]), fm["umar"], fm["uthman"]))
    w("  (p = %s), and %d against %d at the least favourable to a difference, Umar's clear cases against all of"
      % (fmt_p(fm["p"]), fl["umar"], fl["uthman"]))
    w("  Uthman's (p = %s). By official the same three lines are %d against %d (p = %s), %d against %d (p = %s) and"
      % (fmt_p(fl["p"]), gc["umar"], gc["uthman"], fmt_p(gc["p"]), gm["umar"], gm["uthman"], fmt_p(gm["p"])))
    w("  %d against %d (p = %s). In the narrower count, in which the caliph himself sees or asks, they are %d against"
      % (gl["umar"], gl["uthman"], fmt_p(gl["p"]), hc["umar"]))
    w("  %d (p = %s), %d against %d (p = %s) and %d against %d (p = %s)."
      % (hc["uthman"], fmt_p(hc["p"]), hm["umar"], hm["uthman"], fmt_p(hm["p"]), hl["umar"], hl["uthman"], fmt_p(hl["p"])))
    w("- These counts take the place of what the earlier tally gave while Umar's wider net was read only in a sample:")
    w("  the one-sided bound (%d against %d by case, p = %s; %d against %d by official, p = %s) and the scaled estimate"
      % (wc["umar"], wc["uthman"], fmt_p(wc["p"]), wo["umar"], wo["uthman"], fmt_p(wo["p"])))
    w("  (about %.0f clear and doubtful events on Umar's side, %.0f to %.0f). The count that the estimate stood for is %d."
      % (est2, N * lo2, N * hi2, k_u))
    how_d = collections.Counter(c["answer"] for c in DU.values())
    w("- None of Umar's four cases of the first net is a visit or an inspection. In three the official's own letter or")
    w("  sending puts the matter before him (NU1, NU2, NU3); in the fourth he finds the land tax slow in coming (NU4).")
    w("  The one clear case of his wider net is a letter on what reached him (NUW1), in a report of Sayf's. Of the %d"
      % len(DU))
    w("  doubtful matters of his wider net, %d came before him by his own seeing or asking or by the official's own"
      % how_d["1"])
    w("  letter, %d reached him with no one named, and %d does not say how." % (how_d["2"], how_d["4"]))
    w("- Every count here is a floor on both sides. The nets take only events that name an official on the list of")
    w("  tenures, and the first coding marked them. Within the two nets every event has now been read on both sides.")
    w("- Nothing here touches the established layer: every case found is told, and none has been graded, apart from")
    w("  the strong chain for Ibn Amir's reproof that stands outside the census.")
    with open(os.path.join(un, "recall-umar-results.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    with open(os.path.join(un, "recall-umar-results.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(J, fh, ensure_ascii=False, indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    main()
