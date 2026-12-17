"""File the eight papers the user fetched on 28 Nov 2026 (papersAskedFor/) in sources/theory/.

Usage:  python -I method/scripts/file_papersaskedfor.py [--check]

Copies only; the originals in papersAskedFor/ are never changed. Same rules as
file_newresearchv2.py, whose copying routine is used here: an existing target is
never overwritten, and every copy is compared with its original.
The list of what was asked for, with DOIs, is in analysis/round4-leading-design.md, section 10.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # needed under "python -I", which leaves the script's folder off the path

import file_newresearchv2 as filing  # noqa: E402

filing.SRC = os.path.join(filing.ROOT, "papersAskedFor")
filing.MAP = [
    ("khadra1990", "theory", "khadra-1990-prophetic-caliphal-model"),
    ("sidani2008", "theory", "sidani-2008-ibn-khaldun-theory-of-leadership"),
    ("ali2009", "theory", "ali-2009-levels-of-existence-motivation-islam"),
    ("judge2004", "theory", "judge-piccolo-ilies-2004-forgotten-ones"),
    ("faris2011", "theory", "faris-parry-2011-islamic-organizational-leadership"),
    ("ritter2007", "theory", "ritter-lord-2007-previous-leaders"),
    ("hambrick2004", "theory", "hambrick-cannella-2004-ceos-who-have-coos"),
    ("yukl2012", "theory", "yukl-2012-effective-leadership-behavior"),
]

if __name__ == "__main__":
    filing.main()
