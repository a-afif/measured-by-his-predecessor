# The search strings of the study, written for Scopus and Web of Science

Written 17 Dec 2026. Not yet run: Scopus and Web of Science were not searched (the article says so in section 3.5).
These are the fifteen strings run in OpenAlex on 15 Nov 2026 (`method/search-log.md`), with the same words, written
in the syntax of each database, so that anyone with access can run them and log the result in the same way.

**How to run.**

- Scopus: Advanced document search. Paste the string, run it, and note the number of documents found.
- Web of Science: Core Collection, Advanced Search. Paste the string, run it, and note the number of results.
- For each string, note the date, the database, the number of hits, and the export file (RIS or CSV, all records).
- Then screen the new records as in `method/search-log.md`: by title first, then by abstract. A record found in
  OpenAlex already has its decision in `method/search-results.csv`.

`TITLE-ABS-KEY` in Scopus and `TS=` in Web of Science both search the title, the abstract and the keywords. That is
the nearest match to the OpenAlex search, which searched the title, the abstract and the keywords.

| Id | Scopus (Advanced document search) | Web of Science (Advanced Search) |
| --- | --- | --- |
| E01 | `TITLE-ABS-KEY("Umar" AND "Uthman" AND (leadership OR management OR administration OR governance OR accountability))` | `TS=("Umar" AND "Uthman" AND (leadership OR management OR administration OR governance OR accountability))` |
| E02 | `TITLE-ABS-KEY(("Umar ibn al-Khattab" OR "Umar bin Khattab" OR "Umar bin al-Khattab" OR "Omar ibn al-Khattab" OR "Caliph Umar" OR "Caliph Omar") AND (leadership OR management OR administration OR governance OR accountability OR control))` | `TS=(("Umar ibn al-Khattab" OR "Umar bin Khattab" OR "Umar bin al-Khattab" OR "Omar ibn al-Khattab" OR "Caliph Umar" OR "Caliph Omar") AND (leadership OR management OR administration OR governance OR accountability OR control))` |
| E03 | `TITLE-ABS-KEY(("Uthman ibn Affan" OR "Uthman bin Affan" OR "Othman ibn Affan" OR "Usman bin Affan" OR "Caliph Uthman" OR "Caliph Othman") AND (leadership OR management OR administration OR governance OR accountability OR control OR governors))` | `TS=(("Uthman ibn Affan" OR "Uthman bin Affan" OR "Othman ibn Affan" OR "Usman bin Affan" OR "Caliph Uthman" OR "Caliph Othman") AND (leadership OR management OR administration OR governance OR accountability OR control OR governors))` |
| E04 | `TITLE-ABS-KEY((Rashidun OR "rightly guided caliphs" OR "rightly-guided caliphs" OR "Khulafa al-Rashidin" OR "Khulafa ar-Rashidin") AND (leadership OR management OR administration OR governance OR accountability))` | `TS=((Rashidun OR "rightly guided caliphs" OR "rightly-guided caliphs" OR "Khulafa al-Rashidin" OR "Khulafa ar-Rashidin") AND (leadership OR management OR administration OR governance OR accountability))` |
| E05 | `TITLE-ABS-KEY((caliph OR caliphate) AND ("management control" OR "internal control" OR hisbah OR hisba OR "public accountability") AND (Umar OR Uthman OR Rashidun))` | `TS=((caliph OR caliphate) AND ("management control" OR "internal control" OR hisbah OR hisba OR "public accountability") AND (Umar OR Uthman OR Rashidun))` |
| E06 | `TITLE-ABS-KEY(("first fitna" OR "murder of Uthman" OR "killing of Uthman" OR "assassination of Uthman") AND (governors OR administration OR opposition OR causes))` | `TS=(("first fitna" OR "murder of Uthman" OR "killing of Uthman" OR "assassination of Uthman") AND (governors OR administration OR opposition OR causes))` |
| E07 | `TITLE-ABS-KEY("Sayf ibn Umar" OR "Sayf b. Umar")` | `TS=("Sayf ibn Umar" OR "Sayf b. Umar")` |
| E08 | `TITLE-ABS-KEY(("early Islamic" OR "early caliphate" OR Rashidun) AND (governors OR "provincial administration" OR diwan) AND (Umar OR Uthman))` | `TS=(("early Islamic" OR "early caliphate" OR Rashidun) AND (governors OR "provincial administration" OR diwan) AND (Umar OR Uthman))` |
| E09 | `TITLE-ABS-KEY(("leader succession" OR "leadership succession" OR "executive succession") AND (caliph OR caliphate OR Islamic))` | `TS=(("leader succession" OR "leadership succession" OR "executive succession") AND (caliph OR caliphate OR Islamic))` |
| E10 | `TITLE-ABS-KEY(("management history" OR "administrative history" OR "history of management") AND (caliph OR caliphate OR "early Islam" OR Rashidun))` | `TS=(("management history" OR "administrative history" OR "history of management") AND (caliph OR caliphate OR "early Islam" OR Rashidun))` |
| A01 | `TITLE-ABS-KEY("عمر بن الخطاب" AND (الإدارة OR القيادة OR الرقابة OR الولاة OR المحاسبة))` | `TS=("عمر بن الخطاب" AND (الإدارة OR القيادة OR الرقابة OR الولاة OR المحاسبة))` |
| A02 | `TITLE-ABS-KEY("عثمان بن عفان" AND (الإدارة OR القيادة OR الرقابة OR الولاة OR الفتنة))` | `TS=("عثمان بن عفان" AND (الإدارة OR القيادة OR الرقابة OR الولاة OR الفتنة))` |
| A03 | `TITLE-ABS-KEY("الخلفاء الراشدين" AND (الإدارة OR القيادة OR الرقابة OR الولاة))` | `TS=("الخلفاء الراشدين" AND (الإدارة OR القيادة OR الرقابة OR الولاة))` |
| T01 | `TITLE-ABS-KEY(("Hz. Ömer" OR "Hz. Osman" OR "Hz Osman" OR "Hz Ömer") AND (yönetim OR idare OR vali OR valiler OR liderlik OR denetim))` | `TS=(("Hz. Ömer" OR "Hz. Osman" OR "Hz Osman" OR "Hz Ömer") AND (yönetim OR idare OR vali OR valiler OR liderlik OR denetim))` |
| I01 | `TITLE-ABS-KEY(("Umar bin Khattab" OR "Umar bin Khatab" OR "Utsman bin Affan" OR "Usman bin Affan" OR "Khulafaur Rasyidin") AND (kepemimpinan OR manajemen OR pemerintahan OR pengawasan OR administrasi))` | `TS=(("Umar bin Khattab" OR "Umar bin Khatab" OR "Utsman bin Affan" OR "Usman bin Affan" OR "Khulafaur Rasyidin") AND (kepemimpinan OR manajemen OR pemerintahan OR pengawasan OR administrasi))` |

**Notes on the two databases.**

- Both index few Arabic-language journals, and their abstracts are mostly in English, so A01 to A03 will find little.
  The Arabic databases searched for the study (Dar al-Mandumah and al-Manhal) remain the right place for Arabic work.
- If a database refuses a string or reads a symbol differently (a hyphen, an apostrophe, a stop word inside quotation
  marks), change only what its help pages say must change, and note the change in the log.
- An `AND` between bare names (E01) matches the names anywhere in the record, not side by side.

**Logging the result.** Add a section "Scopus and Web of Science (date)" to `method/search-log.md` with one row per
string and database: the string's id, the hits, the records new to the study (not in `method/search-results.csv`),
and those kept after screening. If a kept record changes what section 3.5 of the article says about the literature
("We found no study that sets like act beside like act across the two reigns ..."), the article must be revised.
