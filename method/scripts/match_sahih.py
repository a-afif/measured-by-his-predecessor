"""Module S, step 7: set each tier-1 report beside the text of al-Bukhari or Muslim that its footnote names.

Usage:  python -I method/scripts/match_sahih.py <root> <six-books.sqlite> [--show <volume:report_no> ...]

A report has tier 1 because its footnote names one of the two Sahihs. That does not show that the words the reader
logged stand in the Sahih: the compiler may give another book's wording and name the Sahih for part of the story.
This script reads the hadith numbers out of the footnote, takes the Arabic text of each from the local database of
the Six Books, and measures how much of the reader's quotation is found in it (share of the quotation's runs of
seven letters). It writes <root>/evidence/sound/sahih-match.csv and prints the reports to read: no number found, a
number not in the database, or less than half of the quotation found.

It is a net, not a verdict. A low share means "read the Sahih's text beside the report"; the lead then decides and
records the decision in evidence/sound/lead-settled.csv.
With --show it prints, for the reports named, the reader's line and the full text of each hadith the footnote names.
"""
import csv
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_common import COMMENTARY, NOT_LEADING, letters, light  # noqa: E402

DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
NAMES = {"البخاري": "bukhari", "مسلم": "muslim"}


def numbers(source_named):
    """-> list of (collection, number) the footnote gives for the two Sahihs."""
    s = COMMENTARY.sub(" ", light(source_named)).translate(DIGITS)
    out = []
    for m in re.finditer(r"(?<![ء-ي])[وف]?(البخاري|مسلم)(?![ء-ي])([^()]{0,45})\(([^)]*)\)", s):
        if re.search("الادب|التاريخ|تاريخه|خلق|القراءة|جزء|الكنى|الضعفاء", m.group(2)):
            continue                                    # another book of al-Bukhari
        inside = m.group(3)
        if re.search(r"\d\s*/\s*\d|(?<![ء-ي])[جص]\s*\d|باب|كتاب", inside):
            continue                                    # a volume and page, or a chapter, not a hadith number
        for n in re.findall(r"\d{1,4}", inside):
            out.append((NAMES[m.group(1)], n))
    # numbers given in a row after the first bracket: "البخاري (3700) ... وفي حديث آخر عند البخاري (7218)" is caught above
    seen, uniq = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            uniq.append(x)
    return uniq


def texts(con, collection, number):
    """-> list of (reference, arabic text) for a standard number (Muslim's carries letters: 1823a, 1823b)."""
    base = "https://sunnah.com/%s:%s" % (collection, number)
    rows = con.execute(
        "select h.source_url_or_reference, t.text from hadiths h join collections c on c.id = h.collection_id "
        "join hadith_texts t on t.hadith_id = h.id and t.language = 'arabic' "
        "where c.collection = ? and (h.source_url_or_reference = ? or h.source_url_or_reference glob ?)",
        (collection, base, base + "[a-z]*")).fetchall()
    return [(r[0].rsplit("/", 1)[1], r[1]) for r in rows]


def shingles(s, n=7):
    s = letters(s)
    return {s[i:i + n] for i in range(max(0, len(s) - n + 1))}


def main():
    root, db = os.path.abspath(sys.argv[1]), sys.argv[2]
    sys.stdout.reconfigure(encoding="utf-8")
    con = sqlite3.connect("file:%s?mode=ro" % db.replace("\\", "/"), uri=True)
    rows = list(csv.DictReader(open(os.path.join(root, "evidence", "sound-leading.csv"), encoding="utf-8-sig")))

    if "--show" in sys.argv:
        want = set(sys.argv[sys.argv.index("--show") + 1:])
        for o in rows:
            if "%s:%s" % (o["volume"], o["report_no"]) not in want:
                continue
            print("=" * 100)
            print("%s:%s p.%s | tier %s | %s | %s / %s -> %s" % (o["volume"], o["report_no"], o["printed_page"], o["tier"], o["act"],
                                                               o["person_kind"], o["matter"], o["response"]))
            print("summary:", o["summary"])
            print("quote:  ", o["quote_arabic"])
            print("source: ", o["source_named"])
            print("grading:", o["grading_text"])
            for col, n in numbers(o["source_named"]):
                for ref, text in texts(con, col, n) or [("%s:%s" % (col, n), "(not in the database)")]:
                    print("--- %s" % ref)
                    print(text)
        return

    out = []
    for o in rows:
        if o["tier"] != "1":
            continue
        nums = numbers(o["source_named"])
        q = shingles(o["quote_arabic"])
        best, best_ref, missing = -1.0, "", []
        for col, n in nums:
            found = texts(con, col, n)
            if not found:
                missing.append("%s:%s" % (col, n))
            for ref, text in found:
                share = len(q & shingles(text)) / len(q) if q else 0.0
                if share > best:
                    best, best_ref = share, ref
        flag = ""
        if not nums:
            flag = "no number read from the footnote"
        elif best < 0:
            flag = "number not in the database"
        elif best < 0.5:
            flag = "less than half of the quotation is in the Sahih's text"
        out.append({"volume": o["volume"], "report_no": o["report_no"], "printed_page": o["printed_page"], "caliph": o["caliph"],
                    "while_caliph": o["while_caliph"], "act": o["act"], "response": o["response"],
                    "numbers": " ".join("%s:%s" % x for x in nums), "not_in_database": " ".join(missing),
                    "best_match": best_ref, "share_of_quotation": "" if best < 0 else "%.2f" % best, "flag": flag,
                    "summary": o["summary"][:300]})
    path = os.path.join(root, "evidence", "sound", "sahih-match.csv")
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    acts = [r for r in out if r["act"] != NOT_LEADING and r["while_caliph"] != "no"]
    flagged = [r for r in acts if r["flag"]]
    print("tier-1 lines: %d | acts while caliph or undated: %d | of these to read: %d" % (len(out), len(acts), len(flagged)))
    for r in flagged:
        print("%s:%s p.%s [%s] %s | %s | share %s | %s" % (r["volume"], r["report_no"], r["printed_page"], r["act"][:12], r["numbers"],
                                                         r["flag"], r["share_of_quotation"], r["summary"][:150]))
    print("written:", path)


if __name__ == "__main__":
    main()
