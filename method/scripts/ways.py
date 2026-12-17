"""The three ways of counting what the tradition tells (design, section 8). No AI involved.

  all      every report
  no_sayf  without what is told by Sayf ibn Umar alone
  strict   kept only if at least one of the reports names a transmitter, and neither that name nor the chain recorded
           for that report names Sayf ibn Umar, al-Waqidi or Abu Mikhnaf

The strict way sorts by the names recorded in the first coding. It is not a grading of any report: a report that
reached its compiler through one of the three under another name is kept, and a sound report is not marked as sound.

`weak_route` is the rule of the recount of task 2 (leading_tables.py takes it from here); `sayf` is the rule by which
the census marked an event as Sayf's alone (build_tables.py). `ways` applies both to the reports that tell one
encounter, so that the count is taken at the encounter and not at the event.
"""
import re

WAYS = ("all", "no_sayf", "strict")
NAME3 = re.compile(r"Sayf ibn Umar|Waqidi|Mikhnaf")
CHAIN3 = re.compile("الواقدي|مخنف|(?<!أبي )(?<!ابي )(?<!أبى )(?<!ابى )سيف(?! بن سليمان)")


def sayf(report):
    """A report is Sayf's if he is its recorded transmitter or it comes from a work of his."""
    return report["transmitter"] == "Sayf ibn Umar" or report["source_key"].startswith("Sayf")


def weak_route(report):
    """'' if the report names a transmitter outside the three; otherwise the reason it is set aside."""
    t = report["transmitter"].strip()
    if t.lower() in ("", "none"):
        return "no chain"
    if NAME3.search(t):
        return "one of the three"
    if CHAIN3.search(report["chain"]):
        return "one of the three, in the chain"
    return ""


def ways(reports):
    """The ways of counting in which something told by these reports is kept."""
    out = ["all"]
    if any(not sayf(r) for r in reports):
        out.append("no_sayf")
        if any(not sayf(r) and not weak_route(r) for r in reports):
            out.append("strict")
    return out
