"""The quotation check of paper-D, run on paper-E with the renderings added in the revision (16 Dec 2026). No AI involved.

Usage: python -I -X utf8 method/scripts/check_paperE_quotes.py <root> <paper.md> <report.md>

The new English renderings of Arabic were matched by hand to the Arabic logged in analysis/sunni-anchors.md Part 23.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_paperD_quotes as D  # noqa: E402,F401  (adds the renderings of paper-D to Q.HAND)
import check_paperC_quotes as Q  # noqa: E402

Q.HAND.update({
    "the sunnah of Umar": "Part 23 A (Ibn Hanbal no. 490: «ولم أترك سنة عمر»)",
    "not left the sunnah of Umar": "Part 23 A (Ibn Hanbal no. 490: «ولم أترك سنة عمر»)",
    "I cannot bear it, and neither can he": "Part 23 A (Ibn Hanbal no. 490: «فإني لا أطيقها ولا هو»)",
    "unsteady": "Part 23 A (Ibn Rajab 2/788: «وحديثه ـ خاصة ـ عن زر، وأبي وائل، مضطرب»)",
    "then Abu Bakr likewise, then Umar likewise": "Part 23 B (al-Bukhari no. 3696: «ثم أبو بكر مثله، ثم عمر مثله»)",
    "Have I not a right like theirs? ... Then what is this talk that reaches me from you?":
        "Part 23 B (al-Bukhari no. 3696: «أفليس لي من الحق مثل الذي لهم؟ قلت: بلى، قال: فما هذه الأحاديث التي تبلغني عنكم؟»)",
    "reached Uthman": "Part 23 C (Ibn Sa'd, Khanji 7/51: «فبلغ ذلك عثمان»)",
    "the way of your two companions": "Part 23 G (Sayf, in al-Tabari: «فأرى أن تلزم طريقة صاحبيك»)",
    "reached": "Part 22 / S12 (the reports' own word: «فبلغ ذلك عمر», «بلغ عمر»)",
})

if __name__ == "__main__":
    Q.main()
