"""Dating pass on Uthman's undated critic episodes. The rule is method/dating-pass-rule.md (frozen).

Usage:
  python -I method/scripts/dating_pass.py <root> list
  python -I method/scripts/dating_pass.py <root> dossier <first no.> <last no.>
  python -I method/scripts/dating_pass.py <root> arabic <event id> [<characters a row>]
  python -I method/scripts/dating_pass.py <root> find <regex> [<file name part>] [<hits>]
  python -I method/scripts/dating_pass.py <root> apply

The lead reads the dossiers and writes analysis/dating-pass/decisions.csv (one line an episode). `apply` checks every
line against the rule and runs the two tests the rule fixes. It writes analysis/dating-pass/results.md. Nothing here
changes a census table.
"""
import collections
import csv
import hashlib
import io
import os
import random
import re
import sys

PLACEMENTS = ("early", "late", "on the cut", "no anchor", "conflict")
FIRST, LAST, REIGN = (24, 29), (30, 35), (24, 35)
LEVEL_D = {"stated", "annal", "cue-firm", "cue-probable", "cue-weak"}
LEVEL_C = {"stated", "annal", "cue-firm", "cue-probable"}
INSTR = ["consultation", "public address", "letter of instruction", "appointment", "appointment terms", "removal", "inspection or envoy",
         "complaint heard", "summons to Madinah", "letter of query or reprimand", "wealth recorded or audited",
         "confiscation or sharing of wealth", "punishment", "handling of a critic", "fiscal or legal ruling",
         "stipend or grant decision", "land grant or reserved pasture"]
STRIP = re.compile(u"[ً-ْـ]")


# ----------------------------------------------------------------------------------------------- placing (tested)

def place(lo, hi, anchored):
    if not anchored:
        return "no anchor"
    if hi <= FIRST[1]:
        return "early"
    if lo >= LAST[0]:
        return "late"
    return "on the cut"


def intersect(ranges):
    lo = max(a for a, _ in ranges)
    hi = min(b for _, b in ranges)
    return (lo, hi) if lo <= hi else None


def chance_early(lo, hi):
    lo, hi = max(lo, REIGN[0]), min(hi, REIGN[1])
    early = max(0, min(hi, FIRST[1]) - lo + 1)
    return early / float(hi - lo + 1)


def parse_range(s):
    parts = [int(x) for x in re.split(u"[-–]", s.strip()) if x.strip()]
    return (parts[0], parts[-1])


def check_decision(row):
    bad = []
    p = row.get("placement", "")
    anchors = [a for a in (row.get("anchors") or "").split(";") if a.strip()]
    if p not in PLACEMENTS:
        return ["placement %r is not one of %s" % (p, ", ".join(PLACEMENTS))]
    if not (row.get("reason") or "").strip():
        bad.append("no reason given")
    for a in anchors:
        if a.strip().split("|")[0].strip() not in ("A1", "A2", "A3"):
            bad.append("anchor without a type A1, A2 or A3: %r" % a.strip()[:40])
    if p == "conflict":
        if len(anchors) < 2:
            bad.append("a conflict needs the two anchors that disagree")
        return bad
    try:
        lo, hi = int(row["year_from"]), int(row["year_to"])
    except (KeyError, ValueError):
        return bad + ["year_from and year_to must be years"]
    if lo > hi:
        bad.append("year_from after year_to")
    want = place(lo, hi, anchored=bool(anchors))
    if want != p:
        bad.append("placement %r, but the range %d-%d with %s gives %r" % (p, lo, hi, "anchors" if anchors else "no anchor", want))
    return bad


# ----------------------------------------------------------------------------------------------- data

def table(root, name):
    return list(csv.DictReader(io.open(os.path.join(root, name), encoding="utf-8-sig")))


def load(root):
    per = {r["event_id"]: r for r in table(root, "analysis/periods.csv")}
    ev = {r["event_id"]: r for r in table(root, "evidence/events.csv")}
    return per, ev


def instruments(e):
    return {x.strip() for x in e["instruments"].split(";") if x.strip()}


def dated_d(p):
    return p["tier"] in LEVEL_D and p["period"] in ("U1", "U2", "T1", "T2")


def episodes(root, per=None, ev=None):
    if per is None:
        per, ev = load(root)
    out = [eid for eid, e in ev.items() if e["caliph"] == "Uthman" and e["caliph_acted"] == "true"
           and "handling of a critic" in instruments(e) and not dated_d(per[eid])]
    return sorted(out)


# ----------------------------------------------------------------------------------------------- reading aids

def persons_of(e):
    return [x.strip() for x in e["persons"].split(";") if x.strip()]


WORD = re.compile(r"[A-Za-z']{4,}")
STOP = {"uthman", "with", "from", "after", "that", "this", "them", "their", "about", "over", "into", "when", "they", "ibn", "abd", "allah", "abi", "abu"}


def words(s):
    return {w.lower() for w in WORD.findall(s)} - STOP


ANCHOR_TERMS = re.compile(u"سنة|حصر|محصور|حوصر|الدار|الشام|سير|نفى|نفي|الربذة|مرض|مريض|عاده|عوده|مات|توفي|دفن|جنازة|الموسم|حج|منى|عرفة"
                          u"|عامل|أمير|امير|والي|استعمل|عزل|سعيد بن العاص|الوليد|ابن عامر|ابن أبي سرح|ابن ابي سرح|معاوية|أبو موسى|ابو موسى|الأشتر|الاشتر|مصر|الكوفة|البصرة")


def arabic_of_row(root, r):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import response_common as rc
    return " ".join(rc.arabic(os.path.join(root, "evidence"), r).split())


def dossier(root, first, last):
    per, ev = load(root)
    eps = episodes(root, per, ev)
    rows = {r["id"]: r for r in table(root, "evidence/evidence-table.csv")}
    cue = {r["event_id"]: r for r in table(root, "analysis/cue-dates.csv")}
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import response_tables as RT
    T, entries, man, occ, agree = RT.occasions_of(root)
    cases = occ["case_first"]
    case_of = collections.defaultdict(set)
    for i, c in enumerate(cases):
        for t in c["tellings"]:
            case_of[T[t]["event_id"]].add(i)
    tell_of = collections.defaultdict(list)
    for t in T.values():
        tell_of[t["event_id"]].append(t)
    pindex = collections.defaultdict(set)
    for eid, e in ev.items():
        for p in persons_of(e):
            pindex[p].add(eid)
    for n, eid in enumerate(eps, 1):
        if not (first <= n <= last):
            continue
        e, p = ev[eid], per[eid]
        print("\n=== %d. %s | tier %s %s-%s | %s" % (n, eid, p["tier"], p["year_from"], p["year_to"], e["label"]))
        print("   persons: %s" % e["persons"][:200])
        print("   works: %s | transmitters: %s" % (e["sources"][:120], e["transmitters"][:110]))
        print("   summary: %s" % e["summary"][:300].replace("\n", " "))
        c = cue.get(eid)
        if c:
            print("   module D: %s %s-%s (wide %s-%s) %s | refs %s | %s | %s" % (c["placement"], c["year_from"], c["year_to"], c["wide_from"], c["wide_to"], c["confidence"], c["refs"][:40], c["cue_quote"][:90], c["cue_explained"][:160]))
        for rid in [x.strip() for x in e["row_ids"].replace(",", ";").split(";") if x.strip()]:
            r = rows.get(rid)
            if not r:
                continue
            print("   row %s | %s %s | year %s annal %s | %s | %s" % (rid, r["source_key"].split(",")[0], r["volume_page"], r["year_AH"] or "-", r["annal_year"] or "-", r["transmitter"][:45], r["scope"]))
        for t in tell_of.get(eid, []):
            print("   told: %s (%s) | %s | %s" % (t["person"][:40], t["person_kind"][:24], t["matter"][:32], t["response"]))
        for ci in sorted(case_of.get(eid, ())):
            peers = sorted({T[t]["event_id"] for t in cases[ci]["tellings"]} - {eid})
            for x in peers:
                q = per[x]
                print("   same case (module R): %s | %s %s-%s %s | %s" % (x, q["tier"], q["year_from"], q["year_to"], q["period"], ev[x]["label"][:80]))
        mine, w = set(persons_of(e)), words(e["label"])
        cand = collections.Counter()
        for pp in mine:
            for x in pindex[pp]:
                if x != eid and per[x]["tier"] in LEVEL_C and ev[x]["caliph"] in ("Uthman", "both"):
                    cand[x] += 1
        scored = sorted(cand, key=lambda x: -(cand[x] + len(w & words(ev[x]["label"]))))
        for x in scored[:5]:
            q = per[x]
            print("   shares %d person(s) and %d word(s): %s | %s %s-%s | %s" % (cand[x], len(w & words(ev[x]["label"])), x, q["tier"], q["year_from"], q["year_to"], ev[x]["label"][:80]))
        shown, seen = 0, set()
        for rid in [x.strip() for x in e["row_ids"].replace(",", ";").split(";") if x.strip()]:
            r = rows.get(rid)
            if not r or r["scope"] == "out":
                continue
            try:
                text = STRIP.sub("", arabic_of_row(root, r))
            except Exception:  # noqa: BLE001
                continue
            for m in ANCHOR_TERMS.finditer(text):
                key = (m.group(0), rid)
                if key in seen or shown >= 6:
                    continue
                seen.add(key)
                shown += 1
                print("   [%s] ...%s..." % (rid, text[max(0, m.start() - 55):m.end() + 55]))


def arabic(root, eid, limit):
    per, ev = load(root)
    rows = {r["id"]: r for r in table(root, "evidence/evidence-table.csv")}
    seen = set()
    for rid in [x.strip() for x in ev[eid]["row_ids"].replace(",", ";").split(";") if x.strip()]:
        r = rows.get(rid)
        if not r or r["scope"] == "out":
            continue
        t = arabic_of_row(root, r)
        if t in seen:
            continue
        seen.add(t)
        print("\n--- %s | %s %s | %s" % (rid, r["source_key"], r["volume_page"], r["transmitter"][:60]))
        print(t[:limit] + (" [...]" if len(t) > limit else ""))


def find(root, pattern, part, hits):
    d = os.path.join(root, "sources", "corpus-openiti")
    rx = re.compile(pattern)
    pm = re.compile(r"PageV(\d+)P(\d+)")
    n = 0
    for f in sorted(os.listdir(d)):
        if f.endswith(".md") or (part and part not in f):
            continue
        t = STRIP.sub("", io.open(os.path.join(d, f), encoding="utf-8").read())
        for m in rx.finditer(t):
            marks = list(pm.finditer(t, max(0, m.start() - 20000), m.start()))
            page = ("%s/%s" % (int(marks[-1].group(1)), int(marks[-1].group(2)))) if marks else "?"
            print("   %s | page mark before: %s | ...%s..." % (f.split(".")[0], page, t[max(0, m.start() - 90):m.end() + 140].replace("\n", " ")))
            n += 1
            if n >= hits:
                return


# ----------------------------------------------------------------------------------------------- the tests of the rule

def bits(e):
    have = instruments(e)
    return tuple(1 if i in have else 0 for i in INSTR)


def shares(rows):
    n = float(len(rows))
    return [100.0 * sum(col) / n for col in zip(*rows)]


def gap(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def read_decisions(root, eps):
    path = os.path.join(root, "analysis", "dating-pass", "decisions.csv")
    rows = table(root, "analysis/dating-pass/decisions.csv") if os.path.exists(path) else []
    problems, got = [], {}
    for r in rows:
        for b in check_decision(r):
            problems.append("%s: %s" % (r.get("event_id"), b))
        if r["event_id"] in got:
            problems.append("%s: decided twice" % r["event_id"])
        got[r["event_id"]] = r
    for eid in eps:
        if eid not in got:
            problems.append("%s: no decision" % eid)
    for eid in got:
        if eid not in eps:
            problems.append("%s: not one of the episodes" % eid)
    return got, problems


def frozen_ok(root):
    f = io.open(os.path.join(root, "method", "dating-pass-rule.frozen"), encoding="utf-8").read().split()[0]
    h = hashlib.sha256(io.open(os.path.join(root, "method", "dating-pass-rule.md"), "rb").read()).hexdigest()
    return f == h


def apply(root):
    if not frozen_ok(root):
        sys.exit("the rule file has changed since it was frozen: add a dated amendment and freeze again before applying")
    per, ev = load(root)
    eps = episodes(root, per, ev)
    dec, problems = read_decisions(root, eps)
    if problems:
        print("\n".join(problems))
        sys.exit("%d problem(s): nothing applied" % len(problems))
    g = collections.defaultdict(list)
    for eid, p in per.items():
        e = ev[eid]
        if e["caliph_acted"] != "true" or e["caliph"] not in ("Umar", "Uthman"):
            continue
        if dated_d(p):
            g[p["period"]].append(e)
        elif e["caliph"] == "Uthman" and eid not in dec:
            g["other undated"].append(e)
    placed = collections.defaultdict(list)
    for eid, d in dec.items():
        placed[d["placement"]].append(eid)
    early = [ev[x] for x in placed["early"]]
    late = [ev[x] for x in placed["late"]]
    loose = [ev[x] for x in placed["on the cut"] + placed["no anchor"] + placed["conflict"]]
    U2 = [bits(e) for e in g["U2"]]
    T1 = [bits(e) for e in g["T1"]] + [bits(e) for e in early]
    T2 = [bits(e) for e in g["T2"]] + [bits(e) for e in late]
    rest = [bits(e) for e in g["other undated"]]
    dated_early_share = len(g["T1"]) / float(len(g["T1"]) + len(g["T2"]))
    out = []
    say = out.append
    say("# Dating pass: results")
    say("")
    say("Built by `python -I method/scripts/dating_pass.py . apply` from `analysis/dating-pass/decisions.csv` under the frozen rule `method/dating-pass-rule.md`. Exploratory; the told layer; the first coding of the instruments.")
    say("")
    say("## The 52 episodes")
    say("")
    for k in PLACEMENTS:
        say("- %s: %d" % (k, len(placed[k])))
    say("")
    say("## Test 1: the order of the two steps (level D)")
    say("")
    say("Dated events: Umar 18-23 %d; Uthman 24-29 %d; 30-35 %d. Placed episodes: early %d, late %d. Not placed (on the cut, no anchor, conflict): %d. Other undated or crossing events of Uthman: %d." % (
        len(g["U2"]), len(g["T1"]), len(g["T2"]), len(early), len(late), len(loose), len(rest)))
    say("")
    say("| the other undated events | handover | Uthman early to late | order |")
    say("| --- | --- | --- | --- |")
    rnd = random.Random(20261129)

    def one(t1, t2):
        return gap(shares(U2), shares(t1)), gap(shares(t1), shares(t2))

    worst_turns = False
    for label, mode in (("left out", "out"), ("spread as the dated ones are (%d%% early), median of 300 draws" % round(100 * dated_early_share), "spread"), ("all late", "late"), ("all early", "early")):
        base1 = T1 + [bits(e) for e in loose]
        if mode in ("out", "late", "early"):
            t1 = base1 + (rest if mode == "early" else [])
            t2 = T2 + (rest if mode == "late" else [])
            h, w = one(t1, t2)
            turned = h >= w
            say("| %s | %.1f | %.1f | %s |" % (label, h, w, "turns round" if turned else "holds"))
        else:
            hs, ws, tn = [], [], 0
            for _ in range(300):
                pick = [rnd.random() < dated_early_share for _ in rest]
                t1 = base1 + [b for b, k in zip(rest, pick) if k]
                t2 = T2 + [b for b, k in zip(rest, pick) if not k]
                h, w = one(t1, t2)
                hs.append(h)
                ws.append(w)
                tn += h >= w
            hs.sort()
            ws.sort()
            turned = tn * 2 >= 300
            say("| %s | %.1f | %.1f | turns round in %d%% of draws |" % (label, hs[150], ws[150], round(100.0 * tn / 300)))
        worst_turns = worst_turns or turned
    say("")
    say("Every episode not placed is put in the first half in this table (the worst case for thesis A).")
    say("")
    tn = 0
    chances = []
    for e in loose:
        d = dec[e["event_id"]]
        if d["placement"] == "conflict" or not d["year_from"]:
            chances.append(chance_early(*REIGN))
        else:
            chances.append(chance_early(int(d["year_from"]), int(d["year_to"])))
    for _ in range(2000):
        t1, t2 = list(T1), list(T2)
        for e, c in zip(loose, chances):
            (t1 if rnd.random() < c else t2).append(bits(e))
        pick = [rnd.random() < dated_early_share for _ in rest]
        t1 += [b for b, k in zip(rest, pick) if k]
        t2 += [b for b, k in zip(rest, pick) if not k]
        h, w = one(t1, t2)
        tn += h >= w
    say("Each episode not placed put in the first half with the chance its range gives (no anchor or conflict: one in two), the other undated events spread as the dated ones are: the order turns round in %.1f%% of 2,000 draws." % (100.0 * tn / 2000))
    say("")
    say("## Test 2: critic episodes a year")
    say("")

    def yrs(eid):
        p = per[eid]
        return int(float(p["year_from"])), int(float(p["year_to"]))

    lowF = sum(1 for e in g["T1"] if "handling of a critic" in instruments(e)) + len(early)
    highF = lowF + len(loose)
    t2c = [e for e in g["T2"] if "handling of a critic" in instruments(e)]
    low34 = sum(1 for e in t2c if yrs(e["event_id"])[1] <= 34) + sum(1 for e in late if int(dec[e["event_id"]]["year_to"]) <= 34)
    high34 = low34 + sum(1 for e in t2c if yrs(e["event_id"])[0] <= 34 < yrs(e["event_id"])[1]) \
        + sum(1 for e in late if int(dec[e["event_id"]]["year_from"]) <= 34 < int(dec[e["event_id"]]["year_to"])) + len(loose)
    low35 = len(t2c) + len(late)
    high35 = low35 + len(loose)
    say("| | lowest | highest | a year, lowest | a year, highest |")
    say("| --- | --- | --- | --- | --- |")
    say("| 24-29 | %d | %d | %.1f | %.1f |" % (lowF, highF, lowF / 6.0, highF / 6.0))
    say("| 30-34 | %d | %d | %.1f | %.1f |" % (low34, high34, low34 / 5.0, high34 / 5.0))
    say("| 30-35 | %d | %d | %.1f | %.1f |" % (low35, high35, low35 / 6.0, high35 / 6.0))
    say("")
    say("## Checks beside the rule (added after the decisions were written; not part of the frozen rule)")
    say("")
    q75 = collections.Counter()
    for eid, d in dec.items():
        if d["placement"] in ("conflict",) or not d["year_from"]:
            q75["not placed"] += 1
            continue
        lo, hi = int(d["year_from"]), int(d["year_to"])
        if d["placement"] == "no anchor":
            q75["not placed"] += 1
            continue
        c = chance_early(lo, hi)
        q75["early" if c >= 0.75 else ("late" if c <= 0.25 else "not placed")] += 1
    say("- **By the census's own rule for periods** (a range goes to a half when three quarters of its years lie in it, `assign_periods.py`): early %d, late %d, not placed %d." % (q75["early"], q75["late"], q75["not placed"]))
    judged = [eid for eid, d in dec.items() if d.get("judgement", "n").strip().lower() == "y"]
    say("- **Placements that rest on a judgement of the lead** (marked y): %d (%s). With these set aside (treated as having no anchor):" % (len(judged), ", ".join(dec[x]["no"] for x in sorted(judged, key=lambda x: int(dec[x]["no"])))))
    loose_j = loose + [ev[x] for x in judged if dec[x]["placement"] in ("early", "late")]
    T1j = [bits(e) for e in g["T1"]] + [bits(ev[x]) for x in placed["early"] if x not in judged]
    T2j = [bits(e) for e in g["T2"]] + [bits(ev[x]) for x in placed["late"] if x not in judged]
    tn = 0
    ch = []
    for e in loose_j:
        d = dec[e["event_id"]]
        ch.append(chance_early(*REIGN) if (e["event_id"] in judged or d["placement"] == "conflict" or not d["year_from"]) else chance_early(int(d["year_from"]), int(d["year_to"])))
    for _ in range(2000):
        t1, t2 = list(T1j), list(T2j)
        for e, c in zip(loose_j, ch):
            (t1 if rnd.random() < c else t2).append(bits(e))
        pick = [rnd.random() < dated_early_share for _ in rest]
        t1 += [b for b, k in zip(rest, pick) if k]
        t2 += [b for b, k in zip(rest, pick) if not k]
        h, w = one(t1, t2)
        tn += h >= w
    say("  the order turns round in %.1f%% of 2,000 draws (chances as in test 1)." % (100.0 * tn / 2000))
    say("")
    say("## What follows, by the rule")
    say("")
    if len(early) >= 10:
        verdict = "Ten or more episodes are placed early: thesis A as worded in 4.5 falls, and the paper is thesis B."
    elif not worst_turns:
        verdict = "Fewer than ten are placed early and the worst case keeps the order in every variant: the weak point is mended."
    else:
        ok2 = highF / 6.0 < low34 / 5.0
        verdict = ("Fewer than ten are placed early, but the worst case turns the order in at least one variant: thesis A is not settled, and the paper may not rest on the order of the two steps. "
                   + ("Test 2 holds (the highest rate for 24-29 is below the lowest for 30-34), so the paper may rest on the rate of critic episodes a year." if ok2 else
                      "Test 2 does not hold (the highest rate for 24-29 is not below the lowest for 30-34)."))
    say(verdict)
    say("")
    say("## The decisions")
    say("")
    say("| No. | Event | Range | Placement | Anchors |")
    say("| --- | --- | --- | --- | --- |")
    for n, eid in enumerate(eps, 1):
        d = dec[eid]
        rng = ("%s-%s" % (d["year_from"], d["year_to"])) if d["year_from"] else "-"
        say("| %d | %s | %s | %s | %s |" % (n, eid, rng, d["placement"], d["anchors"].replace("|", ", ")[:220]))
    text = "\n".join(out) + "\n"
    io.open(os.path.join(root, "analysis", "dating-pass", "results.md"), "w", encoding="utf-8", newline="\n").write(text)
    print(text[:text.index("## The decisions")])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root, cmd = os.path.abspath(sys.argv[1]), sys.argv[2]
    if cmd == "list":
        per, ev = load(root)
        for n, eid in enumerate(episodes(root, per, ev), 1):
            p = per[eid]
            print("%2d  %-28s %-12s %3s-%-3s %s" % (n, eid, p["tier"], p["year_from"], p["year_to"], ev[eid]["label"][:90]))
    elif cmd == "dossier":
        dossier(root, int(sys.argv[3]), int(sys.argv[4]))
    elif cmd == "arabic":
        arabic(root, sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1500)
    elif cmd == "find":
        find(root, sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "", int(sys.argv[5]) if len(sys.argv) > 5 else 12)
    elif cmd == "apply":
        apply(root)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
