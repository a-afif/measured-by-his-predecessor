"""Print one or more items of module R with what each reading wrote for them. A viewing aid for the lead; no AI involved.

Usage:  python -I method/scripts/show_response_item.py <root> <out.md> [--text] <item> [<item> ...]

  --text   also print the Arabic passages of the item

Readings looked for: the pilot's two (analysis/focal/pilotR/read1, read2) and the full run's two
(analysis/focal/out, out2). A reading that does not hold the item is left out.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from response_common import ENCOUNTER_FIELDS   # noqa: E402

READINGS = [("pilot, reading 1 (sheet 0.9)", ("analysis", "focal", "pilotR", "read1")),
            ("pilot, reading 2 (sheet 0.9)", ("analysis", "focal", "pilotR", "read2")),
            ("full run, reading 1", ("analysis", "focal", "out")),
            ("full run, reading 2", ("analysis", "focal", "out2"))]


def lines(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return {o["item"]: o for o in map(json.loads, filter(str.strip, fh))}


def main():
    root, out = os.path.abspath(sys.argv[1]), sys.argv[2]
    rest = sys.argv[3:]
    text = "--text" in rest
    items = [a for a in rest if a != "--text"]
    w = []
    for item in items:
        batch = item.split("-")[0]
        src = lines(os.path.join(root, "analysis", "focal", "in", batch + ".jsonl")).get(item)
        if src is None:
            w.append("# %s: not in the batch file\n" % item)
            continue
        w.append("# %s | %s | caliph %s | selected by: %s\n" % (item, src["event_id"], src["caliph"], "; ".join(src["selected_by"])))
        if text:
            for r in src["reports"]:
                w.append("**%s**\n\n%s\n" % (r["row_id"], r["arabic_text"]))
        for name, parts in READINGS:
            o = lines(os.path.join(root, *parts, batch + ".jsonl")).get(item)
            if o is None:
                continue
            w.append("## %s: %d encounter(s)\n" % (name, len(o["encounters"])))
            if o.get("why_none"):
                w.append("- why none: %s" % o["why_none"])
            if o.get("cautions"):
                w.append("- cautions: %s" % o["cautions"])
            for k, e in enumerate(o["encounters"], 1):
                w.append("- **%d. %s** | %s | %s | **%s** | fixed %s | brought by: %s (%s) | while caliph %s | rows %s | key `%s` | quote %s" % (
                    k, e["person"], e["person_kind"], e["matter"], e["response"], e["fixed_penalty"], e["brought_by"] or "-", e["brought_by_kind"] or "-",
                    e["while_caliph"], ",".join(e["rows"]), e["occasion_key"], e.get("quote_status", "?")))
                w.append("  - %s" % e["summary"])
                w.append("  - «%s» (%s): %s" % (e["key_quote_arabic"], e["key_quote_row"], e["key_quote_translation"]))
            w.append("")
    assert set(ENCOUNTER_FIELDS) >= {"person", "summary"}
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(w) + "\n")
    print("items %d | written: %s" % (len(items), out))


if __name__ == "__main__":
    main()
