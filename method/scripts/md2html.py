"""Convert the paper's Markdown draft to a print-ready HTML page (A4, Times New Roman 12 pt).

Usage:  python -I md2html.py <in.md> <out.html>

The HTML is then printed to PDF with a headless browser, for example:
  chrome --headless=new --no-pdf-header-footer --user-data-dir=<scratch dir> --print-to-pdf=<out.pdf> <file URL of the html>
Handles the same Markdown as md2docx.js: title, author lines, ## and ### headings, paragraphs,
**bold**, *italic*, pipe tables, the numbered list of lessons, the reference list, the appendix table.
"""
import html
import os
import re
import sys

CSS = """
@page { size: A4; margin: 1in; @bottom-center { content: counter(page); font-family: "Times New Roman", serif; font-size: 10pt; } }
html { -webkit-print-color-adjust: exact; }
body { font-family: "Times New Roman", Times, serif; font-size: 12pt; line-height: 1.15; margin: 0; color: #000; }
p { margin: 0 0 7pt 0; text-align: justify; orphans: 2; widows: 2; }
h1 { font-size: 15pt; text-align: center; margin: 0 0 10pt 0; line-height: 1.2; }
p.author { text-align: center; margin: 0 0 3pt 0; }
h2 { font-size: 13pt; margin: 14pt 0 6pt 0; break-after: avoid; }
h3 { font-size: 12pt; font-style: italic; margin: 10pt 0 5pt 0; break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 10pt; margin: 0 0 8pt 0; }
th, td { padding: 2.5pt 4pt; vertical-align: top; text-align: center; font-weight: normal; }
th { font-weight: bold; border-top: 0.75pt solid #000; border-bottom: 0.75pt solid #000; }
tbody tr:last-child td { border-bottom: 0.75pt solid #000; }
th:first-child, td:first-child { text-align: left; }
table.t3 th, table.t3 td, table.search th, table.search td { text-align: left; }
table.t3 col.c1 { width: 41%; } table.t3 col.c2 { width: 30%; } table.t3 col.c3 { width: 29%; }
table.expl th, table.expl td { text-align: left; }
table.expl col.c1 { width: 16%; } table.expl col.c2 { width: 44%; } table.expl col.c3 { width: 40%; }
table.steps th, table.steps td { text-align: left; }
table.steps col.c1 { width: 64%; } table.steps col.c2 { width: 18%; } table.steps col.c3 { width: 18%; }
table.occ { font-size: 9.5pt; }
table.occ th:nth-child(2), table.occ td:nth-child(2) { text-align: left; }
table.occ col.c1 { width: 30%; } table.occ col.c2 { width: 53%; } table.occ col.c3 { width: 10%; } table.occ col.c4 { width: 7%; }
table.search { font-size: 8.5pt; }
table.search col.c1 { width: 7%; } table.search col.c2 { width: 85%; } table.search col.c3 { width: 8%; }
table.proc, table.grad, table.grow { font-size: 9pt; }
table.proc th, table.proc td, table.grad th, table.grad td, table.grow th, table.grow td { text-align: left; }
table.proc col.c1 { width: 12%; } table.proc col.c2 { width: 18%; } table.proc col.c3 { width: 38%; } table.proc col.c4 { width: 13%; } table.proc col.c5 { width: 19%; }
table.grad col.c1 { width: 5%; } table.grad col.c2 { width: 23%; } table.grad col.c3 { width: 19%; } table.grad col.c4 { width: 31%; } table.grad col.c5 { width: 22%; }
table.grow col.c1 { width: 19%; } table.grow col.c2 { width: 19%; } table.grow col.c3 { width: 42%; } table.grow col.c4 { width: 20%; }
table.wide col.c1 { width: 20%; }
table.std col.c1 { width: 34%; }
/* paper-C: evidence at a glance; answers by situation; results in two layers */
table.layer col.c1 { width: 15%; } table.layer col.c2 { width: 27%; } table.layer col.c3 { width: 12%; } table.layer col.c4 { width: 8%; } table.layer col.c5 { width: 8%; } table.layer col.c6 { width: 30%; }
table.sit col.c1 { width: 36%; } table.sit col.c2 { width: 16%; } table.sit col.c3 { width: 16%; } table.sit col.c4 { width: 22%; } table.sit col.c5 { width: 10%; }
table.res col.c1 { width: 16%; } table.res col.c2 { width: 29%; } table.res col.c3 { width: 31%; } table.res col.c4 { width: 24%; }
/* paper-D: the cases with no complainant named */
table.case col.c1 { width: 9%; } table.case col.c2 { width: 9%; } table.case col.c3 { width: 24%; } table.case col.c4 { width: 24%; } table.case col.c5 { width: 34%; }
table.case td:nth-child(5) { direction: rtl; text-align: right; }
/* paper-E: file names and hashes; the comparisons read (S8) and those found by a word search (S8c) */
code { font-family: Consolas, "Courier New", monospace; font-size: 0.84em; word-break: break-all; }
table.cmp, table.recall { font-size: 9.5pt; }
table.cmp th, table.cmp td, table.recall th, table.recall td { text-align: left; }
table.cmp col.c1 { width: 5%; } table.cmp col.c2 { width: 32%; } table.cmp col.c3 { width: 10%; } table.cmp col.c4 { width: 8%; } table.cmp col.c5 { width: 45%; }
table.fixed col.c1 { width: 36%; } table.fixed col.c2 { width: 26%; } table.fixed col.c3 { width: 19%; } table.fixed col.c4 { width: 19%; }
table.two col.c1 { width: 70%; } table.two col.c2 { width: 30%; }
table.recall col.c1 { width: 5%; } table.recall col.c2 { width: 34%; } table.recall col.c3 { width: 13%; } table.recall col.c4 { width: 22%; } table.recall col.c5 { width: 7%; } table.recall col.c6 { width: 19%; }
/* paper-F: the cases found outside the selection, seven columns of text (S13b) */
table.found { font-size: 9pt; }
table.found th, table.found td { text-align: left; }
table.found col.c1 { width: 8%; } table.found col.c2 { width: 9%; } table.found col.c3 { width: 15%; } table.found col.c4 { width: 21%; } table.found col.c5 { width: 15%; } table.found col.c6 { width: 10%; } table.found col.c7 { width: 22%; }
/* paper-G: the wider net read whole (S13e, a long first column and four counts); the doubtful matters (S13f) */
table.net col.c1 { width: 44%; } table.net col.c2 { width: 14%; } table.net col.c3 { width: 14%; } table.net col.c4 { width: 14%; } table.net col.c5 { width: 14%; }
table.doubt { font-size: 9pt; }
table.doubt th, table.doubt td { text-align: left; }
table.doubt col.c1 { width: 8%; } table.doubt col.c2 { width: 15%; } table.doubt col.c3 { width: 20%; } table.doubt col.c4 { width: 17%; } table.doubt col.c5 { width: 13%; } table.doubt col.c6 { width: 10%; } table.doubt col.c7 { width: 17%; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
p.caption { text-align: left; margin: 8pt 0 4pt 0; break-after: avoid; }
p.capnum { text-align: left; font-weight: bold; margin: 10pt 0 1pt 0; break-after: avoid; }
p.captitle { text-align: left; font-style: italic; margin: 0 0 5pt 0; break-after: avoid; }
figure { margin: 0 0 4pt 0; break-inside: avoid; break-before: avoid; text-align: center; }
figure svg { width: 100%; height: auto; display: block; }
div.keep { break-inside: avoid; }
p.note { font-size: 10pt; text-align: left; break-before: avoid; margin-bottom: 9pt; }
p.decl { text-align: left; }
p.ref { font-size: 10pt; padding-left: 0.5in; text-indent: -0.5in; text-align: left; margin: 0 0 3pt 0; overflow-wrap: anywhere; }
ol { margin: 0 0 7pt 0; padding-left: 0.375in; }
li { text-align: justify; margin-bottom: 4pt; }
"""


def inline(text):
    # paper-E: a `file name` or hash is set as code, so that it can break at the end of a line
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if len(part) > 2 and part.startswith("`") and part.endswith("`"):
            out.append("<code>%s</code>" % html.escape(part[1:-1], quote=False))
            continue
        s = html.escape(part, quote=False)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        out.append(s)
    return "".join(out)


def table(rows):
    ncol = len(rows[0])
    if ncol == 3 and rows[0][1].strip().lower() == "string":
        cls = "search"
    elif ncol == 3 and rows[0][0].strip().lower() == "explanation":
        cls = "expl"
    elif ncol == 3 and rows[0][0].strip().lower() == "step":
        cls = "steps"
    elif ncol == 4 and rows[0][0].strip().lower() == "official":
        cls = "occ"
    elif ncol == 5 and rows[0][0].strip().lower() == "step":
        cls = "proc"   # revision 1: the procedure, step by step
    elif ncol == 5 and rows[0][0].strip().lower() == "no." and rows[0][2].strip().lower() == "use":
        cls = "cmp"    # paper-E: the comparisons read in Arabic (Table S8)
    elif ncol == 4 and rows[0][0].strip().lower() == "document":
        cls = "fixed"  # paper-E: the documents fixed in advance, with their hashes (Table S9)
    elif ncol == 6 and rows[0][0].strip().lower() == "no.":
        cls = "recall" # paper-E: the comparisons found by a word search (Table S8c)
    elif ncol == 5 and rows[0][0].strip().lower() == "no.":
        cls = "grad"   # revision 1: gradings found for the confronting occasions
    elif ncol == 4 and rows[0][0].strip().lower() == "sense of growth":
        cls = "grow"   # revision 1: what is measured of growth
    elif ncol == 6 and rows[0][0].strip().lower() == "layer":
        cls = "layer"   # paper-C, Table 1
    elif ncol == 5 and rows[0][0].strip().lower().startswith("situation"):
        cls = "sit"     # paper-C, Table 2
    elif ncol == 4 and rows[0][0].strip().lower() == "result":
        cls = "res"     # paper-C, Table 3
    elif ncol == 5 and rows[0][0].strip().lower() == "case":
        cls = "case"    # paper-D, Table S12
    elif ncol == 7 and rows[0][0].strip().lower() == "case":
        cls = "found"  # paper-F: the cases found outside the selection (Table S13b)
    elif ncol == 7 and rows[0][0].strip().lower() == "matter":
        cls = "doubt"  # paper-G: the doubtful matters of Umar's wider net (Table S13f)
    elif ncol == 5 and rows[0][0].strip().lower() == "events of the wider net":
        cls = "net"    # paper-G: the wider net read whole on both sides (Table S13e)
    elif ncol == 2:
        cls = "two"    # paper-E: a list of steps with one count each (Table S13)
    elif ncol == 3:
        cls = "t3"
    elif ncol > 6:
        cls = "wide"
    else:
        cls = "std"
    keep = ' style="break-inside: avoid"' if (len(rows) <= 13 and sum(len(c) for r in rows for c in r) <= 700) else ""
    out = ['<table class="%s"%s><colgroup>%s</colgroup>' % (cls, keep, "".join('<col class="c%d">' % (k + 1) for k in range(ncol)))]
    out.append("<thead><tr>%s</tr></thead><tbody>" % "".join("<th>%s</th>" % inline(c) for c in rows[0]))
    for r in rows[1:]:
        out.append("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r))
    out.append("</tbody></table>")
    return "\n".join(out)


def convert(md, base="."):
    lines = md.replace("\r\n", "\n").split("\n")
    out, i, in_refs, after_title, title = [], 0, False, False, "Paper"
    open_keep = False
    force_keep = False
    small_next = False
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.strip() == "<!-- keep -->":
            # final edition: keep the next table whole with its caption, set slightly smaller so it fits a page
            force_keep = True
            small_next = True
            i += 1
            continue
        if line.startswith("# "):
            title = line[2:].strip()
            out.append("<h1>%s</h1>" % inline(title))
            after_title = True
            i += 1
            continue
        if line.startswith("## "):
            in_refs = line.startswith("## References")
            # revision 2: an appendix carried in the paper starts on a new page
            brk = ' style="break-before: page"' if line.startswith("## Appendix") else ""
            out.append("<h2%s>%s</h2>" % (brk, inline(line[3:])))
            i += 1
            continue
        if line.startswith("### "):
            out.append("<h3>%s</h3>" % inline(line[4:]))
            i += 1
            continue
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)\s*$", line)
        if m_img:
            path = os.path.normpath(os.path.join(base, m_img.group(2)))
            with open(path, encoding="utf-8") as fh:
                svg = fh.read()
            svg = re.sub(r"<\?xml.*?\?>", "", svg)
            svg = re.sub(r'(<svg[^>]*?) width="\d+" height="\d+"', r"\1", svg, count=1)
            out.append('<figure aria-label="%s">%s</figure>' % (html.escape(m_img.group(1), quote=True), svg))
            i += 1
            # a note directly after the figure stays in the same block
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].startswith("*Note.*"):
                out.append('<p class="note">%s</p>' % inline(lines[j]))
                i = j + 1
            if open_keep:
                out.append("</div>")
                open_keep = False
            continue
        if re.match(r"^\*\*(Figure|Table) [A-Z]?\d+[a-z]?\*\*\s*$", line):
            if line.startswith("**Figure"):
                out.append('<div class="keep">')
                open_keep = True
            else:
                # keep a table's caption with the table when the table is short enough to fit on a page
                j, nrows = i + 1, 0
                while j < len(lines) and not lines[j].startswith("|"):
                    j += 1
                nchars = 0
                while j < len(lines) and lines[j].startswith("|"):
                    nrows += 1
                    nchars += len(lines[j])
                    j += 1
                # v7.5: only short tables are kept whole; a long one may break across pages
                # (keeping a 17-row table whole left half a page empty), its caption held to its first rows
                if (nrows <= 12 and nchars <= 700) or force_keep:
                    force_keep = False
                    out.append('<div class="keep">')
                    open_keep = True
            capstyle = '' if (open_keep or line.startswith("**Figure")) else ' style="break-after: avoid"'
            out.append('<p class="capnum"%s>%s</p>' % (capstyle, inline(line.strip().strip("*"))))
            i += 1
            if i < len(lines) and re.match(r"^\*[^*].*\*\s*$", lines[i]):
                out.append('<p class="captitle"%s>%s</p>' % (capstyle, inline(lines[i].strip()[1:-1])))
                i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|\s*-{3}", lines[i]):
                    rows.append([c.strip() for c in re.sub(r"\|\s*$", "", lines[i][1:]).split("|")])
                i += 1
            t_html = table(rows)
            if small_next:
                t_html = t_html.replace("<table ", '<table style="font-size: 9pt" ', 1)
                small_next = False
            out.append(t_html)
            if open_keep:
                # a note directly after the table stays in the same block
                j = i
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and lines[j].startswith("*Note.*"):
                    out.append('<p class="note">%s</p>' % inline(lines[j]))
                    i = j + 1
                out.append("</div>")
                open_keep = False
            continue
        m = re.match(r"^(\d+)\.\s+(.*)$", line)
        if m and not in_refs:
            items = []
            while i < len(lines):
                m2 = re.match(r"^(\d+)\.\s+(.*)$", lines[i])
                if not m2:
                    break
                items.append("<li>%s</li>" % inline(m2.group(2)))
                i += 1
            out.append("<ol>%s</ol>" % "".join(items))
            continue
        i += 1
        if after_title:
            parts = [line]
            while i < len(lines) and lines[i].strip() and not lines[i].startswith("#"):
                parts.append(lines[i])
                i += 1
            out.extend('<p class="author">%s</p>' % inline(p) for p in parts)
            after_title = False
            continue
        if in_refs:
            out.append('<p class="ref">%s</p>' % inline(line))
        elif re.match(r"^\*\*Table \d+\.\*\*", line):
            out.append('<p class="caption">%s</p>' % inline(line))
        elif line.startswith("*Note.*"):
            out.append('<p class="note">%s</p>' % inline(line))
        else:
            out.append("<p>%s</p>" % inline(line))
    return ('<!doctype html>\n<html lang="en-GB"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head>\n<body>\n%s\n</body></html>\n'
            % (html.escape(title.split(":")[0]), CSS, "\n".join(out)))


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as fh:
        page = convert(fh.read(), os.path.dirname(os.path.abspath(src)))
    with open(dst, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page)
    print("written", dst, len(page), "chars")
