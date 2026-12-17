"""The quotation check of paper-F, run on paper-G (16 Dec 2026, latest). No AI involved.

Usage: python -I -X utf8 method/scripts/check_paperG_quotes.py <root> <paper.md> <report.md>

Paper-G adds no quotation to the article: the wider net read whole is reported in counts, and its matters are
described without quoted words. The renderings matched by hand are those of paper-F, and one more: when the copy for
a public repository was made (16 Dec 2026) the check was run on the public logs only, without the two running notes
that had been among the logs, and the one rendering found only in a running note was matched to the logged Arabic.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_paperF_quotes as F  # noqa: E402,F401  (adds the renderings of papers D, E and F to Q.HAND)
import check_paperC_quotes as Q  # noqa: E402

Q.LOGS = [x for x in Q.LOGS if x not in ("analysis/leading-findings.md", "analysis/thesis-options.md")]
Q.HAND["If you wish, withdraw, and be near"] = "Part 15 B4 (al-Bukhari no. 1406: «إن شئت تنحيت فكنت قريبا»)"

if __name__ == "__main__":
    Q.main()
