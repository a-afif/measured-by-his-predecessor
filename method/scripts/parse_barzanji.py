"""Test S: parse al-Barzanji's pages (saved by fetch_turath_pages.py) into one row per numbered report.

Usage:
  python -I parse_barzanji.py <pages_dir> <out_csv> <out_texts_jsonl> <range> [<range> ...]
  python -I parse_barzanji.py --test
A range is first-last page id, e.g. 906-1148.

For each numbered report («NNN - ...», or a sub-unit «NNN / أ- ...») it records: the page ids where it
starts and ends, the volume and printed page, the part and caliph section (from the page headings), the
al-Tabari reference, the footnote number at its end and that footnote's text (al-Barzanji's verdict), a
verdict class by fixed words, a content-rejected flag by fixed words, and a chain class by fixed names.
Rules: method/reception-tests-rule.md, amendment 2 (classes) and amendment 3 (these mendings, written
before any direction was coded). The text given to readers ends at the unit's last al-Tabari reference.
Reports he cites from outside al-Tabari (in footnotes) are not rows.
"""
import csv
import json
import os
import re
import sys

AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
DIAC = re.compile(r"[ً-ٰٟـ]")          # vowel marks and tatweel only (not digits)
REPORT = re.compile(r"(?:^|\n)\s*([٠-٩]{1,4})\s*(?:/\s*([ء-ي])\s*)?-\s*")
FOOT_SPLIT = "_________"
TABREF = re.compile(r"\(\s*([٠-٩]{1,2})\s*[:/]\s*([٠-٩]{1,4})(?:\s*[-/]\s*([٠-٩]{1,4}))?[^)]{0,12}\)")
MARKER = re.compile(r"\(([٠-٩]{1,2})\)")
TAGS = re.compile(r"<[^>]+>")
W = r"(?<![ء-ي])"            # word start
E = r"(?![ء-ي])"             # word end

WEAK = re.compile("|".join([
    "ضعيف", "صعيف", "ضعفه", "مرسل", "منقطع", "معضل", "متروك", "موضوع" + E, W + "واه" + E, W + "واهي",
    "انقطاع", "مجهول", "مجاهيل", "مبهم", "كذاب", "كذبه", "ساقط", "لا يصح", "منكر الحديث", "لم يوثقه",
    "لم نجد له ترجمة", "لم نقف له على ترجمة", "في حفظه شيء",
    "في إسناده (?:الواقدي|سيف|أبو مخنف|أبي مخنف|الكلبي|هشام الكلبي)"]))
SOUND = re.compile(r"إسناده صحيح|إسناده حسن|إسناد صحيح|إسناد حسن|صحيح لغيره|حسن لغيره|رجاله ثقات|رجال إسناده رجال الصحيح"
                   r"|لا بأس به|^\W*صحيح" + E + r"|^\W*حسن" + E)
UPHELD = re.compile(r"متنه صحيح|متنه حسن|وهو صحيح|صحيح لغيره|حسن لغيره|يقويه|شواهد|الشواهد|يشهد له|شاهد|يؤيده|ما يؤيد"
                    r"|يعضده|متابعات|متابعة|يؤيدها|ما يقويها")
CONTENT = re.compile(r"نكارة|نكارات|" + W + r"منكر" + E + r"(?! الحديث)|" + W + r"منكرة|باطل|مخالف|يخالف|شاذ|لا يصح متن")

NAMES = [("Sayf", W + r"سيف" + E),
         ("al-Waqidi", r"الواقدي|محمد بن عمر" + E + r"(?! بن)"),
         ("Abu Mikhnaf", r"أبي مخنف|أبو مخنف|ابي مخنف"),
         ("Ibn al-Kalbi", r"هشام بن محمد|ابن الكلبي|هشام الكلبي|عن هشام[،\s]|قال هشام|" + W + r"الكلبي" + E),
         ("al-Mada'ini", r"المدائني|علي بن محمد|^\W*و?قال علي[:،]|(?:حدثنا|حدثني|أخبرنا) علي(?:[،:]|\s+(?:عن|قال)" + E + ")"),
         ("Ibn Ishaq", r"ابن إسحاق|ابن اسحاق|محمد بن إسحاق")]
VERB = re.compile(r"حدث|أخبر|كتب إلي|كتب إلى السري|ذكر|زعم|روى|بإسناده|نبئت|حكي|حكى|قال أبو جعفر")
CONT = re.compile(r"^\W*(?:و?عن |و?عنه|و?قالوا|و?قالا|و?قال[:،]|رجع الحديث)")


def chain_class(text, prev):
    """Return (class, inherited)."""
    head = DIAC.sub("", text[:200]).strip()
    best = None
    for name, pat in NAMES:
        m = re.search(pat, head)
        if m and (best is None or m.start() < best[1]):
            best = (name, m.start())
    if best:
        return best[0], False
    if VERB.search(head[:120]):
        return "other named", False
    if CONT.search(head) and prev:
        return prev, True
    return "no chain", False


def first_sentence(v):
    v = DIAC.sub("", TAGS.sub("", v)).strip()
    return re.split(r"[\.\n]", v, 1)[0][:220]


def first_paragraph(v):
    v = DIAC.sub("", TAGS.sub("", v)).strip()
    return v.split("\n", 1)[0][:300]


def verdict_class(v):
    """Classes fixed in method/reception-tests-amendment-2.md, applied as amendment 3 says."""
    s, p = first_sentence(v), first_paragraph(v)
    if not s:
        return "none_other"
    if WEAK.search(s):
        return "weak_content_upheld" if UPHELD.search(p) else "weak"
    if SOUND.search(s):
        return "chain_sound"
    return "none_other"


def section(headings, last):
    h = " ".join(headings)
    part = "sound" if "صحيح تاريخ" in h else ("weak" if "ضعيف تاريخ" in h else last[0])
    cal = "Umar" if "عمر بن الخطاب" in h and "تاريخ عمر" in h else ("Uthman" if "تاريخ عثمان" in h else last[1])
    return part, cal


def load_pages(pages_dir, ids):
    pages, last = [], ("?", "?")
    for pid in ids:
        p = os.path.join(pages_dir, f"{pid}.json")
        if not os.path.exists(p):
            continue
        d = json.load(open(p, encoding="utf-8"))
        meta = json.loads(d["meta"]) if isinstance(d["meta"], str) else d["meta"]
        last = section(meta.get("headings") or [], last)
        body, _, foot = d["text"].partition(FOOT_SPLIT)
        body, foot = TAGS.sub("", body), TAGS.sub("", foot)
        notes = {}
        for m in re.finditer(r"\(([٠-٩]{1,2})\)\s*(.*?)(?=\n\s*\([٠-٩]{1,2}\)|\Z)", foot, re.S):
            notes[m.group(1).translate(AR)] = m.group(2).strip()
        pages.append({"pid": pid, "vol": meta.get("vol"), "page": meta.get("page"), "part": last[0], "caliph": last[1],
                      "body": body, "notes": notes})
    return pages


def walk(pages):
    reports, cur = [], None
    for pg in pages:
        starts = [(m.start(), m.end(), m.group(1).translate(AR), m.group(2) or "") for m in REPORT.finditer(pg["body"])]
        segs = []
        if cur is not None:
            end = starts[0][0] if starts else len(pg["body"])
            segs.append((cur, pg["body"][:end]))
        for i, (s, e, num, sub) in enumerate(starts):
            end = starts[i + 1][0] if i + 1 < len(starts) else len(pg["body"])
            cur = {"no": int(num), "sub": sub, "pid_start": pg["pid"], "vol": pg["vol"], "page": pg["page"],
                   "part": pg["part"], "caliph": pg["caliph"], "text": "", "verdict": "", "note_no": ""}
            reports.append(cur)
            segs.append((cur, pg["body"][e:end]))
        for rep, seg in segs:
            rep["text"] += seg
            rep["pid_end"] = pg["pid"]
            # the verdict marker is the last footnote marker before (or at) the unit's last al-Tabari reference
            refs = list(TABREF.finditer(seg))
            upto = seg[:refs[-1].end() + 8] if refs else seg
            ms = MARKER.findall(upto)
            if ms:
                rep["note_no"] = ms[-1].translate(AR)
                rep["verdict"] = pg["notes"].get(rep["note_no"], "")
    return reports


def finish(reports):
    rows, texts, prev = [], [], {}
    for r in reports:
        t = r["text"]
        refs = list(TABREF.finditer(t))
        ref, tail = "", 0
        if refs:
            m = refs[-1]
            ref = m.group(1).translate(AR) + "/" + m.group(2).translate(AR) + ("-" + m.group(3).translate(AR) if m.group(3) else "")
            tail = len(t[m.end():].strip())
            t = t[:m.start()]
        clean = MARKER.sub("", t)
        clean = TABREF.sub("", clean)
        clean = re.sub(r"(?:\s*\.\s*){6,}", " [...] ", clean)
        clean = re.sub(r"[ \t]+", " ", clean).strip()
        key = (r["part"], r["caliph"])
        cc, inh = chain_class(clean, prev.get(key))
        prev[key] = cc
        v = r.get("verdict", "")
        rid = "B%04d%s-%s%d" % (r["no"], r["sub"] and "/" + r["sub"] or "", r["part"][0], r["pid_start"])
        seen = prev.setdefault("_rids", set())
        if rid in seen:                      # a misprinted number repeated on one page: keep both units apart
            k = 2
            while "%s#%d" % (rid, k) in seen:
                k += 1
            rid = "%s#%d" % (rid, k)
        seen.add(rid)
        rows.append({"rid": rid, "no": r["no"], "sub": r["sub"], "part": r["part"], "caliph_section": r["caliph"],
                     "vol": r["vol"], "page": r["page"], "pid_start": r["pid_start"], "pid_end": r.get("pid_end"),
                     "tabari_ref": ref, "tail_chars": tail, "note_no": r["note_no"],
                     "verdict": DIAC.sub("", v).replace("\n", " ")[:400], "verdict_first": first_sentence(v),
                     "verdict_class": verdict_class(v), "content_rejected": bool(CONTENT.search(first_paragraph(v))),
                     "chain_class": cc, "chain_inherited": inh, "chars": len(clean)})
        texts.append({"rid": rid, "text": clean})
    return rows, texts


def selftest():
    cases = [
        ("إسناده صحيح.", "chain_sound"), ("إسناده ضعيف.", "weak"), ("إسناده ضعيف إلا أن متنه صحيح.", "weak_content_upheld"),
        ("إسناده ضعيف. ولبعضه شواهد", "weak_content_upheld"), ("في إسناده الواقدي، ولكن متنه صحيح", "weak_content_upheld"),
        ("في إسناده الواقدي وهو متروك", "weak"), ("في إسناده أبو خلف منكر الحديث", "weak"),
        ("في إسناده مجاهيل الحال، وهو خبر منكر", "weak"), ("هذا إسناد لا بأس به وأخرجه الترمذي", "chain_sound"),
        ("إسناده صحيح. رواه أحمد", "chain_sound"), ("قلنا: وكذلك ذكر الذهبي وفاة أبي عبس", "none_other"), ("", "none_other")]
    bad = 0
    for v, want in cases:
        got = verdict_class(v)
        if got != want:
            print("FAIL verdict", repr(v), got, want); bad += 1
    flags = [("في إسناده الواقدي وهو متروك، وفي متنه نكارة", True), ("إسناده ضعيف إلا أن متنه صحيح.", False),
             ("في إسناده أبو خلف منكر الحديث", False), ("والخبر منكر", True)]
    for v, want in flags:
        if bool(CONTENT.search(first_paragraph(v))) != want:
            print("FAIL content", repr(v)); bad += 1
    chains = [("كتب إلي السري عن شعيب، عن سيف، عن محمد", None, ("Sayf", False)),
              ("حدثني عمر، قال: حدثنا علي بن محمد، عن أبي مخنف", None, ("al-Mada'ini", False)),
              ("حدثني أحمد بن ثابت عن أبي معشر، قال: ضربه بالسيف", None, ("other named", False)),
              ("وعن أبي عثمان وأبي حارثة، قالا: افتتحت إيلياء", "Sayf", ("Sayf", True)),
              ("قال سيف: وذلك في صفر", None, ("Sayf", False)), ("رجع الحديث إلى حديث سيف: قالوا", None, ("Sayf", False)),
              ("المدائني قال: كانت عند عتبة", None, ("al-Mada'ini", False)),
              ("قال علي: وأخبرنا مسلمة، عن داود", None, ("al-Mada'ini", False)),
              ("حدثنا عمر، قال: حدثني علي عن عيسى بن يزيد", None, ("al-Mada'ini", False)),
              ("حدثني جعفر، قال: حدثنا عمرو وعلي بن حسين عن أبيه", None, ("other named", False)),
              ("وحج بالناس في هذه السنة عمر بن الخطاب", "Sayf", ("no chain", False)),
              ("قال محمد بن عمر: وحدثني عبد الله", None, ("al-Waqidi", False)),
              ("في قول الواقدي. فأما أبو معشر", None, ("al-Waqidi", False))]
    for t, prev, want in chains:
        got = chain_class(t, prev)
        if got != want:
            print("FAIL chain", repr(t), got, want); bad += 1
    m = REPORT.search("\n٩٠ / أ- حدّثني عمر")
    if not m or m.group(1) != "٩٠" or m.group(2) != "أ":
        print("FAIL sub-unit"); bad += 1
    print("self-test:", "all pass" if not bad else "%d failures" % bad)
    return bad


def main():
    if sys.argv[1:] == ["--test"]:
        sys.exit(1 if selftest() else 0)
    if selftest():
        sys.exit("self-test failed")
    pages_dir, out_csv, out_jsonl = sys.argv[1:4]
    ids = []
    for r in sys.argv[4:]:
        a, b = r.split("-")
        ids += list(range(int(a), int(b) + 1))
    rows, texts = finish(walk(load_pages(pages_dir, ids)))
    with open(out_jsonl, "w", encoding="utf-8") as fj:
        for t in texts:
            fj.write(json.dumps(t, ensure_ascii=False) + "\n")
    with open(out_csv, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(len(rows), "reports;", sum(r["chars"] for r in rows), "characters")
    print(Counter((r["part"], r["caliph_section"]) for r in rows))
    print(Counter(r["verdict_class"] for r in rows))
    print(Counter(r["chain_class"] for r in rows), "inherited:", sum(r["chain_inherited"] for r in rows))
    print("content_rejected:", sum(r["content_rejected"] for r in rows), "| tail>300:", sum(r["tail_chars"] > 300 for r in rows))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
