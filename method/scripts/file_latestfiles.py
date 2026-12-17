"""File the three works the user fetched on 29 Nov 2026 (latestFiles/) in sources/theory/.

Usage:  python -I method/scripts/file_latestfiles.py [--check]

Copies only; the originals in latestFiles/ are never changed. Same rules as
file_newresearchv2.py, whose copying routine is used here: an existing target is
never overwritten, and every copy is compared with its original.
The list of what was asked for, with DOIs, is in method/search-log.md ("Round 4: leading").
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # needed under "python -I", which leaves the script's folder off the path

import file_newresearchv2 as filing  # noqa: E402

filing.SRC = os.path.join(filing.ROOT, "latestFiles")
filing.MAP = [
    ("BalancedLeadershipBook", "theory", "el-bassiouny-amin-wilson-2023-what-makes-a-balanced-leader"),
    ("lopes2017", "theory", "pereira-lopes-2017-leading-by-fear-and-by-love"),
    ("mccubbins1984", "theory", "mccubbins-schwartz-1984-police-patrols-fire-alarms"),
]

if __name__ == "__main__":
    filing.main()
