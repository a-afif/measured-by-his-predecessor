"""The quotation check of paper-E, run on paper-F with the one rendering added (16 Dec 2026, later). No AI involved.

Usage: python -I -X utf8 method/scripts/check_paperF_quotes.py <root> <paper.md> <report.md>

The new English rendering of Arabic was matched by hand to the Arabic logged in analysis/sunni-anchors.md Part 24 D,
which was read on the printed page (al-Tabari, Dar al-Ma'arif edition, 4/261-262).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_paperE_quotes as E  # noqa: E402,F401  (adds the renderings of paper-D and paper-E to Q.HAND)
import check_paperC_quotes as Q  # noqa: E402

Q.HAND.update({
    "and beware of changing, for I will accept from you only what Umar used to accept":
        "Part 24 D (al-Tabari 4/261–262: «وإياكم أن تغيروا، فإني لست قابلا منكم إلا ما كان عمر يقبل»)",
})

if __name__ == "__main__":
    Q.main()
