"""Draw the two figures of paper-C as SVG (copied from paperB_figures.py; Figure 1 redrawn after the reviews).

Usage: python -I paperC_figures.py <out_dir>

Writes fig-C1-differences.svg and fig-C2-records.svg. Every value is a count of what the early works tell; the source of
each is given beside it and checked by check_paperB_numbers.py. Colours: Umar #184f95, Uthman #eb6834 (the
project's pair; validated with the dataviz palette check, all checks pass in light mode).
"""
import os
import sys

UMAR, UTHMAN = "#184f95", "#eb6834"
UMAR_T, UTHMAN_T = "#c5d3e4", "#fad9cc"          # 25% tints for the second segment of a bar
INK, INK2, GRID = "#1f2328", "#57606a", "#d8dde3"
FONT = "Arial, Helvetica, sans-serif"

# Figure 1: (label, Umar %, Uthman %, source)
ALIKE = [
    ("Firm answers, other situations", 30, 31, "analysis/paperC/stats.md: without the caliph faulted and without the officials"),
    ("Consultation", 10, 11, "analysis/leading-counts.md, share of events in which the caliph acts"),
    ("Appointment", 12, 12, "analysis/leading-counts.md, share of events in which the caliph acts"),
]
UNCLEAR = [
    ("An objection told, distinct acts", 51, 67, "analysis/distinct-acts/results.md, all; strict 53 and 53"),
]
DIFFERENT = [
    ("Firm answers, an official accused", 81, 54, "analysis/paperC/stats.md, official / fault, all, firmest"),
    ("An earlier caliph's practice invoked", 10, 32, "analysis/leading-counts.md, acts of the eleven kinds"),
    ("The caliph himself faulted", 3, 26, "analysis/response-counts.md: 8 of 278 and 82 of 313 cases"),
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace("'", "&#8217;")


def text(x, y, s, size=15, anchor="start", fill=INK, weight="normal"):
    return ('<text x="%.1f" y="%.1f" font-family="%s" font-size="%d" text-anchor="%s" fill="%s" font-weight="%s">%s</text>'
            % (x, y, FONT, size, anchor, fill, weight, esc(s)))


def fig1():
    W, H = 800, 520
    x0, x1, vmax = 300, 760, 90
    sx = lambda v: x0 + (x1 - x0) * v / vmax
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H),
           '<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H)]
    # legend
    out.append('<circle cx="%d" cy="22" r="6" fill="%s" stroke="#ffffff" stroke-width="2"/>' % (x0, UMAR))
    out.append(text(x0 + 12, 27, "Umar"))
    out.append('<circle cx="%d" cy="22" r="6" fill="%s" stroke="#ffffff" stroke-width="2"/>' % (x0 + 90, UTHMAN))
    out.append(text(x0 + 102, 27, "Uthman"))
    top, bottom = 50, 472
    for v in range(0, vmax + 1, 10):
        out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="1"/>' % (sx(v), top, sx(v), bottom, GRID))
        out.append(text(sx(v), bottom + 20, "%d%%" % v, size=14, anchor="middle", fill=INK2))
    y = top + 22
    for head, rows in (("No difference shown", ALIKE), ("Not clear", UNCLEAR), ("A difference told", DIFFERENT)):
        out.append(text(20, y, head, size=15, weight="bold"))
        y += 30
        for label, u, t, _ in rows:
            out.append(text(x0 - 14, y + 5, label, size=15, anchor="end"))
            for val, col, dy in ((u, UMAR, -8), (t, UTHMAN, 8)):
                cx = sx(val)
                out.append('<line x1="%d" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="2"/>' % (x0, y + dy, cx, y + dy, col))
                out.append('<circle cx="%.1f" cy="%d" r="6" fill="%s" stroke="#ffffff" stroke-width="2"/>' % (cx, y + dy, col))
                out.append(text(cx + 11, y + dy + 5, "%d%%" % val, size=13, fill=INK2))
            y += 44
        y += 10
    out.append("</svg>")
    return "\n".join(out)


def fig2():
    # paragraphs naming each caliph (analysis/thesis-b-tests/results.md, test 2)
    rows = [("Umar", 5847, 7022, UMAR, UMAR_T), ("Uthman", 1013, 4317, UTHMAN, UTHMAN_T)]   # analysis/paperC/figure2-boundary.md, words checked whole
    W, H = 800, 205
    x0, x1 = 110, 770
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H),
           '<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H)]
    y = 60
    for name, law, hist, col, tint in rows:
        tot = law + hist
        xl = x0 + (x1 - x0) * law / tot
        bh = 24
        out.append(text(x0 - 14, y + bh / 2 + 5, name, size=16, anchor="end", weight="bold"))
        out.append('<rect x="%d" y="%d" width="%.1f" height="%d" fill="%s"/>' % (x0, y, xl - x0 - 1, bh, col))
        # second segment: 2px gap, 4px rounded data end on the right, square at the gap
        x2 = xl + 1
        w2 = x1 - x2
        out.append('<path d="M%.1f,%d H%.1f a4,4 0 0 1 4,4 V%d a4,4 0 0 1 -4,4 H%.1f Z" fill="%s"/>'
                   % (x2, y, x1 - 4, y + bh - 4, x2, tint))
        out.append(text(x0, y - 9, "Works of law and public finance: %s (%d%%)" % (format(law, ","), round(100 * law / tot)), size=14))
        out.append(text(x1, y - 9, "Histories and biographies: %s (%d%%)" % (format(hist, ","), round(100 * hist / tot)), size=14, anchor="end"))
        y += 90
    out.append("</svg>")
    return "\n".join(out)


def main():
    d = sys.argv[1]
    os.makedirs(d, exist_ok=True)
    for name, svg in (("fig-C1-differences.svg", fig1()), ("fig-C2-records.svg", fig2())):
        open(os.path.join(d, name), "w", encoding="utf-8").write(svg)
        print("wrote", os.path.join(d, name))


if __name__ == "__main__":
    main()
