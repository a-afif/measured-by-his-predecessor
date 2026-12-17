"""Module K: make the lists the case readers are given. No AI involved.

Usage:  python -I method/scripts/make_case_lists.py <root> [--dir <join folder>]

Reads the join folder (analysis/focal/join/, or the one named): the tellings, the entries and the first joining
reading. Builds the occasions of the first joining reading (step 2 of method/response-occasions-rule.md, with the
pairs that are not applied left out) and writes, in <join folder>/case/:

  occasions.json        the occasions: id, caliph, entries, tellings
  K-umar.partN.txt      what a case reader is given for Umar: every occasion, sorted by the person's name
  K-uthman.partN.txt    the same for Uthman
  manifest-J.json       the number of occasions and the ids in each part (the name the runner looks for)

An occasion is shown with its person, who brought the matter and what its tellings say in English: no Arabic, no
event, no row and no code of the three lists. It prints no count beyond the sizes of the two lists.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_join as RJ         # noqa: E402
import response_occasions as RO    # noqa: E402

PART_SIZE = 40000
NAMES = {"Umar": "Umar ibn al-Khattab", "Uthman": "Uthman ibn Affan"}


def first_occasions(join):
    """-> (occasions of the first joining reading, {telling id: telling}, entries, whether the reading is partial)"""
    with open(os.path.join(join, "tellings.jsonl"), encoding="utf-8") as fh:
        T = {t["id"]: t for t in (json.loads(x) for x in fh if x.strip())}
    with open(os.path.join(join, "entries.json"), encoding="utf-8") as fh:
        entries = json.load(fh)
    with open(os.path.join(join, "manifest-J.json"), encoding="utf-8") as fh:
        partial = bool(json.load(fh).get("partial"))
    pairs = set()
    for c in NAMES:
        p = os.path.join(join, "read1", c.lower() + ".json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as fh:
                pairs |= RJ.pairs([g["group"] for g in json.load(fh)["groups"]])
        elif not partial:
            sys.exit("the first joining reading is missing: " + p)
    return RO.close(entries, RO.allowed(pairs, entries, T)[0]), T, entries, partial


def main():
    args = sys.argv[1:]
    root = os.path.abspath(args[0])
    join = os.path.abspath(args[args.index("--dir") + 1]) if "--dir" in args else os.path.join(root, "analysis", "focal", "join")
    occ, T, entries, partial = first_occasions(join)
    out = os.path.join(join, "case")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "occasions.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(occ, fh, ensure_ascii=False, indent=1)
    manifest = {"occasions": len(occ), "partial": partial, "lists": {}}
    for caliph, full in NAMES.items():
        mine = sorted((o for o in occ if o["caliph"] == caliph), key=lambda o: (RJ.sort_key(T[o["tellings"][0]]["person"]), o["occasion"]))
        cut = RJ.parts([RJ.occasion_text(o, T) for o in mine], PART_SIZE)
        ids, n = [], 0
        for k, blocks in enumerate(cut, 1):
            head = "Caliph: %s. Part %d of %d of the list. Exchanges in this part: %d.\n\n" % (full, k, len(cut), len(blocks))
            with open(os.path.join(out, "K-%s.part%d.txt" % (caliph.lower(), k)), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(head + "\n\n".join(blocks) + "\n")
            ids.append([o["occasion"] for o in mine[n:n + len(blocks)]])
            n += len(blocks)
        manifest["lists"][caliph.lower()] = {"entries": len(mine), "parts": len(cut), "ids": ids}
    with open(os.path.join(out, "manifest-J.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=1)
    print("occasions of the first joining reading %d | lists: %s%s" % (
        len(occ), ", ".join("%s %d in %d part(s)" % (c, v["entries"], v["parts"]) for c, v in manifest["lists"].items()), " | PARTIAL" if partial else ""))


if __name__ == "__main__":
    main()
