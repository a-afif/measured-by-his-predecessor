"""Build the chronology card used to place undated events. No AI involved.
  python -I make_chronology_card.py <evidence_dir> <analysis_dir> <method_dir>

The card is a list of datable landmarks. The wording of each landmark and the choice of events behind it are ours;
every year on the card is read by this script from the reports of the census, never typed in: years stated in a report,
and the annal a report is filed under when it stands in a narrative section (see assign_periods.py).
Where the reports behind a landmark give different years, the card shows who gives which. Two ranges are kept:
"wide" is every year given; "core" drops a year given by one source only when it lies more than two years from the
median of the years the sources give. Placement uses the core range; the wide range is kept for a sensitivity check.
Writes <method_dir>/chronology-card.md and <method_dir>/chronology-card.json.
"""
import sys, os, csv, json, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assign_periods as AP
sys.stdout.reconfigure(encoding="utf-8")
ev, an, md = sys.argv[1], sys.argv[2], sys.argv[3]

# id, caliph, landmark, events (without the EV- prefix)
MARKS = [
 ("K01", "Umar", "Umar becomes caliph; Khalid ibn al-Walid loses the chief command in Syria and Abu Ubaydah ibn al-Jarrah takes it", ["UMA-OFF-Syria-01-E10", "UMA-OFF-Syria-01-E11", "UMA-LEAD-05-E36"]),
 ("K02", "Umar", "Abu Ubayd al-Thaqafi sent to Iraq", ["UMA-OFF-Basra-01-E35", "UMA-OFF-Persia-01-E01"]),
 ("K03", "Umar", "Sa'd ibn Abi Waqqas given the command in Iraq; al-Qadisiyyah", ["UMA-OFF-genera-02-E20", "UMA-OFF-genera-01-E31", "UMA-LEAD-04-E62", "UMA-LEAD-04-E71"]),
 ("K04", "Umar", "Utbah ibn Ghazwan sent to Basra and its site settled", ["UMA-OFF-Basra-01-E16", "UMA-LEAD-05-E89"]),
 ("K05", "Umar", "Utbah ibn Ghazwan leaves Basra and dies; succession at Basra", ["UMA-OFF-Basra-01-E19", "UMA-OFF-Basra-01-E20"]),
 ("K06", "Umar", "Accusation against al-Mughirah ibn Shu'bah at Basra; Abu Musa al-Ash'ari replaces him there", ["UMA-OFF-Basra-01-E06", "UMA-OFF-Basra-01-E07", "UMA-OFF-Kufa-01-E06"]),
 ("K07", "Umar", "Army moves from al-Mada'in; Kufa founded", ["UMA-LEAD-04-E70", "UMA-OFF-Kufa-01-E30", "UMA-LEAD-02-E61"]),
 ("K08", "Umar", "Umar's journeys to Syria: al-Jabiyah, the peace of Jerusalem (Ilya), and the turn back at Sargh because of the plague", ["UMA-OFF-Madina-01-E30", "UMA-OFF-Madina-01-E49", "UMA-OFF-Madina-01-E53", "UMA-LEAD-06-E30", "UMA-FIS-01-E42", "UMA-LEAD-01-E21", "UMA-LEAD-02-E10"]),
 ("K09", "Umar", "Khalid ibn al-Walid's wealth examined and his removal", ["UMA-OFF-Syria-01-E44", "UMA-OFF-Syria-01-E45"]),
 ("K10", "Umar", "al-Ala ibn al-Hadrami's raid by sea on Fars and his removal from Bahrain", ["UMA-OFF-Arabia-01-E11", "UMA-OFF-Arabia-01-E10"]),
 ("K11", "Umar", "Dating from the Hijrah introduced", ["UMA-LEAD-06-E29", "UMA-LEAD-01-E28"]),
 ("K12", "Umar", "Year of the Ashes (al-Ramadah): famine at Madinah and relief from the provinces", ["UMA-LEAD-06-E38", "UMA-LEAD-05-E14", "UMA-OFF-genera-02-E15"]),
 ("K13", "Umar", "Plague of Amwas and the deaths of officials in Syria (Abu Ubaydah among them)", ["UMA-OFF-Syria-01-E14"]),
 ("K14", "Umar", "Iyad ibn Ghanm over the Jazirah", ["UMA-OFF-Syria-01-E37", "UMA-OFF-Syria-01-E06"]),
 ("K15", "Umar", "Amr ibn al-As marches to Egypt", ["UMA-LEAD-03-E11", "UMA-OFF-Egypt-01-E07"]),
 ("K16", "Umar", "The register (diwan) of stipends set up", ["UMA-FIS-05-E30", "UMA-FIS-02-E15", "UMA-FIS-04-E72", "UMA-FIS-06-E16", "UMA-OFF-genera-01-E36"]),
 ("K17", "Umar", "Abu Hurayrah over Bahrain; Qudamah ibn Maz'un flogged", ["UMA-OFF-Arabia-01-E07", "UMA-OFF-Arabia-01-E20"]),
 ("K18", "Umar", "Hims: Sa'id ibn Amir, then Umayr ibn Sa'd", ["UMA-OFF-Syria-01-E39"]),
 ("K19", "Umar", "Jews of Khaybar removed and the land divided", ["UMA-OFF-genera-01-E09"]),
 ("K20", "Umar", "Kufan complaints against Sa'd ibn Abi Waqqas and the inquiry", ["UMA-OFF-Kufa-01-E33"]),
 ("K21", "Umar", "Ammar ibn Yasir, Abd Allah ibn Mas'ud and Uthman ibn Hunayf sent to Kufa with separate posts", ["UMA-OFF-Kufa-01-E16"]),
 ("K22", "Umar", "Nihawand; al-Nu'man ibn Muqarrin in command", ["UMA-OFF-Kufa-01-E10", "UMA-OFF-Persia-01-E03"]),
 ("K23", "Umar", "Ammar ibn Yasir removed from Kufa; al-Mughirah ibn Shu'bah appointed", ["UMA-OFF-Kufa-01-E17", "UMA-OFF-Kufa-01-E08"]),
 ("K24", "Umar", "Alexandria taken", ["UMA-LEAD-03-E15"]),
 ("K25", "Umar", "Umar forbids Amr ibn al-As to raid Ifriqiya", ["UMA-LEAD-03-E20"]),
 ("K26", "Umar", "Umar's last Hajj, his killing by Abu Lu'lu'ah, and the council of six", ["UMA-OFF-Arabia-01-E21", "UMA-LEAD-01-E88", "UMA-LEAD-02-E24", "UMA-OFF-Madina-01-E25"]),
 ("K27", "Umar", "al-Mada'in and Jalula taken; their spoils divided", ["UMA-FIS-06-E72", "UMA-LEAD-02-E41", "UMA-FIS-05-E15", "UMA-FIS-05-E16"]),
 ("K28", "Umar", "al-Hurmuzan brought before Umar at Madinah", ["UMA-DIS-Persia-01-E01"]),
 ("K29", "Umar", "Umar enlarges the Sacred Mosque at Makkah", ["UMA-OFF-Arabia-01-E26"]),
 ("K30", "Uthman", "Council, pledge to Uthman and his first address; the case of Ubayd Allah ibn Umar; stipends raised", ["UTH-LEAD-01-E01", "UTH-LEAD-02-E27", "UTH-LEAD-02-E28", "UTH-FIS-02-E22", "UTH-FIS-02-E24"]),
 ("K31", "Uthman", "Amr ibn al-As replaced in Egypt by Abd Allah ibn Sa'd ibn Abi Sarh", ["UTH-OFF-Egypt-01-E01", "UTH-OFF-Egypt-01-E03"]),
 ("K32", "Uthman", "Alexandria revolts and Amr ibn al-As retakes it", ["UTH-LEAD-01-E67", "UTH-FIS-01-E58"]),
 ("K33", "Uthman", "Sa'd ibn Abi Waqqas replaced at Kufa by al-Walid ibn Uqbah", ["UTH-OFF-Kufa-01-E03"]),
 ("K34", "Uthman", "Sacred Mosque at Makkah enlarged; protesting householders imprisoned", ["UTH-DIS-Arabia-01-E02"]),
 ("K35", "Uthman", "Ifriqiya expedition under Ibn Abi Sarh; the fifth given to Marwan ibn al-Hakam", ["UTH-OFF-Egypt-01-E12", "UTH-LEAD-01-E13", "UTH-FIS-01-E23", "UTH-FIS-02-E29", "UTH-LEAD-01-E15"]),
 ("K36", "Uthman", "Mu'awiyah's first expedition by sea; Cyprus", ["UTH-LEAD-02-E01", "UTH-LEAD-01-E75", "UTH-FIS-01-E73"]),
 ("K37", "Uthman", "Abu Musa al-Ash'ari removed from Basra; Abd Allah ibn Amir appointed", ["UTH-OFF-Basra-01-E01", "UTH-OFF-Basra-01-E03"]),
 ("K38", "Uthman", "Uthman enlarges the Prophet's mosque and builds al-Zawra", ["UTH-LEAD-02-E42"]),
 ("K39", "Uthman", "Uthman prays the full prayer at Mina", ["UTH-DIS-Arabia-01-E01"]),
 ("K40", "Uthman", "al-Walid ibn Uqbah removed from Kufa after the wine charge; Sa'id ibn al-As appointed", ["UTH-OFF-Kufa-01-E11", "UTH-DIS-Kufa-01-E18", "UTH-OFF-Kufa-01-E19"]),
 ("K41", "Uthman", "Abu Dharr: dispute with Mu'awiyah in Syria, summons to Madinah, departure to al-Rabadhah", ["UTH-OFF-Syria-01-E01", "UTH-DIS-Syria-01-E10", "UTH-DIS-Madina-01-E65"]),
 ("K42", "Uthman", "Death of Abu Dharr at al-Rabadhah", ["UTH-DIS-Madina-01-E67"]),
 ("K43", "Uthman", "Neighbouring provinces joined to Mu'awiyah's command", ["UTH-OFF-Syria-01-E04"]),
 ("K44", "Uthman", "Death of Abd al-Rahman ibn Awf", ["UTH-DIS-Madina-01-E08"]),
 ("K45", "Uthman", "Kufan critics (al-Ashtar and others) sent to Syria and then to Hims", ["UTH-DIS-Kufa-01-E09", "UTH-DIS-Syria-01-E01", "UTH-DIS-Syria-01-E05", "UTH-DIS-Syria-01-E06"]),
 ("K46", "Uthman", "Humran ibn Aban and Amir ibn Abd Qays sent away from Madinah and Basra", ["UTH-DIS-Basra-01-E01", "UTH-DIS-Basra-01-E02"]),
 ("K47", "Uthman", "Opponents correspond; Ali speaks to Uthman; Uthman consults his summoned governors", ["UTH-DIS-genera-01-E05", "BOT-ALL-01-E41", "UTH-OFF-genera-01-E02"]),
 ("K48", "Uthman", "Kufans turn back Sa'id ibn al-As; Abu Musa al-Ash'ari over Kufa", ["UTH-OFF-Kufa-01-E26", "UTH-DIS-Kufa-01-E06"]),
 ("K49", "Uthman", "Groups from Egypt, Kufa and Basra come to Madinah; Dhu Khushub; the siege and the killing of Uthman", ["UTH-OFF-Madina-01-E09", "UTH-OFF-Egypt-01-E28", "UTH-OFF-Arabia-01-E02", "UTH-DIS-Syria-01-E14"]),
 ("K50", "Uthman", "Muhammad ibn Abi Hudhayfah and Muhammad ibn Abi Bakr speak against Uthman in Egypt; the sea battle of Dhat al-Sawari", ["UTH-DIS-Egypt-01-E08", "UTH-DIS-Egypt-01-E07", "UTH-LEAD-01-E18", "UTH-OFF-Egypt-01-E19"]),
]
# Tenures composed from the landmarks: person, post, start landmark, end landmark
TENURES = [
 ("B01", "Abu Ubaydah ibn al-Jarrah", "chief command in Syria", "K01", "K13"),
 ("B02", "Utbah ibn Ghazwan", "Basra", "K04", "K05"),
 ("B03", "Abu Musa al-Ash'ari", "Basra", "K06", "K37"),
 ("B04", "Sa'd ibn Abi Waqqas", "Iraq command, then Kufa (first tenure)", "K03", "K20"),
 ("B05", "Ammar ibn Yasir", "Kufa", "K21", "K23"),
 ("B06", "Amr ibn al-As", "Egypt", "K15", "K31"),
 ("B07", "Sa'd ibn Abi Waqqas", "Kufa (second tenure, under Uthman)", "K30", "K33"),
 ("B08", "al-Walid ibn Uqbah", "Kufa", "K33", "K40"),
 ("B09", "Sa'id ibn al-As", "Kufa", "K40", "K48"),
 ("B10", "Abd Allah ibn Amir", "Basra", "K37", "K49"),
 ("B11", "Abd Allah ibn Sa'd ibn Abi Sarh", "Egypt", "K31", "K49"),
 ("B12", "Mu'awiyah ibn Abi Sufyan", "Syria under Umar, after the plague of Amwas", "K13", "K26"),
 ("B13", "al-Mughirah ibn Shu'bah", "Kufa", "K23", "K30"),
 ("B14", "al-Mughirah ibn Shu'bah", "Basra", "K05", "K06"),
]

E = {e["event_id"]: e for e in csv.DictReader(open(os.path.join(ev, "events.csv"), encoding="utf-8-sig"))}
R = {r["id"]: r for r in csv.DictReader(open(os.path.join(ev, "evidence-table.csv"), encoding="utf-8-sig"))}
SHORT = lambda s: s.split(",")[0]
card, missing = [], []
for kid, cal, text, ids in MARKS:
    by_year, used, nsrc = {}, [], 0
    for i in ids:
        eid = "EV-" + i
        if eid not in E: missing.append(eid); continue
        rs = [R[x.strip()] for x in E[eid]["row_ids"].split(";") if x.strip() in R]
        st, an_ = AP.row_years(rs)
        if not st and not an_: continue
        for y, srcs in st.items(): by_year.setdefault(y, {}).update({SHORT(s): "stated" for s in srcs})
        for y, srcs in an_.items():
            for s in srcs: by_year.setdefault(y, {}).setdefault(SHORT(s), "annal")
        used.append(eid); nsrc = max(nsrc, int(E[eid]["n_sources"] or 0))
    if not by_year: missing.append(kid + " (no dated report)"); continue
    per_source = [y for y, d in by_year.items() for _ in d]
    med = statistics.median(per_source)
    core = [y for y, d in by_year.items() if not (len(d) == 1 and abs(y - med) > 2)] or list(by_year)
    card.append({"id": kid, "caliph": cal, "landmark": text, "year_from": min(core), "year_to": max(core),
                 "wide_from": min(by_year), "wide_to": max(by_year),
                 "years": {str(y): by_year[y] for y in sorted(by_year)},
                 "basis": "stated in a report" if any(v == "stated" for d in by_year.values() for v in d.values()) else "annal placement only",
                 "max_sources": nsrc, "events": used})
card.sort(key=lambda c: (c["caliph"] != "Umar", c["year_from"], c["year_to"], c["id"]))
K = {c["id"]: c for c in card}
ten = []
for bid, person, post, a, b in TENURES:
    if a in K and b in K:
        ten.append({"id": bid, "person": person, "post": post, "start": a, "end": b, "year_from": K[a]["year_from"], "year_to": K[b]["year_to"],
                    "wide_from": K[a]["wide_from"], "wide_to": K[b]["wide_to"]})
if missing: print("MISSING:", missing)
json.dump({"landmarks": card, "tenures": ten}, open(os.path.join(md, "chronology-card.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def span(a, b): return str(a) if a == b else "%d–%d" % (a, b)
def who(c): return "; ".join("%s: %s" % (y, ", ".join("%s%s" % (s, "" if v == "stated" else " (annal)") for s, v in sorted(d.items()))) for y, d in c["years"].items())
L = ["# Chronology card", "",
     "Built by `method/scripts/make_chronology_card.py` from the census. The landmarks and their wording are ours; every year is read from the reports: a year stated in a report, or the annal a report is filed under when it stands in a narrative section. The card is a tool for placing undated reports, not a finding: its years are the tradition's, and several are disputed.", "",
     "**Core and wide.** Where the sources give different years, *wide* is every year given and *core* drops a year given by one source only when it lies more than two years from the median of the years the sources give. Placement uses the core range; the wide range is kept for a sensitivity check.", "",
     "## Landmarks", "", "| Id | Reign | Landmark | Core AH | Wide AH | Who gives which year | Census events |", "| --- | --- | --- | --- | --- | --- | --- |"]
for c in card:
    L.append("| %s | %s | %s | %s | %s | %s | %s |" % (c["id"], c["caliph"], c["landmark"], span(c["year_from"], c["year_to"]), span(c["wide_from"], c["wide_to"]), who(c), ", ".join(c["events"])))
L += ["", "## Tenures composed from the landmarks", "", "A person named as holding the post places a report between the two landmarks.", "",
      "| Id | Person | Post | From | To | Core span AH | Wide span AH |", "| --- | --- | --- | --- | --- | --- | --- |"]
for t in ten:
    L.append("| %s | %s | %s | %s | %s | %s | %s |" % (t["id"], t["person"], t["post"], t["start"], t["end"], span(t["year_from"], t["year_to"]), span(t["wide_from"], t["wide_to"])))
open(os.path.join(md, "chronology-card.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("landmarks %d, tenures %d" % (len(card), len(ten)))
for c in card: print(c["id"], span(c["year_from"], c["year_to"]), "| wide", span(c["wide_from"], c["wide_to"]), "|", c["landmark"][:52], "|", who(c)[:150])
for t in ten: print(t["id"], t["person"], "|", t["post"], "|", span(t["year_from"], t["year_to"]), "| wide", span(t["wide_from"], t["wide_to"]))
