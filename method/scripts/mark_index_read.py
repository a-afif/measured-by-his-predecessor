"""Mark rows of sources/INDEX.md as read: replace the words "not yet read" in the row of each key named. No AI involved.

Usage:  python -I method/scripts/mark_index_read.py <root> <marks.tsv>

marks.tsv: one line per key, "<key><TAB><new status words>". In the row that begins "| <key> |" every
"**not yet read**" or "not yet read" is replaced by the new words. Line endings are kept. A key whose row is
not found, or whose row does not hold the words, is reported and nothing is written.
"""
import os
import sys


def main():
    root, marks = os.path.abspath(sys.argv[1]), sys.argv[2]
    path = os.path.join(root, "sources", "INDEX.md")
    with open(marks, encoding="utf-8") as fh:
        want = dict(line.rstrip("\r\n").split("\t", 1) for line in fh if line.strip())
    with open(path, encoding="utf-8", newline="") as fh:
        lines = fh.readlines()
    done, problems = [], []
    for key, words in want.items():
        hits = [i for i, l in enumerate(lines) if l.startswith("| %s |" % key)]
        if len(hits) != 1:
            problems.append("%s: %d rows" % (key, len(hits)))
            continue
        i = hits[0]
        if "not yet read" not in lines[i]:
            problems.append("%s: the row does not say 'not yet read'" % key)
            continue
        lines[i] = lines[i].replace("**not yet read**", words).replace("not yet read", words)
        done.append(key)
    if problems:
        sys.exit("nothing written:\n  " + "\n  ".join(problems))
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.writelines(lines)
    print("rows marked: %d" % len(done))


if __name__ == "__main__":
    main()
