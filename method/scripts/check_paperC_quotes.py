"""Check that every quotation in paper-C stands in a logged, page-checked note (29 Nov 2026). No AI involved.

Usage: python -I method/scripts/check_paperC_quotes.py <root> <paper.md> <report.md>

Every double-quoted passage of four words or more, and every Arabic passage in «», in the text from the abstract to
the end of the conclusion (tables and notes included), is looked for, normalised, in the logs that the project rules
allow a citation to rest on: analysis/sunni-anchors.md, analysis/theory-notes.md, analysis/reading/*.md and
*.quotes.jsonl, and the test and review notes of thesis B (where the readings of the reports quoted in paper-B and
paper-C were logged). A passage found in paper-B alone is listed apart: it was checked for paper-B and is to be
confirmed in its log. The script changes nothing; it lists what it cannot find, for reading by hand.
"""
import glob
import json
import os
import re
import sys
import unicodedata

LOGS = ["analysis/sunni-anchors.md", "analysis/theory-notes.md", "analysis/reading/*.md", "analysis/reading/*.quotes.jsonl",
        "analysis/thesis-b-tests/*.md", "analysis/reception/*.md", "analysis/review-paperB.md", "analysis/leading-findings.md",
        "analysis/thesis-options.md"]
ARABIC = re.compile("[؀-ۿ]")
# English renderings of Arabic, matched by hand on 29 Nov 2026 to the Arabic logged in analysis/sunni-anchors.md
# (the logs hold the Arabic, so an English search cannot find them). Key: the start of the rendering; value: where.
HAND = {
    "neither Umar's strength": "Part 20 A (Minhaj 7/451–452: «ولم يكن فيه قوة عمر ولا سياسته»)",
    "there entered into the offices": "Part 20 A (Minhaj 7/451–452: «ودخلت بسبب أقاربه في الولايات والأموال أمور أنكرت عليه»)",
    "killed wrongfully, a martyr": "Part 20 A (Minhaj 7/452: «قتل مظلومًا شهيدًا»)",
    "was killed wrongfully, a martyr": "Part 20 A (Minhaj 7/452: «قتل مظلومًا شهيدًا»)",
    "built on a matter settled": "Parts 20 A and 21 (Minhaj 7/451)",
    "the desire of some people": "Parts 20 A and 21 (Minhaj 7/452)",
    "the weakening of their fear": "Part 20 A (Minhaj 7/452: «وضعف خوفهم من الله ومنه»)",
    "Uthman is a modest man": "Part 20 D (Muslim no. 2402: «إن عثمان رجل حيي»)",
    "If you come to hold anything": "Part 20 B (Ibn Sa'd 3/319)",
    "and he was the maternal uncle": "Part 20 E (al-Bukhari no. 4011)",
    "only on an interpretation": "Part 20 A (Minhaj 8/231)",
    "most who held the matter": "Part 20 A (Minhaj 6/242)",
    "trod you down with his foot": "Parts 20 C and 21 (al-Tabari 4/338: «ولكنه وطئكم برجله»)",
    "I was gentle with you": "Parts 20 C and 21 (al-Tabari 4/338: «ولنت لكم ... فاجترأتم علي»)",
    "its chain has al-Waqidi": "Part 20 C (al-Barzanji 8/545: «في إسناده الواقدي، وهو متروك وفي متنه نكارة»)",
    "for which he had no way out": "Part 20 F (al-Tabari 4/354: «لم يكن عنده منها مخرج»)",
    "I ask God's forgiveness": "Part 20 F (al-Tabari 4/354: «أستغفر الله وأتوب إليه»)",
    "the Egyptian delegation went back": "Part 20 F (al-Tabari 4/355: «ثم رجع الوفد المصريون راضين»)",
    "he trod on his ear": "Part 21 (al-Tabari 4/338: «يطأ على صماخه»)",
    "and you do not do this": "Part 21 (al-Tabari 4/338: «وأنت لا تفعل، ضعفت ورفقت على أقربائك»)",
    "Umar withheld from his kin": "Part 21 (al-Tabari 4/226)",
    "scarce and few beside": "Part 21 (Hammad 2011, p. 8, page image)",
    "You have found fault with Uthman": "Parts 20 G and 21 (Ibn Abi Shaybah no. 34217)",
    "he has filled us with fear": "Part 15 (al-Tabari 4/207: «فإنه قد أخشانا حتى والله ما نستطيع أن نديم إليه أبصارنا»)",
    "I have been gentle with them": "Part 15 (al-Tabari 4/207: «فوالله لقد لنت لهم حتى تخوفت الله في ذلك ...»)",
    "the firmest of them": "Part 14 (al-Tirmidhi no. 3791: «أشدهم في أمر الله عمر»)",
    "the most truthful of them": "Part 14 (al-Tirmidhi no. 3791: «أصدقهم حياء عثمان»)",
    "on the Sunnah of God": "Part 14 (al-Bukhari no. 7207: «على سنة الله ورسوله والخليفتين من بعده»)",
    "abandoned, for all his breadth": "Part 4 F (Ibn Hajar, Taqrib no. 6175: «متروك مع سعة علمه»)",
    "not to be relied on": "Part 4 F (al-Dhahabi, Mizan no. 6992: «لا يوثق به»)",
    "weak in hadith, a mainstay": "Part 1 H (Ibn Hajar, Taqrib no. 2724: «ضعيف في الحديث عمدة في التاريخ»)",
    "for incapacity or betrayal": "Part 9 C (al-Bukhari no. 3700: «عن عجز ولا خيانة»)",
    "is not of your earning": "Part 15 (Muslim no. 2069: «ليس من كدك ولا من كد أبيك ولا من كد أمك»)",
    "by God, they hold that I have wronged": "Part 15 (al-Bukhari no. 3059: «إنهم ليرون أني قد ظلمتهم»)",
    "Umar reserved the pasture before me": "Part 21 (al-Tabari 4/354, read on the page 29 Nov 2026)",
    "overtake this community": "Part 14 (al-Bukhari no. 4987: «أدرك هذه الأمة قبل أن يختلفوا في الكتاب»)",
}


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("ʿ", "'"), ("ʾ", "'"), ("–", "-"), ("—", "-")):
        s = s.replace(a, b)
    s = s.lower().replace("...", " ").replace("…", " ")
    s = re.sub(r"[^a-z0-9' ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def norm_ar(s):
    s = re.sub("[ً-ْٰـ]", "", s)
    s = re.sub("[إأآا]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    s = re.sub("[^ء-ي ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def read_logs(root):
    text = ""
    for pat in LOGS:
        for f in sorted(glob.glob(os.path.join(root, pat))):
            raw = open(f, encoding="utf-8", errors="replace").read()
            if f.endswith(".jsonl"):
                for line in raw.splitlines():
                    if line.strip():
                        try:
                            text += json.loads(line).get("quote", "") + "\n"
                        except ValueError:
                            pass
            else:
                text += raw + "\n"
    return text


def pieces(q):
    """A quotation with an ellipsis is looked for piece by piece."""
    return [p.strip() for p in re.split(r"\.\.\.|…", q) if len(p.split()) >= 3] or [q]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root, paper, report = sys.argv[1:4]
    text = open(paper, encoding="utf-8").read()
    body = text.split("## Abstract", 1)[1].split("## Data availability", 1)[0]
    logs = read_logs(root)
    logs_en, logs_ar = norm(logs), norm_ar(logs)
    pb = os.path.join(root, "drafts", "paper-B.md")        # an earlier draft; not in the public repository
    paperB = open(pb, encoding="utf-8").read() if os.path.exists(pb) else ""
    paperB_en = norm(paperB)
    found, only_b, missing, by_hand = [], [], [], []
    quotes = [m.group(1) for m in re.finditer(r'"([^"\n]{3,}?)"', body)]
    quotes = [q for q in quotes if len(q.split()) >= 4]
    for q in quotes:
        ps = [norm(p) for p in pieces(q)]
        hand = [v for k, v in HAND.items() if q.startswith(k)]
        if all(p in logs_en for p in ps):
            found.append(q)
        elif hand:
            by_hand.append((q, hand[0]))
        elif all(p in paperB_en for p in ps):
            only_b.append(q)
        else:
            missing.append(q)
    ar_found, ar_missing = [], []
    for m in re.finditer("«([^»]+)»", body):
        q = m.group(1)
        if not ARABIC.search(q) or q.strip() == "الخليفة":
            continue
        (ar_found if norm_ar(q) in logs_ar else ar_missing).append(q)
    L = ["# Quotations in `%s` checked against the logs\n" % os.path.basename(paper),
         "English quotations of four words or more: %d; found in a log: %d; renderings of Arabic matched by hand to the "
         "logged Arabic: %d; found only in paper-B: %d; not found: %d." % (
             len(quotes), len(found), len(by_hand), len(only_b), len(missing)),
         "Arabic passages: %d; found: %d; not found: %d.\n" % (len(ar_found) + len(ar_missing), len(ar_found), len(ar_missing)),
         "## Not found in any log (to be read by hand)\n"] + ["- \"%s\"" % q for q in missing] + \
        ["", "## Renderings of Arabic matched by hand\n"] + ["- \"%s\": %s" % (q[:70], w) for q, w in by_hand] + \
        ["", "## Found only in paper-B (to be confirmed in the log)\n"] + ["- \"%s\"" % q for q in only_b] + \
        ["", "## Arabic not found\n"] + ["- «%s»" % q for q in ar_missing]
    open(report, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
