"""Test O: find compilers' statements of omission in the OpenITI corpus (read-only).

Usage: python -I omission_hits.py <corpus_dir> <out_csv> <out_contexts_txt>

The phrase list is the one frozen in method/reception-tests-rule.md (test O). Diacritics and
tatweel are removed before matching. Each hit gets an id, the work, the last page mark before
it (OpenITI marks close a page, so the hit stands on the page after the mark), and 600
characters of context before and 300 after. Coding is done by hand in a separate file.
"""
import csv
import os
import re
import sys

DIAC = re.compile(r"[ً-ٰٟـ]")
PHRASES = [
    r"كره ذكر", r"كرهت ذكر", r"كرهنا ذكر", r"أكره ذكر", r"اكره ذكر", r"نكره ذكر",
    r"أعرضت عن", r"أعرضنا عن", r"اعرضت عن", r"اعرضنا عن",
    r"تركت ذكر", r"تركنا ذكر", r"أترك ذكر", r"اترك ذكر", r"نترك ذكر",
    r"أمسكت عن", r"أمسكنا عن", r"امسكت عن", r"امسكنا عن", r"نمسك عن", r"الإمساك عن", r"الامساك عن",
    r"أضربت عن", r"أضربنا عن", r"اضربت عن", r"اضربنا عن",
    r"لا يحسن ذكر", r"لا يحتمل", r"لا يليق", r"لا ينبغي ذكر", r"لا أحب أن أذكر", r"لا احب ان اذكر",
    r"لم أحب أن أذكر", r"لم احب ان اذكر",
    r"طويت", r"طوينا", r"سكت عن ذكر", r"سكتنا عن",
    r"لبشاعته", r"لشناعته", r"شنيعة", r"شنيع", r"قبيحة لا",
    r"الكف عن", r"نكف عن",
]
PAT = re.compile("(" + "|".join(PHRASES) + ")")
MARK = re.compile(r"PageV(\d+)P(\d+)")


def main(corpus, out_csv, out_txt):
    rows = []
    ctx_out = open(out_txt, "w", encoding="utf-8")
    for name in sorted(os.listdir(corpus)):
        p = os.path.join(corpus, name)
        if not os.path.isfile(p) or name.lower().startswith("readme"):
            continue
        text = DIAC.sub("", open(p, encoding="utf-8").read())
        work = ".".join(name.split(".")[:2])
        marks = [(m.start(), m.group(1), m.group(2)) for m in MARK.finditer(text)]
        mi = 0
        for m in PAT.finditer(text):
            while mi + 1 < len(marks) and marks[mi + 1][0] < m.start():
                mi += 1
            last = marks[mi] if marks and marks[mi][0] < m.start() else None
            hid = f"O{len(rows) + 1:04d}"
            before = text[max(0, m.start() - 600): m.start()]
            after = text[m.start(): m.end() + 300]
            rows.append({
                "hit": hid, "work": work, "phrase": m.group(1),
                "mark_before": f"V{last[1]}P{last[2]}" if last else "",
                "offset": m.start(),
            })
            ctx_out.write(f"### {hid} | {work} | {m.group(1)} | after mark {rows[-1]['mark_before']}\n")
            ctx_out.write(before.replace("\n", " ") + " ⟦" + after.replace("\n", " ") + "\n\n")
    with open(out_csv, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["hit", "work", "phrase", "mark_before", "offset"])
        w.writeheader()
        w.writerows(rows)
    by = {}
    for r in rows:
        by[r["work"]] = by.get(r["work"], 0) + 1
    print(len(rows), "hits")
    for k, v in sorted(by.items()):
        print(" ", k, v)


if __name__ == "__main__":
    main(*sys.argv[1:4])
