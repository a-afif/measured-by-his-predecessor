"""Share of the events carrying a critical report about Uthman that name no transmitter
other than a given set, or give no chain at all.

Usage:  python -I critical_share.py <evidence_dir>

Reads events.csv. An event counts when its `caliph` field names Uthman and its `tendency`
field contains "critical". It is "only through the set" when `no_chain_only` is true, or
it names no transmitter, or every transmitter named contains one of the set's names.
This sorts by transmitter only; it is not a grading of each report.
"""
import csv
import re
import sys


def main(evidence_dir):
    with open(evidence_dir + "/events.csv", encoding="utf-8-sig", newline="") as fh:
        events = list(csv.DictReader(fh))
    crit = [e for e in events if "critical" in e["tendency"] and "Uthman" in e["caliph"]]

    def only(names):
        n = 0
        for e in crit:
            ts = [x.strip() for x in re.split(r"[;|]", e["transmitters"]) if x.strip()]
            no_chain = e["no_chain_only"].strip().lower() in ("y", "yes", "true", "1")
            if no_chain or not ts or all(any(k in t for k in names) for t in ts):
                n += 1
        return n

    total = len(crit)
    print("Events with a critical report about Uthman:", total)
    no_chain = sum(1 for e in crit if e["no_chain_only"].strip().lower() in ("y", "yes", "true", "1")
                   or not e["transmitters"].strip())
    print("  of which no chain at all:", no_chain)
    for label, names in [
        ("al-Waqidi or Abu Mikhnaf, or no chain", ["Waqidi", "Mikhnaf"]),
        ("the same, with Ibn al-Kalbi", ["Waqidi", "Mikhnaf", "Kalbi"]),
        ("the same, with Ibn al-Kalbi and Sayf ibn Umar", ["Waqidi", "Mikhnaf", "Kalbi", "Sayf"]),
    ]:
        n = only(names)
        print("  only through %s: %d (%d%%)" % (label, n, round(100 * n / total)))


if __name__ == "__main__":
    main(sys.argv[1])
