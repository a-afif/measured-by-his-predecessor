"""Cut the stage-1 (Tier A) ranges of the corpus into extraction chunks and write a manifest.
  python -I cut_stage1.py <out_dir>
Chunks are about 38,000 characters and break only before a heading or a paragraph that opens a new chain,
so that a report is not split between two chunks where that can be avoided.
"""
import sys, os, re, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus as C

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
TARGET, HARD = 38000, 52000
OPEN = re.compile(r"^(و?كتب الي|و?حدثني|و?حدثنا|و?اخبرنا|و?اخبرني|و?قال ابو جعفر|و?في هذه السنه|و?فيها |و?ذكر |و?قال الواقدي|و?قال علي بن محمد|و?قال المدائني|"
                  r"و?قال ابو مخنف|و?قال هشام|و?قال ابن اسحاق|و?قالوا|\d+ ?-|و?اما |و?حج بالناس|و?زعم|و?روي)")

def line(p):
    a, b = C.fmt_page(p["page_start"]), C.fmt_page(p["page_end"])
    pg = a if a == b else "%s-%s" % (a, b.split("/")[-1])
    return "¶%d [%s] %s%s" % (p["n"], pg, "## " if p["kind"] == "h" else "", p["text"])

def split(paras):
    chunks, cur, size = [], [], 0
    for p in paras:
        starts = p["kind"] == "h" or bool(OPEN.match(C.norm(p["text"])[:40]))
        if cur and ((size >= TARGET and starts) or size >= HARD):
            chunks.append(cur); cur, size = [], 0
        cur.append(p); size += len(p["text"])
    if cur:
        if chunks and size < 9000:
            chunks[-1].extend(cur)
        else:
            chunks.append(cur)
    return chunks

manifest = []
def emit(code, prefix, paras, context, year_of=None):
    for i, ch in enumerate(split(paras), 1):
        cid = "%s-%02d" % (code, i)
        ctx = context
        if year_of:
            ctx += " The annal in force at the start of this chunk is the year %s AH; later year headings inside the chunk change it." % year_of(ch[0]["n"])
        path = os.path.join(OUT, cid + ".txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("CHUNK: %s\nCORPUS FILE: %s\nCONTEXT: %s\nPARAGRAPHS: %d (¶%d to ¶%d)\nFORMAT: ¶number [volume/page] text ; '##' marks a heading\n---\n"
                     % (cid, C.find_file(prefix), ctx, len(ch), ch[0]["n"], ch[-1]["n"]))
            fh.write("\n".join(line(p) for p in ch) + "\n")
        manifest.append({"id": cid, "context": ctx, "paras": len(ch), "chars": sum(len(p["text"]) for p in ch),
                         "pages": "%s to %s" % (C.fmt_page(ch[0]["page_start"]), C.fmt_page(ch[-1]["page_end"]))})

def rng(P, a, b):
    return [p for p in P if a <= p["n"] <= b]

# ---- al-Tabari, years 13-35 AH ----
P = C.paragraphs("0310Tabari")
YEARS = {"ثلاث عشره": 13, "اربع عشره": 14, "خمس عشره": 15, "ست عشره": 16, "سبع عشره": 17, "ثمان عشره": 18, "تسع عشره": 19, "عشرين": 20,
         "احدي وعشرين": 21, "اثنتين وعشرين": 22, "ثلاث وعشرين": 23, "اربع وعشرين": 24, "خمس وعشرين": 25, "ست وعشرين": 26, "سبع وعشرين": 27,
         "ثمان وعشرين": 28, "تسع وعشرين": 29, "ثلاثين": 30, "احدي وثلاثين": 31, "اثنتين وثلاثين": 32, "ثلاث وثلاثين": 33, "اربع وثلاثين": 34,
         "خمس وثلاثين": 35, "ست وثلاثين": 36}
marks = []
for p in P:
    t = C.norm(p["text"])
    if t.startswith("ثم دخلت سنه") and len(t) < 60 and "مائ" not in t:
        y = re.sub(r"^ثم دخلت سنه( سنه)? ", "", t).strip()
        if y in YEARS:
            marks.append((p["n"], YEARS[y]))
start = next(n for n, y in marks if y == 13); end = next(n for n, y in marks if y == 36) - 1
def tab_year(n):
    return max((y for m, y in marks if m <= n and 13 <= y <= 36), default=13)
emit("TAB", "0310Tabari", rng(P, start, end),
     "al-Tabari, Tarikh al-Rusul wa-l-Muluk, annals for 13-35 AH (caliphates of Umar, 13-23, and Uthman, 23-35). Tier A: record every report. "
     "Put the annal year in `annal_year`.", tab_year)

# ---- Ibn Shabba: Umar and Uthman sections ----
P = C.paragraphs("0262CumarIbnShabba")
a = next(p["n"] for p in P if p["kind"] == "h" and C.norm(p["text"]).startswith("ذكر هجره عمر بن الخطاب"))
b = next(p["n"] for p in P if p["kind"] == "h" and C.norm(p["text"]).startswith("مقتل عمر بن الخطاب"))
emit("SHB-U", "0262CumarIbnShabba", rng(P, a, b - 1),
     "Ibn Shabba, Tarikh al-Madinah: the section on Umar ibn al-Khattab. Tier A: record every report. Headings like [ص: 664] are page headings, not content. "
     "Ibn Shabba gives hadith-style chains; put the whole chain in `chain`.")
emit("SHB-T", "0262CumarIbnShabba", rng(P, b, P[-1]["n"]),
     "Ibn Shabba, Tarikh al-Madinah: from the killing of Umar and the shura through the whole section on Uthman ibn Affan. Tier A: record every report. "
     "Headings like [ص: 1064] are page headings, not content. Ibn Shabba gives hadith-style chains; put the whole chain in `chain`.")

# ---- al-Baladhuri, Ansab al-Ashraf: Uthman and Umar sections ----
P = C.paragraphs("0279Baladhuri.Ansab")
def first(pred, after=0):
    return next(p["n"] for p in P if p["n"] > after and pred(C.norm(p["text"])))
ua = first(lambda t: "فولد عفان بن ابي العاص عثمان بن عفان" in t)
ub = first(lambda t: "وولد لعثمان بن عفان" in t[:40], ua)
emit("ANS-T", "0279Baladhuri.Ansab", rng(P, ua, ub - 1),
     "al-Baladhuri, Ansab al-Ashraf: the section on Uthman ibn Affan (his conduct, what was objected to, the governors, the critics, his killing). Tier A: record every report. "
     "NOTE: the page numbers of this corpus file do not match the edition named in Shamela; copy them as shown and add the word 'corpus-paging' in `notes` of every row. "
     "Paragraphs often begin with a report number such as '1376-'; include it in `volume_page`.")
oa = first(lambda t: t.startswith("نسب بني عدي بن كعب"))
ob = first(lambda t: t.startswith("واما عبيد الله بن عمر بن الخطاب"), oa)
emit("ANS-U", "0279Baladhuri.Ansab", rng(P, oa, ob - 1),
     "al-Baladhuri, Ansab al-Ashraf: the section on Umar ibn al-Khattab within the genealogy of Banu Adi. Tier A: record every report. "
     "NOTE: the page numbers of this corpus file do not match the edition named in Shamela; copy them as shown and add the word 'corpus-paging' in `notes` of every row.")

# ---- Ibn Sa'd: the two caliphs, then officials and critics ----
P = C.paragraphs("0230IbnSacd")
entry = re.compile(r"^(\d+) +(.*)")   # norm() turns "14- name" into "14 name"
heads = [(p["n"], entry.match(C.norm(p["text"]))) for p in P if p["kind"] == "h"]
heads = [(n, m.group(2)) for n, m in heads if m]
def bio(name_rx):
    out = []
    for i, (n, name) in enumerate(heads):
        if re.match(name_rx, name):
            nxt = heads[i + 1][0] if i + 1 < len(heads) else P[-1]["n"] + 1
            out.append((n, nxt - 1, name))
    return out
for code, rx, who in (("ISD-T", r"عثمان بن عفان", "Uthman ibn Affan"), ("ISD-U", r"عمر بن الخطاب", "Umar ibn al-Khattab")):
    a, b, _ = bio(rx)[0]
    emit(code, "0230IbnSacd", rng(P, a, b),
         "Ibn Sa'd, al-Tabaqat al-Kubra (al-Ilmiyyah edition): the biography of %s. Tier A: record every report. Reports on his life before he became caliph "
         "(conversion, battles with the Prophet, appearance, family) are out of scope." % who)
OFFICIALS = ["سعد بن ابي وقاص", "ابو موسي الاشعري", "المغيره بن شعبه", "عمار بن ياسر", "عبد الله بن مسعود", "عمرو بن العاص", "معاويه بن ابي سفيان",
             "ابو عبيده بن الجراح", "خالد بن الوليد", "عتبه بن غزوان", "عثمان بن حنيف", "حذيفه بن اليمان", "محمد بن مسلمه", "ابو ذر", "الوليد بن عقبه",
             "سعيد بن العاص", "عبد الله بن عامر", "عبد الله بن سعد بن ابي سرح", "ابو هريره", "يعلي بن اميه", "يعلي بن منيه", "عثمان بن ابي العاص",
             "عياض بن غنم", "عمير بن سعد", "سعيد بن عامر", "سلمان الفارسي", "عبد الرحمن بن عوف", "عبد الله بن الارقم", "مروان بن الحكم",
             "قدامه بن مظعون", "العلاء بن الحضرمي", "يزيد بن ابي سفيان", "شرحبيل بن حسنه", "النعمان بن مقرن", "زياد بن ابي سفيان", "جرير بن عبد الله",
             "الاشتر", "مالك بن الحارث", "محمد بن ابي حذيفه", "محمد بن ابي بكر", "عبد الله بن عباس", "زيد بن ثابت", "ابي بن كعب", "معاذ بن جبل",
             "ابو الدرداء", "عباده بن الصامت", "كعب بن سور", "شريح", "سمره بن جندب", "عبد الرحمن بن سمره", "حبيب بن مسلمه", "الاحنف بن قيس",
             "عبد الله بن خالد بن اسيد", "علي بن اميه", "نافع بن عبد الحارث", "عتاب بن اسيد", "خالد بن العاص", "سفيان بن عبد الله", "عبد الله بن ابي ربيعه"]
sel, seen, names = [], set(), []
for nm in OFFICIALS:
    for a, b, name in bio(re.escape(nm)):
        if a in seen: continue
        seen.add(a); part = rng(P, a, b); size = sum(len(p["text"]) for p in part)
        if size > 60000:      # very long entries: keep the first 60,000 characters
            acc, keep = 0, []
            for p in part:
                if acc > 60000: break
                keep.append(p); acc += len(p["text"])
            part = keep
        sel.append((a, part)); names.append(name[:40])
sel.sort()
flat = [p for _, part in sel for p in part]
emit("ISD-O", "0230IbnSacd", flat,
     "Ibn Sa'd, al-Tabaqat al-Kubra: biographies of governors, treasurers, judges, inspectors and critics who served or opposed Umar and Uthman. "
     "The entries are NOT consecutive: a heading 'number - name' starts each new biography. Tier A: record every report, but a report is in scope only if it shows "
     "Umar or Uthman appointing, instructing, checking, correcting, removing, paying or answering the person; reports with no act by a caliph but about the person's "
     "conduct in office are `context`; everything else (conversion, battles with the Prophet, death, family, hadith he transmitted) is out of scope.")

# ---- Khalifah ----
P = C.paragraphs("0240Ibn")
a = next(p["n"] for p in P if C.norm(p["text"]).startswith("سنه ثلاث عشره"))
b = next(p["n"] for p in P if C.norm(p["text"]).startswith("سنه ست وثلاثين"))
emit("KHA", "0240Ibn", rng(P, a, b - 1),
     "Khalifah ibn Khayyat, Tarikh: years 13-35 AH, including his lists of the governors, judges and officials of Umar and of Uthman. Tier A: record every report. "
     "In the lists ('تسمية عمال ...') write one row per province paragraph, with every named official in `persons`, `instrument` as ['appointment'] and the list's caliph in `caliph`. "
     "Year paragraphs begin 'سنة ...': put that year in `annal_year`.")

# ---- Ibn Abd al-Hakam ----
P = C.paragraphs("0257Ibn")
h = {C.norm(p["text"])[:40]: p["n"] for p in P if p["kind"] == "h"}
def hn(start):
    return next(n for t, n in h.items() if t.startswith(start))
part = rng(P, hn("ذكر سبب دخول عمرو بن العاص مصر"), hn("ذكر الخطط") - 1) + rng(P, hn("خروج عمرو الي الريف"), hn("ذكر من كان يخرج علي غزو المغرب") - 1)
emit("IAH", "0257Ibn", part,
     "Ibn Abd al-Hakam, Futuh Misr: the conquest and early administration of Egypt under Amr ibn al-As (for Umar) and Abd Allah ibn Sa'd ibn Abi Sarh (for Uthman), "
     "including Umar's sharing of his governors' wealth, the delay of the Egyptian revenue, the removal of Amr, and the campaigns in Ifriqiya. Tier A: record every report. "
     "(The long section on the settlement plots of Fustat has been left out.)")

# ---- al-Kindi ----
P = C.paragraphs("0350Muh")
b = next(p["n"] for p in P if "ولايه قيس بن سعد بن عباده" in C.norm(p["text"])[:60])
emit("KIN", "0350Muh", rng(P, 2, b - 1),
     "al-Kindi, Kitab al-Wulat (governors of Egypt): Amr ibn al-As, Abd Allah ibn Sa'd ibn Abi Sarh, and the seizure of Egypt by Muhammad ibn Abi Hudhayfah. "
     "Tier A: record every report. Lines beginning BIO_MAN$ are headings added by the corpus.")

# ---- al-Ya'qubi ----
P = C.paragraphs("0292Yac")
a = next(p["n"] for p in P if p["kind"] == "h" and C.norm(p["text"]).startswith("ايام عمر بن الخطاب"))
b = next(p["n"] for p in P if p["kind"] == "h" and C.norm(p["text"]).startswith("خلافه امير") and p["n"] > a)
emit("YAQ", "0292Yac", rng(P, a, b - 1),
     "al-Ya'qubi, Tarikh: the reigns of Umar and Uthman. Tier A: record every report. al-Ya'qubi rarely gives chains (use transmitter 'none' and flag 'no chain') "
     "and writes from a pro-Alid standpoint; record what he says without comment.")

# ---- Sayf ibn Umar ----
P = C.paragraphs("0200Sayf")
b = next(p["n"] for p in P if p["kind"] == "h" and C.norm(p["text"]).startswith("خلافه علي بن ابي طالب"))
emit("SAY", "0200Sayf", rng(P, 1, b - 1),
     "Sayf ibn Umar, Kitab al-Fitnah wa-Waq'at al-Jamal (as reconstructed by a modern editor): the part on the revolt against Uthman and his killing. "
     "Tier A: record every report. The transmitter of every report here is 'Sayf ibn Umar'; section headings were added by the modern editor.")

json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
c = Counter(m["id"].rsplit("-", 1)[0] for m in manifest)
print("chunks:", len(manifest), "| total chars: %.2f M" % (sum(m["chars"] for m in manifest) / 1e6))
for k, v in c.items():
    ms = [m for m in manifest if m["id"].rsplit("-", 1)[0] == k]
    print("  %-6s %2d chunks, %7d chars, paras %d, %s ... %s" % (k, v, sum(m["chars"] for m in ms), sum(m["paras"] for m in ms), ms[0]["pages"].split(" to ")[0], ms[-1]["pages"].split(" to ")[-1]))
print("largest chunk:", max(m["chars"] for m in manifest), "smallest:", min(m["chars"] for m in manifest))
print("Ibn Sa'd officials found (%d):" % len(names), "; ".join(names))
