"""Cut a chunk of the corpus into a numbered-paragraph text file for extraction.
  python -I make_chunk.py pages  <prefix> <out.txt> <vol> <first_page> <last_page> "<context>"
  python -I make_chunk.py paras  <prefix> <out.txt> <first_n> <last_n> "<context>"
  python -I make_chunk.py filter <prefix> <out.txt> <skip> <take> "<context>"   (Tier B keyword candidates)
Each line: ¶<n> [vol/page] text      (¶n is stable for a given corpus file)
"""
import sys, re
sys.stdout.reconfigure(encoding="utf-8")
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus as C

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

mode, prefix, out = sys.argv[1], sys.argv[2], sys.argv[3]
P = C.paragraphs(prefix)
if mode == "pages":
    vol, a, b = int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
    sel = [p for p in P if p["page_start"] and p["page_start"][0] == vol and a <= p["page_start"][1] <= b]
elif mode == "paras":
    a, b = int(sys.argv[4]), int(sys.argv[5])
    sel = [p for p in P if a <= p["n"] <= b]
else:
    skip, take = int(sys.argv[4]), int(sys.argv[5])
    cand = [p for p in P if is_candidate(p)]
    sel = cand[skip:skip + take]
    print("candidates in text:", len(cand))
context = sys.argv[-1]
with open(out, "w", encoding="utf-8") as fh:
    fh.write("CORPUS FILE: %s\nCONTEXT: %s\nPARAGRAPHS: %d (¶%d to ¶%d)\nFORMAT: ¶number [volume/page] text ; '##' marks a heading\n---\n"
             % (C.find_file(prefix), context, len(sel), sel[0]["n"], sel[-1]["n"]))
    if mode == "filter":
        byn = {p["n"]: p for p in P}; chosen = {p["n"] for p in sel}; lines = []
        for p in sel:
            prev = byn.get(p["n"] - 1)
            if prev and prev["n"] not in chosen and prev["kind"] == "p":
                lines.append(line(prev, ctx=True))
            lines.append(line(p))
        fh.write("\n".join(lines) + "\n")
    else:
        fh.write("\n".join(line(p) for p in sel) + "\n")
print(out.split("/")[-1], "paragraphs:", len(sel), "chars:", sum(len(p["text"]) for p in sel), "pages:", C.fmt_page(sel[0]["page_start"]), "to", C.fmt_page(sel[-1]["page_end"]))
