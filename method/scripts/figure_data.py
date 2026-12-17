"""Numbers behind the paper's figures, computed from the census tables.

Usage:  python -I figure_data.py <evidence_dir> <analysis_dir> <method_dir>

Writes <analysis_dir>/figures/figure-data.json. Definitions follow four_period_tables.py:
dating level C = year stated in a report, or filed in a narrative annal, or placed by a firm or
probable cue; an event counts in a period only when its span lies in one period.
Distances use the al-Thurayya gazetteer (places and route network) in <analysis_dir>/figures/basedata.
"""
import collections
import csv
import heapq
import json
import math
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ev, an, me = sys.argv[1], sys.argv[2], sys.argv[3]


def rd(p):
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


E = {e["event_id"]: e for e in rd(os.path.join(ev, "events.csv"))}
P = {p["event_id"]: p for p in rd(os.path.join(an, "periods.csv"))}
PERS = ["U1", "U2", "T1", "T2"]
LEVEL = {"A": lambda t: t == "stated",
         "B": lambda t: t in ("stated", "annal"),
         "C": lambda t: t in ("stated", "annal", "cue-firm", "cue-probable"),
         "D": lambda t: t != "none"}
CENTRE = {"Madinah", "Makkah"}


def ins(e):
    return {x.strip() for x in e["instruments"].split(";") if x.strip() and x.strip() != "none"}


def acted(e):
    return e["caliph_acted"] == "true"


def dissent(e):
    return e["theme"] == "DIS" or "handling of a critic" in ins(e)


def sel(level, pred):
    out = collections.defaultdict(list)
    for eid, p in P.items():
        e = E[eid]
        if p["period"] in PERS and LEVEL[level](p["tier"]) and pred(e):
            out[p["period"]].append(e)
    return out


out = {}

# ---- 1. flow
rows = rd(os.path.join(ev, "evidence-table.csv"))
scope = collections.Counter(r["scope"] for r in rows)
tiers = collections.Counter(P[eid]["tier"] for eid, e in E.items() if acted(e))
placed = {lev: {k: len(v) for k, v in sel(lev, acted).items()} for lev in "ABCD"}
out["flow"] = {
    "rows": len(rows), "rows_by_scope": dict(scope),
    "works": len({r["source_key"] for r in rows}),
    "events": len(E), "events_caliph_acts": sum(1 for e in E.values() if acted(e)),
    "acts_by_caliph": dict(collections.Counter(e["caliph"] for e in E.values() if acted(e))),
    "acted_by_tier": dict(tiers), "placed_by_level": placed,
    "placed_C_total": sum(placed["C"].values()),
}

# ---- 2. instruments by period, level C
base = sel("C", acted)
n = {k: len(base[k]) for k in PERS}
INSTR = [("Consultation", {"consultation"}), ("Public address", {"public address"}),
         ("Appointment", {"appointment"}), ("Letter of instruction", {"letter of instruction"}),
         ("Removal", {"removal"}), ("Complaint heard", {"complaint heard"}),
         ("Inspector or envoy sent", {"inspection or envoy"}),
         ("Official's wealth audited or shared, or letter of query",
          {"letter of query or reprimand", "wealth recorded or audited", "confiscation or sharing of wealth"}),
         ("Handling of a critic", {"handling of a critic"})]
table = []
for label, keys in INSTR:
    c = {k: sum(1 for e in base[k] if ins(e) & keys) for k in PERS}
    table.append({"label": label, "count": c, "share": {k: round(100.0 * c[k] / n[k], 1) for k in PERS}})
c = {k: sum(1 for e in base[k] if e["province"] in CENTRE) for k in PERS}
table.append({"label": "Set in Madinah or Makkah", "count": c, "share": {k: round(100.0 * c[k] / n[k], 1) for k in PERS}})
out["instruments"] = {"n": n, "rows": table}

# ---- 3. events per year, level C, single-year spans
yr_act, yr_dis = collections.Counter(), collections.Counter()
for eid, p in P.items():
    e = E[eid]
    if e["caliph"] not in ("Umar", "Uthman") or not LEVEL["C"](p["tier"]):
        continue
    if p["year_from"] == "" or p["year_from"] != p["year_to"]:
        continue
    y = int(p["year_from"])
    if acted(e):
        yr_act[y] += 1
    if dissent(e):
        yr_dis[y] += 1
out["per_year"] = {"years": list(range(13, 36)),
                   "caliph_acts": [yr_act[y] for y in range(13, 36)],
                   "dissent": [yr_dis[y] for y in range(13, 36)]}

# ---- 4. advisers by period (dating level D, as in four-periods.md)
C = [r for r in rd(os.path.join(an, "consultation.csv")) if r["is_consultation"] == "True"]
A = [a for a in rd(os.path.join(an, "consultation-advisers.csv")) if a["event_id"] in {r["event_id"] for r in C}]
look = {r["person"]: r for r in rd(os.path.join(me, "persons-lookup.csv"))}
byev = collections.defaultdict(list)
for a in A:
    byev[a["event_id"]].append(a["adviser"])
COLLECTIVE = re.compile(r"the people|the muslims|companions|emigrants|ansar|quraysh|leading men|assembly|notables|men of badr|the army|delegation", re.I)


def per_of(eid, lev="D"):
    p = P.get(eid)
    return p["period"] if p and p["period"] in PERS and LEVEL[lev](p["tier"]) else ""


def classes_of(name, cal):
    lk = look.get(name, {})
    s = set()
    if lk.get("council_six"):
        s.add("six")
    if lk.get("kin_of_" + cal.lower()):
        s.add("kin")
    if lk.get("official_of_" + cal.lower()):
        s.add("official")
    return s


adv = {}
for k in PERS:
    evs = [r for r in C if per_of(r["event_id"]) == k]
    d = {"n": len(evs)}
    for cl in ("official", "six", "kin"):
        d[cl] = sum(1 for r in evs if any(cl in classes_of(nm, r["caliph"]) for nm in byev.get(r["event_id"], [])))
    d["body"] = sum(1 for r in evs if COLLECTIVE.search(r["groups"]))
    adv[k] = d
out["advisers"] = adv
out["consultations"] = {"total": len(C), "by_caliph": dict(collections.Counter(r["caliph"] for r in C)),
                        "topic": {cal: dict(collections.Counter(r["topic"] for r in C if r["caliph"] == cal)) for cal in ("Umar", "Uthman")}}

# ---- 5. comparisons
X = [r for r in rd(os.path.join(an, "comparisons.csv")) if r["is_comparison"] == "True"]
out["comparisons"] = {
    "total": len(X),
    "by_speaker_direction": {sp: dict(collections.Counter(r["direction"] for r in X if r["speaker_side"] == sp))
                             for sp in sorted({r["speaker_side"] for r in X})},
    "theme": dict(collections.Counter(r["theme"] for r in X)),
    "precedent_used_by": dict(collections.Counter(r["precedent_used_by"] for r in X if r["precedent_invoked"] == "True")),
}

# ---- 6. decisions on expansion; acts and their reception
G = [r for r in rd(os.path.join(an, "growth-decisions.csv")) if r["is_expansion_decision"] == "True"]
out["expansion"] = {cal: dict(collections.Counter(r["decision"] for r in G if r["caliph"] == cal)) for cal in ("Umar", "Uthman")}
PA = [r for r in rd(os.path.join(an, "paired-acts.csv")) if r["act_type"] != "none of these"]
OBJ = ("objection at the time", "objection later, among the charges", "both approval and objection")
rec = {}
for t in sorted({r["act_type"] for r in PA}):
    rec[t] = {cal: [sum(1 for r in PA if r["act_type"] == t and r["caliph"] == cal and r["reaction"] in OBJ),
                    sum(1 for r in PA if r["act_type"] == t and r["caliph"] == cal)] for cal in ("Umar", "Uthman")}
out["reception"] = rec

# ---- 7. critical reports about Uthman by transmitter
crit = [e for e in E.values() if "critical" in e["tendency"] and "Uthman" in e["caliph"]]


def tset(e):
    return [x.strip() for x in re.split(r"[;|]", e["transmitters"]) if x.strip()]


def only(e, names):
    ts = tset(e)
    return bool(ts) and all(any(k in t for k in names) for t in ts)


nochain = [e for e in crit if e["no_chain_only"].strip().lower() == "true" or not tset(e)]
rest = [e for e in crit if e not in nochain]
wa = [e for e in rest if only(e, ["Waqidi", "Mikhnaf"])]
rest2 = [e for e in rest if e not in wa]
sayf = [e for e in rest2 if only(e, ["Waqidi", "Mikhnaf", "Kalbi", "Sayf"])]
out["critical"] = {"total": len(crit), "no_chain": len(nochain), "waqidi_or_abu_mikhnaf_only": len(wa),
                   "adds_sayf_or_ibn_al_kalbi": len(sayf), "other_transmitters": len(rest2) - len(sayf)}

# ---- 8. tenures: distinct person, province and post per caliph
off = rd(os.path.join(ev, "officials.csv"))
ten = {}
for cal in ("Umar", "Uthman"):
    rows_c = [o for o in off if o["caliph"] == cal]
    seen = {}
    for o in rows_c:
        k = (o["person"].strip().lower(), o["province"].strip().lower(), o["post"].strip().lower())
        seen.setdefault(k, set()).add(o["how_left"].strip().lower())
    removed = sum(1 for v in seen.values() if any("remov" in x or "dismiss" in x for x in v))
    stated = sum(1 for v in seen.values() if any(x and "not stated" not in x and x != "unknown" for x in v))
    ten[cal] = {"rows": len(rows_c), "distinct": len(seen), "removed": removed, "exit_stated": stated,
                "how_left": dict(collections.Counter(o["how_left"].strip().lower() for o in rows_c).most_common(8))}
out["tenures"] = ten

# ---- 8b. every coded instrument, whole census, by caliph (events in which the caliph acts)
ALL_INSTR = ["consultation", "public address", "letter of instruction", "appointment", "appointment terms", "removal",
             "inspection or envoy", "complaint heard", "summons to Madinah", "letter of query or reprimand",
             "wealth recorded or audited", "confiscation or sharing of wealth", "punishment", "handling of a critic",
             "fiscal or legal ruling", "stipend or grant decision", "land grant or reserved pasture"]


def census(pred):
    d = {}
    for cal in ("Umar", "Uthman"):
        evs = [e for e in E.values() if e["caliph"] == cal and acted(e) and pred(e)]
        d[cal] = {"n": len(evs), "counts": {i: sum(1 for e in evs if i in ins(e)) for i in ALL_INSTR},
                  "centre": sum(1 for e in evs if e["province"] in CENTRE)}
    return d


out["census_instruments"] = census(lambda e: True)
out["census_instruments_not_sayf_alone"] = census(lambda e: e["sayf_only"] != "true")
out["census_instruments_two_sources"] = census(lambda e: int(e["n_sources"] or 0) >= 2)
out["single_source_share"] = round(100.0 * sum(1 for e in E.values() if int(e["n_sources"] or 0) <= 1) / len(E), 1)

# ---- 8c. instruments by period for all codes, with and without events resting on Sayf alone
def by_period(pred):
    b = sel("C", lambda e: acted(e) and pred(e))
    return {"n": {k: len(b[k]) for k in PERS},
            "counts": {i: {k: sum(1 for e in b[k] if i in ins(e)) for k in PERS} for i in ALL_INSTR},
            "centre": {k: sum(1 for e in b[k] if e["province"] in CENTRE) for k in PERS}}


out["period_instruments"] = by_period(lambda e: True)
out["period_instruments_not_sayf_alone"] = by_period(lambda e: e["sayf_only"] != "true")
levB = sel("B", acted)
out["period_instruments_level_B"] = {"n": {k: len(levB[k]) for k in PERS},
                                     "counts": {i: {k: sum(1 for e in levB[k] if i in ins(e)) for k in PERS} for i in ALL_INSTR}}

# ---- 8d. placement rate by caliph, and the garrison towns in the late dissent events
out["placement"] = {cal: {"acts": sum(1 for e in E.values() if e["caliph"] == cal and acted(e)),
                          "placed_C": sum(1 for eid, p in P.items() if E[eid]["caliph"] == cal and acted(E[eid]) and p["period"] in PERS and LEVEL["C"](p["tier"]))}
                    for cal in ("Umar", "Uthman")}
late = [E[eid] for eid, p in P.items() if p["period"] == "T2" and LEVEL["C"](p["tier"]) and dissent(E[eid])]
TOWN = re.compile(r"\b(Egypt|Egyptians?|Kufa|Kufans?|Basra|Basrans?|al-Fustat|Misr)\b", re.I)
named = [e for e in late if TOWN.search(" ".join((e["label"], e["summary"], e["persons"], e["province"])))]
out["late_dissent"] = {"n": len(late), "names_egypt_kufa_or_basra": len(named),
                       "province_field": dict(collections.Counter(e["province"] for e in late).most_common(8))}

# ---- 9. distances from Madinah (al-Thurayya gazetteer)
bd = os.path.join(an, "figures", "basedata")
pl = json.load(open(os.path.join(bd, "althurayya-places.geojson"), encoding="utf-8"))["features"]
coord = {}
for f in pl:
    cd = f["properties"]["cornuData"]
    coord[cd["cornu_URI"]] = (float(cd["coord_lon"]), float(cd["coord_lat"]), cd.get("toponym_search", ""), cd.get("top_type_hom", ""))
routes = json.load(open(os.path.join(bd, "althurayya-routes.json"), encoding="utf-8"))["features"]
graph = collections.defaultdict(list)
for r in routes:
    pr = r["properties"]
    a, b, m = pr.get("sToponym"), pr.get("eToponym"), pr.get("Meter")
    if a and b and m:
        graph[a].append((b, float(m)))
        graph[b].append((a, float(m)))


def dijkstra(src):
    dist = {src: 0.0}
    pq = [(0.0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e18):
            continue
        for v, w in graph.get(u, []):
            nd = d + w
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist


def gc(a, b):
    lon1, lat1, lon2, lat2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(h))


MAD = "MADINA_396E244N_S"
dist = dijkstra(MAD)
TOWNS = [("Madinah", MAD), ("Makkah", "MAKKA_398E213N_S"), ("al-Ta'if", "TAIF_404E212N_S"), ("San'a", "SANA_442E153N_S"),
         ("al-Janad", "JANAD_441E136N_S"), ("Kufa", "KUFA_443E320N_S"), ("Basra", "BASRA_477E304N_S"),
         ("al-Fustat", "FUSTAT_312E300N_S"), ("Damascus", "DIMASHQ_363E335N_S"), ("Hims", "HIMS_367E347N_S"),
         ("Qinnasrin", "QINNASRIN_370E359N_S"), ("Mosul", "MAWSIL_431E363N_S"), ("Alexandria", "ISKANDARIYYA_299E311N_S"),
         ("Barqa", "BARQA_208E323N_S"), ("Qarqisiya", "QARQISIYYA_404E351N_S"), ("Hulwan", "HULWAN_459E344N_S"),
         ("Hamadhan", "HAMADHAN_485E347N_S"), ("al-Rayy", "RAYY_515E356N_S"), ("Isfahan", "ISBAHAN_516E326N_S"),
         ("Istakhr", "ISTAKHR_529E299N_S"), ("Nishapur", "NAYSABUR_587E361N_S"), ("Marw", "MARW_621E376N_S"),
         ("Ardabil", "ARDABIL_483E382N_S"), ("Hajar (al-Bahrayn)", "HAJAR_499E247N_R")]
tw = []
for name, uri in TOWNS:
    if uri not in coord:
        tw.append({"name": name, "uri": uri, "missing": True})
        continue
    lon, lat, top, typ = coord[uri]
    tw.append({"name": name, "uri": uri, "lon": lon, "lat": lat, "gazetteer_name": top, "type": typ,
               "straight_km": round(gc(coord[MAD], (lon, lat))),
               "route_km": round(dist[uri] / 1000.0) if uri in dist else None})
out["towns"] = tw
out["route_network"] = {"nodes": len(graph), "edges": len(routes), "reachable_from_madinah": len(dist)}

os.makedirs(os.path.join(an, "figures"), exist_ok=True)
with open(os.path.join(an, "figures", "figure-data.json"), "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in ("flow", "instruments", "per_year", "advisers", "comparisons", "expansion", "critical", "route_network")}, ensure_ascii=False, indent=None)[:6000])
print()
for t in tw:
    print(t)
