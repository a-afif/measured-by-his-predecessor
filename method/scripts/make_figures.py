"""Draw the paper's figures as SVG from analysis/figures/figure-data.json and the base map data.

Usage:  python -I make_figures.py <analysis_dir>

Writes <analysis_dir>/figures/fig1-map.svg ... fig7-comparisons.svg. All figures are 602 px wide
(6.27 in at 96 px per inch, the text width of an A4 page with 1-inch margins), set in Arial, and
use two fixed colours for the two caliphs (checked for colour-blind and greyscale separation).
"""
import json
import math
import os
import sys

an = sys.argv[1]
FD = os.path.join(an, "figures")
D = json.load(open(os.path.join(FD, "figure-data.json"), encoding="utf-8"))
EXTRA = os.path.join(FD, "figure-extra.json")
X = json.load(open(EXTRA, encoding="utf-8")) if os.path.exists(EXTRA) else {}

W = 602
FONT = "Arial, Helvetica, sans-serif"
INK, INK2, MUTED, GRID, AXIS = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
UMAR, UTHMAN = "#184f95", "#eb6834"
UMAR_L, UTHMAN_L = "#9ec5f4", "#f6c3ae"
LAND, WATER = "#f0efec", "#ffffff"
PERS = ["U1", "U2", "T1", "T2"]
PLAB = {"U1": "13–17", "U2": "18–23", "T1": "24–29", "T2": "30–35"}
PCOL = {"U1": UMAR, "U2": UMAR, "T1": UTHMAN, "T2": UTHMAN}


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tw(s, size):
    """Rough width of a string in Arial at the given size (px)."""
    w = 0.0
    for ch in str(s):
        if ch in "il.,;:'|!()[] ":
            w += 0.28
        elif ch in "fjrt-–":
            w += 0.34
        elif ch in "mwMW%":
            w += 0.86
        elif ch.isupper() or ch in "@&":
            w += 0.68
        else:
            w += 0.55
    return w * size


class Svg:
    def __init__(self, w, h, title, desc):
        self.w, self.h = w, h
        self.parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="%s" role="img">' % (w, h, w, h, FONT),
                      "<title>%s</title><desc>%s</desc>" % (esc(title), esc(desc)),
                      '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>' % (w, h)]

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=11, anchor="start", fill=INK, weight="normal", italic=False, rotate=None, spacing=None):
        extra = ""
        if italic:
            extra += ' font-style="italic"'
        if rotate is not None:
            extra += ' transform="rotate(%.1f %.1f %.1f)"' % (rotate, x, y)
        if spacing:
            extra += ' letter-spacing="%s"' % spacing
        self.add('<text x="%.1f" y="%.1f" font-size="%.1f" text-anchor="%s" fill="%s" font-weight="%s"%s>%s</text>' % (x, y, size, anchor, fill, weight, extra, esc(s)))

    def line(self, x1, y1, x2, y2, stroke=AXIS, width=1.0, cap="butt", dash=None):
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.2f" stroke-linecap="%s"%s/>' % (x1, y1, x2, y2, stroke, width, cap, d))

    def rect(self, x, y, w, h, fill, stroke="none", sw=0, rx=0, opacity=None):
        o = ' fill-opacity="%.2f"' % opacity if opacity is not None else ""
        self.add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="%.2f" rx="%.1f"%s/>' % (x, y, max(0, w), max(0, h), fill, stroke, sw, rx, o))

    def circle(self, x, y, r, fill, stroke="#ffffff", sw=1.5):
        self.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%.2f"/>' % (x, y, r, fill, stroke, sw))

    def path(self, d, fill="none", stroke=INK, sw=1.0, extra=""):
        self.add('<path d="%s" fill="%s" stroke="%s" stroke-width="%.2f" stroke-linejoin="round" stroke-linecap="round" %s/>' % (d, fill, stroke, sw, extra))

    def bar_top(self, x, y, w, h, fill, r=2.0):
        """A column with rounded data end and square baseline."""
        if h <= 0.01:
            return
        r = min(r, w / 2.0, h)
        d = "M%.1f %.1f V%.1f Q%.1f %.1f %.1f %.1f H%.1f Q%.1f %.1f %.1f %.1f V%.1f Z" % (
            x, y + h, y + r, x, y, x + r, y, x + w - r, x + w, y, x + w, y + r, y + h)
        self.add('<path d="%s" fill="%s"/>' % (d, fill))

    def save(self, name):
        self.parts.append("</svg>")
        p = os.path.join(FD, name)
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(self.parts) + "\n")
        print("written", name, "%dx%d" % (self.w, self.h))


def wrap(s, size, width):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(t, size) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def legend_caliphs(s, x, y):
    s.circle(x, y - 3.5, 4.5, UMAR, sw=0)
    s.text(x + 9, y, "Umar", 10.5, fill=INK2)
    s.circle(x + 52, y - 3.5, 4.5, UTHMAN, sw=0)
    s.text(x + 61, y, "Uthman", 10.5, fill=INK2)


# ------------------------------------------------------------------ Figure 1: flow
def fig_flow():
    f = D["flow"]
    H = 386
    s = Svg(W, H, "From the early works to the dated events", "Flow diagram of how the census was built and dated.")
    bx, bw = 150, 300

    def box(y, h, lines, bold_first=True, fill="#ffffff"):
        s.rect(bx, y, bw, h, fill, stroke=AXIS, sw=1, rx=3)
        yy = y + 16
        for i, ln in enumerate(lines):
            s.text(bx + bw / 2, yy, ln, 11 if i == 0 else 10, anchor="middle", fill=INK if i == 0 else INK2, weight="bold" if (i == 0 and bold_first) else "normal")
            yy += 13.5

    def arrow(y1, y2):
        x = bx + bw / 2
        s.line(x, y1, x, y2 - 4, stroke=MUTED, width=1.2)
        s.path("M%.1f %.1f l-4 -6 h8 z" % (x, y2), fill=MUTED, stroke="none", sw=0)

    def side(y, lines, right=True):
        x0 = bx + bw + 14 if right else bx - 14
        s.line(bx + bw if right else bx, y, x0 - (2 if right else -2), y, stroke=GRID, width=1)
        yy = y - 3 - (len(lines) - 1) * 6
        for ln in lines:
            s.text(x0 + (2 if right else -2), yy + 3.5, ln, 9.5, anchor="start" if right else "end", fill=INK2)
            yy += 12

    rs = f["rows_by_scope"]
    box(8, 36, ["%d early Arabic works" % f["works"], "composed before about 350 AH"])
    arrow(44, 62)
    box(62, 36, ["{:,} reports recorded".format(f["rows"]), "one row per report, with its transmitter and Arabic text"])
    side(80, ["{:,} set aside as outside".format(rs.get("out", 0)), "the question"])
    arrow(98, 116)
    box(116, 36, ["{:,} reports kept".format(rs.get("in", 0) + rs.get("context", 0)),
                  "{:,} in which a caliph acts, decides or speaks · {:,} background".format(rs.get("in", 0), rs.get("context", 0))])
    arrow(152, 170)
    box(170, 36, ["{:,} events".format(f["events"]), "parallel reports of the same happening grouped together"])
    arrow(206, 224)
    ac = f["acts_by_caliph"]
    box(224, 36, ["{:,} events in which a caliph acts".format(f["events_caliph_acts"]),
                  "Umar {:,} · Uthman {:,} · both {:,}".format(ac.get("Umar", 0), ac.get("Uthman", 0), ac.get("both", 0))])
    t = f["acted_by_tier"]
    side(242, ["{:,} not placed: no usable".format(f["events_caliph_acts"] - f["placed_C_total"]), "date, or a span that", "crosses two periods"])
    arrow(260, 278)
    c = f["placed_by_level"]["C"]
    pa = sum(f["placed_by_level"]["A"].values())
    pb = sum(f["placed_by_level"]["B"].values())
    box(278, 36, ["{:,} events placed in one of four periods".format(f["placed_C_total"]),
                  "by a stated year {:,} · an annal year {:,} · a cue in the text {:,}".format(pa, pb - pa, f["placed_C_total"] - pb)])
    # four period boxes
    y0, bw4, gap = 336, 128, 14
    x0 = (W - (4 * bw4 + 3 * gap)) / 2
    names = {"U1": "Umar, 13–17 AH", "U2": "Umar, 18–23 AH", "T1": "Uthman, 24–29 AH", "T2": "Uthman, 30–35 AH"}
    xc = bx + bw / 2
    s.line(xc, 314, xc, 324, stroke=MUTED, width=1.2)
    s.line(x0 + bw4 / 2, 324, x0 + 3 * (bw4 + gap) + bw4 / 2, 324, stroke=MUTED, width=1.2)
    for i, k in enumerate(PERS):
        x = x0 + i * (bw4 + gap)
        s.line(x + bw4 / 2, 324, x + bw4 / 2, 332, stroke=MUTED, width=1.2)
        s.path("M%.1f %.1f l-4 -6 h8 z" % (x + bw4 / 2, 336), fill=MUTED, stroke="none", sw=0)
        s.rect(x, y0, bw4, 40, "#ffffff", stroke=PCOL[k], sw=1.5, rx=3)
        s.text(x + bw4 / 2, y0 + 16, names[k], 10.5, anchor="middle", weight="bold")
        s.text(x + bw4 / 2, y0 + 31, "%d events" % c[k], 10.5, anchor="middle", fill=INK2)
    s.save("fig2-flow.svg")


# ------------------------------------------------------------------ small multiples helper
def panel(s, x, y, w, h, title, vals, ymax, n=None, hollow=None, fmt="%d%%", title_size=10.5):
    """One small panel: four period values joined by a grey line, markers coloured by caliph."""
    lines = wrap(title, title_size, w - 4)
    for i, ln in enumerate(lines[:2]):
        s.text(x, y + 10 + i * 12.5, ln, title_size, weight="bold")
    top = y + 34
    ph = h - 34 - 16
    base = top + ph
    s.line(x, base, x + w - 6, base, stroke=AXIS, width=1)
    xs = [x + 12 + i * (w - 6 - 24) / 3.0 for i in range(4)]
    # boundary between the reigns
    xm = (xs[1] + xs[2]) / 2.0
    s.line(xm, top - 2, xm, base, stroke=GRID, width=1)
    pts = [(xs[i], base - ph * (vals[i] / float(ymax))) for i in range(4)]
    s.path("M" + " L".join("%.1f %.1f" % p for p in pts), stroke=AXIS, sw=1.6)
    for i, k in enumerate(PERS):
        px, py = pts[i]
        if hollow and k in hollow:
            s.circle(px, py, 3.6, "#ffffff", stroke=PCOL[k], sw=1.8)
        else:
            s.circle(px, py, 4.2, PCOL[k], stroke="#ffffff", sw=1.5)
        lab = "<1%" if 0 < vals[i] < 0.5 else ("%.0f%%" % vals[i])
        s.text(px, py - 8, lab, 9.5, anchor="middle", fill=INK)
        s.text(px, base + 12, PLAB[k], 8.5, anchor="middle", fill=MUTED)


# ------------------------------------------------------------------ Figure 3: whole census, by caliph
def fig_census():
    c = D["census_instruments"]
    k = X.get("checks", {})
    nu, nt = float(c["Umar"]["n"]), float(c["Uthman"]["n"])

    def pct(code):
        return 100.0 * c["Umar"]["counts"][code] / nu, 100.0 * c["Uthman"]["counts"][code] / nt

    groups = [("Directing", [("Letter of instruction", "letter of instruction"), ("Fiscal or legal ruling", "fiscal or legal ruling"),
                             ("Consultation", "consultation"), ("Public address", "public address")]),
              ("Appointing and granting", [("Appointment", "appointment"), ("Stipend or grant decision", "stipend or grant decision"),
                                           ("Land grant or reserved pasture", "land grant or reserved pasture")]),
              ("Dissent", [("Handling of a critic", "handling of a critic")])]
    rows = []
    for g, items in groups:
        rows.append(("head", g))
        for lab, code in items:
            rows.append(("row", lab, pct(code)))
    # the five codes for control were re-read and are drawn by occasion in fig_oversight, not here
    rows.append(("head", "Place"))
    rows.append(("row", "Set in Madinah or Makkah", (100.0 * c["Umar"]["centre"] / nu, 100.0 * c["Uthman"]["centre"] / nt)))
    rowh, headh = 19, 22
    body = sum(headh if r[0] == "head" else rowh for r in rows)
    H = 30 + body + 26
    s_ = Svg(W, H, "What each caliph is reported doing, whole census", "Dot plot of the share of each caliph's reported acts that show each instrument.")
    left, right = 196, 44
    pw = W - left - right
    xmax = 60.0

    def Xp(v):
        return left + pw * v / xmax

    def fmt(v):
        return "<1%" if 0 < v < 0.5 else "%.0f%%" % v

    legend_caliphs(s_, 4, 12)
    s_.text(W - 2, 12, "Share of the caliph's reported acts (%); Umar n = 1,666, Uthman n = 633", 9.5, anchor="end", fill=MUTED)
    top = 24
    ybot = top + body
    for t in (0, 10, 20, 30, 40, 50, 60):
        s_.line(Xp(t), top + 4, Xp(t), ybot + 2, stroke=GRID if t else AXIS, width=1)
        s_.text(Xp(t), ybot + 14, "%d%%" % t, 9, anchor="middle", fill=MUTED)
    y = top
    for r in rows:
        if r[0] == "head":
            s_.text(4, y + 16, r[1], 10.5, weight="bold")
            y += headh
            continue
        lab, (u, t) = r[1], r[2]
        cy = y + rowh / 2.0
        s_.text(left - 10, cy + 3.5, lab, 10, anchor="end", fill=INK)
        s_.line(Xp(min(u, t)), cy, Xp(max(u, t)), cy, stroke=AXIS, width=2)
        close = abs(Xp(u) - Xp(t)) < 9
        for v, col, dy in ((u, UMAR, -3.2), (t, UTHMAN, 3.2)):
            s_.circle(Xp(v), cy + (dy if close else 0), 4.4, col, stroke="#ffffff", sw=1.4)
        lo, hi = (u, t) if u <= t else (t, u)
        if abs(Xp(hi) - Xp(lo)) < 22 or Xp(lo) - 8 - tw(fmt(lo), 9) < left + 3:
            s_.text(Xp(hi) + 8, cy + 3.5, fmt(u) + " and " + fmt(t), 9, fill=INK2)
        else:
            s_.text(Xp(lo) - 8, cy + 3.5, fmt(lo), 9, anchor="end", fill=INK2)
            s_.text(Xp(hi) + 8, cy + 3.5, fmt(hi), 9, fill=INK2)
        y += rowh
    s_.save("fig3-census.svg")


# ------------------------------------------------------------------ Figure 4: instruments by period
def fig_instruments():
    pi = D["period_instruments"]
    n = pi["n"]
    order = [("consultation", "Consultation"), ("public address", "Public address"), ("letter of instruction", "Letter of instruction"),
             ("fiscal or legal ruling", "Fiscal or legal ruling"), ("appointment", "Appointment"),
             ("stipend or grant decision", "Stipend or grant decision"), ("handling of a critic", "Handling of a critic"),
             ("centre", "Set in Madinah or Makkah")]
    pw, ph_, gapx = 142, 116, 10
    H = 22 + 2 * (ph_ + 6) + 6
    s = Svg(W, H, "What the caliph is reported doing, by period", "Eight small charts, one per instrument, each with four period shares.")
    legend_caliphs(s, 4, 12)
    s.text(W - 2, 12, "Share of the period's placed events (%); years AH below each panel", 9.5, anchor="end", fill=MUTED)
    for i, (key, title) in enumerate(order):
        r, c = divmod(i, 4)
        x = 2 + c * (pw + gapx)
        y = 22 + r * (ph_ + 6)
        src = pi["centre"] if key == "centre" else pi["counts"][key]
        vals = [100.0 * src[k] / n[k] for k in PERS]
        panel(s, x, y, pw, ph_, title, vals, 64)
    s.save("fig4-periods.svg")


# ------------------------------------------------------------------ Figure 5: advisers by period
def fig_advisers():
    a = D["advisers"]
    cls = [("official", "An office-holder of the caliph"), ("six", "One of the six of Umar's council"),
           ("kin", "A kinsman of the caliph"), ("body", "A body of people, unnamed")]
    pw, ph_, gapx = 142, 132, 10
    H = 22 + ph_ + 6
    s = Svg(W, H, "Who is consulted, by period", "Four small charts of the share of consultations naming each kind of adviser.")
    legend_caliphs(s, 4, 12)
    s.text(W - 2, 12, "Share of the period's consultations (%%); hollow marker: only %d consultations" % a["T1"]["n"], 9.5, anchor="end", fill=MUTED)
    for i, (k, title) in enumerate(cls):
        x = 2 + i * (pw + gapx)
        vals = [100.0 * a[p][k] / a[p]["n"] for p in PERS]
        panel(s, x, 22, pw, ph_, title, vals, 88, hollow={"T1"})
    s.save("figX-advisers.svg")


# ------------------------------------------------------------------ Figure 6: events per year
def fig_years():
    py = D["per_year"]
    yrs, acts, dis = py["years"], py["caliph_acts"], py["dissent"]
    H = 352
    s = Svg(W, H, "Events per year", "Two bar charts by year 13 to 35 AH: events in which the caliph acts, and dissent events.")
    left, right = 34, 8
    pw = W - left - right
    band = pw / float(len(yrs))
    bw = min(16, band - 4)
    ymax = 200.0

    def chart(top, ph, vals, title, label_min):
        base = top + ph
        # reign shading labels
        for t in (0, 50, 100, 150, 200):
            yy = base - ph * t / ymax
            s.line(left, yy, W - right, yy, stroke=GRID if t else AXIS, width=1)
            s.text(left - 5, yy + 3.5, str(t), 9, anchor="end", fill=MUTED)
        s.text(left, top - 8, title, 10.5, weight="bold")
        for i, y in enumerate(yrs):
            x = left + i * band + (band - bw) / 2.0
            h = ph * vals[i] / ymax
            s.bar_top(x, base - h, bw, h, UMAR if y <= 23 else UTHMAN)
            if vals[i] >= label_min:
                s.text(x + bw / 2.0, base - h - 4, str(vals[i]), 9, anchor="middle")
        return base

    b1 = chart(24, 112, acts, "Events in which the caliph acts", 60)
    b2 = chart(184, 112, dis, "Events of dissent (opposition, complaint against the caliph, or his handling of a critic)", 10)
    for i, y in enumerate(yrs):
        x = left + i * band + band / 2.0
        s.text(x, b2 + 13, str(y), 9, anchor="middle", fill=INK2)
    # reign brackets
    xb = left + 11 * band
    yb = b2 + 22
    s.line(left + 2, yb, xb - 3, yb, stroke=UMAR, width=2)
    s.text((left + xb) / 2.0, yb + 13, "Umar, 13–23 AH", 10, anchor="middle", fill=INK2)
    s.line(xb + 3, yb, W - right - 2, yb, stroke=UTHMAN, width=2)
    s.text((xb + W - right) / 2.0, yb + 13, "Uthman, 24–35 AH", 10, anchor="middle", fill=INK2)
    s.save("fig7-years.svg")


# ------------------------------------------------------------------ Figure 6: oversight of named officials, by occasion
def fig_oversight():
    o = X.get("oversight")
    if not o:
        print("fig6: no oversight data in figure-extra.json; skipped")
        return
    cf = X.get("confront", {})
    share = cf.get("share_Uthman", 633.0 / 2299)
    # rows: (label, key in the oversight block, or ("confront", basis)); None = group heading
    rows = [("Any of the five acts", "any_act"),
            (None, "Acts at a distance"),
            ("Complaint against him heard", "complaint"), ("Inspector or envoy sent", "envoy"), ("Removed from his post", "removed"),
            (None, "Acts that confront the official"),
            ("Summoned to answer", "summons"), ("Penalty on the official", "punished"),
            ("Summons, penalty or reckoning of wealth", "confront")]
    panels = [("All occasions", o["occasions"], cf.get("all")), ("Told by two or more works", o["occasions_two_works"], cf.get("two_works"))]
    rowh, barh, headh = 34, 11, 20
    top = 58
    body = sum(headh if r[0] is None else rowh for r in rows)
    H = top + body + 14
    s = Svg(W, H, "Oversight of named officials, by occasion", "Paired bars: the number of distinct occasions on which each caliph is reported doing each act to a named official, with the number expected for Uthman if the occasions were told in proportion to the two records.")
    legend_caliphs(s, 4, 12)
    s.line(140, 4, 140, 16, stroke=INK, width=2)
    s.text(146, 12.5, "number Uthman would have if told in proportion to the two caliphs' records", 9.5, fill=INK2)
    left = 196
    gap = 22
    pw = (W - left - gap - 26) / 2.0
    xmax = 50.0
    for pi_, (title, d, c) in enumerate(panels):
        x0 = left + pi_ * (pw + gap)
        s.text(x0, 44, title, 10.5, weight="bold")
        for t in (0, 10, 20, 30, 40, 50):
            xx = x0 + pw * t / xmax
            s.line(xx, top - 4, xx, top + body - 6, stroke=GRID if t else AXIS, width=1)
            s.text(xx, top + body + 6, str(t), 9, anchor="middle", fill=MUTED)
        y = top
        for lab, key in rows:
            if lab is None:
                if pi_ == 0:
                    s.text(4, y + 14, key, 10, weight="bold", fill=INK)
                y += headh
                continue
            if pi_ == 0:
                s.text(left - 10, y + 14, lab, 10, anchor="end", weight="bold" if key == "any_act" else "normal")
            if key == "confront":
                vals = {"Umar": c["Umar"]["total"], "Uthman": c["Uthman"]["total"]} if c else {"Umar": 0, "Uthman": 0}
            else:
                vals = {"Umar": d["Umar"][key], "Uthman": d["Uthman"][key]}
            exp = (vals["Umar"] + vals["Uthman"]) * share
            for j, (cal, col) in enumerate((("Umar", UMAR), ("Uthman", UTHMAN))):
                v = vals[cal]
                yy = y + j * (barh + 2)
                w = pw * v / xmax
                if v:
                    s.rect(x0, yy, max(w, 1.5), barh, col, rx=2)
                lx = x0 + max(w, 0) + 5
                if cal == "Uthman":
                    xe = x0 + pw * exp / xmax
                    s.line(xe, yy - 2, xe, yy + barh + 2, stroke=INK, width=2)
                    lx = max(lx, xe + 5)
                s.text(lx, yy + barh - 2, str(v), 9.5, fill=INK)
            y += rowh
    s.save("fig6-oversight.svg")


# ------------------------------------------------------------------ Figure 8: comparisons
def fig_comparisons():
    c = D["comparisons"]
    sp = c["by_speaker_direction"]
    order = [("Uthman himself", "Uthman himself"), ("supporter of Uthman", "A defender of Uthman"),
             ("critic of Uthman", "A critic of Uthman"), ("later narrator", "A later narrator"), ("unclear", "Speaker unclear")]
    cats = [("treats them alike", "The two are treated alike", "#898781", "#ffffff"),
            ("contrast without judgement", "A difference, stated without judgement", "#e6e5df", INK),
            ("favours Umar", "A difference that favours Umar", UMAR, "#ffffff")]
    H = 268
    s = Svg(W, H, "Where the sources compare the two caliphs", "Stacked bars: 80 comparisons by speaker and by direction.")
    # legend
    pos = [(4, 4), (310, 4), (4, 22)]
    for (lx, ly), (key, lab, col, _) in zip(pos, cats):
        s.rect(lx, ly, 11, 11, col, rx=2)
        s.text(lx + 15, ly + 9.5, lab, 9.5, fill=INK2)
    s.rect(310, 22, 11, 11, "#ffffff", stroke=UTHMAN, sw=1.5, rx=2)
    s.text(325, 31.5, "A difference that favours Uthman: none found", 9.5, fill=INK2)
    left, top, rowh, barh = 124, 48, 26, 16
    maxn = 40.0
    pw = W - left - 44
    for i, (key, lab) in enumerate(order):
        y = top + i * rowh
        s.text(left - 8, y + barh - 4, lab, 10.5, anchor="end")
        x = left
        tot = sum(sp.get(key, {}).values())
        for ck, _, col, tcol in cats:
            n = sp.get(key, {}).get(ck, 0)
            if not n:
                continue
            w = pw * n / maxn
            s.rect(x, y, w - 2, barh, col, rx=2)
            if w - 2 >= 14:
                s.text(x + (w - 2) / 2.0, y + barh - 4.5, str(n), 9.5, anchor="middle", fill=tcol)
            x += w
        s.text(x + 4, y + barh - 4.5, "n = %d" % tot, 9.5, fill=MUTED)
    s.line(left - 1, top - 4, left - 1, top + 5 * rowh - 6, stroke=AXIS, width=1)
    # second block: who invokes Umar's practice as the standard
    y = top + 5 * rowh + 14
    pu = c["precedent_used_by"]
    tot = sum(pu.values())
    s.text(4, y, "Umar's practice invoked as the standard of argument (%d of the %d comparisons), by:" % (tot, c["total"]), 10.5, weight="bold")
    y += 8
    for lab, key, col in (("Uthman or his defenders", "Uthman or his supporters", UTHMAN), ("His critics", "his critics", "#898781"), ("A narrator", "narrator", "#c3c2b7")):
        n = pu.get(key, 0)
        s.text(left - 8, y + barh - 4, lab, 10.5, anchor="end")
        w = pw * n / maxn
        s.rect(left, y, w, barh, col, rx=2)
        s.text(left + w + 5, y + barh - 4.5, str(n), 9.5)
        y += 22
    s.save("fig8-comparisons.svg")


# ------------------------------------------------------------------ Figure 4: governors' timeline
def fig_governors():
    g = X.get("governors")
    if not g:
        print("fig4: no governors data in figure-extra.json; skipped")
        return
    y0, y1 = g["year_from"], g["year_to"]
    left, right = 86, 10
    pw = W - left - right
    rowh = 34
    rows = g["rows"]
    H = 56 + len(rows) * rowh + 62
    s = Svg(W, H, "Governors of the main provinces", "Timeline of governors by province, 17 to 35 AH.")

    def X_(yr):
        return left + pw * (yr - y0) / float(y1 - y0)

    # legend
    s.rect(4, 4, 18, 10, UMAR, rx=2)
    s.text(26, 13, "appointed by Umar", 9.5, fill=INK2)
    s.rect(126, 4, 18, 10, UTHMAN, rx=2)
    s.text(148, 13, "appointed by Uthman", 9.5, fill=INK2)
    s.rect(258, 4, 18, 10, "#ffffff", stroke=MUTED, sw=1, rx=2)
    s.add('<path d="M258 14 l10 -10 M266 14 l10 -10" stroke="%s" stroke-width="1"/>' % MUTED)
    s.text(280, 13, "the reports differ on the year", 9.5, fill=INK2)
    s.text(432, 13, "† a relative of Uthman", 9.5, fill=INK2)
    s.path("M10 20.5 l-4.2 7 h8.4 z", fill=INK, stroke="none", sw=0)
    s.text(26, 28.5, "change that follows a complaint or refusal by the people of the town", 9.5, fill=INK2)
    top = 52
    # year grid
    for yr in range(y0, y1 + 1):
        x = X_(yr)
        s.line(x, top - 4, x, top + len(rows) * rowh, stroke=GRID, width=1)
        if yr < y1:
            s.text(x + pw / float(y1 - y0) / 2.0, top + len(rows) * rowh + 13, str(yr), 9, anchor="middle", fill=INK2)
    for i, r in enumerate(rows):
        y = top + i * rowh
        s.text(left - 8, y + 17, r["province"], 10.5, anchor="end", weight="bold")
        if r.get("sub"):
            s.text(left - 8, y + 28, r["sub"], 8.5, anchor="end", fill=MUTED)
        for t in r["tenures"]:
            a, b = t["from"], t["to"]
            xa, xb = X_(a), X_(b)
            if t["by"] == "differ":
                pid = "hd%d%d" % (i, int(a * 10))
                s.add('<defs><pattern id="%s" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="#ffffff"/><rect width="1.6" height="5" fill="%s"/></pattern></defs>' % (pid, MUTED))
                s.rect(xa + 1, y + 6, xb - xa - 2, 16, "url(#%s)" % pid, stroke=MUTED, sw=0.8, rx=2)
                if t["name"]:
                    s.text((xa + xb) / 2.0, y + 3, t["name"], 9, anchor="middle", fill=INK)
                continue
            col = UMAR if t["by"] == "Umar" else UTHMAN
            s.rect(xa + 1, y + 6, xb - xa - 2, 16, col, rx=2)
            # uncertain spans, hatched
            for u0, u1 in t.get("uncertain", []):
                ua, ub = X_(u0), X_(u1)
                pid = "h%d%d" % (i, int(u0 * 10))
                s.add('<defs><pattern id="%s" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="#ffffff"/><rect width="2" height="5" fill="%s"/></pattern></defs>' % (pid, col))
                s.rect(ua + 1, y + 6, ub - ua - 2, 16, "url(#%s)" % pid, stroke=col, sw=0.8, rx=2)
            lab = t["name"] + (" †" if t.get("kin") else "")
            wlab = tw(lab, 9)
            if t.get("label") == "above" or wlab > (xb - xa - 6):
                lx = (xa + xb) / 2.0 + t.get("dx", 0)
                s.text(lx, y + 3 + t.get("dy", 0), lab, 9, anchor=t.get("anchor", "middle"), fill=INK)
            else:
                s.text((xa + xb) / 2.0, y + 17.5, lab, 9, anchor="middle", fill="#ffffff")
            if t.get("complaint"):
                s.path("M%.1f %.1f l-4.2 7 h8.4 z" % (xb, y + 24.5), fill=INK, stroke="#ffffff", sw=0.8)
        for mk in r.get("marks", []):
            s.path("M%.1f %.1f l-4.2 7 h8.4 z" % (X_(mk), y + 24.5), fill=INK, stroke="#ffffff", sw=0.8)
    yb = top + len(rows) * rowh + 22
    xb = X_(24)
    s.line(left + 2, yb, xb - 3, yb, stroke=UMAR, width=2)
    s.text((left + xb) / 2.0, yb + 13, "Umar's caliphate", 10, anchor="middle", fill=INK2)
    s.line(xb + 3, yb, W - right - 2, yb, stroke=UTHMAN, width=2)
    s.text((xb + W - right) / 2.0, yb + 13, "Uthman's caliphate", 10, anchor="middle", fill=INK2)
    s.text(left, yb + 30, "Years AH. " + g.get("foot", ""), 9, fill=MUTED)
    s.save("fig5-governors.svg")


# ------------------------------------------------------------------ Figure 2: map
R_EARTH = 6371.0088
LON0, LAT0 = 39.60908, 24.47782


def proj(lon, lat):
    la, lo, la0, lo0 = math.radians(lat), math.radians(lon), math.radians(LAT0), math.radians(LON0)
    cosc = math.sin(la0) * math.sin(la) + math.cos(la0) * math.cos(la) * math.cos(lo - lo0)
    cosc = max(-1.0, min(1.0, cosc))
    c = math.acos(cosc)
    k = 1.0 if c < 1e-9 else c / math.sin(c)
    x = R_EARTH * k * math.cos(la) * math.sin(lo - lo0)
    y = R_EARTH * k * (math.cos(la0) * math.sin(la) - math.sin(la0) * math.cos(la) * math.cos(lo - lo0))
    return x, y, c


def clip_poly(pts, box):
    """Sutherland-Hodgman clipping of a ring to a rectangle (xmin, ymin, xmax, ymax)."""
    xmin, ymin, xmax, ymax = box

    def clip(pts, inside, inter):
        out = []
        if not pts:
            return out
        prev = pts[-1]
        for cur in pts:
            if inside(cur):
                if not inside(prev):
                    out.append(inter(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(inter(prev, cur))
            prev = cur
        return out

    def ix(xc):
        return lambda a, b: (xc, a[1] + (b[1] - a[1]) * (xc - a[0]) / (b[0] - a[0]))

    def iy(yc):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (yc - a[1]) / (b[1] - a[1]), yc)

    pts = clip(pts, lambda p: p[0] >= xmin, ix(xmin))
    pts = clip(pts, lambda p: p[0] <= xmax, ix(xmax))
    pts = clip(pts, lambda p: p[1] >= ymin, iy(ymin))
    pts = clip(pts, lambda p: p[1] <= ymax, iy(ymax))
    return pts


def fig_map():
    bd = os.path.join(FD, "basedata")
    cfg = X.get("map", {})
    # viewport in km (projected), x east, y north
    xmin, xmax, ymin, ymax = cfg.get("view", [-2250, 2800, -1420, 1820])
    Hm = int(round(W * (ymax - ymin) / float(xmax - xmin)))
    H = Hm + 2
    s = Svg(W, H, "The state governed from Madinah", "Map of the provincial seats named in the sources, with rings of distance from Madinah.")
    sc = W / float(xmax - xmin)

    def P(lon, lat):
        x, y, c = proj(lon, lat)
        return (x - xmin) * sc, (ymax - y) * sc, c

    box = (xmin - 300, ymin - 300, xmax + 300, ymax + 300)
    s.add('<defs><clipPath id="mapclip"><rect x="0" y="0" width="%d" height="%d"/></clipPath></defs>' % (W, Hm))
    s.add('<g clip-path="url(#mapclip)">')
    s.rect(0, 0, W, Hm, WATER)
    land = json.load(open(os.path.join(bd, "ne_50m_land.geojson"), encoding="utf-8"))
    d = []
    for f in land["features"]:
        geom = f["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            ring = poly[0]
            pr = []
            near = False
            for lon, lat in ring:
                x, y, c = proj(lon, lat)
                if c > math.radians(150):
                    continue
                pr.append((x, y))
                if box[0] <= x <= box[2] and box[1] <= y <= box[3]:
                    near = True
            if not near or len(pr) < 3:
                continue
            cl = clip_poly(pr, box)
            if len(cl) < 3:
                continue
            d.append("M" + " L".join("%.1f %.1f" % ((x - xmin) * sc, (ymax - y) * sc) for x, y in cl) + " Z")
    s.add('<path d="%s" fill="%s" stroke="%s" stroke-width="0.6" stroke-linejoin="round" fill-rule="evenodd"/>' % (" ".join(d), LAND, AXIS))
    # lakes (inland seas)
    lakes = json.load(open(os.path.join(bd, "ne_50m_lakes.geojson"), encoding="utf-8"))
    d = []
    for f in lakes["features"]:
        nm = (f["properties"].get("name") or "")
        if nm not in ("Caspian Sea", "Lake Urmia", "Lake Van", "Dead Sea", "Aral Sea"):
            continue
        geom = f["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            pr = [proj(lon, lat)[:2] for lon, lat in poly[0]]
            cl = clip_poly(pr, box)
            if len(cl) >= 3:
                d.append("M" + " L".join("%.1f %.1f" % ((x - xmin) * sc, (ymax - y) * sc) for x, y in cl) + " Z")
    if d:
        s.add('<path d="%s" fill="%s" stroke="%s" stroke-width="0.6"/>' % (" ".join(d), WATER, AXIS))
    # rivers
    riv = json.load(open(os.path.join(bd, "ne_50m_rivers_lake_centerlines.geojson"), encoding="utf-8"))
    d = []
    for f in riv["features"]:
        nm = (f["properties"].get("name") or "")
        if nm not in ("Nile", "Tigris", "Euphrates", "Amu Darya", "Shatt al Arab"):
            continue
        geom = f["geometry"]
        lines = geom["coordinates"] if geom["type"] == "MultiLineString" else [geom["coordinates"]]
        for ln in lines:
            seg = []
            for lon, lat in ln:
                x, y, c = proj(lon, lat)
                if box[0] <= x <= box[2] and box[1] <= y <= box[3]:
                    seg.append("%.1f %.1f" % ((x - xmin) * sc, (ymax - y) * sc))
                else:
                    if len(seg) > 1:
                        d.append("M" + " L".join(seg))
                    seg = []
            if len(seg) > 1:
                d.append("M" + " L".join(seg))
    if d:
        s.add('<path d="%s" fill="none" stroke="#9ec5f4" stroke-width="0.9" stroke-linejoin="round" stroke-linecap="round"/>' % " ".join(d))
    # graticule
    for lon in range(10, 81, 10):
        pts = ["%.1f %.1f" % P(lon, lat)[:2] for lat in range(0, 51, 2)]
        s.add('<path d="M%s" fill="none" stroke="#d6d5cf" stroke-width="0.5"/>' % " L".join(pts))
    for lat in range(10, 51, 10):
        pts = ["%.1f %.1f" % P(lon, lat)[:2] for lon in range(5, 86, 2)]
        s.add('<path d="M%s" fill="none" stroke="#d6d5cf" stroke-width="0.5"/>' % " L".join(pts))
    # rings
    cx, cy, _ = P(LON0, LAT0)
    for rk in (500, 1000, 1500, 2000, 2500):
        s.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#898781" stroke-width="0.7" stroke-dasharray="1 3" stroke-linecap="round"/>' % (cx, cy, rk * sc))
        ang = math.radians(cfg.get("ring_label_bearing", 222))
        lx, ly = cx + rk * sc * math.sin(ang), cy - rk * sc * math.cos(ang)
        if 0 < lx < W and 0 < ly < Hm:
            t = "{:,} km".format(rk)
            s.rect(lx - tw(t, 8.5) / 2 - 2, ly - 8, tw(t, 8.5) + 4, 11, "#ffffff", opacity=0.85)
            s.text(lx, ly + 0.5, t, 8.5, anchor="middle", fill=INK2)
    s.add("</g>")
    s.rect(0.5, 0.5, W - 1, Hm - 1, "none", stroke=AXIS, sw=1)
    # graticule labels
    for lon in (20, 30, 40, 50):
        # find where meridian crosses the bottom edge
        best = None
        for lat10 in range(650, 0, -1):
            px, py, _ = P(lon, lat10 / 10.0)
            if py >= 3:
                best = (px, py)
                break
        if best and 6 < best[0] < W - 30:
            s.text(best[0] + 3, 10, "%d°E" % lon, 8, fill=MUTED)
    for lat in (20, 30, 40):
        best = None
        for lon10 in range(50, 900):
            px, py, _ = P(lon10 / 10.0, lat)
            if px >= 2:
                best = (px, py)
                break
        if best and 8 < best[1] < Hm - 4:
            s.text(3, best[1] - 3, "%d°N" % lat, 8, fill=MUTED)
    # region labels
    for r in cfg.get("regions", []):
        x, y, _ = P(r["lon"], r["lat"])
        s.text(x, y, r["name"], r.get("size", 9.5), anchor="middle", fill="#6f6e69", italic=True, spacing="1.2")
        if r.get("sub"):
            s.text(x, y + 11, r["sub"], 8, anchor="middle", fill="#6f6e69")
    # towns
    towns = {t["name"]: t for t in D["towns"] if not t.get("missing")}
    for m in cfg.get("points", []):
        t = towns[m["town"]]
        x, y, _ = P(t["lon"], t["lat"])
        kind = m.get("kind", "seat")
        if kind == "centre":
            s.add('<path d="M%.1f %.1f l2.6 5.6 6.1 0.7 -4.5 4.2 1.2 6 -5.4 -3 -5.4 3 1.2 -6 -4.5 -4.2 6.1 -0.7 z" fill="%s" stroke="#ffffff" stroke-width="1"/>' % (x, y - 8.5, INK))
        elif kind == "seat":
            s.circle(x, y, 4.2, UMAR, stroke="#ffffff", sw=1.4)
        elif kind == "seat35":
            s.circle(x, y, 4.2, UMAR, stroke="#ffffff", sw=1.4)
        elif kind == "district":
            s.circle(x, y, 3.4, "#ffffff", stroke=UTHMAN, sw=1.8)
        elif kind == "both":
            s.circle(x, y, 4.6, UMAR, stroke="#ffffff", sw=1.4)
            s.circle(x, y, 6.4, "none", stroke=UTHMAN, sw=1.5)
        else:
            s.rect(x - 2.5, y - 2.5, 5, 5, MUTED, stroke="#ffffff", sw=1)
        lab = m.get("label", m["town"])
        dx, dy = m.get("dx", 7), m.get("dy", 3.5)
        size = 10 if kind in ("seat", "both", "centre", "seat35") else 9
        wgt = "bold" if kind == "centre" else "normal"
        anchor = m.get("anchor", "start")
        wl = tw(lab, size)
        bx = x + dx - (wl if anchor == "end" else (wl / 2 if anchor == "middle" else 0))
        s.rect(bx - 1.5, y + dy - size + 1, wl + 3, size + 2, "#ffffff", opacity=0.72)
        s.text(x + dx, y + dy, lab, size, anchor=anchor, weight=wgt, fill=INK if kind != "other" else INK2)
        if m.get("km"):
            s.text(x + dx, y + dy + 10.5, "{:,} km".format(t["route_km"] or t["straight_km"]), 8.5, anchor=anchor, fill=INK2)
    # legend
    lg = cfg.get("legend_xy", [8, Hm - 82])
    lx, ly = lg
    s.rect(lx, ly, 240, 90, "#ffffff", stroke=AXIS, sw=1, rx=2, opacity=0.94)
    s.circle(lx + 11, ly + 13, 4.2, UMAR, stroke="#ffffff", sw=1.2)
    s.text(lx + 22, ly + 16.5, "Seat of a governor in the lists of 23 or 35 AH", 9, fill=INK)
    s.circle(lx + 11, ly + 29, 3.4, "#ffffff", stroke=UTHMAN, sw=1.8)
    s.text(lx + 22, ly + 32.5, "District seat beneath a governor in 35 AH", 9, fill=INK)
    s.text(lx + 22, ly + 43, "(named in Sayf's lists only)", 8.5, fill=INK2)
    s.add('<circle cx="%.1f" cy="%.1f" r="6" fill="none" stroke="#898781" stroke-width="0.8" stroke-dasharray="1 3" stroke-linecap="round"/>' % (lx + 11, ly + 56))
    s.text(lx + 22, ly + 59.5, "Straight-line distance from Madinah", 9, fill=INK)
    s.text(lx + 22, ly + 70.5, "Figures under names: distance by road (km)", 8.5, fill=INK2)
    s.rect(lx + 8.5, ly + 78.5, 5, 5, MUTED, stroke="#ffffff", sw=1)
    s.text(lx + 22, ly + 84.5, "Other town; region with the years of its conquest", 9, fill=INK)
    bx0, by0, kmbar = W - 16 - 500 * sc, Hm - 14, 500
    s.rect(bx0 - 6, by0 - 14, 500 * sc + 12, 22, "#ffffff", opacity=0.85)
    s.line(bx0, by0, bx0 + kmbar * sc, by0, stroke=INK2, width=1.2)
    for xx in (bx0, bx0 + kmbar * sc / 2.0, bx0 + kmbar * sc):
        s.line(xx, by0 - 3, xx, by0, stroke=INK2, width=1.2)
    s.text(bx0, by0 - 5, "0", 8, anchor="middle", fill=INK2)
    s.text(bx0 + kmbar * sc, by0 - 5, "500 km", 8, anchor="middle", fill=INK2)
    s.save("fig1-map.svg")


if __name__ == "__main__":
    which = sys.argv[2:] or ["map", "flow", "census", "instruments", "governors", "oversight", "years", "comparisons"]
    fn = {"flow": fig_flow, "map": fig_map, "census": fig_census, "instruments": fig_instruments, "governors": fig_governors,
          "advisers": fig_advisers, "oversight": fig_oversight, "years": fig_years, "comparisons": fig_comparisons}
    for w in which:
        fn[w]()
