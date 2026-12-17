"""Make the masked batches of the masking test of module R (method/masking-test-rule.md). No AI involved.

Usage:  python -I method/scripts/make_masked_batches.py <root> [--count]

Draws the four further batches by the seed of the rule, masks the two caliphs' names in every passage of the nine
batches (masking_common.mask), and writes, with the same item codes and row ids as the unmasked batches:
    <root>/analysis/focal/maskR/in/Rnn.jsonl        one line per event: as in analysis/focal/in, with the masked Arabic
                                                    and the draw (mask_tokens, mask_letters)
    <root>/analysis/focal/maskR/in/Rnn.partK.txt    the text a masked reader is given
    <root>/analysis/focal/maskR/mask-log.csv        replacements by event and kind
    <root>/analysis/focal/maskR/manifest.json       the batches, the draw, the rule's hash
It reads analysis/focal/in and never writes there. It runs nothing if the rule is not frozen or has changed.
With --count, prints the draw and the counts and writes nothing.
"""
import collections
import csv
import hashlib
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import masking_common as MC  # noqa: E402
import response_common as RC  # noqa: E402

DOUBLE = ["R05", "R06", "R14", "R22", "R31"]
SEED = 20261130


def rule_state(root):
    rule = os.path.join(root, "method", "masking-test-rule.md")
    mark = os.path.join(root, "method", "masking-test-rule.frozen")
    digest = hashlib.sha256(open(rule, "rb").read()).hexdigest()
    if not os.path.exists(mark):
        return digest, "not frozen"
    frozen = (open(mark, encoding="utf-8").read().split() or [""])[0]
    return digest, "frozen" if frozen == digest else "changed since it was frozen"


def drawn(root):
    """Section 2 of the rule: four batches of R04 to R35 other than the five read twice."""
    names = sorted(f[:-6] for f in os.listdir(os.path.join(root, "analysis", "focal", "in"))
                   if len(f) == 9 and f.startswith("R") and f.endswith(".jsonl"))
    pool = sorted(b for b in names if 4 <= int(b[1:]) <= 35 and b not in DOUBLE)
    return sorted(random.Random(SEED).sample(pool, 4))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root = os.path.abspath(sys.argv[1])
    count_only = "--count" in sys.argv
    digest, state = rule_state(root)
    if state != "frozen":
        sys.exit("the masking rule is %s: nothing is made" % state)
    extra = drawn(root)
    batches = sorted(DOUBLE + extra)
    print("rule %s (frozen) | the five read twice: %s | drawn by seed %d: %s" % (digest[:12], ", ".join(DOUBLE), SEED, ", ".join(extra)))
    src = os.path.join(root, "analysis", "focal", "in")
    out_dir = os.path.join(root, "analysis", "focal", "maskR", "in")
    log, manifest = [], []
    for b in batches:
        items = [json.loads(x) for x in open(os.path.join(src, b + ".jsonl"), encoding="utf-8") if x.strip()]
        masked = []
        for it in items:
            tokens = MC.draw(it["event_id"])
            c = collections.Counter()
            reps = []
            for r in it["reports"]:
                t, k = MC.mask(r["arabic_text"], tokens)
                left = MC.unmasked(t)
                if left:
                    sys.exit("%s %s: a name is left after masking: %r" % (b, it["item"], left[:3]))
                c.update(k)
                reps.append({"row_id": r["row_id"], "arabic_text": t})
            m = dict(it, reports=reps, mask_tokens=tokens, mask_letters=MC.letters(tokens))
            masked.append(m)
            n_umar = sum(v for k, v in c.items() if k.startswith("Umar"))
            n_uthman = sum(v for k, v in c.items() if k.startswith("Uthman"))
            own = n_umar if it["caliph"] == "Umar" else n_uthman if it["caliph"] == "Uthman" else min(n_umar, n_uthman)
            log.append({"batch": b, "item": it["item"], "event_id": it["event_id"], "caliph": it["caliph"],
                        "umar_letter": "س" if tokens["Umar"] == MC.TOKEN_S else "ص",
                        "umar_replaced": n_umar, "uthman_replaced": n_uthman,
                        "kinds": "; ".join("%s %d" % (k, v) for k, v in sorted(c.items())),
                        "caliph_of_event_never_masked": "yes" if own == 0 else ""})
        n_parts = max(it["part"] for it in masked)
        texts = {}
        for k in range(1, n_parts + 1):
            p_items = [it for it in masked if it["part"] == k]
            text = RC.render(b, k, p_items)
            for it in p_items:
                if it["event_id"] in text or any(r["row_id"] not in text for r in it["reports"]):
                    sys.exit("the text of %s part %d is not as it should be (%s)" % (b, k, it["item"]))
            if MC.unmasked(text):
                sys.exit("the text of %s part %d still names a caliph" % (b, k))
            texts[k] = text
        manifest.append({"batch": b, "events": len(masked), "parts": n_parts, "read_twice_unmasked": b in DOUBLE,
                         "characters": sum(len(t) for t in texts.values()),
                         "caliphs": dict(collections.Counter(it["caliph"] for it in masked))})
        if count_only:
            continue
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, b + ".jsonl"), "w", encoding="utf-8", newline="\n") as fh:
            for it in masked:
                fh.write(json.dumps(it, ensure_ascii=False) + "\n")
        for k, text in texts.items():
            with open(os.path.join(out_dir, "%s.part%d.txt" % (b, k)), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
    ev = len(log)
    never = sum(1 for r in log if r["caliph_of_event_never_masked"])
    print("batches %d | events %d (%s) | characters %d | replacements Umar %d, Uthman %d | events whose caliph is never named: %d" % (
        len(batches), ev, dict(collections.Counter(r["caliph"] for r in log)), sum(m["characters"] for m in manifest),
        sum(r["umar_replaced"] for r in log), sum(r["uthman_replaced"] for r in log), never))
    for m in manifest:
        print("  %s  events %2d  parts %d  characters %6d  %s%s" % (m["batch"], m["events"], m["parts"], m["characters"], m["caliphs"],
                                                                 "  (read twice unmasked)" if m["read_twice_unmasked"] else ""))
    if count_only:
        return
    stage = os.path.join(root, "analysis", "focal", "maskR")
    with open(os.path.join(stage, "mask-log.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(log[0]))
        w.writeheader()
        w.writerows(log)
    with open(os.path.join(stage, "manifest.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"rule": "method/masking-test-rule.md", "rule_sha256": digest, "seed": SEED, "double": DOUBLE, "drawn": extra,
                   "batches": manifest}, fh, ensure_ascii=False, indent=1)
    print("written: %s" % out_dir)


if __name__ == "__main__":
    main()
