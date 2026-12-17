"""File the useful PDFs of newResearchV2/ in sources/ under author-year-title names.

Usage:  python -I method/scripts/file_newresearchv2.py [--check]

Copies only. The originals in newResearchV2/ are never changed, moved or deleted.
An existing target is never overwritten: it is compared with the original instead.
With --check nothing is copied; the script only reports what it would do.

Each entry: (start of the original file name, folder under sources/, key).
The start must match exactly one file in newResearchV2/.
The reasons for the choice of files are in analysis/review-round3.md, section 8.
"""
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, "newResearchV2")
DST = os.path.join(ROOT, "sources")

MAP = [
    # classical works in modern editions
    ("3625 - ", "primary", "ibn-al-mibrad-2000-mahd-al-sawab"),
    ("فضائل_عثمان_بن_عفان", "primary", "abd-allah-ibn-ahmad-2000-fadail-uthman"),
    ("3302456057298716197", "primary", "ibn-taymiyyah-nd-al-siyasah-al-shariyyah"),
    # modern books
    ("2974 - ", "modern-arabic", "al-ghabban-1999-fitnat-maqtal-uthman"),
    ("عصر الخلافة الراشدة", "modern-arabic", "al-umari-nd-asr-al-khilafah-al-rashidah"),
    ("ar_Jam3_alathar", "modern-arabic", "hammad-2011-jami-al-athar-uthman"),
    ("ar_Shheed_AlM7rab", "modern-arabic", "al-isa-2010-shahid-al-mihrab-umar"),
    ("cy7mpipacq", "modern-arabic", "al-shal-2016-athar-al-wad-riwayat-al-tarikh"),
    ("OmarbHattab", "modern-arabic", "al-sallabi-2023-umar-fasl-al-khitab"),
    ("pdf_16296826016122fba9453d2.pdf", "modern-arabic", "shahin-2005-dirasat-asr-al-khulafa-al-rashidin"),
    ("الإدارة_الإسلامية_في_عز_العرب", "modern-arabic", "kurd-ali-2014-al-idarah-al-islamiyyah"),
    ("fetnah-on-khalifah", "modern-arabic", "allal-2008-ruus-al-fitnah"),
    ("A03557", "modern-arabic", "abu-hamdiyyah-nd-al-idarah-al-siyasiyyah-umar"),
    ("B0063_77_338", "modern-arabic", "shibli-numani-1939-al-farooq-vol1"),
    # western
    ("e429458c", "western", "hagemann-grant-2025-between-rebels-and-rulers"),
    ("9783110669800", "western", "hagemann-heidemann-2020-transregional-regional-elites"),
    # articles and theses
    ("JARTF_", "articles", "al-harithi-2003-dawabit-al-tawliyah-wa-l-azl"),
    ("syast_", "articles", "najri-ben-mahiyyah-2022-uthman-wulat-rasail"),
    ("Veredas+4992", "articles", "gokalp-tuncer-2026-origins-of-criticisms-uthman"),
    ("ARTDAU_", "articles", "buayt-2021-nafaqat-idariyyah-uthman"),
    ("1792-6375-1-PB", "articles", "fawaris-abu-al-samn-2018-tafwid-idari-umar"),
    ("33eaefe6811dbd683f1b0d02ce35f82b", "articles", "al-bayati-nd-tanzim-idari-wilayat"),
    ("jcoeduw,+91575", "articles", "nayif-2014-ikhtiyar-al-wulat"),
    ("1376934339591", "articles", "al-ghamidi-2009-qaidat-al-tasarruf-maslahah"),
    ("1434-Article", "articles", "almusawa-2026-delegitimisation-uthman"),
    ("1399-Article", "articles", "supriadin-2026-reassessing-uthman"),
    ("BFSA_", "articles", "al-shaddi-2019-siyasat-uthman-kharijin"),
    ("14.pdf", "articles", "kamal-hamad-2025-ikhtiyarat-uthman"),
    ("JARTS_", "articles", "al-ahmari-2022-qiyadah-tahwiliyyah-umar"),
    ("611225a1", "articles", "shath-2015-al-idarah-al-umariyyah"),
    ("13.pdf", "articles", "al-zuhayli-nd-al-hukm-wa-l-idarah"),
    ("11-", "articles", "altaf-nd-al-nizam-al-raqabi-al-islami"),
    ("1.+Mas+Adah", "articles", "wahab-dikuraisyin-2024-umar-policy-indonesia"),
    ("JLR_Volume 54", "articles", "muhammad-2026-idarah-misriyyah"),
    ("BFLA_", "articles", "ismail-nd-abqariyyat-umar-idarah"),
    ("التنظيمات", "articles", "al-fatafitah-2024-tanzimat-idariyyah-umar"),
    ("JPUD_", "articles", "al-mursi-2026-tatawwur-al-tanzim-al-idari"),
    ("دور_مدينة_عسقلان", "articles", "majallat-al-dirasat-al-tarikhiyyah-2024-no64-full-issue-al-azzam"),
    ("2919921", "articles", "ayyash-2002-al-wulat-wa-l-ummal-thesis"),
    # theory
    ("principles-management", "theory", "bright-2019-principles-of-management-openstax"),
]


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    check_only = "--check" in sys.argv
    sys.stdout.reconfigure(encoding="utf-8")
    names = sorted(os.listdir(SRC))
    keys = [k for _, _, k in MAP]
    if len(set(keys)) != len(keys):
        sys.exit("STOP: a key is used twice")
    done = 0
    for start, folder, key in MAP:
        hits = [n for n in names if n.startswith(start)]
        if len(hits) != 1:
            sys.exit("STOP: %r matches %d files" % (start, len(hits)))
        src = os.path.join(SRC, hits[0])
        dst = os.path.join(DST, folder, key + ".pdf")
        if os.path.exists(dst):
            same = md5(src) == md5(dst)
            print("%-9s %s/%s.pdf  <-  %s" % ("same" if same else "DIFFERS", folder, key, hits[0]))
            if not same:
                sys.exit("STOP: a different file already has this name")
        elif check_only:
            print("would copy %s/%s.pdf  <-  %s" % (folder, key, hits[0]))
        else:
            shutil.copy2(src, dst)
            if md5(src) != md5(dst):
                sys.exit("STOP: copy of %s does not match its original" % hits[0])
            print("copied    %s/%s.pdf  <-  %s" % (folder, key, hits[0]))
        done += 1
    print("entries: %d" % done)


if __name__ == "__main__":
    main()
