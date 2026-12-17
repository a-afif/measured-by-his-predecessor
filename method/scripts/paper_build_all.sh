#!/usr/bin/env bash
# Build Word and PDF for one or more drafts (a paper and its supplement) from their Markdown.
# Usage: bash method/scripts/paper_build_all.sh <project root> <scratchpad> <name> [<name> ...]
#   e.g. bash method/scripts/paper_build_all.sh . <scratchpad> paper-F paper-F-supplement
# Each <name> is a file drafts/<name>.md; drafts/<name>.pdf and drafts/<name>.docx are written.
# The scratchpad must hold docxbuild/node_modules with the npm package docx (npm install docx there first).
# The same steps as paperE_build_all.sh, with the names given as arguments.
set -e
ROOT="$1"
SCR="$2"
shift 2
cd "$ROOT"
mkdir -p "$SCR/build" "$SCR/pages"
CHROME="C:/Program Files/Google/Chrome/Application/chrome.exe"
WINSCR=$(cygpath -w "$SCR")
MIXSCR=$(cygpath -m "$SCR")
export NODE_PATH="$WINSCR\\docxbuild\\node_modules"
for name in "$@"; do
  python -I -X utf8 method/scripts/md2html.py "drafts/$name.md" "$SCR/build/$name.html"
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer "--user-data-dir=$WINSCR\\chrome-profile" "--print-to-pdf=$WINSCR\\build\\$name.pdf" "file:///$MIXSCR/build/$name.html" >/dev/null 2>&1
  cp "$SCR/build/$name.pdf" "drafts/$name.pdf"
  node method/scripts/md2docx.js "drafts/$name.md" "drafts/$name.docx"
  ls -la "drafts/$name.md" "drafts/$name.pdf" "drafts/$name.docx"
done
