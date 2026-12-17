"""The quotation check of paper-C, run on paper-D with the renderings added in the revision (1 Dec 2026). No AI involved.

Usage: python -I -X utf8 method/scripts/check_paperD_quotes.py <root> <paper.md> <report.md>

The new English renderings of Arabic were matched by hand to the Arabic logged in analysis/sunni-anchors.md Part 22.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_paperC_quotes as Q  # noqa: E402

Q.HAND.update({
    "the people of knowledge": "Part 22 C (al-Halimi 3/210: «وقال أهل العلم»)",
    "differed from Umar's view in this": "Part 22 C (al-Halimi 3/210: «خالفا رأي عمر في ذلك»)",
    "was looking to the good of the flock and guarding himself": "Part 22 C (al-Halimi 3/211: «كان ناظرًا للرعية محتاطًا لنفسه»)",
    "wrote to him threatening him and calling him weak": "Part 22 D (Ibn Sa'd, Khanji 7/51: «فكتب إليه عثمان يتوعده ويضعفه ويقول: تعرضت للبلاء»)",
    "found fault with it": "Part 22 D (Ibn Abi Shaybah no. 13120: «فعاب ذلك عليه عثمان بن عفان وغيره وكرهه»)",
    "If Uthman takes office, he is a man in whom there is gentleness": "Part 22 B (Fath 7/67: «فإن ولي عثمان فرجل فيه لين، وإن ولي علي فستختلف عليه الناس»)",
    "a sound view": "Part 22 C (al-Halimi 3/210: «وذلك رأي سديد»)",
})

if __name__ == "__main__":
    Q.main()
