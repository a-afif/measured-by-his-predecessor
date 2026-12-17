"""Print the paragraph numbers where al-Tabari's annals for given hijri years begin (years 13-36)."""
import sys, re
sys.stdout.reconfigure(encoding="utf-8")
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus as C
P = C.paragraphs("0310Tabari")
start = next(i for i, p in enumerate(P) if C.norm(p["text"]).startswith("ثم دخلت سنه ثلاث عشره"))
for i in range(start, len(P)):
    t = C.norm(P[i]["text"])
    if t.startswith("ثم دخلت سنه") and len(t) < 60 and "مائ" not in t:
        print(P[i]["n"], C.fmt_page(P[i]["page_start"]), t)
        if "سبع وثلاثين" in t: break
