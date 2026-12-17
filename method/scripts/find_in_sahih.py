"""Module S, step 7, the other way round: reports whose footnote does not name a Sahih but whose words stand in one.

Usage:  python -I method/scripts/find_in_sahih.py <root> <six-books.sqlite> [<least share, default 0.6>]

For every act of leading (and every objection made away from the caliph) whose tier by rule is not 1, the reader's
quotation is looked for in the whole Arabic text of al-Bukhari and of Muslim: the share of the quotation's runs of
seven letters found in one hadith. Reports at or above the least share are printed with the hadith number, most
alike first, and written to <root>/evidence/sound/found-in-sahih.csv.

A net for both caliphs alike, not a verdict: the lead reads the Sahih's text beside the report, and records a change
of tier in evidence/sound/lead-settled.csv only when the act as coded stands in the Sahih's wording.
Quotations shorter than 25 letters are left out (too short to tell).
"""
import collections
import csv
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_common import NOT_LEADING, letters  # noqa: E402

N = 7


def shingles(s):
    s = letters(s)
    return {s[i:i + N] for i in range(max(0, len(s) - N + 1))}


def main():
    root, db = os.path.abspath(sys.argv[1]), sys.argv[2]
    least = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
    sys.stdout.reconfigure(encoding="utf-8")
    con = sqlite3.connect("file:%s?mode=ro" % db.replace("\\", "/"), uri=True)
    index = collections.defaultdict(set)
    refs = []
    for ref, text in con.execute(
            "select h.source_url_or_reference, t.text from hadiths h join collections c on c.id = h.collection_id "
            "join hadith_texts t on t.hadith_id = h.id and t.language = 'arabic' where c.collection in ('bukhari', 'muslim')"):
        k = len(refs)
        refs.append(ref.rsplit("/", 1)[1])
        for g in shingles(text):
            index[g].add(k)
    rows = list(csv.DictReader(open(os.path.join(root, "evidence", "sound-leading.csv"), encoding="utf-8-sig")))
    out = []
    for o in rows:
        if o["tier"] == "1" or o["while_caliph"] == "no":
            continue
        if o["act"] == NOT_LEADING and o["objection_away"] != "yes":
            continue
        q = shingles(o["quote_arabic"])
        if len(letters(o["quote_arabic"])) < 25 or not q:
            continue
        hits = collections.Counter(k for g in q for k in index.get(g, ()))
        if not hits:
            continue
        k, n = hits.most_common(1)[0]
        share = n / len(q)
        if share >= least:
            out.append({"volume": o["volume"], "report_no": o["report_no"], "printed_page": o["printed_page"], "caliph": o["caliph"],
                        "tier_by_rule": o["tier"], "act": o["act"], "response": o["response"], "found_in": refs[k],
                        "share_of_quotation": "%.2f" % share, "source_named": o["source_named"][:300], "summary": o["summary"][:300]})
    out.sort(key=lambda r: -float(r["share_of_quotation"]))
    path = os.path.join(root, "evidence", "sound", "found-in-sahih.csv")
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["volume", "report_no", "printed_page", "caliph", "tier_by_rule", "act", "response", "found_in",
                                           "share_of_quotation", "source_named", "summary"])
        w.writeheader()
        w.writerows(out)
    print("hadith texts indexed: %d | reports found at a share of %.2f or more: %d" % (len(refs), least, len(out)))
    for r in out:
        print("%s:%s p.%s t%s [%s] in %s share %s | %s || %s" % (r["volume"], r["report_no"], r["printed_page"], r["tier_by_rule"], r["act"][:10],
                                                             r["found_in"], r["share_of_quotation"], r["source_named"][:110], r["summary"][:110]))
    print("written:", path)


if __name__ == "__main__":
    main()
