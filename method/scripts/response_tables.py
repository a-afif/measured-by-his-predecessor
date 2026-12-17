"""Module R: the tables by caliph. Step 4 of method/response-occasions-rule.md. No AI involved.

Usage:  python -I method/scripts/response_tables.py <root> [--check]

Reads analysis/focal/join/ (tellings.jsonl, entries.json, read1/ and read2/ of the joining readers) and writes
analysis/response-counts.md and analysis/response-counts.json: the caliph's response by situation (kind of person
by matter), like for like,

  in three ways of counting      all | no_sayf | strict                       (method/scripts/ways.py)
  by two ways of taking a telling  firmest | gentlest                          (response_occasions.codes)
  under four joinings            the first joining reading | the pairs both made | the pairs either made | none across events
  at the level of the case       the first joining reading, then the first case reading | the pairs both case readings made | either
  and twice more                 without the events dated to year 35 (the siege): exchanges, and cases

--check builds everything and prints only totals that are not split by caliph. Nothing is written. It is for
trying the tool on the real files without drawing up the count.

Rules fixed before any count (rule file, step 4): a situation is compared only if each caliph has at least eight
occasions in it on the two sides (responses 1 to 6); a plain refusal and an answer not reported are shown beside
them and are in no share; an occasion any of whose tellings kept tells a penalty fixed by the law is set apart.
"""
import collections
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_join as RJ          # noqa: E402
import response_occasions as RO     # noqa: E402
from sound_common import MATTER, PERSON as PERSON_KIND   # noqa: E402
from score_response_second import FIRMER, GENTLER    # noqa: E402
from ways import WAYS                                # noqa: E402

CALIPHS = ("Umar", "Uthman")
TAKINGS = ("firmest", "gentlest")
SIDES = ("gentler", "firmer", "declines", "none")
FLOOR = 8
JOININGS = (("first", "the first joining reading"), ("both", "only the pairs both joining readings made"),
            ("either", "every pair either joining reading made"), ("none", "no joining across events"),
            ("first_no35", "the first joining reading, without the events dated to year 35"),
            ("case_first", "cases: the first joining reading, then the first case reading"),
            ("case_both", "cases: the first joining reading, then only the pairs both case readings made"),
            ("case_either", "cases: the first joining reading, then every pair either case reading made"),
            ("case_first_no35", "cases by the first readings, without the events dated to year 35"))
EXCHANGES = ("first", "both", "either", "none")
MARK = ("<!-- reading: written by hand, kept when the tables are built again -->", "<!-- /reading -->")


def side(response):
    return "gentler" if response in GENTLER else "firmer" if response in FIRMER else "declines" if response == "declines" else "none"


def fisher(a, b, c, d):
    """Fisher's exact test, two-sided (the tables no likelier than the one seen), for the table [[a, b], [c, d]].
    None if a row or a column is empty."""
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d
    if 0 in (r1, r2, c1, b + d):
        return None
    p = lambda x: math.comb(r1, x) * math.comb(r2, c1 - x) / math.comb(n, c1)
    seen = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, c1 - r2), min(r1, c1) + 1) if p(x) <= seen * (1 + 1e-9)))


def siege_year(periods):
    """The events dated to year 35 and to no other year (rows of analysis/periods.csv): the year of the siege."""
    return {r["event_id"] for r in periods if r["year_from"] == "35" and r["year_to"] in ("", "35")}


def empty():
    return {c: collections.Counter() for c in CALIPHS}


def tally(occasions, T, way, by):
    """One count: every occasion kept in this way, once, in the situation and on the side of the telling taken."""
    out = {"cells": collections.defaultdict(empty), "by_kind": collections.defaultdict(empty), "by_matter": collections.defaultdict(empty),
           "all": empty(), "responses": empty(), "fixed": dict.fromkeys(CALIPHS, 0), "both_sides": dict.fromkeys(CALIPHS, 0),
           "occasions": dict.fromkeys(CALIPHS, 0), "tellings": dict.fromkeys(CALIPHS, 0)}
    for o in occasions:
        c = RO.codes(o, T, way, by)
        if c is None:
            continue
        who = o["caliph"]
        out["occasions"][who] += 1
        out["tellings"][who] += c["tellings_kept"]
        if any(T[i]["fixed_penalty"] == "yes" for i in o["tellings"] if way in T[i]["ways"]):
            out["fixed"][who] += 1
            continue
        if c["sides_told"] == ["firmer", "gentler"]:
            out["both_sides"][who] += 1
        s = side(c["response"])
        out["cells"][(c["person_kind"], c["matter"])][who][s] += 1
        out["by_kind"][c["person_kind"]][who][s] += 1
        out["by_matter"][c["matter"]][who][s] += 1
        out["all"][who][s] += 1
        out["responses"][who][c["response"]] += 1
    return out


def comparable(cell, floor=FLOOR):
    return all(cell[c]["gentler"] + cell[c]["firmer"] >= floor for c in CALIPHS)


def share(cell, who):
    n = cell[who]["gentler"] + cell[who]["firmer"]
    return None if not n else cell[who]["firmer"] / n


def line(name, cell):
    """One row of a table: the four counts for each caliph, then the comparison or the reason there is none."""
    cols = [name] + [str(cell[c][s]) for c in CALIPHS for s in SIDES]
    if not comparable(cell):
        return "| " + " | ".join(cols + ["too few to compare", ""]) + " |"
    u, t = share(cell, "Umar"), share(cell, "Uthman")
    p = fisher(cell["Umar"]["firmer"], cell["Umar"]["gentler"], cell["Uthman"]["firmer"], cell["Uthman"]["gentler"])
    return "| " + " | ".join(cols + ["%.0f%% and %.0f%%" % (100 * u, 100 * t), "n/a" if p is None else "%.3f" % p]) + " |"


HEAD = ("| %s | Umar: gentler | firmer | refuses | none told | Uthman: gentler | firmer | refuses | none told | firmer share of the two sides | Fisher p |\n"
        "|---|---|---|---|---|---|---|---|---|---|---|")


def table(title, first, rows):
    return ["**%s**" % title, "", HEAD % first] + rows + [""]


def direction(cell):
    """'Umar' or 'Uthman': whose share of firmer answers is the higher; '=' if equal; '' if the situation is too thin."""
    if not comparable(cell):
        return ""
    u, t = share(cell, "Umar"), share(cell, "Uthman")
    return "=" if u == t else "Umar" if u > t else "Uthman"


def load(root):
    join = os.path.join(root, "analysis", "focal", "join")
    with open(os.path.join(join, "tellings.jsonl"), encoding="utf-8") as fh:
        T = {t["id"]: t for t in (json.loads(x) for x in fh if x.strip())}
    with open(os.path.join(join, "entries.json"), encoding="utf-8") as fh:
        entries = json.load(fh)
    with open(os.path.join(join, "manifest-J.json"), encoding="utf-8") as fh:
        man = json.load(fh)
    if man.get("partial"):
        sys.exit("the entries were made from a partial reading")
    made = {}
    for reading in ("read1", "read2"):
        made[reading] = set()
        for c in CALIPHS:
            with open(os.path.join(join, reading, c.lower() + ".json"), encoding="utf-8") as fh:
                made[reading] |= RJ.pairs([g["group"] for g in json.load(fh)["groups"]])
    dropped = {r: RO.allowed(made[r], entries, T)[1] for r in made}
    made = {r: RO.allowed(made[r], entries, T)[0] for r in made}
    man["pairs_not_applied"] = {r: len(v) for r, v in dropped.items()}
    kase = {}
    for reading in ("read1", "read2"):
        kase[reading] = set()
        for c in CALIPHS:
            with open(os.path.join(join, "case", reading, c.lower() + ".json"), encoding="utf-8") as fh:
                kase[reading] |= RJ.pairs([g["group"] for g in json.load(fh)["groups"]])
    with open(os.path.join(join, "case", "occasions.json"), encoding="utf-8") as fh:
        listed = [(o["occasion"], o["tellings"]) for o in json.load(fh)]
    man["case_pairs"] = {"first": kase["read1"], "both": kase["read1"] & kase["read2"], "either": kase["read1"] | kase["read2"]}
    man["case_listed"] = listed
    man["case_agreement"] = RJ.agreement(kase["read1"], kase["read2"])
    return T, entries, man, {"first": made["read1"], "both": made["read1"] & made["read2"], "either": made["read1"] | made["read2"], "none": set()}, RJ.agreement(made["read1"], made["read2"])


def occasions_of(root):
    """Everything the tables are built from: -> (tellings by id, entries, what was read, {joining: occasions}, agreement of the joining readings)."""
    T, entries, man, pairs, agree = load(root)
    import csv
    with open(os.path.join(root, "analysis", "periods.csv"), encoding="utf-8-sig", newline="") as fh:
        drop = siege_year(csv.DictReader(fh))
    occ = {j: RO.close(entries, pairs[j]) for j in EXCHANGES}
    assert [(o["occasion"], o["tellings"]) for o in occ["first"]] == man.pop("case_listed"), "the case readers were given other occasions than these"
    case_pairs, blocked = man.pop("case_pairs"), {}
    for k in ("first", "both", "either"):
        occ["case_" + k], blocked[k] = RO.merge_cases(occ["first"], RJ.components(case_pairs[k]), entries, T)
    occ["first_no35"] = RO.without(occ["first"], T, drop)
    occ["case_first_no35"] = RO.without(occ["case_first"], T, drop)
    man["case_merges_not_made"] = {k: len(v) for k, v in blocked.items()}
    return T, entries, man, occ, agree


def main():
    root, check = os.path.abspath(sys.argv[1]), "--check" in sys.argv
    T, entries, man, occ, agree = occasions_of(root)
    counts = {(j, w, b): tally(occ[j], T, w, b) for j, _ in JOININGS for w in WAYS for b in TAKINGS}
    for (j, w, b), t in counts.items():       # every occasion kept is counted once
        for c in CALIPHS:
            assert sum(t["all"][c].values()) + t["fixed"][c] == t["occasions"][c], (j, w, b, c)
    if check:
        print("tellings %d | entries %d | occasions: %s | joined pairs: first %d, second %d, both %d (share %.2f)" % (
            len(T), len(entries), ", ".join("%s %d" % (j, len(occ[j])) for j, _ in JOININGS), agree["first"], agree["second"], agree["both"], agree["share"]))
        print("checked: every occasion kept is counted once in each of the %d counts. Nothing written." % len(counts))
        return
    cells = [(k, m) for k in PERSON_KIND for m in MATTER]
    L = ["# How each caliph answered a person: what the tradition tells (module R)", "",
         "Built by `method/scripts/response_tables.py` from the first reading of module R, joined into occasions by "
         "`method/response-occasions-rule.md`. Every number here counts what the early books tell. None of it is graded: "
         "it is not a statement of what is established.", ""]
    out_md = os.path.join(root, "analysis", "response-counts.md")
    kept = ""
    if os.path.exists(out_md):
        with open(out_md, encoding="utf-8") as fh:
            old = fh.read()
        if MARK[0] in old and MARK[1] in old:
            kept = old.split(MARK[0], 1)[1].split(MARK[1], 1)[0]
    L += [MARK[0], kept.strip("\n") or "(no reading written yet)", MARK[1], ""]
    L += ["## 1. What was read and joined", "",
          "Events read: %d. Encounters written by the readers: %d; left out (not while caliph, or the quotation not found): %d; counted, as tellings: %d. "
          "After joining inside an event: %d entries." % (man["events_read"], man["encounters"], man["left_out"], man["tellings"], man["entries"]), "",
          "The two joining readings made %d and %d pairs of entries; %d pairs are common to both (%.0f%% of the pairs either made)."
          % (agree["first"], agree["second"], agree["both"], 100 * agree["share"]), "",
          "Pairs of a joining reading that are not applied (two entries of one event that the first reader wrote apart as two kinds of matter): "
          "%d and %d." % (man["pairs_not_applied"]["read1"], man["pairs_not_applied"]["read2"]), "",
          "At the level of the case, the two case readings made %d and %d pairs among the occasions of the first joining reading; %d pairs are common "
          "to both (%.0f%% of the pairs either made). Merges not made, for the same reason as above: %d."
          % (man["case_agreement"]["first"], man["case_agreement"]["second"], man["case_agreement"]["both"], 100 * man["case_agreement"]["share"],
             man["case_merges_not_made"]["first"]), "",
          "| Joining | Way of counting | Occasions: Umar | Uthman | Tellings an occasion: Umar | Uthman | A fixed penalty: Umar | Uthman | Both sides told: Umar | Uthman |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for j, name in JOININGS:
        for w in WAYS:
            t = counts[(j, w, "firmest")]
            L.append("| %s | %s | %d | %d | %.2f | %.2f | %d | %d | %d | %d |" % (
                name, w, t["occasions"]["Umar"], t["occasions"]["Uthman"],
                t["tellings"]["Umar"] / max(1, t["occasions"]["Umar"]), t["tellings"]["Uthman"] / max(1, t["occasions"]["Uthman"]),
                t["fixed"]["Umar"], t["fixed"]["Uthman"], t["both_sides"]["Umar"], t["both_sides"]["Uthman"]))
    L += ["", "\"Both sides told\": occasions of which one telling has a gentler answer (1 to 3) and another a firmer one (4 to 6).", ""]
    n = 2
    for j, name in JOININGS:
        L += ["## %d. Joining: %s" % (n, name), ""]
        n += 1
        for w in WAYS:
            for b in TAKINGS:
                t = counts[(j, w, b)]
                L += ["### Way of counting: %s. Telling taken: the %s" % (w, b), ""]
                L += table("Like for like: the kind of person and the matter", "Situation",
                           [line("%s / %s" % (k, m), t["cells"][(k, m)]) for k, m in cells if sum(sum(t["cells"][(k, m)][c].values()) for c in CALIPHS)])
                L += table("By the kind of person alone (less like for like)", "Kind of person", [line(k, t["by_kind"][k]) for k in PERSON_KIND])
                L += table("By the matter alone (less like for like)", "Matter", [line(m, t["by_matter"][m]) for m in MATTER])
                L += table("All situations together (two unequal records, not a finding about the two men)", "", [line("all", t["all"])])
    L += ["## %d. Does a difference hold whichever telling is taken?" % n, "",
          "For every situation that can be compared in at least one count: the caliph whose share of firmer answers is the higher, in each count. "
          "A blank means too few to compare in that count. By the rule fixed beforehand, a difference is reported as holding only if the "
          "direction is the same by the firmest and by the gentlest telling.", "",
          "| Situation | Joining | " + " | ".join("%s, %s" % (w, b) for w in WAYS for b in TAKINGS) + " |", "|---|---|" + "---|" * (len(WAYS) * len(TAKINGS))]
    names = [("%s / %s" % c, "cells", c) for c in cells] + [(k, "by_kind", k) for k in PERSON_KIND] + [(m, "by_matter", m) for m in MATTER] + [("all", "all", None)]
    for label, part, key in names:
        get = lambda t: t["all"] if part == "all" else t[part][key]
        if not any(comparable(get(t)) for t in counts.values()):
            continue
        for j, name in JOININGS:
            L.append("| %s | %s | %s |" % (label, name, " | ".join(direction(get(counts[(j, w, b)])) for w in WAYS for b in TAKINGS)))
    L.append("")
    with open(out_md, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    flat = lambda t: {"cells": {"%s / %s" % k: {c: dict(v[c]) for c in CALIPHS} for k, v in t["cells"].items()},
                      "by_kind": {k: {c: dict(v[c]) for c in CALIPHS} for k, v in t["by_kind"].items()},
                      "by_matter": {k: {c: dict(v[c]) for c in CALIPHS} for k, v in t["by_matter"].items()},
                      "all": {c: dict(t["all"][c]) for c in CALIPHS}, "responses": {c: dict(t["responses"][c]) for c in CALIPHS},
                      "fixed": t["fixed"], "both_sides": t["both_sides"], "occasions": t["occasions"], "tellings": t["tellings"]}
    with open(os.path.join(root, "analysis", "response-counts.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"read": man, "joining_agreement": agree, "floor": FLOOR,
                   "counts": {"%s | %s | %s" % k: flat(t) for k, t in counts.items()}}, fh, ensure_ascii=False, indent=1)
    print("written: analysis/response-counts.md and .json (%d counts)" % len(counts))


if __name__ == "__main__":
    main()
