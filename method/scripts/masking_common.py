"""The masking of the two caliphs' names for the masking test of module R (method/masking-test-rule.md). No AI involved.

mask(text, tokens) -> (masked text, Counter of replacements by kind)
    tokens: {"Umar": token, "Uthman": token}. The text is first set on single spaces (as the reader's text is).
draw(event_id) -> {"Umar": token, "Uthman": token}: the seeded draw of section 3 of the rule.
"""
import collections
import random
import re

TOKEN_S = "الخليفة (س)"
TOKEN_P = "الخليفة (ص)"
LETTERS = {"س": TOKEN_S, "ص": TOKEN_P}
SEED = "20261130"

L = "ء-ي"                                     # the Arabic letters (no vowel marks)
# The name is left alone after these words (whole words, a joined و/ف/ب/ك/ل set aside: «وابن عمر» is Ibn Umar).
# Checked on the whole word, not on the last letters: «أيام عمر» is Umar, not «أم عمر».
NOT_AFTER = {"بن", "ابن", "بنت", "ابنة", "أبو", "أبي", "أبا", "ابو", "ابي", "ابا", "أم", "ام"}
PRE = "(?<![%s])" % L
PRO = "(?P<pro>(?:[وف])?(?:[بكل])?)"         # a joined و/ف, then a joined ب/ك/ل; either may be absent
END = "(?![%s])" % L
PROCLITIC = re.compile("^(?:[وف])?(?:[بكل])?")


def prev_word(text, at):
    """The word before position `at`, with a joined و/ف/ب/ك/ل set aside (both the whole word and the stripped one)."""
    w = text[:at].rstrip().split(" ")[-1] if text[:at].strip() else ""
    w = re.sub("[^%s]" % L, "", w)
    return {w, PROCLITIC.sub("", w)}


def _name(word, father):
    """'Umar' / 'Uthman' as a word, with the whole 'X bin father' when it follows; not 'X bin Y' for another Y."""
    return PRE + PRO + "(?P<n>" + word + "(?: ا?بن " + father + "|(?! ا?بن )))" + END


PATTERNS = [
    ("Umar", "name", re.compile(_name("عمر", "الخطاب"))),
    ("Umar", "ibn al-Khattab", re.compile("(?<![%s])" % L + PRO + "(?P<n>ابن الخطاب)" + END)),
    ("Umar", "ibn al-Khattab", re.compile("(?<=يا )(?P<pro>)(?P<n>بن الخطاب)" + END)),
    ("Umar", "Abu Hafs", re.compile("(?<![%s])" % L + PRO + "(?P<n>(?:أبو|أبا|أبي|ابو|ابا|ابي) حفص)" + END)),
    ("Umar", "al-Faruq", re.compile("(?<![%s])" % L + "(?P<pro>(?:[وف])?(?:[بك])?)(?P<n>الفاروق)" + END)),
    ("Umar", "al-Faruq", re.compile("(?<![%s])" % L + "(?P<pro>(?:[وف])?ل)(?P<n>لفاروق)" + END)),
    ("Uthman", "name", re.compile(_name("عثمان", "عفان"))),
    ("Uthman", "ibn Affan", re.compile("(?<![%s])" % L + PRO + "(?P<n>ابن عفان)" + END)),
    ("Uthman", "ibn Affan", re.compile("(?<=يا )(?P<pro>)(?P<n>بن عفان)" + END)),
    ("Uthman", "Dhu al-Nurayn", re.compile("(?<![%s])" % L + PRO + "(?P<n>(?:ذو|ذا|ذي) النورين)" + END)),
]
OATH = re.compile(" (?:الله|أبي|أبيك|أبيه|ابي|ابيك|ابيه)(?![%s])" % L)


def _put(pro, token):
    """The token with the joined letters kept: ل + ال is written لل."""
    if pro.endswith("ل"):
        return pro + token[1:]
    return pro + token


def keep(text, m, caliph, kind):
    """Whether a match of a pattern is the caliph's name, by the words round it."""
    before = prev_word(text, m.start())
    if kind == "name":
        if before & NOT_AFTER:
            return False                          # Ibn Umar, Hafsah bint Umar, Abu Uthman, Umm Umar
        if caliph == "Umar" and m.group("pro").endswith("ل") and m.group("n") == "عمر" and OATH.match(text, m.end()):
            return False                          # لعمر الله, لعمر أبيك: an oath, not the name
    if kind == "ibn al-Khattab" and before & {"زيد", "عمر"}:
        return False                              # Zayd ibn al-Khattab; «ابن عمر ابن الخطاب», whose «عمر» was left alone
    if kind == "ibn Affan" and "عثمان" in before:
        return False                              # «أبان ابن عثمان ابن عفان»
    if m.group(0).startswith("بن ") and "يا" not in before:
        return False                              # «يا بن الخطاب» only
    return True


def mask(text, tokens):
    text = " ".join(text.split())
    hits = []
    for caliph, kind, pat in PATTERNS:
        for m in pat.finditer(text):
            if not keep(text, m, caliph, kind):
                continue
            hits.append((m.start(), m.end(), caliph, kind, m.group("pro")))
    hits.sort()
    out, at, count = [], 0, collections.Counter()
    for a, b, caliph, kind, pro in hits:
        if a < at:                                # inside a span already replaced
            continue
        out.append(text[at:a])
        out.append(_put(pro, tokens[caliph]))
        at = b
        count[caliph + ": " + kind] += 1
    out.append(text[at:])
    return "".join(out), count


def draw(event_id):
    """Section 3 of the rule: Umar gets «س» if the draw is under one half."""
    if random.Random(SEED + ":" + event_id).random() < 0.5:
        return {"Umar": TOKEN_S, "Uthman": TOKEN_P}
    return {"Umar": TOKEN_P, "Uthman": TOKEN_S}


def letters(tokens):
    """{"س": caliph, "ص": caliph}: how the reader's letter maps back."""
    back = {v: k for k, v in tokens.items()}
    return {letter: back[tok] for letter, tok in LETTERS.items()}


def unmasked(text):
    """Forms of either name that the mask would have replaced, still in a text (an empty list for a masked text)."""
    left = []
    text = " ".join(text.split())
    for caliph, kind, pat in PATTERNS:
        for m in pat.finditer(text):
            if keep(text, m, caliph, kind):
                left.append((caliph, kind, m.group(0)))
    return left
