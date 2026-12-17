import csv, json, sys, os
sys.stdout.reconfigure(encoding="utf-8")
root, out = sys.argv[1], sys.argv[2]
csv.field_size_limit(10**9)
O = list(csv.DictReader(open(os.path.join(root, "analysis/oversight-occasions.csv"), encoding="utf-8-sig")))
E = {e["event_id"]: e for e in csv.DictReader(open(os.path.join(root, "evidence/events.csv"), encoding="utf-8-sig"))}
rows = list(csv.DictReader(open(os.path.join(root, "evidence/evidence-table.csv"), encoding="utf-8-sig")))
print(list(rows[0].keys()))
R = {r["id"]: r for r in rows}
K_EXTRA = {
    "Amr ibn al-As: property shared by Ibn Maslamah (reckoning of wealth)": ["EV-UMA-OFF-Egypt-01-E03"],
    "Khalid ibn al-Walid: house searched (reckoning of wealth)": ["EV-UMA-OFF-genera-01-E89"],
    "Abu Musa al-Ash'ari: sealed chest kept back (reckoning of wealth)": ["EV-UMA-OFF-Persia-01-E12"],
    "officials named in a poet's verses: half their wealth taken (reckoning of wealth)": ["EV-UMA-OFF-genera-01-E11", "EV-UMA-OFF-Basra-01-E02", "EV-UMA-OFF-genera-02-E30"],
    "Utbah ibn Abi Sufyan: trading gain taken (reckoning of wealth)": ["EV-UMA-OFF-genera-02-E62"],
    "Mujashi' ibn Mas'ud: winnings taken (reckoning of wealth)": ["EV-UMA-OFF-Basra-01-E33"],
}
occs = []
for o in O:
    if o["class"] == "named" and ("summoned to answer" in o["acts"] or "punished" in o["acts"]):
        occs.append((o["caliph"], o["official"] + ": " + o["matter"] + " [" + o["acts"] + "]", [x.strip() for x in o["events"].split(";") if x.strip()]))
for k, ids in K_EXTRA.items():
    occs.append(("Umar", k, ids))
lines = []
for n, (cal, label, ids) in enumerate(occs, 1):
    lines.append("\n## %d. %s — %s" % (n, cal, label))
    for i in ids:
        e = E[i]
        lines.append("  event %s | works: %s" % (i, e["sources"]))
        for rid in [x.strip() for x in e["row_ids"].split(";") if x.strip()]:
            r = R.get(rid)
            if not r: continue
            ar = (r.get("arabic_snippet") or "")[:200] + " || chain: " + (r.get("chain") or "")[:160] + " || " + (r.get("quote_or_paraphrase") or "")[:140]
            lines.append("    - %s | %s | %s | transmitter: %s | %s" % (rid, r.get("source_key"), r.get("volume_page"), (r.get("transmitter") or "")[:120], ar))
open(out, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print(len(occs), "occasions;", len(lines), "lines")
