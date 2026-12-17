"""Literature search in OpenAlex with fixed strings. No AI involved.
  python -I openalex_search.py <method_dir> <YYYY-MM-DD>

Each string is searched in titles and abstracts (OpenAlex filter title_and_abstract.search). For each string the
script records the number of hits and keeps the 50 most cited and the 50 most recent records. Nothing personal is
sent: the request carries a generic client name only.
Writes <method_dir>/search-results.csv (one line per record per string) and <method_dir>/search-log.md.
The second argument is the date of the search, written into the log.
"""
import sys, os, csv, json, time, urllib.request, urllib.parse
sys.stdout.reconfigure(encoding="utf-8")
md, today = sys.argv[1], sys.argv[2]
UA = {"User-Agent": "literature-search/1.0 (bibliographic lookup)"}
STRINGS = [
 ("E01", "English", '"Umar" AND "Uthman" AND (leadership OR management OR administration OR governance OR accountability)'),
 ("E02", "English", '("Umar ibn al-Khattab" OR "Umar bin Khattab" OR "Umar bin al-Khattab" OR "Omar ibn al-Khattab" OR "Caliph Umar" OR "Caliph Omar") AND (leadership OR management OR administration OR governance OR accountability OR control)'),
 ("E03", "English", '("Uthman ibn Affan" OR "Uthman bin Affan" OR "Othman ibn Affan" OR "Usman bin Affan" OR "Caliph Uthman" OR "Caliph Othman") AND (leadership OR management OR administration OR governance OR accountability OR control OR governors)'),
 ("E04", "English", '(Rashidun OR "rightly guided caliphs" OR "rightly-guided caliphs" OR "Khulafa al-Rashidin" OR "Khulafa ar-Rashidin") AND (leadership OR management OR administration OR governance OR accountability)'),
 ("E05", "English", '(caliph OR caliphate) AND ("management control" OR "internal control" OR hisbah OR hisba OR "public accountability") AND (Umar OR Uthman OR Rashidun)'),
 ("E06", "English", '("first fitna" OR "murder of Uthman" OR "killing of Uthman" OR "assassination of Uthman") AND (governors OR administration OR opposition OR causes)'),
 ("E07", "English", '("Sayf ibn Umar" OR "Sayf b. Umar")'),
 ("E08", "English", '("early Islamic" OR "early caliphate" OR Rashidun) AND (governors OR "provincial administration" OR diwan) AND (Umar OR Uthman)'),
 ("E09", "English", '("leader succession" OR "leadership succession" OR "executive succession") AND (caliph OR caliphate OR Islamic)'),
 ("E10", "English", '("management history" OR "administrative history" OR "history of management") AND (caliph OR caliphate OR "early Islam" OR Rashidun)'),
 ("A01", "Arabic", '"عمر بن الخطاب" AND (الإدارة OR القيادة OR الرقابة OR الولاة OR المحاسبة)'),
 ("A02", "Arabic", '"عثمان بن عفان" AND (الإدارة OR القيادة OR الرقابة OR الولاة OR الفتنة)'),
 ("A03", "Arabic", '"الخلفاء الراشدين" AND (الإدارة OR القيادة OR الرقابة OR الولاة)'),
 ("T01", "Turkish", '("Hz. Ömer" OR "Hz. Osman" OR "Hz Osman" OR "Hz Ömer") AND (yönetim OR idare OR vali OR valiler OR liderlik OR denetim)'),
 ("I01", "Indonesian and Malay", '("Umar bin Khattab" OR "Umar bin Khatab" OR "Utsman bin Affan" OR "Usman bin Affan" OR "Khulafaur Rasyidin") AND (kepemimpinan OR manajemen OR pemerintahan OR pengawasan OR administrasi)'),
]
FIELDS = "id,doi,title,publication_year,type,language,cited_by_count,primary_location,authorships,open_access"
def get(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            err = "%s: %s" % (type(e).__name__, e); time.sleep(3)
    return {"_error": err}
recs, log = [], []
for sid, lang, q in STRINGS:
    base = "https://api.openalex.org/works?filter=title_and_abstract.search:" + urllib.parse.quote(q) + "&select=" + FIELDS + "&per-page=50"
    seen, n, err = set(), None, ""
    for order in ("cited_by_count:desc", "publication_date:desc"):
        d = get(base + "&sort=" + order)
        if "_error" in d: err = d["_error"]; continue
        n = d.get("meta", {}).get("count")
        for w in d.get("results", []):
            if w["id"] in seen: continue
            seen.add(w["id"])
            loc = w.get("primary_location") or {}; src = loc.get("source") or {}
            recs.append({"string": sid, "openalex_id": w["id"].rsplit("/", 1)[-1], "doi": (w.get("doi") or "").replace("https://doi.org/", ""), "year": w.get("publication_year") or "",
                         "title": (w.get("title") or "").replace("\n", " "), "authors": "; ".join((a.get("author") or {}).get("display_name", "") for a in (w.get("authorships") or [])[:5]),
                         "venue": src.get("display_name") or "", "type": w.get("type") or "", "language": w.get("language") or "", "cited_by": w.get("cited_by_count") or 0,
                         "open_access": (w.get("open_access") or {}).get("is_oa"), "kept_as": order.split(":")[0], "decision": "", "reason": ""})
        time.sleep(0.4)
    log.append((sid, lang, q, n, len(seen), err))
    print(sid, n, len(seen), err)
with open(os.path.join(md, "search-results.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(recs[0].keys())); w.writeheader(); w.writerows(recs)
uniq = len({r["openalex_id"] for r in recs})
L = ["# Literature search log", "",
     "Search run on %s by `method/scripts/openalex_search.py` in OpenAlex (api.openalex.org), an open index of scholarly works. It stands in for the Scopus and Web of Science search first planned, which the team did not run. Each string was searched in titles and abstracts. For each string the 50 most cited and the 50 most recent records were kept for screening; the full hit count is recorded. No date limit and no language limit were set." % today, "",
     "| Id | Language | Search string | Hits | Records kept |", "| --- | --- | --- | --- | --- |"]
for sid, lang, q, n, k, err in log:
    L.append("| %s | %s | `%s` | %s | %d |" % (sid, lang, q.replace("|", "\\|"), n if n is not None else "failed: " + err, k))
L += ["", "Records kept: %d lines, %d different works (`method/search-results.csv`). Screening decisions are recorded in the `decision` and `reason` columns of that file." % (len(recs), uniq), "",
      "Limits. OpenAlex indexes fewer Arabic and Turkish journals than regional databases; its abstracts are incomplete for older works; and a title-and-abstract search misses studies that treat the two caliphs inside a wider work. Books central to the subject were therefore taken from the reference lists of the works already held (`sources/INDEX.md`), not from this search.", ""]
open(os.path.join(md, "search-log.md"), "w", encoding="utf-8").write("\n".join(L))
print("records", len(recs), "unique works", uniq)
