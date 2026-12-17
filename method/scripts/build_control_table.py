"""Tally the re-reading of reported checks on officials (module K).

Usage:  python -I build_control_table.py <evidence_dir> <analysis_dir>

Reads analysis/focal/out/K*.jsonl (each must pass validate_control.py), joins the events' caliph and
period, writes analysis/control-checks.csv, and stores the counts of the two kinds that are checks on
a named official under "checks" in analysis/figures/figure-extra.json.
"""
import collections
import csv
import glob
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ev, an = sys.argv[1], sys.argv[2]
E = {e["event_id"]: e for e in csv.DictReader(open(os.path.join(ev, "events.csv"), encoding="utf-8-sig"))}
P = {p["event_id"]: p for p in csv.DictReader(open(os.path.join(an, "periods.csv"), encoding="utf-8-sig"))}
LEVEL_C = ("stated", "annal", "cue-firm", "cue-probable")
rows = []
for f in sorted(glob.glob(os.path.join(an, "focal", "out", "K*.jsonl"))):
    for line in open(f, encoding="utf-8"):
        if line.strip():
            rows.append(json.loads(line))
out = []
for r in rows:
    e, p = E[r["event_id"]], P.get(r["event_id"], {})
    per = p.get("period", "") if p.get("tier") in LEVEL_C and p.get("period") in ("U1", "U2", "T1", "T2") else ""
    out.append({"event_id": r["event_id"], "caliph": e["caliph"], "period": per, "kind": r["kind"], "official": r["official"],
                "post": r["post"], "kinship_stated": r["kinship_stated"], "what": r["what"], "trigger": r["trigger"],
                "outcome": r["outcome"], "chain_first_names": r["chain_first_names"], "key_quote_row": r["key_quote_row"],
                "key_quote_arabic": r["key_quote_arabic"], "key_quote_translation": r["key_quote_translation"],
                "machine_summary_ok": r["machine_summary_ok"], "cautions": r["cautions"], "sayf_only": e["sayf_only"], "n_sources": e["n_sources"]})
with open(os.path.join(an, "control-checks.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
kinds = ["wealth of a named official", "query or reprimand to a named official", "general rule for officials", "not a check on an official"]
print("events re-read:", len(out))
for k in kinds:
    c = collections.Counter(o["caliph"] for o in out if o["kind"] == k)
    print("%-42s Umar %3d  Uthman %3d" % (k, c["Umar"], c["Uthman"]))
for k in kinds[:2]:
    print("\n" + k)
    print("  by period:", dict(collections.Counter((o["caliph"], o["period"] or "not placed") for o in out if o["kind"] == k)))
    print("  trigger:", dict(collections.Counter((o["caliph"], o["trigger"]) for o in out if o["kind"] == k)))
    print("  outcome:", dict(collections.Counter((o["caliph"], o["outcome"]) for o in out if o["kind"] == k)))
    print("  resting on Sayf alone:", sum(1 for o in out if o["kind"] == k and o["sayf_only"] == "true"))
    for o in out:
        if o["kind"] == k:
            print("   -", o["caliph"], "|", o["official"][:70], "|", o["chain_first_names"][:60], "|", o["period"] or "-")
print("\nfirst summary judged wrong:", sum(1 for o in out if o["machine_summary_ok"] is False), "of", len(out))
fx = os.path.join(an, "figures", "figure-extra.json")
d = json.load(open(fx, encoding="utf-8"))
d["checks"] = {"wealth": {c: sum(1 for o in out if o["kind"] == kinds[0] and o["caliph"] == c) for c in ("Umar", "Uthman")},
               "query": {c: sum(1 for o in out if o["kind"] == kinds[1] and o["caliph"] == c) for c in ("Umar", "Uthman")},
               "not_a_check": {c: sum(1 for o in out if o["kind"] == kinds[3] and o["caliph"] == c) for c in ("Umar", "Uthman")},
               "general_rule": {c: sum(1 for o in out if o["kind"] == kinds[2] and o["caliph"] == c) for c in ("Umar", "Uthman")},
               "re_read": {c: sum(1 for o in out if o["caliph"] == c) for c in ("Umar", "Uthman")}}
json.dump(d, open(fx, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("figure-extra.json: checks =", d["checks"])
