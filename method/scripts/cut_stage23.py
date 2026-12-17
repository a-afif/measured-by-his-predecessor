"""Cut stage 2 (Tier B, keyword-selected) and stage 3 (Tier C) chunks and write a manifest.
  python -I cut_stage23.py <out_dir>
Tier B chunks hold keyword-selected paragraphs (with the preceding paragraph as context, marked c¶).
"""
import sys, os, re, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus as C

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
CAL = r"(عمر بن الخطاب|عثمان بن عفان|\bعمر\b|\bعثمان\b|ابن عفان|ابن الخطاب)"
ADM = (r"(استعمل|ولاه|ولاها|ولي |عزل|عامله|عماله|عمال|العمال|كتب الي|كتب اليه|فكتب|خراج|جزيه|بيت المال|العطاء|الديوان|قاسم|شاطر|شكا|شكوا|شكاه|وفد|الوفد|"
       r"الامصار|امير|امراء|حاسب|محاسب|تفقد|بعث محمد بن مسلمه|حمي|اقطع|الفيء|الصوافي|نفي|سير|حبس|استشار|شاور|الشوري)")
NOT_CALIPH = (r"(عمر بن عبد العزيز|عبد الله بن عمر|عبيد الله بن عمر|ابن عمر|بن عمر|ابي عمر|ابو عمر|"
              r"عثمان بن حنيف|عثمان بن ابي العاص|ابن عثمان|بن عثمان|ابي عثمان|ابو عثمان)")

def is_candidate(p):
    t = C.norm(p["text"])
    return bool(p["kind"] == "p" and re.search(CAL, re.sub(NOT_CALIPH, " ", t)) and re.search(ADM, t))

def line(p, ctx=False):
    a, b = C.fmt_page(p["page_start"]), C.fmt_page(p["page_end"])
    pg = a if a == b else "%s-%s" % (a, b.split("/")[-1])
    return "%s¶%d [%s] %s%s" % ("c" if ctx else "", p["n"], pg, "## " if p["kind"] == "h" else "", p["text"])

manifest = []
def write(cid, prefix, lines, n, chars, context, source, pages):
    with open(os.path.join(OUT, cid + ".txt"), "w", encoding="utf-8") as fh:
        fh.write("CHUNK: %s\nCORPUS FILE: %s\nCONTEXT: %s\nPARAGRAPHS: %d\nFORMAT: ¶number [volume/page] text ; '##' marks a heading ; a line starting c¶ is context only\n---\n"
                 % (cid, C.find_file(prefix), context, n))
        fh.write("\n".join(lines) + "\n")
    manifest.append({"id": cid, "source": source, "context": context, "paras": n, "chars": chars, "pages": pages})

def tier_b(code, prefix, source, note, lo=None, hi=None):
    P = C.paragraphs(prefix); byn = {p["n"]: p for p in P}
    cand = [p for p in P if is_candidate(p) and (lo is None or lo <= p["n"] <= hi)]
    chosen = {p["n"] for p in cand}
    groups, cur, size = [], [], 0
    for p in cand:
        if cur and (size >= 36000 or len(cur) >= 110):
            groups.append(cur); cur, size = [], 0
        cur.append(p); size += len(p["text"])
    if cur:
        if groups and len(cur) < 25: groups[-1].extend(cur)
        else: groups.append(cur)
    for i, g in enumerate(groups, 1):
        lines = []
        for p in g:
            prev = byn.get(p["n"] - 1)
            if prev and prev["n"] not in chosen and prev["kind"] == "p": lines.append(line(prev, ctx=True))
            lines.append(line(p))
        ctx = ("%s Keyword-selected paragraphs (Tier B): they are NOT consecutive, so treat each ¶ paragraph as its own report unless adjacent numbers clearly continue one report. "
               "Many will be out of scope: the filter also catches Umar ibn Abd al-Aziz, Abd Allah ibn Umar, other men named Uthman, and rulings with no administrative side. "
               "Only reports on the conduct of the caliphs Umar ibn al-Khattab or Uthman ibn Affan in leading and controlling the state are in scope. "
               "Most are undated. If the bracket shows [?] or [0/0] there is no page; where a paragraph begins with a report number, give it in `volume_page`. %s" % (source + ".", note))
        write("%s-%02d" % (code, i), prefix, lines, len(g), sum(len(p["text"]) for p in g), ctx, source,
              "%s to %s" % (C.fmt_page(g[0]["page_start"]), C.fmt_page(g[-1]["page_end"])))
    return len(cand)

OPEN = re.compile(r"^(و?حدثني|و?حدثنا|و?اخبرنا|و?ذكر |و?قال |و?قالوا|و?ثم |و?فلما |\d+ )")
def tier_c(code, prefix, source, a, b, note):
    P = [p for p in C.paragraphs(prefix) if a <= p["n"] <= b]
    chunks, cur, size = [], [], 0
    for p in P:
        starts = p["kind"] == "h" or bool(OPEN.match(C.norm(p["text"])[:30]))
        if cur and ((size >= 38000 and starts) or size >= 52000):
            chunks.append(cur); cur, size = [], 0
        cur.append(p); size += len(p["text"])
    if cur:
        if chunks and size < 9000: chunks[-1].extend(cur)
        else: chunks.append(cur)
    for i, ch in enumerate(chunks, 1):
        ctx = "%s. Tier C: record every report. %s" % (source, note)
        write("%s-%02d" % (code, i), prefix, [line(p) for p in ch], len(ch), sum(len(p["text"]) for p in ch), ctx, source,
              "%s to %s" % (C.fmt_page(ch[0]["page_start"]), C.fmt_page(ch[-1]["page_end"])))

def head(prefix, start, after=0):
    return next(p["n"] for p in C.paragraphs(prefix) if p["kind"] == "h" and p["n"] > after and C.norm(p["text"]).startswith(start))

# ---------------- stage 2: Tier B ----------------
counts = {}
counts["AYU"] = tier_b("AYU", "0182Abu", "Abu Yusuf, Kitab al-Kharaj", "")
counts["AUB"] = tier_b("AUB", "0224Qasim", "Abu Ubayd, Kitab al-Amwal", "")
counts["IZJ"] = tier_b("IZJ", "0251Ibn", "Ibn Zanjawayh, Kitab al-Amwal", "Much of this book repeats Abu Ubayd through another chain; record each report as it stands.")
counts["YAD"] = tier_b("YAD", "0203Yahya", "Yahya ibn Adam, Kitab al-Kharaj", "")
counts["ARZ"] = tier_b("ARZ", "0211Cabd", "Abd al-Razzaq, al-Musannaf", "A hadith collection arranged by legal topic.")
counts["IAS"] = tier_b("IAS", "0235Ibn", "Ibn Abi Shaybah, al-Musannaf", "A hadith collection arranged by legal topic.")
counts["WAK"] = tier_b("WAK", "0306Wakic", "Waki', Akhbar al-Qudat", "Reports on judges; appointments of judges and the caliph's letters to them are in scope.")
counts["JAH"] = tier_b("JAH", "0331Jah", "al-Jahshiyari, Kitab al-Wuzara wa-l-Kuttab", "Reports on secretaries and the registers (diwan).")
counts["FUT"] = tier_b("FUT", "0279Baladhuri.Futuh", "al-Baladhuri, Futuh al-Buldan",
                       "A conquest-by-region narrative; conquest details are out of scope unless a caliph appoints, instructs, taxes, grants or removes.")
# ---------------- stage 3: Tier C ----------------
tier_c("DIN", "0282Abu", "al-Dinawari, al-Akhbar al-Tiwal: the conquests under Abu Bakr and Umar and the reign of Uthman",
       head("0282Abu", "الفتوحات الاسلاميه في عهد ابي بكر"), head("0282Abu", "ولايه علي بن ابي طالب") - 1,
       "al-Dinawari gives few chains (use transmitter 'none' and flag 'no chain'). Battle narrative is out of scope.")
a = head("0276Ibn", "مرض ابي بكر واستخلاف"); b = head("0276Ibn", "بيعه علي بن ابي طالب", a) - 1
tier_c("IMS", "0276Ibn", "pseudo-Ibn Qutaybah, al-Imamah wa-l-Siyasah: from Abu Bakr's appointment of Umar to the burial of Uthman", a, b,
       "The attribution of this book to Ibn Qutaybah is disputed; record what it says without comment. It gives few chains.")
a = head("0346Mas", "ذكر خلافه عمر بن الخطاب"); b = head("0346Mas", "ذكر خلافه", head("0346Mas", "ذكر خلافه عثمان بن عفان")) - 1
tier_c("MAS", "0346Mas", "al-Mas'udi, Muruj al-Dhahab: the caliphates of Umar and Uthman", a, b,
       "al-Mas'udi gives few chains (use transmitter 'none' and flag 'no chain') and writes from a pro-Alid standpoint; record what he says without comment.")
a = head("0314Ibn", "ذكر ابتداء مقتل عمر بن الخطاب")
P = C.paragraphs("0314Ibn")
b = next(p["n"] for p in P if p["n"] > a and p["kind"] == "h" and re.search(r"(بيعه علي|خلافه علي|ذكر بيعه امير)", C.norm(p["text"])[:80])) - 1 \
    if any(p["n"] > a and p["kind"] == "h" and re.search(r"(بيعه علي|خلافه علي|ذكر بيعه امير)", C.norm(p["text"])[:80]) for p in P) else a + 560
tier_c("IAK-T", "0314Ibn", "Ibn A'tham al-Kufi, Kitab al-Futuh: from the killing of Umar and the shura through the caliphate and killing of Uthman", a, b,
       "Ibn A'tham gives collective or no chains (use transmitter 'none' and flag 'no chain') and writes from a pro-Alid standpoint; record what he says without comment.")
counts["IAK-U"] = tier_b("IAK-U", "0314Ibn", "Ibn A'tham al-Kufi, Kitab al-Futuh (the caliphate of Umar)",
                         "This part is mostly conquest narrative, which is out of scope. Ibn A'tham gives collective or no chains.", head("0314Ibn", "ذكر خلافه عمر بن الخطاب"), a - 1)

json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
c = Counter(m["id"].rsplit("-", 1)[0] for m in manifest)
print("chunks:", len(manifest), "| total chars: %.2f M" % (sum(m["chars"] for m in manifest) / 1e6))
for k, v in c.items():
    ms = [m for m in manifest if m["id"].rsplit("-", 1)[0] == k]
    print("  %-6s %2d chunks, %7d chars, %4d paragraphs%s" % (k, v, sum(m["chars"] for m in ms), sum(m["paras"] for m in ms), (" (candidates %d)" % counts[k]) if k in counts else ""))
print("ids:", json.dumps([m["id"] for m in manifest]))
