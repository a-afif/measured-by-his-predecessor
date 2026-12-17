"""Module J: compare the two joining readings, and set the first against an earlier joining. No AI involved.

Usage:  python -I method/scripts/score_join.py <root> <report.md>

1. The two joining readings of each list: groups, entries joined, the pairs each made, the pairs both made, and the
   share of the pairs either made that both made. Every pair only one of them made is listed with the entries, for
   reading.
2. A check from outside: the oversight reading of an earlier step (analysis/oversight-occasions.json) had joined, by
   another road, events that tell one occasion of oversight of a named official. For every such occasion that stands
   in two or more of the events read here, the entries naming that official are looked up: they should fall into one
   occasion of the first joining reading. Where they do not, either a join was missed or the two events tell
   different exchanges with the same official; the list is for reading, not a score.

It holds no count of responses and none by caliph beyond the sizes of the two lists.
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_join as RJ                        # noqa: E402
import response_occasions as RO                   # noqa: E402
from score_response_second import name_words      # noqa: E402

CALIPHS = ("umar", "uthman")


def names_alike(a, b):
    """A name word in common, short names too (Sa'd, Amr, Ali): rough, and meant only to find what to read."""
    return any(x == y or (min(len(x), len(y)) >= 4 and (x.startswith(y) or y.startswith(x))) for x in name_words(a) for y in name_words(b))


def m_check(m_occasions, T, occasions):
    """m_occasions: {key: {"official", "events"}}. T: {telling id: telling}. occasions: [{"occasion", "tellings"}].
    -> one line for each oversight occasion whose official is named in tellings of two or more of its events."""
    where = {i: o["occasion"] for o in occasions for i in o["tellings"]}
    out = []
    for key, m in m_occasions.items():
        mine = [t for t in T.values() if t["event_id"] in m["events"] and names_alike(t["person"], m["official"])]
        events = {t["event_id"] for t in mine}
        if len(events) < 2:
            continue
        out.append({"key": key, "official": m["official"], "events_with_him": len(events), "tellings": sorted(t["id"] for t in mine),
                    "occasions": len({where[t["id"]] for t in mine})})
    return out


def m_summary(lines):
    return {"looked_for": len(lines), "in_one": sum(1 for x in lines if x["occasions"] == 1), "in_pieces": sum(1 for x in lines if x["occasions"] > 1)}


def main():
    root, out = os.path.abspath(sys.argv[1]), sys.argv[2]
    join = os.path.join(root, "analysis", "focal", "join")
    with open(os.path.join(join, "tellings.jsonl"), encoding="utf-8") as fh:
        T = {t["id"]: t for t in (json.loads(x) for x in fh if x.strip())}
    with open(os.path.join(join, "entries.json"), encoding="utf-8") as fh:
        entries = json.load(fh)
    E = {e["entry"]: e for e in entries}
    L = ["# Module J: the two joining readings compared", "", "Built by `method/scripts/score_join.py`. It measures the joining; it holds no count of responses.", "",
         "| List | Entries | Groups: reading 1 | reading 2 | Entries in groups: reading 1 | reading 2 | Pairs: reading 1 | reading 2 | Pairs both made | Share of the pairs either made |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    made, doubts, not_applied = {"read1": set(), "read2": set()}, [], []
    for c in CALIPHS:
        g = {}
        for r in ("read1", "read2"):
            with open(os.path.join(join, r, c + ".json"), encoding="utf-8") as fh:
                o = json.load(fh)
            g[r] = [x["group"] for x in o["groups"]]
            doubts += [(c, r, x) for x in o["maybe"]]
        p1, n1 = RO.allowed(RJ.pairs(g["read1"]), entries, T)
        p2, n2 = RO.allowed(RJ.pairs(g["read2"]), entries, T)
        not_applied += [(c, "read1", x) for x in sorted(n1)] + [(c, "read2", x) for x in sorted(n2)]
        made["read1"] |= p1
        made["read2"] |= p2
        a = RJ.agreement(p1, p2)
        L.append("| %s | %d | %d | %d | %d | %d | %d | %d | %d | %.0f%% |" % (
            c, sum(1 for e in entries if e["caliph"].lower() == c), len(g["read1"]), len(g["read2"]), sum(map(len, g["read1"])), sum(map(len, g["read2"])),
            a["first"], a["second"], a["both"], 100 * a["share"]))
    a = RJ.agreement(made["read1"], made["read2"])
    L += ["| both lists | %d | | | | | %d | %d | %d | %.0f%% |" % (len(entries), a["first"], a["second"], a["both"], 100 * a["share"]), ""]
    occ = {name: RO.close(entries, p) for name, p in (("reading 1", made["read1"]), ("pairs both made", made["read1"] & made["read2"]),
                                                      ("pairs either made", made["read1"] | made["read2"]), ("no joining across events", set()))}
    L += ["Occasions after joining: " + "; ".join("%s, %d" % (k, len(v)) for k, v in occ.items()) + ".", ""]
    show = lambda i: "%s %s: %s" % (i, T[E[i]["tellings"][0]]["person"], T[E[i]["tellings"][0]]["summary"])
    for title, ps in (("Pairs only the first joining reading made", made["read1"] - made["read2"]), ("Pairs only the second joining reading made", made["read2"] - made["read1"])):
        L += ["## %s (%d)" % (title, len(ps)), ""] + ["- %s\n  - %s" % (show(x), show(y)) for x, y in sorted(ps)] + [""]
    L += ["## Pairs a joining reading made that are not applied (%d)" % len(not_applied), "",
          "Two entries of one event that the first reader wrote apart as two kinds of matter stay apart (rule file, step 2).", ""]
    L += ["- %s, %s: %s / %s" % (c, r, show(x), show(y)) for c, r, (x, y) in not_applied] + [""]
    L += ["## Doubts the joining readers wrote down (%d)" % len(doubts), ""] + ["- %s, %s: %s (%s)" % (c, r, ", ".join(x["maybe"]), x.get("why", "")) for c, r, x in doubts] + [""]
    case_dir = os.path.join(join, "case")
    cases = None
    if os.path.exists(os.path.join(case_dir, "read1", "umar.json")):
        kase = {"read1": set(), "read2": set()}
        L += ["## The two case readings (module K)", "", "| List | Occasions | Groups: reading 1 | reading 2 | Pairs: reading 1 | reading 2 | Pairs both made | Share of the pairs either made |",
              "|---|---|---|---|---|---|---|---|"]
        for c in CALIPHS:
            g = {}
            for r in ("read1", "read2"):
                with open(os.path.join(case_dir, r, c + ".json"), encoding="utf-8") as fh:
                    g[r] = [x["group"] for x in json.load(fh)["groups"]]
                kase[r] |= RJ.pairs(g[r])
            k = RJ.agreement(RJ.pairs(g["read1"]), RJ.pairs(g["read2"]))
            L.append("| %s | %d | %d | %d | %d | %d | %d | %.0f%% |" % (c, sum(1 for o in occ["reading 1"] if o["caliph"].lower() == c), len(g["read1"]), len(g["read2"]),
                                                                 k["first"], k["second"], k["both"], 100 * k["share"]))
        k = RJ.agreement(kase["read1"], kase["read2"])
        L += ["| both lists | %d | | | %d | %d | %d | %.0f%% |" % (len(occ["reading 1"]), k["first"], k["second"], k["both"], 100 * k["share"]), ""]
        made_cases = {name: RO.merge_cases(occ["reading 1"], RJ.components(p), entries, T) for name, p in (
            ("the first case reading", kase["read1"]), ("pairs both case readings made", kase["read1"] & kase["read2"]), ("pairs either made", kase["read1"] | kase["read2"]))}
        L += ["Cases after merging: " + "; ".join("%s, %d" % (n, len(v[0])) for n, v in made_cases.items()) + ".", "",
              "Merges the first case reading asked for that are not made (one event, two kinds of matter; or the two caliphs): %d." % len(made_cases["the first case reading"][1]), ""]
        cases = made_cases["the first case reading"][0]
        print("case pairs: first %d, second %d, both %d (share %.2f) | cases %d" % (k["first"], k["second"], k["both"], k["share"], len(cases)))
    with open(os.path.join(root, "analysis", "oversight-occasions.json"), encoding="utf-8") as fh:
        m = json.load(fh)["occasions"]
    tl = {i: t for i, t in T.items()}
    lines = m_check(m, tl, [{"occasion": o["occasion"], "tellings": o["tellings"]} for o in occ["reading 1"]])
    s = m_summary(lines)
    L += ["## A check from outside: the occasions of oversight joined at an earlier step", "",
          "Occasions of oversight whose official is named in entries of two or more of their events: %d. All such entries fall into one occasion of the first "
          "joining reading: %d. In more than one: %d (a join missed, or different exchanges with the same official: listed for reading)."
          % (s["looked_for"], s["in_one"], s["in_pieces"]), ""]
    L += ["- %s (%s): events %d, occasions here %d, tellings %s" % (x["key"], x["official"], x["events_with_him"], x["occasions"], " ".join(x["tellings"]))
          for x in lines if x["occasions"] > 1] + [""]
    if cases is not None:
        lc = m_check(m, tl, [{"occasion": o["occasion"], "tellings": o["tellings"]} for o in cases])
        sc = m_summary(lc)
        L += ["At the level of the case (the first case reading), the same check: looked for %d, in one case %d, in more than one %d." % (sc["looked_for"], sc["in_one"], sc["in_pieces"]), ""]
        L += ["- %s (%s): events %d, cases here %d" % (x["key"], x["official"], x["events_with_him"], x["occasions"]) for x in lc if x["occasions"] > 1] + [""]
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    print("pairs: first %d, second %d, both %d (share %.2f) | oversight occasions looked for %d, in one %d | written: %s" % (
        a["first"], a["second"], a["both"], a["share"], s["looked_for"], s["in_one"], out))


if __name__ == "__main__":
    main()
