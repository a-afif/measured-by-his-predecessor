"""One spelling for each person named as an adviser. No AI involved. Used by build_focal_tables.py and score_focal_second.py."""
import re

def canon(n):
    s = n.strip().lower().replace("'", "").replace("’", "").replace("`", "").replace("ʿ", "").replace("ʾ", "")
    s = re.sub(r"\babdullah\b|\babdallah\b", "abd allah", s); s = re.sub(r"\bubaydullah\b|\bubaydillah\b|\bubaydallah\b", "ubayd allah", s)
    s = re.sub(r"\b(\w+?)ah\b", r"\1a", s); s = re.sub(r"\bb\.\s*", "ibn ", s); s = re.sub(r"\s+", " ", s)
    return s
CANON = ["Ali ibn Abi Talib", "Uthman ibn Affan", "Umar ibn al-Khattab", "Abd al-Rahman ibn Awf", "Sa'd ibn Abi Waqqas", "al-Zubayr ibn al-Awwam", "Talhah ibn Ubayd Allah",
         "Abu Ubaydah ibn al-Jarrah", "Sa'id ibn Zayd", "Mu'adh ibn Jabal", "Ubayy ibn Ka'b", "Zayd ibn Thabit", "Abd Allah ibn Mas'ud", "Abd Allah ibn Abbas", "Abd Allah ibn Umar",
         "al-Abbas ibn Abd al-Muttalib", "Ammar ibn Yasir", "Abu Dharr", "Hudhayfah ibn al-Yaman", "Muhammad ibn Maslamah", "Abu Musa al-Ash'ari", "Amr ibn al-As",
         "Mu'awiyah ibn Abi Sufyan", "al-Mughirah ibn Shu'bah", "Khalid ibn al-Walid", "Sa'id ibn al-As", "Abd Allah ibn Amir", "Abd Allah ibn Sa'd ibn Abi Sarh", "al-Walid ibn Uqbah",
         "Marwan ibn al-Hakam", "Ka'b al-Ahbar", "al-Hurmuzan", "al-Ahnaf ibn Qays", "Aishah", "Hafsah", "Abu Hurayrah", "Anas ibn Malik", "Jarir ibn Abd Allah", "al-Nu'man ibn Muqarrin",
         "Uthman ibn Hunayf", "Salman al-Farisi"]
ALIAS = {canon(c): c for c in CANON}
for short, full in {"ali": "Ali ibn Abi Talib", "uthman": "Uthman ibn Affan", "umar": "Umar ibn al-Khattab", "abd al-rahman": "Abd al-Rahman ibn Awf", "ibn awf": "Abd al-Rahman ibn Awf",
                    "sad": "Sa'd ibn Abi Waqqas", "sad ibn malik": "Sa'd ibn Abi Waqqas", "al-zubayr": "al-Zubayr ibn al-Awwam", "talha": "Talhah ibn Ubayd Allah", "talha ibn ubaydullah": "Talhah ibn Ubayd Allah",
                    "abu ubayda": "Abu Ubaydah ibn al-Jarrah", "muadh": "Mu'adh ibn Jabal", "ubayy": "Ubayy ibn Ka'b", "zayd": "Zayd ibn Thabit", "ibn masud": "Abd Allah ibn Mas'ud",
                    "ibn abbas": "Abd Allah ibn Abbas", "ibn umar": "Abd Allah ibn Umar", "al-abbas": "al-Abbas ibn Abd al-Muttalib", "ammar": "Ammar ibn Yasir", "abu dharr al-ghifari": "Abu Dharr",
                    "hudhayfa": "Hudhayfah ibn al-Yaman", "abu musa": "Abu Musa al-Ash'ari", "abd allah ibn qays": "Abu Musa al-Ash'ari", "amr": "Amr ibn al-As", "muawiya": "Mu'awiyah ibn Abi Sufyan",
                    "al-mughira": "al-Mughirah ibn Shu'bah", "khalid": "Khalid ibn al-Walid", "ibn amir": "Abd Allah ibn Amir", "ibn abi sarh": "Abd Allah ibn Sa'd ibn Abi Sarh",
                    "abd allah ibn sad": "Abd Allah ibn Sa'd ibn Abi Sarh", "abd allah ibn abi sarh": "Abd Allah ibn Sa'd ibn Abi Sarh", "al-walid": "al-Walid ibn Uqbah", "marwan": "Marwan ibn al-Hakam",
                    "kab": "Ka'b al-Ahbar", "al-ahnaf": "al-Ahnaf ibn Qays", "aisha": "Aishah", "aisha bint abi bakr": "Aishah", "hafsa": "Hafsah", "hafsa bint umar": "Hafsah", "abu hurayra": "Abu Hurayrah",
                    "anas": "Anas ibn Malik", "jarir": "Jarir ibn Abd Allah", "jarir ibn abd allah al-bajali": "Jarir ibn Abd Allah", "salman": "Salman al-Farisi", "al-numan": "al-Nu'man ibn Muqarrin",
                    "abd allah ibn al-abbas": "Abd Allah ibn Abbas", "said ibn al-as": "Sa'id ibn al-As"}.items():
    ALIAS[canon(short)] = full

def one_spelling(name):
    return ALIAS.get(canon(name), name.strip())
