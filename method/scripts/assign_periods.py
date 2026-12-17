"""Assign every event to one of four periods. No AI involved.
  python -I assign_periods.py <evidence_dir> <analysis_dir>

Periods: U1 = Umar 13-17 AH, U2 = Umar 18-23, T1 = Uthman 24-29, T2 = Uthman 30-35.

Dating tiers, from strongest to weakest:
  stated  a report itself gives the year (events.csv, year_basis "stated in a report")
  annal   the report is filed in an annal of al-Tabari or Khalifah, inside a narrative section
  cue     placed by a quoted cue in the Arabic against the chronology card (analysis/cue-dates.csv, if present)
  none    undated

Why "annal" needs a filter: al-Tabari closes each reign with the caliph's lineage, description, conduct, sermons and
elegies, all filed under the year of his death (23 and 35 AH), and Khalifah closes each reign with a list of all its
governors. A report in those sections is not dated by the annal it stands in. The paragraph ranges below were read
off the section headings of the two texts in sources/corpus-openiti/ (paragraph numbers as given by corpus.py).

Writes <analysis_dir>/periods.csv and <evidence_dir>/annal-exclusions.csv, and prints a summary.
"""
import sys, os, re, csv, collections
sys.stdout.reconfigure(encoding="utf-8")

EXCLUDED = {
    "0310Tabari": [
        (9325, 9543, "al-Tabari, annal 23: Umar's lineage, description, family, conduct, sermons, elegies (from 'dhikr nasab Umar' to before 'qissat al-shura')"),
        (10367, 10423, "al-Tabari, annal 35: 'dhikr ba'd siyar Uthman'"),
        (10502, 10525, "al-Tabari, annal 35: Uthman's description, conversion, lineage, family"),
        (10531, 10537, "al-Tabari, annal 35: 'dhikr ba'd khutab Uthman'"),
        (10542, 10595, "al-Tabari, annal 35: elegies"),
    ],
    "0240IbnKhayyat": [
        (478, 491, "Khalifah: list of Umar's governors and officers, filed at his death"),
        (591, 604, "Khalifah: list of Uthman's governors and officers, filed at his death"),
    ],
}
PERIODS = {"Umar": [("U1", 13, 17), ("U2", 18, 23)], "Uthman": [("T1", 24, 29), ("T2", 30, 35)]}
REIGN = {"Umar": (13, 23), "Uthman": (23, 36)}   # Uthman: the council of late 23 AH and the aftermath in 36 belong to his reign's events


def years(s):
    s = re.sub(r"\([^)]*\)", " ", s or "")
    return [int(x) for x in re.findall(r"(?<!\d)(\d{1,2})(?!\d)", s) if 11 <= int(x) <= 37]


def excluded(row):
    for pre, ranges in EXCLUDED.items():
        if row["corpus_file"].startswith(pre):
            ps = [int(x) for x in re.findall(r"\d+", row["paras"])]
            for a, b, why in ranges:
                if any(a <= p <= b for p in ps):
                    return why
    return ""


def period(caliph, lo, hi):
    """Return (period, note). A range is given to a period when at least three quarters of its years fall in it;
    otherwise it 'straddles' the cut and is left out of the period counts."""
    if caliph not in PERIODS:
        return "", "comparison event: no period"
    r0, r1 = REIGN[caliph]
    if hi < r0 or lo > r1:
        return "", "year outside the reign (retrospective or misplaced report)"
    (p1, a1, b1), (p2, a2, b2) = PERIODS[caliph]
    lo, hi = max(lo, a1), min(hi, b2)
    n = hi - lo + 1
    n1 = max(0, min(hi, b1) - lo + 1)
    if n1 == n:
        return p1, ""
    if n1 == 0:
        return p2, ""
    if n1 / n >= 0.75:
        return p1, "range %d-%d: %d of %d years in %s" % (lo, hi, n1, n, p1)
    if (n - n1) / n >= 0.75:
        return p2, "range %d-%d: %d of %d years in %s" % (lo, hi, n - n1, n, p2)
    return "straddles", "range %d-%d crosses the cut" % (lo, hi)


def row_years(rows_of_event, ex_ids=None):
    """Years the reports of one event give: stated in a report, and annal years from narrative sections."""
    st, an_ = collections.defaultdict(set), collections.defaultdict(set)
    for r in rows_of_event:
        for y in years(r["year_AH"]): st[y].add(r["source_key"])
        if not (excluded(r) if ex_ids is None else r["id"] in ex_ids):
            for y in years(r["annal_year"]): an_[y].add(r["source_key"])
    return st, an_


def main(ev, an):
    rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(ev, "evidence-table.csv"), encoding="utf-8-sig"))}
    events = list(csv.DictReader(open(os.path.join(ev, "events.csv"), encoding="utf-8-sig")))
    cue = {}
    cue_path = os.path.join(an, "cue-dates.csv")
    if os.path.exists(cue_path):
        cue = {r["event_id"]: r for r in csv.DictReader(open(cue_path, encoding="utf-8-sig"))}

    ex_rows = []
    for r in rows.values():
        why = excluded(r)
        if why and re.match(r"\d", r["annal_year"].strip() or "x"):
            ex_rows.append({"row_id": r["id"], "source_key": r["source_key"], "paras": r["paras"], "annal_year": r["annal_year"], "section": why})
    with open(os.path.join(ev, "annal-exclusions.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["row_id", "source_key", "paras", "annal_year", "section"]); w.writeheader(); w.writerows(ex_rows)
    ex_ids = {x["row_id"] for x in ex_rows}

    out, stats = [], collections.Counter()
    for e in events:
        rs = [rows[i.strip()] for i in e["row_ids"].split(";") if i.strip() in rows]
        stated_rows = sorted({y for r in rs for y in years(r["year_AH"])})
        annal_ok = sorted({y for r in rs if r["id"] not in ex_ids for y in years(r["annal_year"])})
        annal_bad = sorted({y for r in rs if r["id"] in ex_ids for y in years(r["annal_year"])})
        ys = years(e["year_AH"])
        tier, lo, hi, note = "none", "", "", ""
        if e["year_basis"].startswith("stated") and ys:
            tier, lo, hi = "stated", min(ys), max(ys)
        elif e["year_basis"].startswith("annal") and ys:
            if annal_ok:
                tier, lo, hi = "annal", min(annal_ok), max(annal_ok)
                if (min(ys), max(ys)) != (lo, hi):
                    note = "events.csv had %s; narrative annal rows give %d-%d" % (e["year_AH"], lo, hi)
            elif stated_rows:
                tier, lo, hi = "stated", min(stated_rows), max(stated_rows)
            else:
                stats["annal year dropped (obituary or list section)"] += 1
                note = "annal %s is an obituary or list section, not a date" % ",".join(map(str, annal_bad or ys))
        per, pnote = ("", "")
        if tier != "none":
            per, pnote = period(e["caliph"], lo, hi)
            if not per and e["caliph"] in PERIODS:
                stats["year outside the reign -> undated"] += 1
                tier, lo, hi = "none", "", ""
        c = cue.get(e["event_id"])
        if tier == "none" and c and c.get("year_from", "").strip().isdigit() and c.get("year_to", "").strip().isdigit():
            lo, hi = int(c["year_from"]), int(c["year_to"])
            per, pnote2 = period(e["caliph"], lo, hi)
            if per:
                tier = "cue-" + (c.get("confidence") or "unrated")
                pnote = pnote2
                note = (note + "; " if note else "") + "cue: " + (c.get("cue_type") or "")
            else:
                lo, hi = "", ""
        out.append({"event_id": e["event_id"], "caliph": e["caliph"], "theme": e["theme"], "province": e["province"], "caliph_acted": e["caliph_acted"],
                    "tier": tier, "year_from": lo, "year_to": hi, "period": per if tier != "none" else "",
                    "note": "; ".join(x for x in (note, pnote) if x)})
    with open(os.path.join(an, "periods.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)

    print("rows whose annal year is not a date: %d" % len(ex_rows))
    for k, v in stats.items(): print("  %s: %d" % (k, v))
    for cal in ("Umar", "Uthman"):
        S = [o for o in out if o["caliph"] == cal]
        print("%s: %d events | tier %s" % (cal, len(S), dict(collections.Counter(o["tier"].split("-")[0] for o in S))))
        print("   period (all events): %s" % dict(collections.Counter(o["period"] or "undated" for o in S)))
        print("   period (caliph acts): %s" % dict(collections.Counter(o["period"] or "undated" for o in S if o["caliph_acted"] == "true")))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
