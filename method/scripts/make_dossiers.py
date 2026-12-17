"""Build case dossiers from events.csv and officials.csv for the analysis stage. No AI involved.
  python -I make_dossiers.py <evidence_dir> <analysis_dir>
One dossier per caliph and province group (events on officials and on dissent, plus the tenure list), and thematic
dossiers per caliph for fiscal control and for leadership. Writes <analysis_dir>/dossiers/in/<name>.jsonl and prints the names.
"""
import sys, os, csv, json, re
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
ev, an = sys.argv[1], sys.argv[2]
E = list(csv.DictReader(open(os.path.join(ev, "events.csv"), encoding="utf-8-sig")))
T = list(csv.DictReader(open(os.path.join(ev, "officials.csv"), encoding="utf-8-sig")))
d = os.path.join(an, "dossiers", "in"); os.makedirs(d, exist_ok=True); os.makedirs(os.path.join(an, "dossiers", "out"), exist_ok=True)
for f in os.listdir(d):
    if f.endswith(".jsonl"): os.remove(os.path.join(d, f))
GROUP = {"Kufa": "Kufa", "Basra": "Basra", "Syria": "Syria-Jazirah", "Jazirah": "Syria-Jazirah", "Egypt": "Egypt-Ifriqiya", "Ifriqiya": "Egypt-Ifriqiya",
         "Makkah": "Arabia", "Yemen": "Arabia", "Bahrain-Oman": "Arabia", "Persia-Khurasan": "East", "Armenia-Adharbayjan": "East", "Madinah": "Madinah", "general": "General"}
def yr(v):
    m = re.search(r"\d+", v or ""); return int(m.group(0)) if m else 99
def item(e):
    return {"event_id": e["event_id"], "label": e["label"], "year_AH": e["year_AH"], "year_basis": e["year_basis"], "province": e["province"],
            "caliph_acted": e["caliph_acted"], "instruments": e["instruments"], "persons": e["persons"], "reports": int(e["n_rows"]), "sources": e["sources"],
            "transmitters": e["transmitters"], "sayf_only": e["sayf_only"], "tendency": e["tendency"], "contested": e["contested"], "topos": e["topos"],
            "versions": e["versions"], "differences": e["differences"][:350], "summary": e["summary"][:520]}
slices = defaultdict(list)
for e in E:
    cal = e["caliph"] if e["caliph"] in ("Umar", "Uthman") else None
    th = e["theme"]
    if th == "ALL" or cal is None:
        slices[("Both", "comparisons", "")].append(e); continue
    if th in ("OFF", "DIS"):
        slices[(cal, "officials-and-dissent", GROUP.get(e["province"], "General"))].append(e)
    elif th == "FIS":
        slices[(cal, "fiscal", "")].append(e)
    else:
        slices[(cal, "leadership", "")].append(e)
names = []
for (cal, th, grp), es in sorted(slices.items()):
    es.sort(key=lambda e: (yr(e["year_AH"]), e["event_id"]))
    items = [item(e) for e in es]
    ten = []
    if th == "officials-and-dissent":
        provs = [p for p, g in GROUP.items() if g == grp]
        ten = [{k: t[k] for k in ("tenure_id", "province", "post", "person", "appointed_by", "start_year", "end_year", "how_left", "reason_reported",
                                 "relation_reported", "complaints_or_checks", "conflicts")} for t in T if t["caliph"] == cal and t["province"] in provs]
        for t in ten:
            for k in ("reason_reported", "complaints_or_checks", "conflicts"): t[k] = t[k][:300]
    parts, cur, n = [], [], 0
    for it in items:
        s = len(json.dumps(it, ensure_ascii=False))
        if cur and n + s > 150000: parts.append(cur); cur, n = [], 0
        cur.append(it); n += s
    if cur: parts.append(cur)
    for k, part in enumerate(parts, 1):
        name = "D-%s-%s%s%s" % (cal, th, ("-" + grp) if grp else "", ("-part%d" % k) if len(parts) > 1 else "")
        names.append(name)
        with open(os.path.join(d, name + ".jsonl"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"dossier": name, "caliph": cal, "theme": th, "province_group": grp, "part": "%d of %d" % (k, len(parts)),
                                 "events": len(part), "tenures": len(ten) if k == 1 else 0}, ensure_ascii=False) + "\n")
            if k == 1:
                for t in ten: fh.write(json.dumps({"tenure": t}, ensure_ascii=False) + "\n")
            for it in part: fh.write(json.dumps(it, ensure_ascii=False) + "\n")
        print("%-52s events %4d tenures %3d  %.0f KB" % (name, len(part), len(ten) if k == 1 else 0, os.path.getsize(os.path.join(d, name + ".jsonl")) / 1000))
print(json.dumps(names))
