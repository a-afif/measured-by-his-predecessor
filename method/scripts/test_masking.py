"""Tests of the masking of the two caliphs' names (method/masking-test-rule.md, section 3). No AI involved.

Usage:  python -I method/scripts/test_masking.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import masking_common as MC  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
FAILED, N = [], 0
T = {"Umar": MC.TOKEN_S, "Uthman": MC.TOKEN_P}
S, P = MC.TOKEN_S, MC.TOKEN_P


def case(name, got, want):
    global N
    N += 1
    ok = got == want
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else "\n     got  %r\n     want %r" % (got, want)))
    if not ok:
        FAILED.append(name)


def m(text):
    return MC.mask(text, T)[0]


# ------------------------------------------------------------------ forms that are replaced
case("Umar alone", m("فقال عمر: لا"), "فقال %s: لا" % S)
case("Umar ibn al-Khattab as a whole", m("أن عمر بن الخطاب كتب"), "أن %s كتب" % S)
case("Umar ibn al-Khattab spelt with alif", m("أن عمر ابن الخطاب كتب"), "أن %s كتب" % S)
case("Ibn al-Khattab alone", m("فقال ابن الخطاب"), "فقال %s" % S)
case("O son of al-Khattab, without alif", m("يا بن الخطاب اتق الله"), "يا %s اتق الله" % S)
case("Abu Hafs, three cases", [m("يا أبا حفص"), m("قال أبو حفص"), m("إلى أبي حفص")], ["يا %s" % S, "قال %s" % S, "إلى %s" % S])
case("al-Faruq", m("وكان الفاروق"), "وكان %s" % S)
case("Uthman alone", m("فقال عثمان رضي الله عنه"), "فقال %s رضي الله عنه" % P)
case("Uthman ibn Affan as a whole", m("بايعوا عثمان بن عفان"), "بايعوا %s" % P)
case("Ibn Affan alone", m("فقال ابن عفان"), "فقال %s" % P)
case("O son of Affan, without alif", m("يا بن عفان"), "يا %s" % P)
case("Dhu al-Nurayn, three cases", [m("ذو النورين"), m("إلى ذي النورين"), m("رأيت ذا النورين")], [P, "إلى %s" % P, "رأيت %s" % P])
case("a passage that names both keeps the two apart", m("كتب عمر إلى عثمان"), "كتب %s إلى %s" % (S, P))
case("punctuation after the name", m("عمر، وعثمان."), "%s، و%s." % (S, P))
case("after a word that ends like Umm: in the days of Umar", m("في أيام عمر"), "في أيام %s" % S)
case("after a word that ends like Umm: Uthman's slave", m("غلام عثمان"), "غلام %s" % P)
case("after a word that ends like Abi: a Bedouin to Umar", m("فقال أعرابي عمر"), "فقال أعرابي %s" % S)
case("after a word that ends like ibn: in Umar's milk", m("قام عمر"), "قام %s" % S)

# ------------------------------------------------------------------ joined letters
case("and Umar", m("أبو بكر وعمر"), "أبو بكر و%s" % S)
case("to Umar: ل with the article is written لل", m("فقيل لعمر"), "فقيل ل%s" % S[1:])
case("with Umar", m("فجيء بعمر"), "فجيء ب%s" % S)
case("like Umar", m("كعمر في عدله"), "ك%s في عدله" % S)
case("and to Uthman", m("ولعثمان مال"), "ول%s مال" % P[1:])
case("then Uthman", m("فعثمان أحق"), "ف%s أحق" % P)
case("and Ibn al-Khattab", m("وابن الخطاب"), "و%s" % S)
case("to Ibn Affan", m("لابن عفان"), "ل%s" % P[1:])
case("to al-Faruq", m("للفاروق"), "ل%s" % S[1:])

# ------------------------------------------------------------------ names left alone
same = [
    ("Ibn Umar", "عبد الله بن عمر"),
    ("Ibn Umar with alif", "قال ابن عمر"),
    ("to Ibn Umar", "قيل لابن عمر"),
    ("Ibn Umar ibn al-Khattab", "عبد الله بن عمر بن الخطاب"),
    ("Ibn Umar ibn al-Khattab, with alif", "عبد الله ابن عمر ابن الخطاب"),
    ("and Ibn Umar", "وابن عمر"),
    ("Aban ibn Uthman ibn Affan, with alif", "أبان ابن عثمان ابن عفان"),
    ("Hafsah bint Umar", "حفصة بنت عمر"),
    ("Umar ibn Abd al-Aziz", "عمر بن عبد العزيز"),
    ("Umar ibn Sa'd", "عمر بن سعد"),
    ("Umar ibn Sa'd with alif", "عمر ابن سعد"),
    ("Zayd ibn al-Khattab", "زيد بن الخطاب"),
    ("Zayd ibn al-Khattab with alif", "زيد ابن الخطاب"),
    ("Uthman ibn Hunayf", "عثمان بن حنيف"),
    ("Uthman ibn Abi al-As", "عثمان بن أبي العاص"),
    ("Uthman ibn Maz'un", "عثمان بن مظعون"),
    ("Aban ibn Uthman ibn Affan", "أبان بن عثمان بن عفان"),
    ("Amr ibn Uthman", "عمرو بن عثمان"),
    ("Abu Uthman al-Nahdi", "أبو عثمان النهدي"),
    ("Abu Umar", "أبا عمر"),
    ("Amr", "عمرو بن العاص"),
    ("Ma'mar", "حدثنا معمر"),
    ("Imran", "عمران بن حصين"),
    ("an oath: la-'amru Allah", "لعمر الله"),
    ("an oath: la-'amri", "لعمري"),
    ("an oath: la-'amru abika", "لعمر أبيك"),
    ("the Commander of the Faithful", "يا أمير المؤمنين"),
    ("Hafsah", "حفصة"),
    ("the Uthmani party", "العثمانية"),
]
for name, text in same:
    case("left alone: " + name, m(text), text)

# ------------------------------------------------------------------ counts, the draw, and what is left
txt, c = MC.mask("قال عمر بن الخطاب لعثمان وعمر حاضر", T)
case("replacements are counted by caliph and kind", dict(c), {"Umar: name": 2, "Uthman: name": 1})
case("nothing of either name is left in a masked text", MC.unmasked(txt), [])
case("a text of other names is left whole and counted as nothing", MC.mask("حدثنا معمر عن ابن عمر", T), ("حدثنا معمر عن ابن عمر", {}))
case("the text is set on single spaces", m("قال\n  عمر"), "قال %s" % S)
d = MC.draw("E-test-1")
case("the draw gives each caliph a token, and the two differ", sorted(d) == ["Umar", "Uthman"] and d["Umar"] != d["Uthman"], True)
case("the draw is the same each time", MC.draw("E-test-1"), d)
draws = [MC.draw("E%d" % i)["Umar"] == S for i in range(400)]
case("the draw falls about half each way (between 160 and 240 of 400)", 160 <= sum(draws) <= 240, True)
case("the reader's letters map back to the caliphs", MC.letters({"Umar": P, "Uthman": S}), {"س": "Uthman", "ص": "Umar"})
case("no token names a caliph", any(w in (S + P) for w in ("عمر", "عثمان", "Umar", "Uthman")), False)

# ------------------------------------------------------------------ the masked reader's prompt, and finishing a masked batch
import json      # noqa: E402
import tempfile  # noqa: E402
import run_response_reader as RR     # noqa: E402
import finish_response_batch as FB   # noqa: E402
import response_common as RC         # noqa: E402

pr_plain = RR.prompt("s.md", ["p1.txt"], ["o1.jsonl"], [3])
pr_mask = RR.prompt("s.md", ["p1.txt"], ["o1.jsonl"], [3], masked=True)
case("the masked prompt is the plain prompt with one paragraph added", pr_mask.startswith(pr_plain) and len(pr_mask) > len(pr_plain), True)
case("the masked prompt names both tokens", "الخليفة (س)" in pr_mask and "الخليفة (ص)" in pr_mask, True)
case("the masked prompt says nothing of the caliphs' names, the question or the reputations",
     any(w in pr_mask.lower() for w in ("umar", "uthman", "firm", "gentle", "manner", "lenient", "hypothes", "pilot")), False)
case("a token's letter is read in its three forms", [FB.mask_letter(x) for x in ("س", "(س)", "الخليفة (ص)", "Umar")], ["س", "س", "ص", "Umar"])

root = tempfile.mkdtemp(prefix="mask-root-")
stage = os.path.join(root, "analysis", "focal", "maskR")
os.makedirs(os.path.join(stage, "in"))
os.makedirs(os.path.join(stage, "raw", "mask"))
os.makedirs(os.path.join(stage, "logs"))
text = "فكتب إليه %s: لا تعاقبهم ولكن احملهم إلي حتى أنظر في أمرهم" % P
item = {"item": "R01-01", "part": 1, "event_id": "EV-TEST-1", "caliph": "Uthman", "selected_by": ["critic"],
        "reports": [{"row_id": "R00001", "arabic_text": text}],
        "mask_tokens": {"Umar": S, "Uthman": P}, "mask_letters": {"س": "Umar", "ص": "Uthman"}}
with open(os.path.join(stage, "in", "R01.jsonl"), "w", encoding="utf-8") as fh:
    fh.write(json.dumps(item, ensure_ascii=False) + "\n")
enc = {"caliph": "الخليفة (ص)", "while_caliph": "yes", "person": "the Egyptians", "person_kind": RC.PERSON[2],
       "matter": RC.MATTER[2], "response": "explains or persuades", "fixed_penalty": "no", "brought_by": "Ibn Abi Sarh",
       "brought_by_kind": RC.PERSON[0], "rows": ["R00001"], "summary": "A governor asks leave to punish; the caliph refuses.",
       "key_quote_arabic": "%s: لا تعاقبهم ولكن احملهم إلي" % P, "key_quote_row": "R00001",
       "key_quote_translation": "Do not punish them, but send them to me", "occasion_key": "governor-asks-to-punish"}
with open(os.path.join(stage, "raw", "mask", "R01.part1.jsonl"), "w", encoding="utf-8") as fh:
    fh.write(json.dumps({"item": "R01-01", "encounters": [enc], "why_none": "", "cautions": ""}, ensure_ascii=False) + "\n")
case("a sound masked batch finishes", FB.finish(root, "mask", "mask", "R01", quiet=True), 0)
out = [json.loads(x) for x in open(os.path.join(stage, "out", "R01.jsonl"), encoding="utf-8")]
e = out[0]["encounters"][0]
case("the caliph is taken back from the event's draw, and the reader's letter is kept", (e["caliph"], e["caliph_as_read"]), ("Uthman", "ص"))
case("the quotation is found in the masked passage", e["quote_status"], "exact")
case("the reader's own file is not changed", json.loads(open(os.path.join(stage, "raw", "mask", "R01.part1.jsonl"), encoding="utf-8").read())["encounters"][0]["caliph"], "الخليفة (ص)")
enc_bad = dict(enc, caliph="Uthman")
with open(os.path.join(stage, "raw", "mask", "R01.part1.jsonl"), "w", encoding="utf-8") as fh:
    fh.write(json.dumps({"item": "R01-01", "encounters": [enc_bad], "why_none": "", "cautions": ""}, ensure_ascii=False) + "\n")
case("a masked batch whose caliph field names a caliph does not finish", FB.finish(root, "mask", "mask", "R01", quiet=True), 1)
case("the joined path of a masked batch is maskR/out", FB.joined_path(root, "mask", "mask", "R07").endswith(os.path.join("maskR", "out", "R07.jsonl")), True)

print("cases %d | failed %d" % (N, len(FAILED)))
sys.exit(1 if FAILED else 0)
