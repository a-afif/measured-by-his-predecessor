"""Exploratory cuts of the existing tables, made on 29 Nov 2026 to choose a thesis. No AI involved.

Usage:  python -I method/scripts/explore_thesis.py <root> <part> [<part> ...]
Parts:  acts  compare  works  firsts  dissent  kinwealth  voice  profile  permute  team
        dating  bound  tip  parallel [list]  power  checked  series  size   (added to see what would mend thesis A)

EXPLORATORY: every table here was drawn after the main results had been seen. Nothing printed by this
script is a finding of the paper until it is rebuilt by a tested tool and the Arabic behind it is read again.
It reads only; it writes nothing.
"""
import collections
import csv
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.abspath(sys.argv[1])
PARTS = sys.argv[2:]

LEGAL = {"Abd al-Razzaq, al-Musannaf", "Ibn Abi Shaybah, al-Musannaf", "Abu Ubayd, Kitab al-Amwal",
         "Ibn Zanjawayh, Kitab al-Amwal", "Abu Yusuf, Kitab al-Kharaj", "Yahya ibn Adam, Kitab al-Kharaj",
         "Waki', Akhbar al-Qudat"}
OBJ = {"objection at the time", "both approval and objection", "objection later, among the charges"}


def table(name):
    return list(csv.DictReader(open(os.path.join(ROOT, name), encoding="utf-8-sig")))


def periods():
    return {r["event_id"]: r for r in table("analysis/periods.csv")}


def pct(a, b):
    return "%d of %d (%d%%)" % (a, b, round(100.0 * a / b)) if b else "0 of 0"


def part_acts():
    per = periods()
    rows = [r for r in table("analysis/paired-acts.csv") if r["act_type"] and r["act_type"] != "none of these"]  # as four_period_tables.py
    print("\n== ACTS of the paired kinds, by caliph and period (all dating tiers; period as periods.csv gives it)")
    by = collections.defaultdict(lambda: [0, 0, 0])
    for r in rows:
        p = per.get(r["event_id"], {})
        key = (r["caliph"], p.get("period") or "undated")
        by[key][0] += 1
        by[key][1] += r["reaction"] in OBJ
        by[key][2] += r["appeals_to_predecessor"].strip().lower() in ("true", "yes", "1")
    for key in sorted(by):
        n, o, a = by[key]
        print("  %-8s %-16s acts %3d | objection %s | earlier practice cited %s" % (key[0], key[1], n, pct(o, n), pct(a, n)))
    print("\n   reaction values:", collections.Counter(r["reaction"] for r in rows).most_common())
    print("\n== Uthman's acts with an objection, by year (year_from-year_to, tier)")
    c = collections.Counter()
    for r in rows:
        if r["caliph"] == "Uthman" and r["reaction"] in OBJ:
            p = per.get(r["event_id"], {})
            c[(p.get("year_from", ""), p.get("year_to", ""), p.get("tier", ""))] += 1
    for k, v in sorted(c.items()):
        print("  ", k, v)
    print("\n== Who cites the earlier practice (acts where it is cited): reaction by caliph")
    c = collections.Counter((r["caliph"], r["reaction"]) for r in rows if r["appeals_to_predecessor"].strip().lower() in ("true", "yes", "1"))
    for k, v in sorted(c.items()):
        print("  ", k, v)
    print("\n== Carriers of the acts: objection share where the event does not rest on Sayf alone or on no chain")
    for cal in ("Umar", "Uthman"):
        sub = [r for r in rows if r["caliph"] == cal and r["sayf_only"].lower() not in ("true", "yes", "1") and r["no_chain_only"].lower() not in ("true", "yes", "1")]
        print("  ", cal, pct(sum(r["reaction"] in OBJ for r in sub), len(sub)))


def part_kinwealth():
    rows = [r for r in table("analysis/paired-acts.csv") if r["act_type"] in ("wealth to the caliph's kin or himself", "reserved pasture", "appointment of a kinsman")]
    for cal in ("Umar", "Uthman"):
        for t in ("wealth to the caliph's kin or himself", "reserved pasture"):
            print("\n== %s | %s" % (cal, t))
            for r in rows:
                if r["caliph"] == cal and r["act_type"] == t:
                    print("  [%s] %s | reaction: %s | pred: %s | %s" % (r["event_id"], r["act"][:110], r["reaction"], r["appeals_to_predecessor"], r["summary"][:230].replace("\n", " ")))


def part_compare():
    rows = [r for r in table("analysis/comparisons.csv") if r["is_comparison"].strip().lower() in ("true", "yes", "1")]
    print("\n== COMPARISONS confirmed:", len(rows))
    for field in ("theme", "speaker_side", "direction", "when_said", "precedent_invoked", "precedent_used_by"):
        print("  ", field, collections.Counter(r[field] for r in rows).most_common())
    print("\n   precedent_used_by x direction:")
    c = collections.Counter((r["precedent_used_by"], r["direction"]) for r in rows if r["precedent_invoked"].strip().lower() in ("true", "yes", "1"))
    for k, v in sorted(c.items()):
        print("     ", k, v)
    weak = lambda r: r["sayf_only"].lower() in ("true", "yes", "1") or r["no_chain_only"].lower() in ("true", "yes", "1")
    print("\n   resting on Sayf alone or on no chain:", sum(weak(r) for r in rows), "of", len(rows))
    print("   precedent used, by side, leaving those out:", collections.Counter(r["precedent_used_by"] for r in rows if r["precedent_invoked"].strip().lower() in ("true", "yes", "1") and not weak(r)).most_common())
    print("\n   theme x speaker_side:")
    c = collections.Counter((r["theme"], r["speaker_side"]) for r in rows)
    for k, v in sorted(c.items()):
        print("     ", k, v)
    print("\n   the comparisons on severity and gentleness:")
    for r in rows:
        if "sever" in r["theme"]:
            print("     [%s] %s | %s | %s | %s" % (r["event_id"], r["speaker"], r["speaker_side"], r["transmitters"][:80], r["summary"][:260].replace("\n", " ")))


def part_works():
    c = collections.Counter()
    yr = collections.Counter()
    for r in csv.DictReader(open(os.path.join(ROOT, "evidence", "evidence-table.csv"), encoding="utf-8-sig")):
        if r["scope"] != "in" or r["caliph"] not in ("Umar", "Uthman"):
            continue
        kind = "law and public finance" if r["source_key"] in LEGAL else "histories and biography"
        c[(kind, r["caliph"])] += 1
        c[("domain " + r["domain"], r["caliph"], kind)] += 1
    print("\n== ROWS in scope by kind of work")
    for kind in ("law and public finance", "histories and biography"):
        u, t = c[(kind, "Umar")], c[(kind, "Uthman")]
        print("   %-26s Umar %5d  Uthman %5d  ratio %.1f : 1" % (kind, u, t, u / float(t)))
    tu = c[("law and public finance", "Umar")] + c[("histories and biography", "Umar")]
    tt = c[("law and public finance", "Uthman")] + c[("histories and biography", "Uthman")]
    print("   share of each caliph's rows that stand in works of law and public finance: Umar %s, Uthman %s" % (pct(c[("law and public finance", "Umar")], tu), pct(c[("law and public finance", "Uthman")], tt)))
    print("\n   by domain (law | histories), Umar then Uthman:")
    doms = sorted({k[0] for k in c if k[0].startswith("domain ")})
    for d in doms:
        print("     %-50s Umar %4d | %4d   Uthman %4d | %4d" % (d[:50], c[(d, "Umar", "law and public finance")], c[(d, "Umar", "histories and biography")], c[(d, "Uthman", "law and public finance")], c[(d, "Uthman", "histories and biography")]))


def part_firsts():
    pat = re.compile(u"أول من|اول من")
    strip = re.compile(u"[ً-ْـ]")
    out = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(ROOT, "evidence", "evidence-table.csv"), encoding="utf-8-sig")):
        if r["scope"] not in ("in", "context") or r["caliph"] not in ("Umar", "Uthman", "both"):
            continue
        text = strip.sub("", r["arabic_snippet"])
        m = pat.search(text)
        if m:
            out[r["caliph"]].append((r["id"], r["source_key"], r["tendency"], r["domain"][:22], text[max(0, m.start() - 30):m.start() + 110].replace("\n", " ")))
    for cal in ("Umar", "Uthman", "both"):
        print("\n== 'the first to' in the Arabic of the rows, %s: %d rows | tendency: %s" % (cal, len(out[cal]), collections.Counter(x[2] for x in out[cal]).most_common()))
        for x in out[cal][:60]:
            print("   [%s] %s | %s | %s | %s" % x)


def part_dissent():
    per = periods()
    ev = {r["event_id"]: r for r in table("evidence/events.csv")}
    print("\n== DISSENT events of Umar's reign (theme dissent, or handling of a critic)")
    for eid, p in per.items():
        e = ev[eid]
        if e["caliph"] != "Umar":
            continue
        if "dissent" in p["theme"].lower() or "critic" in e["instruments"].lower():
            print("   [%s] %s-%s %s | %s | %s" % (eid, p["year_from"], p["year_to"], p["tier"], e["label"][:90], e["transmitters"][:60]))


def part_voice():
    """Who puts what to each caliph, and when. Counted by TELLING (a much-told exchange counts more than once)."""
    import json
    per = periods()
    tell = [json.loads(x) for x in open(os.path.join(ROOT, "analysis", "focal", "join", "tellings.jsonl"), encoding="utf-8") if x.strip()]
    firm = {"rebukes", "penalises or exiles", "removes from office"}
    gentle = {"accepts and changes", "explains or persuades", "lets pass or pardons"}
    print("\n== TELLINGS:", len(tell), collections.Counter(t["caliph"] for t in tell).most_common())
    for way in ("all", "strict"):
        sub = [t for t in tell if way in t["ways"]]
        print("\n-- way of counting: %s (%d tellings)" % (way, len(sub)))
        c = collections.Counter((t["caliph"], t["matter"], t["person_kind"]) for t in sub)
        for matter in ("a criticism of the caliph himself", "a measure of the caliph", "an alleged fault of an official", "a request", "other"):
            for cal in ("Umar", "Uthman"):
                row = [(k[2], v) for k, v in c.items() if k[0] == cal and k[1] == matter]
                print("   %-34s %-7s %4d | %s" % (matter, cal, sum(v for _, v in row), "; ".join("%s %d" % (a.replace("a Companion who objects or advises", "Companion").replace("a critic from the provinces", "provincial"), b) for a, b in sorted(row, key=lambda x: -x[1]))))
    print("\n-- by period (all tellings): matter x caliph-period")
    c = collections.Counter()
    for t in tell:
        p = per.get(t["event_id"], {})
        c[(t["matter"], p.get("period") or "undated")] += 1
    cols = ["U1", "U2", "T1", "T2", "straddles", "undated"]
    print("   %-36s %s" % ("", "  ".join("%9s" % x for x in cols)))
    for matter in ("a criticism of the caliph himself", "a measure of the caliph", "an alleged fault of an official", "a request", "other"):
        print("   %-36s %s" % (matter, "  ".join("%9d" % c[(matter, x)] for x in cols)))
    print("\n-- Uthman, criticism of the caliph himself and objections to a measure, by person kind and period")
    c = collections.Counter()
    for t in tell:
        if t["caliph"] == "Uthman" and t["matter"] in ("a criticism of the caliph himself", "a measure of the caliph"):
            p = per.get(t["event_id"], {})
            c[(t["matter"], t["person_kind"], p.get("period") or "undated")] += 1
    for k in sorted({(a, b) for a, b, _ in c}):
        print("   %-34s %-36s %s" % (k[0], k[1], "  ".join("%s %d" % (x, c[(k[0], k[1], x)]) for x in cols)))
    print("\n-- Uthman, single-year events: criticism of the caliph himself by year and kind of person")
    c = collections.Counter()
    for t in tell:
        if t["caliph"] == "Uthman" and t["matter"] == "a criticism of the caliph himself":
            p = per.get(t["event_id"], {})
            if p.get("year_from") and p.get("year_from") == p.get("year_to"):
                c[(p["year_from"], t["person_kind"].replace("a Companion who objects or advises", "Companion").replace("a critic from the provinces", "provincial"))] += 1
    for k, v in sorted(c.items()):
        print("     ", k, v)
    print("\n-- firm share of the answers on the two sides, by caliph and period (tellings)")
    c = collections.defaultdict(lambda: [0, 0])
    for t in tell:
        p = per.get(t["event_id"], {})
        key = (t["caliph"], p.get("period") or "undated")
        if t["response"] in firm:
            c[key][0] += 1
            c[key][1] += 1
        elif t["response"] in gentle:
            c[key][1] += 1
    for k in sorted(c):
        print("     %-8s %-10s %s" % (k[0], k[1], pct(c[k][0], c[k][1])))
    print("\n-- Umar: the tellings in which a person faults the caliph himself")
    for t in tell:
        if t["caliph"] == "Umar" and t["matter"] == "a criticism of the caliph himself":
            print("     [%s] %s | %s | %s | %s" % (t["event_id"], t["person"][:50], t["person_kind"], t["response"], t["summary"][:200]))


INSTR = ["consultation", "public address", "letter of instruction", "appointment", "appointment terms", "removal", "inspection or envoy",
         "complaint heard", "summons to Madinah", "letter of query or reprimand", "wealth recorded or audited",
         "confiscation or sharing of wealth", "punishment", "handling of a critic", "fiscal or legal ruling",
         "stipend or grant decision", "land grant or reserved pasture"]
LEVELS = {"A": {"stated"}, "B": {"stated", "annal"}, "C": {"stated", "annal", "cue-firm", "cue-probable"},
          "D": {"stated", "annal", "cue-firm", "cue-probable", "cue-weak"}}


def part_profile():
    """Shares of the instruments in each period, and how far the periods stand from one another."""
    per = periods()
    ev = {r["event_id"]: r for r in table("evidence/events.csv")}

    def ins(e):
        return {x.strip() for x in e["instruments"].split(";") if x.strip() and x.strip() != "none"}

    def build(level, drop35, sayf):
        groups = collections.defaultdict(list)
        for eid, p in per.items():
            e = ev[eid]
            if e["caliph_acted"] != "true" or p["tier"] not in LEVELS[level] or p["period"] not in ("U1", "U2", "T1", "T2"):
                continue
            if sayf and e["sayf_only"].lower() in ("true", "yes", "1"):
                continue
            if drop35 and p["period"] == "T2" and (p["year_to"] == "35"):
                continue
            groups[p["period"]].append(e)
        prof = {}
        for g, es in groups.items():
            prof[g] = [100.0 * sum(i in ins(e) for e in es) / len(es) for i in INSTR]
        return groups, prof

    def dist(a, b):
        return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5

    for level in ("B", "C", "D"):
        for drop35 in (False, True):
            for sayf in (False, True):
                groups, prof = build(level, drop35, sayf)
                if len(prof) < 4:
                    continue
                n = {g: len(groups[g]) for g in ("U1", "U2", "T1", "T2")}
                d = {(a, b): dist(prof[a], prof[b]) for a in prof for b in prof if a < b}
                print("\n-- level %s%s%s | events %s" % (level, " | T2 without events ending in year 35" if drop35 else "", " | not resting on Sayf alone" if sayf else "", n))
                print("   distance between the periods' shares (percentage points, 17 instruments):")
                print("      Umar early - Umar late %.1f | Umar late - Uthman early %.1f | Umar early - Uthman early %.1f | Uthman early - Uthman late %.1f | Umar late - Uthman late %.1f" % (
                    d[("U1", "U2")], d[("T1", "U2")], d[("T1", "U1")], d[("T1", "T2")], d[("T2", "U2")]))
                if level == "C":
                    for i, name in enumerate(INSTR):
                        print("      %-36s %5.0f %5.0f %5.0f %5.0f" % (name, prof["U1"][i], prof["U2"][i], prof["T1"][i], prof["T2"][i]))


def part_permute():
    """Is the distance between two neighbouring periods larger than chance gives for groups of that size?"""
    import random
    per = periods()
    ev = {r["event_id"]: r for r in table("evidence/events.csv")}

    def vec(es):
        return [100.0 * sum(i in {x.strip() for x in e["instruments"].split(";")} for e in es) / len(es) for i in INSTR]

    def dist(a, b):
        return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5

    rnd = random.Random(20261129)
    for level in ("B", "C", "D"):
        for drop35 in (False, True):
            g = collections.defaultdict(list)
            for eid, p in per.items():
                e = ev[eid]
                if e["caliph_acted"] != "true" or p["tier"] not in LEVELS[level] or p["period"] not in ("U1", "U2", "T1", "T2"):
                    continue
                if drop35 and p["period"] == "T2" and p["year_to"] == "35":
                    continue
                g[p["period"]].append(e)
            print("\n-- level %s%s" % (level, " | T2 without events ending in year 35" if drop35 else ""))
            for a, b, name in (("U1", "U2", "Umar early - Umar late"), ("U2", "T1", "the handover: Umar late - Uthman early"), ("T1", "T2", "Uthman early - Uthman late")):
                seen = dist(vec(g[a]), vec(g[b]))
                pool = g[a] + g[b]
                na = len(g[a])
                more = 0
                sims = []
                for _ in range(4000):
                    rnd.shuffle(pool)
                    d = dist(vec(pool[:na]), vec(pool[na:]))
                    sims.append(d)
                    more += d >= seen
                sims.sort()
                print("   %-42s n %3d and %3d | seen %5.1f | by chance: middle %5.1f, 95th of 100 %5.1f | share of shuffles as large: %.3f" % (
                    name, len(g[a]), len(g[b]), seen, sims[len(sims) // 2], sims[int(len(sims) * 0.95)], more / 4000.0))


def part_team():
    """Who held the four great provinces, year by year, and who had appointed him."""
    rows = table("evidence/officials.csv")
    for prov in ("Kufa", "Basra", "Egypt", "Syria"):
        print("\n== %s: governors recorded with a start year between 17 and 35" % prov)
        sub = [r for r in rows if prov.lower() in r["province"].lower() and "govern" in r["post"].lower()]
        for r in sorted(sub, key=lambda r: (r["start_year"] or "99", r["person"])):
            if r["start_year"] and r["start_year"].isdigit() and not (17 <= int(r["start_year"]) <= 35):
                continue
            print("   %-34s caliph %-7s by %-8s %s-%s | left: %s | kin: %s" % (r["person"][:34], r["caliph"], r["appointed_by"][:8], r["start_year"], r["end_year"], r["how_left"][:40], r["relation_reported"][:50]))


# ---------------------------------------------------------------------------------------------------------
# Parts added 29 Nov 2026 (night) to see what would mend the weak points of thesis A. Exploratory, as above.
# ---------------------------------------------------------------------------------------------------------

_BITS = {}


def bits(e):
    """The seventeen instruments of an event as a row of 0 and 1 (first coding)."""
    b = _BITS.get(e["event_id"])
    if b is None:
        have = {x.strip() for x in e["instruments"].split(";")}
        b = _BITS[e["event_id"]] = tuple(1 if i in have else 0 for i in INSTR)
    return b


def shares(rows):
    """Share of each instrument, in per cent, over rows of 0 and 1."""
    n = float(len(rows))
    return [100.0 * sum(col) / n for col in zip(*rows)]


def gap(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def gap_events(a, b):
    return gap(shares([bits(e) for e in a]), shares([bits(e) for e in b]))


def acting(level="D"):
    """Events in which Umar or Uthman acts: the four periods (dated at the level given), 'undated <caliph>'
    (no date at all) and 'crossing <caliph>' (a date, but one that does not fall inside one of the four periods)."""
    per = periods()
    ev = {r["event_id"]: r for r in table("evidence/events.csv")}
    g = collections.defaultdict(list)
    for eid, p in per.items():
        e = ev[eid]
        if e["caliph_acted"] != "true" or e["caliph"] not in ("Umar", "Uthman"):
            continue
        if p["tier"] in LEVELS[level] and p["period"] in ("U1", "U2", "T1", "T2"):
            g[p["period"]].append(e)
        elif p["tier"] == "none":
            g["undated " + e["caliph"]].append(e)
        else:
            g["crossing " + e["caliph"]].append(e)
    return per, ev, g


def is_critic(e):
    return "handling of a critic" in {x.strip() for x in e["instruments"].split(";")}


def part_dating():
    """How much of each caliph's record of acts carries a date, and what the undated part is made of."""
    per, ev, g = acting("D")
    c = collections.Counter()
    for eid, p in per.items():
        e = ev[eid]
        if e["caliph_acted"] == "true" and e["caliph"] in ("Umar", "Uthman"):
            c[(e["caliph"], p["tier"])] += 1
    tiers = ("stated", "annal", "cue-firm", "cue-probable", "cue-weak", "none")
    print("\n== DATING of the events in which the caliph acts")
    for cal in ("Umar", "Uthman"):
        tot = sum(c[(cal, t)] for t in tiers)
        print("   %-7s %4d events | %s | with a date %s" % (cal, tot, " | ".join("%s %d" % (t, c[(cal, t)]) for t in tiers), pct(tot - c[(cal, "none")], tot)))
    print("   groups at level D:", {k: len(v) for k, v in sorted(g.items())})
    for cal in ("Umar", "Uthman"):
        und = g["undated " + cal]
        top = collections.Counter(i for e in und for i in INSTR if bits(e)[INSTR.index(i)]).most_common(7)
        print("   undated, %s (%d): %s" % (cal, len(und), "; ".join("%s %d" % kv for kv in top)))


def part_bound():
    """Worst cases. Where could the undated events fall, and would the order of the two steps turn round?"""
    import random
    per, ev, g = acting("D")
    print("\n== WORST CASES for the undated events (level D; distance between the periods' shares, percentage points)")
    print("   as dated: Umar early - late %.1f | the handover %.1f | Uthman early - late %.1f" % (
        gap_events(g["U1"], g["U2"]), gap_events(g["U2"], g["T1"]), gap_events(g["T1"], g["T2"])))
    ut = g["undated Uthman"] + g["crossing Uthman"]
    crit = [e for e in ut if is_critic(e)]
    rest = [e for e in ut if not is_critic(e)]
    print("\n   Uthman: %d events undated or not inside one half of the reign (%d undated, %d crossing); %d of them a handling of a critic" % (
        len(ut), len(g["undated Uthman"]), len(g["crossing Uthman"]), len(crit)))
    for name, early, late in (("all of them in his FIRST six years", ut, []), ("all of them in his LAST six years", [], ut),
                              ("the %d critic events in the first six years, the rest in the last" % len(crit), crit, rest),
                              ("the %d critic events in the first six years, the rest left out" % len(crit), crit, []),
                              ("the %d critic events in the last six years, the rest left out" % len(crit), [], crit)):
        h = gap_events(g["U2"], g["T1"] + early)
        w = gap_events(g["T1"] + early, g["T2"] + late)
        print("      %-66s handover %5.1f | early - late %5.1f | %s" % (name, h, w, "order holds" if w > h else "ORDER TURNS ROUND"))
    uu = g["undated Umar"]
    print("\n   Umar: %d undated events" % len(uu))
    print("      %-66s handover %5.1f" % ("all of them in his last six years", gap_events(g["U2"] + uu, g["T1"])))
    print("      %-66s handover %5.1f" % ("all of them in his first years", gap_events(g["U2"], g["T1"])))
    rnd = random.Random(20261129)
    ds = sorted(gap_events(g["U2"] + [e for e in uu if rnd.random() < 0.57], g["T1"]) for _ in range(500))
    print("      %-66s handover middle %.1f, from %.1f to %.1f in 500 draws" % ("spread by the length of the two halves (57% to the last six)", ds[250], ds[0], ds[-1]))
    print("      against Uthman early - late, as dated: %.1f" % gap_events(g["T1"], g["T2"]))


def part_tip():
    """How many of Uthman's undated critic events would have to fall early for the order of the two steps to turn round?"""
    import random
    per, ev, g = acting("D")
    ut = g["undated Uthman"] + g["crossing Uthman"]
    crit = [e for e in ut if is_critic(e)]
    rest = [e for e in ut if not is_critic(e)]
    dated_crit = {k: sum(is_critic(e) for e in g[k]) for k in ("U1", "U2", "T1", "T2")}
    early_share = len(g["T1"]) / float(len(g["T1"]) + len(g["T2"]))
    print("\n== TIPPING POINT (level D). Dated events with a handling of a critic:", dated_crit)
    print("   %d undated or crossing critic events of Uthman; %d other undated or crossing events" % (len(crit), len(rest)))
    rnd = random.Random(20261129)
    DRAWS = 300
    for name, rule in (("the other undated events left out", None), ("the other undated events spread as the dated ones are (%d%% early)" % round(100 * early_share), early_share),
                       ("the other undated events all late", 0.0), ("the other undated events all early", 1.0)):
        print("\n   -- %s" % name)
        first_mid = first_any = None
        line = []
        for k in range(0, len(crit) + 1):
            turned = 0
            hs, ws = [], []
            for _ in range(DRAWS):
                rnd.shuffle(crit)
                e_crit, l_crit = crit[:k], crit[k:]
                if rule is None:
                    e_rest, l_rest = [], []
                else:
                    e_rest = [e for e in rest if rnd.random() < rule]
                    took = set(id(e) for e in e_rest)
                    l_rest = [e for e in rest if id(e) not in took]
                h = gap_events(g["U2"], g["T1"] + e_crit + e_rest)
                w = gap_events(g["T1"] + e_crit + e_rest, g["T2"] + l_crit + l_rest)
                hs.append(h)
                ws.append(w)
                turned += h >= w
            hs.sort()
            ws.sort()
            if first_any is None and turned > 0:
                first_any = k
            if first_mid is None and turned * 2 >= DRAWS:
                first_mid = k
            if k in (0, 5, 10, 15, 20, 26, 39, len(crit)):
                line.append("k=%d: handover %.1f, early-late %.1f, turned in %d%%" % (k, hs[DRAWS // 2], ws[DRAWS // 2], round(100.0 * turned / DRAWS)))
        for x in line:
            print("      " + x)
        print("      the order first turns round in any draw at k = %s; in half the draws at k = %s (of %d)" % (first_any, first_mid, len(crit)))
    print("\n   -- each undated critic event early with a given chance (the other undated events spread as the dated ones are), 2000 draws")
    for label, p in (("as among the dated critic events of Uthman (%d of %d early)" % (dated_crit["T1"], dated_crit["T1"] + dated_crit["T2"]), dated_crit["T1"] / float(dated_crit["T1"] + dated_crit["T2"])),
                     ("one in four", 0.25), ("one in two", 0.5), ("three in four", 0.75)):
        turned = 0
        for _ in range(2000):
            e_crit = [e for e in crit if rnd.random() < p]
            took = set(id(e) for e in e_crit)
            l_crit = [e for e in crit if id(e) not in took]
            e_rest = [e for e in rest if rnd.random() < early_share]
            took = set(id(e) for e in e_rest)
            l_rest = [e for e in rest if id(e) not in took]
            turned += gap_events(g["U2"], g["T1"] + e_crit + e_rest) >= gap_events(g["T1"] + e_crit + e_rest, g["T2"] + l_crit + l_rest)
        print("      %-62s the order turns round in %5.1f%% of draws" % (label, 100.0 * turned / 2000))


# Death years as Khalifah ibn Khayyat's annals give them in the local text (sources/corpus-openiti, annals of 32 and 33).
# A finding aid: each is to be read on the page of the printed edition before the paper leans on it.
DEATHS = (("Abd al-Rahman ibn Awf", re.compile(r"\bAwf\b"), 32), ("Abd Allah ibn Mas'ud", re.compile(r"(?<!Mujashi ibn )Mas'?ud"), 32),
          ("Abu Dharr", re.compile(r"Abu Dharr"), 32), ("al-Abbas ibn Abd al-Muttalib", re.compile(r"(?<![Ii]bn )\bal-Abbas\b"), 33),
          ("al-Miqdad ibn al-Aswad", re.compile(r"Miqdad"), 33))


def part_parallel():
    """Can the undated events of Uthman be placed by what the tradition itself dates: another telling of the same case, or the death of the person named?"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import response_tables as RT
    T, entries, man, occ, agree = RT.occasions_of(ROOT)
    per = periods()
    ev = {r["event_id"]: r for r in table("evidence/events.csv")}
    cases = occ["case_first"]
    ev_cases = collections.defaultdict(set)
    ev_persons = collections.defaultdict(set)
    for i, c in enumerate(cases):
        for t in c["tellings"]:
            ev_cases[T[t]["event_id"]].add(i)
    for t in T.values():
        ev_persons[t["event_id"]].add(t["person"])

    def dated(eid):
        return per[eid]["period"] in ("U1", "U2", "T1", "T2")

    und = [eid for eid, e in ev.items() if e["caliph"] == "Uthman" and e["caliph_acted"] == "true" and not dated(eid)]
    crit = [eid for eid in und if is_critic(ev[eid])]
    print("\n== PLACING the undated events of Uthman by the tradition's own dates")
    print("   undated or not inside one half of the reign, caliph acts: %d | of them a handling of a critic: %d" % (len(und), len(crit)))

    def by_case(eid):
        if eid not in ev_cases:
            return "not in the response reading"
        ps = collections.Counter()
        for ci in ev_cases[eid]:
            for t in cases[ci]["tellings"]:
                e2 = T[t]["event_id"]
                if e2 != eid and dated(e2):
                    ps[per[e2]["period"]] += 1
        if not ps:
            return "in a case with no dated telling"
        if len(ps) == 1:
            return "placed by a dated telling of the same case: " + list(ps)[0]
        return "the dated tellings of the case differ"

    def by_death(eid):
        text = ev[eid]["label"] + " ; " + " ; ".join(sorted(ev_persons.get(eid, ())))
        hits = [(name, year) for name, pat, year in DEATHS if pat.search(text)]
        return min(hits, key=lambda x: x[1]) if hits else None

    for name, eids in (("all %d" % len(und), und), ("the %d critic events" % len(crit), crit)):
        print("\n   -- %s, by another telling of the same case" % name)
        c = collections.Counter(by_case(eid) for eid in eids)
        for k, v in sorted(c.items(), key=lambda x: -x[1]):
            print("      %3d  %s" % (v, k))
    print("\n   -- the %d critic events, by the death of a person named in them (Khalifah's annals)" % len(crit))
    c = collections.Counter()
    both = collections.Counter()
    for eid in crit:
        d = by_death(eid)
        c[("names %s, who died in %d" % d) if d else "no such person named"] += 1
        both[(by_case(eid).split(":")[0], "dead by 32 or 33" if d else "no death year")] += 1
    for k, v in sorted(c.items(), key=lambda x: -x[1]):
        print("      %3d  %s" % (v, k))
    print("\n   -- the two together")
    for k, v in sorted(both.items(), key=lambda x: -x[1]):
        print("      %3d  %s | %s" % (v, k[0], k[1]))
    if "list" in PARTS:
        for eid in crit:
            p = per[eid]
            d = by_death(eid)
            print("      [%s %s-%s] %s | %s | %s" % (p["tier"], p["year_from"], p["year_to"], by_case(eid).replace("placed by a dated telling of the same case: ", "same case "), ("dead by %d" % d[1]) if d else "-", ev[eid]["label"][:100]))


def part_power():
    """Could so few events in Uthman's first six years hide a break at the succession?
    Suppose his early years had really been a blend: a share f of their events like his later years, the rest like
    Umar's later years. Draw as many events as his early years have, and see how far from Umar's later years they fall."""
    import random
    rnd = random.Random(20261129)
    print("\n== DETECTABILITY: what the few events of Uthman's first six years can still tell")
    for level in ("B", "C", "D"):
        per, ev, g = acting(level)
        n = len(g["T1"])
        u2 = [bits(e) for e in g["U2"]]
        base = shares(u2)
        seen = gap(base, shares([bits(e) for e in g["T1"]]))
        for late_name, late_events in (("his last six years", g["T2"]), ("his years 30 to 34", [e for e in g["T2"] if per[e["event_id"]]["year_to"] != "35"])):
            late = [bits(e) for e in late_events]
            print("\n   level %s | %d events in his first six years | seen distance at the handover %.1f | blend towards %s (%d events)" % (level, n, seen, late_name, len(late)))
            for f in (0.0, 0.25, 0.5, 0.75, 1.0):
                ds = []
                for _ in range(2000):
                    rows = [rnd.choice(late) if rnd.random() < f else rnd.choice(u2) for _ in range(n)]
                    ds.append(gap(base, shares(rows)))
                ds.sort()
                below = sum(d <= seen for d in ds)
                print("      f = %.2f: distance middle %5.1f, 5th of 100 %5.1f, 95th %5.1f | as small as seen in %5.1f%% of draws" % (f, ds[1000], ds[100], ds[1900], 100.0 * below / 2000))


def part_checked():
    """What of the first coding has already been read again, and does the period result stand on those codes?"""
    import json
    per = periods()
    ev = {r["event_id"]: r for r in table("evidence/events.csv")}
    D = LEVELS["D"]

    def P(eid):
        p = per[eid]
        return p["period"] if p["tier"] in D and p["period"] in ("U1", "U2", "T1", "T2") else "undated"

    cols = ("U1", "U2", "T1", "T2", "undated")
    yes = lambda v: v.strip().lower() in ("true", "yes", "1")
    C = {r["event_id"]: yes(r["is_consultation"]) for r in table("analysis/consultation.csv")}
    tell = [json.loads(x) for x in open(os.path.join(ROOT, "analysis", "focal", "join", "tellings.jsonl"), encoding="utf-8") if x.strip()]
    has = collections.Counter(t["event_id"] for t in tell)
    sel = {r["event_id"] for r in table("analysis/focal/response-selection.csv")}
    PA = {r["event_id"]: bool(r["act_type"]) and r["act_type"] != "none of these" for r in table("analysis/paired-acts.csv")}
    print("\n== THE FIRST CODING AGAINST THE LATER RE-READINGS (period at level D)")
    c = collections.defaultdict(lambda: [0, 0])
    for eid, ok in C.items():
        c[P(eid)][0] += 1
        c[P(eid)][1] += ok
    print("   consultation (first coding) read again by module C: " + " | ".join("%s %s" % (k, pct(c[k][1], c[k][0])) for k in cols))
    c = collections.defaultdict(lambda: [0, 0, 0])
    for eid, e in ev.items():
        if is_critic(e) and e["caliph"] in ("Umar", "Uthman"):
            k = P(eid)
            c[k][0] += 1
            c[k][1] += eid in sel
            c[k][2] += has[eid] > 0
    print("   handling of a critic (first coding): read again by module R, and an encounter found: " + " | ".join("%s %d read, %s" % (k, c[k][1], pct(c[k][2], c[k][1])) for k in cols))
    c = collections.defaultdict(lambda: [0, 0])
    for eid, ok in PA.items():
        c[P(eid)][0] += 1
        c[P(eid)][1] += ok
    print("   paired acts read again by module P, an act of the kinds confirmed: " + " | ".join("%s %s" % (k, pct(c[k][1], c[k][0])) for k in cols))

    # how much of the dated record has been read again by any focal module
    read = collections.defaultdict(set)
    for name, f, key in (("C", "analysis/consultation.csv", "event_id"), ("P", "analysis/paired-acts.csv", "event_id"), ("X", "analysis/comparisons.csv", "event_id"),
                         ("R", "analysis/focal/response-selection.csv", "event_id")):
        for r in table(f):
            read[r[key]].add(name)
    for f, name in (("analysis/oversight-checks.csv", "M"), ("analysis/growth-decisions.csv", "G"), ("analysis/succession.csv", "S")):
        try:
            for r in table(f):
                if r.get("event_id"):
                    read[r["event_id"]].add(name)
        except IOError:
            print("   (not found: %s)" % f)
    tot = collections.Counter()
    got = collections.Counter()
    for eid, e in ev.items():
        if e["caliph_acted"] == "true" and e["caliph"] in ("Umar", "Uthman") and P(eid) != "undated":
            tot[P(eid)] += 1
            got[P(eid)] += bool(read.get(eid))
    print("   dated events in which the caliph acts, read again by at least one focal module: " + " | ".join("%s %s" % (k, pct(got[k], tot[k])) for k in cols[:4]))

    # the three steps with the two codes that were read again put right (a consultation the re-reading did not confirm is dropped; so is a critic event with no encounter)
    def fixed(e):
        b = list(bits(e))
        eid = e["event_id"]
        if eid in C and not C[eid]:
            b[INSTR.index("consultation")] = 0
        if eid in sel and not has[eid]:
            b[INSTR.index("handling of a critic")] = 0
        return b

    print("\n   the three steps, first coding | with the re-read codes put right | on the two re-read instruments alone | on the fifteen never re-read as a whole")
    ic, ih = INSTR.index("consultation"), INSTR.index("handling of a critic")
    for level in ("B", "C", "D"):
        for drop35 in (False, True):
            _, _, g = acting(level)
            if drop35:
                g["T2"] = [e for e in g["T2"] if per[e["event_id"]]["year_to"] != "35"]
            out = []
            for a, b in (("U1", "U2"), ("U2", "T1"), ("T1", "T2")):
                A0, B0 = shares([bits(e) for e in g[a]]), shares([bits(e) for e in g[b]])
                A1, B1 = shares([fixed(e) for e in g[a]]), shares([fixed(e) for e in g[b]])
                two = gap([A1[ic], A1[ih]], [B1[ic], B1[ih]])
                others = gap([x for i, x in enumerate(A0) if i not in (ic, ih)], [x for i, x in enumerate(B0) if i not in (ic, ih)])
                out.append("%.1f | %.1f | %.1f | %.1f" % (gap(A0, B0), gap(A1, B1), two, others))
            print("      level %s%s: Umar early-late %s  ||  handover %s  ||  Uthman early-late %s" % (level, " without year 35" if drop35 else "", out[0], out[1], out[2]))


def part_series():
    """Year by year: is the record of Uthman's first six years thin in everything, or only in dispute?"""
    per = periods()
    ev = {r["event_id"]: r for r in table("evidence/events.csv")}
    themes = ("LEAD", "OFF", "FIS", "DIS", "ALL")
    for level in ("B", "D"):
        c = collections.defaultdict(collections.Counter)
        for eid, p in per.items():
            if p["tier"] not in LEVELS[level] or not p["year_from"] or p["year_from"] != p["year_to"]:
                continue
            try:
                y = int(float(p["year_from"]))
            except ValueError:
                continue
            e = ev[eid]
            c[y]["all"] += 1
            c[y][p["theme"]] += 1
            if e["caliph_acted"] == "true":
                c[y]["acts"] += 1
                c[y]["critic"] += is_critic(e)
        print("\n== EVENTS BY YEAR (one year only; level %s)" % level)
        print("   %-34s %s" % ("year", " ".join("%3d" % y for y in range(13, 36))))
        for k, name in (("all", "all events"), ("acts", "the caliph acts"), ("critic", "  of which handling of a critic"), ("LEAD", "theme: leading"), ("OFF", "theme: officials"),
                        ("FIS", "theme: finance"), ("DIS", "theme: dissent")):
            print("   %-34s %s" % (name, " ".join("%3d" % c[y][k] for y in range(13, 36))))
        for name, ys in (("Umar 13-17", range(13, 18)), ("Umar 18-23", range(18, 24)), ("Uthman 24-29", range(24, 30)), ("Uthman 30-34", range(30, 35)), ("Uthman 35", (35,))):
            tot = sum(c[y]["all"] for y in ys)
            dis = sum(c[y]["DIS"] for y in ys)
            print("   %-13s events %4d (%.1f a year) | not dissent %4d (%.1f a year) | dissent %4d (%.1f a year)" % (name, tot, tot / float(len(ys)), tot - dis, (tot - dis) / float(len(ys)), dis, dis / float(len(ys))))


def part_size():
    """How much Arabic a second reading of the dated events would have to cover."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import response_common as rc
    per, ev, g = acting("D")
    rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "evidence", "evidence-table.csv"), encoding="utf-8-sig"))}
    evidence = os.path.join(ROOT, "evidence")
    miss = [0]

    def chars(e):
        seen, n = set(), 0
        for rid in [x.strip() for x in e["row_ids"].replace(",", ";").split(";") if x.strip()]:
            r = rows.get(rid)
            if not r or r["scope"] == "out":
                continue
            try:
                t = " ".join(rc.arabic(evidence, r).split())
            except Exception:
                miss[0] += 1
                continue
            if t not in seen:
                seen.add(t)
                n += len(t)
        return n

    print("\n== SIZE of a second reading of the dated events (level D), Arabic characters")
    parts = collections.OrderedDict()
    parts["Umar 13-17"] = g["U1"]
    parts["Umar 18-23"] = g["U2"]
    parts["Uthman 24-29"] = g["T1"]
    parts["Uthman 30-34"] = [e for e in g["T2"] if per[e["event_id"]]["year_to"] != "35"]
    parts["Uthman, year 35"] = [e for e in g["T2"] if per[e["event_id"]]["year_to"] == "35"]
    size = {}
    for k, es in parts.items():
        size[k] = sum(chars(e) for e in es)
        print("   %-16s events %3d | characters %8d | per event %5d | read once, at 3,100 tokens for 1,000 characters: %.2f million tokens" % (
            k, len(es), size[k], size[k] / max(1, len(es)), size[k] * 3.1 / 1e6))
    print("   rows whose text could not be read:", miss[0])
    tot = sum(size.values())
    print("   all five: %d characters, %.2f million tokens read once" % (tot, tot * 3.1 / 1e6))


for part in PARTS:
    if part == "list":
        continue
    {"profile": part_profile, "permute": part_permute, "team": part_team, "acts": part_acts, "compare": part_compare, "works": part_works, "firsts": part_firsts, "dissent": part_dissent, "kinwealth": part_kinwealth, "voice": part_voice,
     "dating": part_dating, "bound": part_bound, "tip": part_tip, "parallel": part_parallel, "power": part_power, "checked": part_checked, "series": part_series, "size": part_size}[part]()
