"""Class every person named as an adviser. No AI involved.
  python -I make_persons_lookup.py <evidence_dir> <analysis_dir> <method_dir>

Writes <method_dir>/persons-lookup.csv, one line per adviser named in consultation-advisers.csv. Classes:
  council_six          one of the six men Umar named to choose his successor (the census has the reports)
  banu_hashim          the Prophet's clan
  kin_of_umar, kin_of_uthman   kinship or clan tie to the caliph, with the basis
  official_of_umar, official_of_uthman   held a governorship, a command of war and prayer, or a deputyship in a
                       province under that caliph AT SOME TIME, by evidence/officials.csv (not necessarily at the
                       moment of the consultation)
The kin and clan sets are ours and are listed below with their basis; every one must be sourced in the paper.
A person may fall in several classes.
"""
import sys, os, csv, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from names import one_spelling
ev, an, md = sys.argv[1], sys.argv[2], sys.argv[3]

SIX = {"Ali ibn Abi Talib", "Uthman ibn Affan", "Abd al-Rahman ibn Awf", "Sa'd ibn Abi Waqqas", "al-Zubayr ibn al-Awwam", "Talhah ibn Ubayd Allah"}
HASHIM = {"Ali ibn Abi Talib": "cousin and son-in-law of the Prophet", "al-Abbas ibn Abd al-Muttalib": "uncle of the Prophet", "Abd Allah ibn Abbas": "son of al-Abbas", "Aqil ibn Abi Talib": "brother of Ali"}
KIN_UMAR = {"Abd Allah ibn Umar": "son", "Hafsah": "daughter", "Ubayd Allah ibn Umar": "son", "Sa'id ibn Zayd": "cousin of Umar, of Banu Adi (genealogy; to source)"}
KIN_UTHMAN = {"al-Walid ibn Uqbah": "brother through his mother (census row R05190, Ibn Sa'd)",
              "Abd Allah ibn Amir": "son of Uthman's maternal uncle (census row R01227, al-Mada'ini in al-Tabari)",
              "Abd Allah ibn Sa'd ibn Abi Sarh": "foster-brother (census rows R05873, R08926, R09189)",
              "Marwan ibn al-Hakam": "cousin (census row R05124, Ibn Sa'd)",
              "Sa'id ibn al-As": "kinsman, of Banu Umayyah (census row R05113, Ibn Sa'd)",
              "Mu'awiyah ibn Abi Sufyan": "of Banu Umayyah, Uthman's clan (genealogy; to source)",
              "al-Hakam ibn Abi al-As": "paternal uncle (genealogy; to source)"}
PROVINCIAL = {"governor", "war and prayer", "deputy"}

off = collections.defaultdict(lambda: collections.defaultdict(set))
for o in csv.DictReader(open(os.path.join(ev, "officials.csv"), encoding="utf-8-sig")):
    if o["post"] in PROVINCIAL and o["province"] not in ("Madinah",) and o["caliph"] in ("Umar", "Uthman"):
        off[one_spelling(o["person"].split(" (")[0])][o["caliph"]].add(o["province"])
adv = collections.Counter()
for a in csv.DictReader(open(os.path.join(an, "consultation-advisers.csv"), encoding="utf-8-sig")):
    adv[a["adviser"]] += 1
rows = []
for p, n in adv.most_common():
    rows.append({"person": p, "mentions": n, "council_six": "y" if p in SIX else "", "banu_hashim": HASHIM.get(p, ""),
                 "kin_of_umar": KIN_UMAR.get(p, ""), "kin_of_uthman": KIN_UTHMAN.get(p, ""),
                 "official_of_umar": "; ".join(sorted(off[p]["Umar"])) if p in off else "", "official_of_uthman": "; ".join(sorted(off[p]["Uthman"])) if p in off else ""})
with open(os.path.join(md, "persons-lookup.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("persons:", len(rows))
for r in rows[:40]:
    print("%-34s %3d six=%-1s hashim=%-1s kinU=%-1s kinT=%-1s offU=%-28s offT=%s" % (r["person"][:34], r["mentions"], r["council_six"], "y" if r["banu_hashim"] else "", "y" if r["kin_of_umar"] else "", "y" if r["kin_of_uthman"] else "", r["official_of_umar"][:28], r["official_of_uthman"][:40]))
