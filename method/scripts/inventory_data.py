"""Inventory of the project's data: one line a file, plus summary facts for the data report.

Usage:  python -I method/scripts/inventory_data.py <project root> <out csv> <out json>

Read only. It opens every file in sources/ and in the folders of originals, and
writes only the two output files named on the command line. For each PDF it
takes the text layer of up to 40 pages spread through the book (PyMuPDF), and
measures characters a page, the share of Arabic letters, and whether an Arabic
layer looks broken (the test of extract_text_layers.py). For each machine text
in sources/ocr-text/ it measures pages covered and the share of its words found
in a word list (Arabic: words occurring at least 5 times in the OpenITI texts
of al-Tabari, Ibn Sa'd and Ibn Shabba; English: words found in at least 3 of
the English text layers). It joins each file to its row in sources/INDEX.md,
to the reading notes (analysis/reading/*.quotes.jsonl and *.md), and to
analysis/sunni-anchors.md and analysis/theory-notes.md by its key. Originals
are hashed (MD5) so that each can be matched to a filed copy.
"""
import collections
import csv
import hashlib
import json
import os
import re
import sys
import unicodedata

import pymupdf

pymupdf.TOOLS.mupdf_display_errors(False)

FILED = ["primary", "modern-arabic", "western", "articles", "theory", "_set-aside"]
ORIGINALS = ["research", "new", "newResearchV2", "latestNeededFiles", "whats found",
             "papersAskedFor", "latestFiles", "2 books"]
AR = re.compile("[ء-ي]")
LAT = re.compile("[A-Za-z]")
ARWORD = re.compile("[ء-ي]{2,}")
ENWORD = re.compile("[A-Za-z]{2,}")
MARKS = re.compile("[ً-ْٰـ]")
PAGEMARK = re.compile(r"^=== (?:pdf )?page (\d+)", re.M)


def norm_ar(t):
    t = unicodedata.normalize("NFKC", t)
    t = MARKS.sub("", t)
    return t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")


def looks_broken(text):
    words = re.findall("[ء-ي]+", text)
    if len(words) < 300:
        return False
    article = sum(1 for w in words if len(w) > 3 and w.startswith("ال")) / float(len(words))
    single = sum(1 for w in words if len(w) == 1) / float(len(words))
    mixed = len(re.findall("[ء-ي][0-9¬�][ء-ي]", text)) / float(len(words))
    return article < 0.08 or single > 0.30 or mixed > 0.01


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def pdf_measure(path):
    out = {"pages": "", "chars_per_page": "", "arabic_share": "", "layer": "", "broken": ""}
    try:
        doc = pymupdf.open(path)
    except Exception as e:  # noqa
        out["layer"] = "cannot open"
        return out, ""
    n = doc.page_count
    out["pages"] = n
    idx = sorted(set(int(i * n / 40) for i in range(40))) if n > 40 else range(n)
    texts = []
    for i in idx:
        try:
            texts.append(doc[i].get_text())
        except Exception:  # noqa
            texts.append("")
    doc.close()
    text = "\n".join(texts)
    k = max(1, len(texts))
    cpp = len(text.strip()) / k
    a, l = len(AR.findall(text)), len(LAT.findall(text))
    out["chars_per_page"] = int(cpp)
    out["arabic_share"] = round(a / (a + l), 2) if a + l else ""
    if cpp < 100:
        out["layer"] = "none (scan)"
    elif a > l and looks_broken(text):
        out["layer"] = "broken (font codes)"
        out["broken"] = "yes"
    elif cpp < 600:
        out["layer"] = "thin"
    else:
        out["layer"] = "good"
    return out, text


def build_lexicons(root):
    ar = collections.Counter()
    corpus = os.path.join(root, "sources", "corpus-openiti")
    for name in os.listdir(corpus):
        if name.startswith(("0310Tabari", "0230IbnSacd", "0262CumarIbnShabba")):
            with open(os.path.join(corpus, name), encoding="utf-8", errors="replace") as f:
                ar.update(ARWORD.findall(norm_ar(f.read())))
    arlex = {w for w, c in ar.items() if c >= 5}
    return arlex


def text_measure(path, arlex, enlex):
    with open(path, encoding="utf-8", errors="replace") as f:
        t = f.read()
    pages = len(set(PAGEMARK.findall(t)))
    a, l = len(AR.findall(t)), len(LAT.findall(t))
    if a > l:
        words = ARWORD.findall(norm_ar(t))
        hit = sum(1 for w in words if w in arlex)
    else:
        words = [w.lower() for w in ENWORD.findall(t)]
        hit = sum(1 for w in words if w in enlex)
    return {"pages": pages, "chars": len(t), "lang": "ar" if a > l else "en",
            "word_hit": round(hit / len(words), 2) if words else ""}


def parse_index(root):
    rows, section = {}, ""
    with open(os.path.join(root, "sources", "INDEX.md"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("## "):
                section = line[3:].strip()
            if line.startswith("| ") and not line.startswith("| ---") and not line.startswith("| Key"):
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                key = cells[0].strip("`* ")
                if key and key not in rows:
                    rows[key] = {"section": section, "text": cells[-1] if len(cells) > 1 else "",
                                 "row": line}
    return rows


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root, out_csv, out_json = sys.argv[1:4]
    src = os.path.join(root, "sources")
    ocrdir = os.path.join(src, "ocr-text")
    index = parse_index(root)

    # notes that cite a file
    reading = os.path.join(root, "analysis", "reading")
    quoted = collections.Counter()
    for name in os.listdir(reading):
        if name.endswith(".quotes.jsonl"):
            with open(os.path.join(reading, name), encoding="utf-8") as f:
                for line in f:
                    try:
                        j = json.loads(line)
                    except ValueError:
                        continue
                    fk = os.path.splitext(os.path.basename(j.get("file", "")))[0]
                    quoted[fk] += 1
    notes_text = ""
    for name in os.listdir(reading):
        if name.endswith(".md"):
            notes_text += open(os.path.join(reading, name), encoding="utf-8").read()
    notes_all = notes_text
    for extra in ("analysis/theory-notes.md", "analysis/sunni-anchors.md", "drafts/paper-rev2.1.md",
                  "analysis/leading-findings.md", "analysis/thesis-options.md"):
        notes_all += open(os.path.join(root, extra), encoding="utf-8").read()
    notes_low = notes_all.lower().replace("’", "'")
    anchors = open(os.path.join(root, "analysis", "sunni-anchors.md"), encoding="utf-8").read()
    theory = open(os.path.join(root, "analysis", "theory-notes.md"), encoding="utf-8").read()

    arlex = build_lexicons(root)
    rows, texts_en = [], []
    hashes = {}
    for folder in FILED:
        d = os.path.join(src, folder)
        for name in sorted(os.listdir(d)):
            p = os.path.join(d, name)
            if not os.path.isfile(p):
                continue
            key, ext = os.path.splitext(name)
            r = {"area": "sources/" + folder, "file": name, "key": key, "ext": ext.lower(),
                 "mb": round(os.path.getsize(p) / 1e6, 1)}
            hashes.setdefault(md5(p), []).append("sources/%s/%s" % (folder, name))
            if ext.lower() == ".pdf":
                m, t = pdf_measure(p)
                r.update(m)
                if m["layer"] == "good" and m["arabic_share"] != "" and m["arabic_share"] < 0.2:
                    words = [w.lower() for w in ENWORD.findall(t)]
                    texts_en.append(set(words))
                    r["_words"] = words
            else:
                r["layer"] = "not a PDF"
            ix = index.get(key)
            r["index_row"] = "yes" if ix else "NO"
            r["index_text"] = (ix or {}).get("text", "")[:120]
            r["offset_known"] = "yes" if ix and re.search(r"PDF page|printed page|print pages", ix["row"], re.I) else ""
            for suf, col in ((".txt", "layer_txt"), (".ocr.txt", "ocr_txt"), (".print-pages.txt", "print_pages_txt")):
                r[col] = "yes" if os.path.exists(os.path.join(ocrdir, key + suf)) else ""
            r["quotes_checked"] = quoted.get(key, 0)
            r["in_reading_notes"] = "yes" if key in notes_text else ""
            r["in_sunni_anchors"] = "yes" if key in anchors else ""
            r["in_theory_notes"] = "yes" if key in theory else ""
            r["index_says_unread"] = "yes" if ix and "not yet read" in ix["row"].lower() else ""
            m = re.match(r"^(?:al-)?([a-z]+)[a-z-]*?-(\d{4}|nd)-", key)
            hit = ""
            if m:
                author, year = m.group(1), m.group(2)
                yr = "n.d." if year == "nd" else year
                if re.search(r"%s[^\n]{0,60}?%s" % (re.escape(author), re.escape(yr)), notes_low):
                    hit = "yes"
            r["named_in_notes"] = hit
            rows.append(r)

    # English lexicon: words in >= 3 English text layers
    dfreq = collections.Counter()
    for s in texts_en:
        dfreq.update(s)
    enlex = {w for w, c in dfreq.items() if c >= 3}
    for r in rows:
        words = r.pop("_words", None)
        if words:
            r["layer_word_hit"] = round(sum(1 for w in words if w in enlex) / len(words), 2)
            if r["layer_word_hit"] < 0.6:
                r["layer"] = "junk (Latin OCR on Arabic print)"

    # machine texts
    ocr_files = {}
    for name in sorted(os.listdir(ocrdir)):
        if name.endswith(".txt") and not name.endswith(".check.txt"):
            ocr_files[name] = text_measure(os.path.join(ocrdir, name), arlex, enlex)
    keys = {r["key"] for r in rows}
    for r in rows:
        for suf, col in ((".ocr.txt", "ocr"), (".txt", "layer")):
            m = ocr_files.get(r["key"] + suf) or next((v for n, v in ocr_files.items() if suf == ".ocr.txt" and n.startswith(r["key"] + "-pp")), None)
            if m:
                if col == "ocr" and not r.get("ocr_txt"):
                    r["ocr_txt"] = "part"
                r[col + "_pages"] = m["pages"]
                r[col + "_word_hit"] = m["word_hit"]
    orphan_texts = [n for n in ocr_files if re.sub(r"(\.ocr|\.print-pages)?\.txt$", "", n) not in keys]

    # judgement: best machine-readable form of each filed file
    for r in rows:
        if r.get("ext") != ".pdf":
            r["machine_text"] = "other format"
        elif r.get("layer") == "good" and not (r.get("layer_word_hit") != None and r.get("layer_word_hit", 1) != "" and r.get("arabic_share", 0) not in ("",) and r["arabic_share"] > 0.5 and r.get("layer_word_hit", 1) < 0.5):
            r["machine_text"] = "text layer"
        elif r.get("layer_txt") and r.get("layer_word_hit", 0) != "" and r.get("layer_word_hit", 0) >= 0.6:
            r["machine_text"] = "text layer (normalised .txt)"
        elif r.get("ocr_txt"):
            pages = r.get("ocr_pages") or 0
            full = r.get("pages") and pages >= 0.9 * r["pages"]
            q = r.get("ocr_word_hit") or 0
            r["machine_text"] = "OCR %s, %s" % ("full" if full else "partial (%s of %s pp.)" % (pages, r.get("pages")),
                                               "good" if q >= 0.7 else ("fair" if q >= 0.55 else "poor"))
        elif r.get("layer_txt") and r.get("layer") == "thin":
            r["machine_text"] = "thin text layer"
        elif r.get("layer") == "broken (font codes)":
            r["machine_text"] = "NONE usable (broken layer)"
        elif r.get("layer") == "thin":
            r["machine_text"] = "thin text layer"
        elif r.get("layer") == "good":
            r["machine_text"] = "poor text layer"
        else:
            r["machine_text"] = "NONE (images only)"

    # originals
    orig_rows = []
    for folder in ORIGINALS + [""]:
        d = os.path.join(root, folder) if folder else root
        if not os.path.isdir(d):
            continue
        for dp, dn, fn in os.walk(d):
            if not folder:
                dn[:] = []
            for name in fn:
                p = os.path.join(dp, name)
                ext = os.path.splitext(name)[1].lower()
                if not folder and ext not in (".pdf", ".docx", ".doc", ".md", ".xlsx"):
                    continue
                if not folder and name in ("CLAUDE.md", "HANDOVER.md"):
                    continue
                h = md5(p)
                copies = hashes.get(h, [])
                rr = {"area": folder or "(root)", "file": os.path.relpath(p, d), "ext": ext,
                      "mb": round(os.path.getsize(p) / 1e6, 1),
                      "filed_copy": "; ".join(copies) if copies else ""}
                if ext == ".pdf":
                    m, _ = pdf_measure(p) if not copies else ({"layer": "", "pages": ""}, "")
                    rr["layer"] = m.get("layer", "")
                    rr["pages"] = m.get("pages", "")
                orig_rows.append(rr)

    # corpus
    readme = open(os.path.join(src, "corpus-openiti", "README.md"), encoding="utf-8").read()
    corpus_rows = []
    census = collections.Counter()
    with open(os.path.join(root, "evidence", "evidence-table.csv"), encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            census[row.get("corpus_file", "")] += 1
    for name in sorted(os.listdir(os.path.join(src, "corpus-openiti"))):
        if name == "README.md":
            continue
        p = os.path.join(src, "corpus-openiti", name)
        with open(p, encoding="utf-8", errors="replace") as f:
            t = f.read()
        marks = len(re.findall(r"PageV\d+P\d+", t))
        stem = name.split("-ara")[0]
        cal = ""
        for line in readme.splitlines():
            if line.startswith("| " + stem.split(".")[0] + "." + stem.split(".")[1]) if stem.count(".") >= 1 else False:
                cal = "match" if "Match" in line else ("DO NOT MATCH" if "not match" in line.lower() else ("no page marks" if "No page" in line else line[-40:]))
        if not cal:
            cal = "no page marks" if marks == 0 else "not calibrated"
        used = sum(v for k, v in census.items() if k and (k in name or name.startswith(os.path.basename(k))))
        corpus_rows.append({"area": "sources/corpus-openiti", "file": name, "ext": "openiti",
                            "mb": round(os.path.getsize(p) / 1e6, 1), "pages": marks,
                            "machine_text": "plain text", "index_text": "page marks: " + cal,
                            "quotes_checked": used})

    cols = ["area", "file", "key", "ext", "mb", "pages", "layer", "chars_per_page", "arabic_share",
            "machine_text", "layer_txt", "layer_pages", "layer_word_hit", "ocr_txt", "ocr_pages",
            "ocr_word_hit", "print_pages_txt", "offset_known", "index_row", "index_text",
            "quotes_checked", "in_reading_notes", "in_sunni_anchors", "in_theory_notes", "named_in_notes", "index_says_unread", "filed_copy"]
    with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows + corpus_rows + orig_rows:
            w.writerow(r)

    summary = {
        "filed": len(rows),
        "machine_text": collections.Counter(r["machine_text"] for r in rows).most_common(),
        "machine_text_by_folder": {fo: collections.Counter(r["machine_text"] for r in rows if r["area"] == "sources/" + fo).most_common() for fo in FILED},
        "no_index_row": [r["area"] + "/" + r["file"] for r in rows if r["index_row"] == "NO"],
        "index_keys_without_file": sorted(k for k, v in index.items() if re.match(r"^[a-z0-9][a-z0-9-]+$", k) and k not in keys and v["section"].split(" ")[0].rstrip("/") in FILED),
        "not_usable": [(r["area"] + "/" + r["file"], r["machine_text"], r.get("pages")) for r in rows if r["machine_text"].startswith(("NONE", "thin", "OCR partial"))],
        "ocr_quality": {n: m for n, m in ocr_files.items()},
        "orphan_texts": orphan_texts,
        "read": sum(1 for r in rows if r["quotes_checked"] or r["in_reading_notes"] or r["in_sunni_anchors"] or r["in_theory_notes"] or r["named_in_notes"]),
        "quotes_checked_files": sum(1 for r in rows if r["quotes_checked"]),
        "index_says_unread": [r["area"] + "/" + r["file"] for r in rows if r["index_says_unread"]],
        "unread_not_set_aside": [r["area"] + "/" + r["file"] for r in rows if r["area"] != "sources/_set-aside" and not (r["quotes_checked"] or r["in_reading_notes"] or r["in_sunni_anchors"] or r["in_theory_notes"] or r["named_in_notes"])],
        "duplicates_in_sources": [v for v in hashes.values() if len(v) > 1],
        "originals": len(orig_rows),
        "originals_by_area": collections.Counter(r["area"] for r in orig_rows).most_common(),
        "originals_without_copy": [(r["area"], r["file"], r["mb"], r.get("layer", ""), r.get("pages", "")) for r in orig_rows if not r["filed_copy"]],
        "corpus": [(r["file"], r["pages"], r["index_text"], r["quotes_checked"]) for r in corpus_rows],
        "census_by_corpus_file": census.most_common(),
    }
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print("filed", len(rows), "corpus", len(corpus_rows), "originals", len(orig_rows))


if __name__ == "__main__":
    main()
