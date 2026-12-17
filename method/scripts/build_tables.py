"""Apply the corrections, merge events and tenures, and print the first counts. No AI involved.
  python -I build_tables.py <evidence_dir>
Writes evidence-table.csv (corrected rows, with parallel_group = event id), events.csv, officials.csv, and counts.md.
"""
import sys, os, json, csv, re
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding="utf-8")
ev = sys.argv[1]
tp = os.path.join(ev, "evidence-table.csv")
rows = list(csv.DictReader(open(tp, encoding="utf-8-sig")))
cols = list(rows[0].keys())
byid = {r["id"]: r for r in rows}
def S(v): return [x.strip() for x in (v or "").split(";") if x.strip()]
def J(x): return "; ".join(str(v) for v in x) if isinstance(x, list) else ("" if x is None else str(x))
def load(kind):
    d = os.path.join(ev, kind, "out"); out = []
    for f in sorted(os.listdir(d)):
        for line in open(os.path.join(d, f), encoding="utf-8"):
            line = line.strip()
            if line:
                try: o = json.loads(line); o["_batch"] = f[:-6]; out.append(o)
                except Exception: print("bad JSON in", f)
    return out

# ---- 1. corrections ----
nfix = 0
for f in load("fix"):
    r = byid.get(f.get("id"))
    if not r or f.get("verdict") != "corrected" or "corrected after machine check" in r["notes"]: continue
    r["quote_or_paraphrase"] = f.get("paraphrase", r["quote_or_paraphrase"])
    for k in ("scope", "caliph", "province", "tendency", "year_AH"):
        if f.get(k) not in (None, ""): r[k] = str(f[k])
    for k in ("instrument", "persons"):
        if f.get(k) is not None: r[k] = J(f[k])
    r["notes"] = (r["notes"] + " | " if r["notes"] else "") + "corrected after machine check: " + f.get("explanation", "")
    nfix += 1

# ---- 2. events ----
events = load("events")
assigned = Counter(i for e in events for i in e.get("row_ids", []))
elig = [r["id"] for r in rows if r["scope"] in ("in", "context")]
SAYF = lambda r: r["transmitter"] == "Sayf ibn Umar" or r["source_key"].startswith("Sayf")
LATE_OR_NOCHAIN = {"none", ""}
E = []
for e in events:
    rs = [byid[i] for i in e.get("row_ids", []) if i in byid]
    if not rs: continue
    for r in rs: r["parallel_group"] = e["event_id"]
    tr = sorted({r["transmitter"] for r in rs if r["transmitter"] not in LATE_OR_NOCHAIN})
    src = sorted({r["source_key"] for r in rs})
    tend = Counter(r["tendency"] for r in rs)
    E.append({"event_id": e["event_id"], "theme": e["_batch"].split("-")[2], "label": e.get("label", ""), "caliph": e.get("caliph", ""), "province": e.get("province", ""),
              "year_AH": e.get("year_AH", ""), "year_basis": e.get("year_basis", ""), "caliph_acted": str(bool(e.get("caliph_acted"))).lower(),
              "instruments": J(e.get("instruments", [])), "persons": J(e.get("persons", [])), "n_rows": len(rs), "n_in_rows": sum(1 for r in rs if r["scope"] == "in"),
              "n_sources": len(src), "sources": J(src), "n_transmitters": len(tr), "transmitters": J(tr),
              "sayf_only": str(all(SAYF(r) for r in rs)).lower(), "no_chain_only": str(not tr).lower(),
              "tendency": "; ".join("%s %d" % kv for kv in tend.most_common()), "contested": "y" if any(r["contested (y/n)"] == "y" for r in rs) else "n",
              "topos": "y" if any("topos" in r["flag"] for r in rs) else "n",
              "versions": e.get("versions", ""), "differences": e.get("differences", ""), "summary": e.get("summary", ""), "row_ids": J(e.get("row_ids", []))})
with open(os.path.join(ev, "events.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(E[0].keys())); w.writeheader(); w.writerows(E)
with open(tp, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)

# ---- 3. officials ----
T = []
for t in load("officials"):
    t = {k: (J(v) if isinstance(v, list) else v) for k, v in t.items()}
    t["batch"] = t.pop("_batch"); T.append(t)
tcols = ["tenure_id", "province", "post", "person", "caliph", "appointed_by", "start_year", "end_year", "how_left", "reason_reported", "relation_reported",
         "complaints_or_checks", "conflicts", "row_ids", "notes", "batch"]
with open(os.path.join(ev, "officials.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=tcols, extrasaction="ignore"); w.writeheader(); w.writerows(T)

# ---- 4. counts ----
L = ["# First counts from the census (machine-coded; not findings until verified)\n",
     "Rows corrected after the checks: %d. Events: %d (rows eligible %d; assigned to an event %d; assigned twice %d). Tenures: %d.\n"
     % (nfix, len(E), len(elig), sum(1 for i in elig if assigned[i]), sum(1 for i in elig if assigned[i] > 1), len(T))]
acted = [e for e in E if e["caliph_acted"] == "true" and e["caliph"] in ("Umar", "Uthman")]
def cond(es, c):
    if c == "all": return es
    if c == "no Sayf-only": return [e for e in es if e["sayf_only"] == "false"]
    if c == "two or more sources": return [e for e in es if e["n_sources"] >= 2]
    if c == "named chain, not Sayf-only": return [e for e in es if e["sayf_only"] == "false" and e["no_chain_only"] == "false"]
CONDS = ["all", "no Sayf-only", "named chain, not Sayf-only", "two or more sources"]
L.append("## Events in which the caliph acts, by caliph\n\n| Condition | Umar | Uthman |\n| --- | --- | --- |")
for c in CONDS:
    es = cond(acted, c); L.append("| %s | %d | %d |" % (c, sum(1 for e in es if e["caliph"] == "Umar"), sum(1 for e in es if e["caliph"] == "Uthman")))
INS = ["appointment", "appointment terms", "removal", "rotation", "separation of military and fiscal posts", "inspection or envoy", "complaint heard", "summons to Madinah",
       "Hajj accountability session", "wealth recorded or audited", "confiscation or sharing of wealth", "letter of query or reprimand", "letter of instruction", "punishment",
       "consultation", "public address", "fiscal or legal ruling", "stipend or grant decision", "revenue target or remittance", "land grant or reserved pasture", "handling of a critic"]
L.append("\n## Events by instrument (Umar / Uthman), under each condition\n\n| Instrument | " + " | ".join(CONDS) + " |\n| --- | " + " | ".join("---" for _ in CONDS) + " |")
for i in INS:
    cells = []
    for c in CONDS:
        es = [e for e in cond(acted, c) if i in S(e["instruments"])]
        cells.append("%d / %d" % (sum(1 for e in es if e["caliph"] == "Umar"), sum(1 for e in es if e["caliph"] == "Uthman")))
    L.append("| %s | %s |" % (i, " | ".join(cells)))
L.append("\n## Events in which the caliph acts, by province (Umar / Uthman), all and without Sayf-only\n\n| Province | all | no Sayf-only |\n| --- | --- | --- |")
for p in ["Madinah", "general", "Kufa", "Basra", "Syria", "Jazirah", "Egypt", "Ifriqiya", "Makkah", "Yemen", "Bahrain-Oman", "Persia-Khurasan", "Armenia-Adharbayjan"]:
    a = [e for e in acted if e["province"] == p]; b = cond(a, "no Sayf-only")
    L.append("| %s | %d / %d | %d / %d |" % (p, sum(1 for e in a if e["caliph"] == "Umar"), sum(1 for e in a if e["caliph"] == "Uthman"),
                                             sum(1 for e in b if e["caliph"] == "Umar"), sum(1 for e in b if e["caliph"] == "Uthman")))
L.append("\n## Source profile of events (caliph acts)\n\n| | Umar | Uthman |\n| --- | --- | --- |")
for name, f in (("Sayf-only events", lambda e: e["sayf_only"] == "true"), ("Events with no named transmitter", lambda e: e["no_chain_only"] == "true"),
                ("Events with two or more sources", lambda e: e["n_sources"] >= 2), ("Events with any critical report", lambda e: "critical" in e["tendency"]),
                ("Events marked contested", lambda e: e["contested"] == "y"), ("Events whose versions differ", lambda e: e["versions"] == "differ")):
    u = [e for e in acted if e["caliph"] == "Umar"]; t = [e for e in acted if e["caliph"] == "Uthman"]
    L.append("| %s | %d (%.0f%%) | %d (%.0f%%) |" % (name, sum(map(f, u)), 100 * sum(map(f, u)) / len(u), sum(map(f, t)), 100 * sum(map(f, t)) / len(t)))
L.append("\n## Tenures of officials\n\n| | Umar | Uthman |\n| --- | --- | --- |")
tu = [t for t in T if t.get("caliph") == "Umar"]; tt = [t for t in T if t.get("caliph") == "Uthman"]
L.append("| Tenures recorded | %d | %d |" % (len(tu), len(tt)))
for k in ("removed", "transferred", "died or killed", "resigned", "still in post at the caliph's death", "not stated"):
    L.append("| How left: %s | %d | %d |" % (k, sum(1 for t in tu if t.get("how_left") == k), sum(1 for t in tt if t.get("how_left") == k)))
L.append("| Kinship or tie to the caliph stated in a report | %d | %d |" % (sum(1 for t in tu if t.get("relation_reported")), sum(1 for t in tt if t.get("relation_reported"))))
L.append("| Complaint, inspection, audit, summons or reprimand reported | %d | %d |" % (sum(1 for t in tu if t.get("complaints_or_checks")), sum(1 for t in tt if t.get("complaints_or_checks"))))
L.append("| Rows disagree about the tenure | %d | %d |" % (sum(1 for t in tu if t.get("conflicts")), sum(1 for t in tt if t.get("conflicts"))))
L.append("\nGovernor tenures by province (Umar / Uthman): " + "; ".join("%s %d / %d" % (p, sum(1 for t in tu if t.get("province") == p and t.get("post") in ("governor", "war and prayer")),
         sum(1 for t in tt if t.get("province") == p and t.get("post") in ("governor", "war and prayer"))) for p in ["Kufa", "Basra", "Syria", "Egypt", "Makkah", "Yemen", "Bahrain-Oman", "Persia-Khurasan"]))
open(os.path.join(ev, "counts.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
