"""The quotation check of paper-G, run on paper-H (17 Dec 2026). No AI involved.

Usage: python -I -X utf8 method/scripts/check_paperH_quotes.py <root> <paper.md> <report.md>

Paper-H adds no quotation to the article: the two authors' own reading of the matters of oversight is reported in
counts, and the statements on sources, contributions and tools quote nothing. The renderings matched by hand are
those of paper-G. One note that weighed the reviews of an earlier draft is no longer among the logs: it is a note of
the working conversation and is not in the public repository.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_paperG_quotes as G  # noqa: E402,F401  (sets the public logs and the renderings matched by hand)
import check_paperC_quotes as Q  # noqa: E402

Q.LOGS = [x for x in Q.LOGS if x != "analysis/review-paperB.md"]
# the one rendering that had been found only in that note, matched to the Arabic logged for the report
Q.HAND["has filled us with fear"] = "Part 15 A4 (al-Tabari 4/207, Aslam: «كلم عمر بن الخطاب، فإنه قد أخشانا»)"

if __name__ == "__main__":
    Q.main()
