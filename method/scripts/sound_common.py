"""Shared pieces for module S (the two collections of sound reports): the books, the closed lists,
Arabic normalising, and the rule that sets a report's tier from the footnote sentences a reader copied.

Tier (design, section 8), set by rule and never by the reader:
  1     the footnote names al-Bukhari's Sahih or Muslim's as a source of the report
  2     a scholar other than the compiler judges the report or its chain sound or good
  3     the judgement of sound or good is the compiler's own
  weak  the footnote judges it weak, or names a defect, and nothing above applies
  none  no judgement of the chain (this includes "its men are trustworthy" and verdicts on single narrators)
Only a verdict on the report or its chain counts ("its chain is sound", "so the report is good", "X judged it
sound"). A verdict on a narrator ("trustworthy", "no harm in him") does not. Where a note gives a verdict and then
a defect, the later of the two decides.
The rule works on copied Arabic and is a first sorting. Every line the paper uses is read again on the page
(plan, task 3, step 7).
"""
import os
import re

BOOKS = {
    "umar": {"pdf": "sources/modern-arabic/hammad-2008-jami-al-athar-umar.pdf",
             "ocr": "sources/ocr-text/hammad-2008-jami-al-athar-umar.ocr.txt", "offset": 2, "caliph": "Umar"},
    "uthman": {"pdf": "sources/modern-arabic/hammad-2011-jami-al-athar-uthman.pdf",
               "ocr": "sources/ocr-text/hammad-2011-jami-al-athar-uthman.ocr.txt", "offset": 0, "caliph": "Uthman"},
}  # offset: PDF page = printed page + offset

FIELDS = ["batch", "volume", "pdf_page", "printed_page", "report_no", "caliph", "while_caliph", "act", "person_kind", "matter",
          "response", "objection_recorded", "objector", "summary", "quote_arabic", "source_named", "grading_text", "occasion_key", "cautions"]
NOT_LEADING = "not an act of leading"
RESPONDING = "responding to a person"
SEEING = "seeing to the people himself"            # added at the pilot (sheet v1.0)
ACTS = [RESPONDING, "consulting", "appointing or removing", "giving or withholding", "deciding a public measure", "instructing",
        SEEING, "a saying about leading", NOT_LEADING]
SHORT_FIELDS = ["batch", "volume", "pdf_page", "printed_page", "report_no", "caliph", "act", "summary"]   # a report that is not an act
PERSON = ["an official", "a Companion who objects or advises", "a critic from the provinces", "a petitioner", "other"]
MATTER = ["a measure of the caliph", "an alleged fault of an official", "a criticism of the caliph himself", "a request", "other"]
RESPONSE = ["accepts and changes", "explains or persuades", "lets pass or pardons", "declines", "rebukes", "penalises or exiles",
            "removes from office", "no response reported"]   # "declines" was added at the pilot (sheet v1.0)

MARKS = re.compile("[ً-ْٰـ‌-‏؜]")
FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ی": "ي",
                      "ؤ": "و", "ئ": "ي", "ة": "ه", "ک": "ك"})
ALEF = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})


def light(s):
    """Vowel marks and tatweel removed, the forms of alef folded, spaces kept: for the tier rule."""
    return re.sub(r"\s+", " ", MARKS.sub("", s or "").translate(ALEF)).strip()


def letters(s):
    """Arabic letters only, folded: for the loose comparison with the OCR text."""
    s = MARKS.sub("", s or "").translate(FOLD).replace("ء", "")
    return re.sub("[^ء-ي]", "", s)


def ocr_pages(root, volume):
    text = open(os.path.join(root, BOOKS[volume]["ocr"]), encoding="utf-8").read()
    parts = re.split(r"=== page (\d+) ===", text)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}


# ---------------------------------------------------------------- the tier rule
NAME_BEFORE = {"بن", "ابن", "ابي", "ابو", "ابا", "بنت"}
GRADING_BEFORE = {"شرط", "رجال", "رجاله", "شرطهما"}
NOT_SAHIH_AFTER = ("في الادب", "في التاريخ", "في تاريخه", "في خلق", "في القراءة", "في رفع", "في جزء", "تعليقا", "معلقا", "في الكنى",
                   "في الضعفاء")
L = "[ء-ي]"                        # an Arabic letter
VERDICT = "(صحيح|حسن|جيد|قوي|ثابت)"
ANCHOR = "(اسناده|اسنادها|اسناد|الاسناد|سنده|باسناد|بسند|الاثر|الحديث|الخبر|هو|هذا)"
# a verdict on the report or its chain
CHAIN_POS = re.compile(
    "(?<!%s)[وفب]?%s(?!%s)[^|،.؛:]{0,30}?(?<!%s)%s(?!%s)" % (L, ANCHOR, L, L, VERDICT, L)      # "its chain is sound", "so the report is good"
    + "|(?<!%s)[وف]?(صححه|صححها|حسنه|حسنها|جوده|قواه)(?!%s)" % (L, L)                            # "X judged it sound"
    + "|(?<!%s)[وف]?(صحح|حسن|جود|قوى)\\s+(اسناده|سنده)" % L                                      # "X judged its chain sound"
    + "|(?<!%s)%s\\s+(بمجموع|لغيره|لذاته|موقوف|مرفوع|على شرط)" % (L, VERDICT)                      # "good by its two chains", "sound, by the standard of"
    + "|[«\"]\\s*[وف]?(اسناده\\s+|اسناد\\s+)?%s\\s*[»\"]" % VERDICT                                # a quoted one-word verdict
    + "|^\\s*%s\\s*$" % VERDICT)
NEGATED = re.compile("غير صحيح|ليس بصحيح|لا يصح|لا يثبت|غير ثابت")
CHAIN_NEG = re.compile("ضعيف|ضعفه|لا يصح|غير صحيح|ليس بصحيح|منكر|واه|موضوع|لا يثبت|منقطع|انقطاع|معضل|جهالة|مجهول|"
                       "فيه مقال|علتان|علة|لم يدرك|لم يسمع")
# titles and phrases that hold the word "sahih" without judging this report
MASK = re.compile("رجال الصحيحين|رجال الصحيح|في صحيحه|صحيح البخاري|صحيح مسلم|صحيح ابن حبان|صحيح ابن خزيمة|حسن الحديث|صحيح الحديث")
GRADER_VERB = re.compile("(صححه|صححها|حسنه|حسنها|جوده|قواه|صحح\\s+اسناده|حسن\\s+اسناده|جود\\s+اسناده|قوى\\s+اسناده|صحح\\s+سنده|حسن\\s+سنده)")
MODERN = re.compile("الالباني|شاكر|الارناؤوط|الارنؤوط|الدويش|د\\. ?عبد ?السلام|دراسة نقدية|السلسلة الصحيحة|صحيح الجامع|صحيح سنن|ارواء الغليل|محققه")
SAID = re.compile("^[وف]?(قال|قاله|ذكر)\\s+(?!قلت)")
# the title of a commentary on one of the two Sahihs: to cite the commentary is not to name the Sahih as the source.
# (Found on the page, 29 Nov 2026: "فتح الباري بشرح صحيح البخاري (9/19)" stood for Ibn Hajar's own words, Uthman volume p. 269.)
# "صحيح مسلم بشرح النووي" and "مسلم الصحيح شرح النووي" are not touched: there the Sahih is named first.
COMMENTARY = re.compile("[بل]?شرح\\s+(صحيح\\s+)?(البخاري|مسلم)"
                        "|(شرح|حاشية|تعليق)\\s+[ء-ي]+(\\s+[ء-ي]+)?\\s+على\\s+(صحيح\\s+)?(البخاري|مسلم)")


def in_sahihayn(source_named):
    s = COMMENTARY.sub(" ", light(source_named))
    # "الشيخان ... برواية البلاذري" is the title of a printed part of Ansab al-ashraf (the two shaykhs are Abu Bakr and Umar)
    if re.search("متفق عليه|الشيخان(?!\\s+(برواية|ابو بكر))|اخرجاه|في الصحيحين", s):
        return True
    words = re.sub("[،؛,;()\\[\\]«»\"]", " ", s).split()
    for i, w in enumerate(words):
        base = re.sub("^[وف]", "", w.strip(".:"))
        if base not in ("البخاري", "مسلم"):
            continue
        prev = words[i - 1] if i else ""
        nxt = " ".join(words[i + 1:i + 3])
        if base == "مسلم" and (prev in NAME_BEFORE or words[i + 1:i + 2] == ["بن"]):
            continue                      # a narrator's name
        if prev in GRADING_BEFORE:
            continue                      # "by Muslim's standard", "the men of al-Bukhari": a grading, not a source
        if any(nxt.startswith(x) for x in NOT_SAHIH_AFTER):
            continue                      # another book of al-Bukhari
        return True
    return False


def judge(j):
    """One copied judgement -> ("pos", named) | ("neg", False) | ("", False)."""
    hide = lambda m: "#" * len(m.group(0))
    cleaned = MASK.sub(hide, NEGATED.sub(hide, j))
    pos = [(m.start(), m.end()) for m in CHAIN_POS.finditer(cleaned)]
    neg = [m.end() for m in CHAIN_NEG.finditer(j)]
    last_pos, last_neg = (pos[-1][1] if pos else -1), (max(neg) if neg else -1)
    if last_pos > last_neg:
        named = bool(GRADER_VERB.search(j) or MODERN.search(j))
        said = SAID.match(j)
        if said and not named:
            # "X said: ..." counts only if the verdict stands in the first clause of what X said
            colon = j.find(":")
            start = colon + 1 if 0 <= colon <= 70 else said.end()
            ends = [k for k in (j.find(c, start) for c in "،؛") if k != -1]
            end = min(ends) if ends else len(j)
            named = any(start <= a < end for a, _ in pos)
        return "pos", named
    if last_neg >= 0:
        return "neg", False
    return "", False


def tier(source_named, grading_text):
    """-> (tier, note). tier is "1", "2", "3", "weak" or "none"."""
    if in_sahihayn(source_named):
        return "1", "names al-Bukhari or Muslim"
    g = light(grading_text)
    if not g or g == "none":
        return "none", "no judgement copied"
    named_pos = weak = False
    last_own = ""                       # among the compiler's own statements the later one decides
    for j in [x.strip() for x in g.split("|") if x.strip()]:
        kind, named = judge(j)
        if kind == "pos" and named:
            named_pos = True
        elif kind == "pos":
            last_own = "pos"
        elif kind == "neg":
            last_own, weak = "neg", True
    if named_pos:
        return "2", "sound or good by a named scholar" + ("; a defect is also noted: read the note" if weak else "")
    if last_own == "pos":
        return "3", "sound or good in the compiler's own judgement" + ("; a defect is also noted: read the note" if weak else "")
    if last_own == "neg":
        return "weak", "judged weak or a defect named"
    return "none", "narrators called trustworthy, no verdict on the chain" if "ثقات" in g or "ثقة" in g else "no verdict recognised"
