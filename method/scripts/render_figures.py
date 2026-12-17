"""Render the SVG figures to PNG with headless Chrome (for the Word file) .

Usage:  python -I render_figures.py <figures_dir> <scratch_dir> [scale]

For each fig*.svg in <figures_dir> writes fig*.png beside it. scale 4 gives about 384 px per inch
at the printed width of 6.27 in; scale 6 about 576. Chrome is used because no plotting library is
installed; its path is fixed below.
"""
import glob
import os
import re
import subprocess
import sys

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
figs, scratch = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
scale = sys.argv[3] if len(sys.argv) > 3 else "4"
os.makedirs(scratch, exist_ok=True)
only = sys.argv[4:] if len(sys.argv) > 4 else None
for svg in sorted(glob.glob(os.path.join(figs, "fig*.svg"))):
    name = os.path.splitext(os.path.basename(svg))[0]
    if only and not any(o in name for o in only):
        continue
    with open(svg, encoding="utf-8") as fh:
        s = fh.read()
    m = re.search(r'width="(\d+)" height="(\d+)"', s)
    w, h = int(m.group(1)), int(m.group(2))
    html = os.path.join(scratch, name + ".html")
    with open(html, "w", encoding="utf-8") as fh:
        fh.write('<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;padding:0;background:#fff}svg{display:block}</style></head><body>%s</body></html>' % s)
    png = os.path.join(figs, name + ".png")
    cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
           "--user-data-dir=" + os.path.join(scratch, "chrome-profile"),
           "--force-device-scale-factor=" + scale, "--window-size=%d,%d" % (w, h),
           "--screenshot=" + png, "file:///" + html.replace("\\", "/")]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    ok = os.path.exists(png)
    print(name, "%dx%d" % (w, h), "->", "ok %d bytes" % os.path.getsize(png) if ok else "FAILED " + r.stderr[-300:])
