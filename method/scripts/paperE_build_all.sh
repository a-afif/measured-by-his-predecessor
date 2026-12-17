#!/usr/bin/env bash
# Build Word and PDF for the paper and its supplement, then render the PDF pages as images.
# Usage: bash method/scripts/paperE_build_all.sh <project root> <scratchpad>
# The scratchpad must hold docxbuild/node_modules with the npm package docx (npm install docx there first).
set -e
ROOT="$1"
SCR="$2"
cd "$ROOT"
mkdir -p "$SCR/paperE" "$SCR/pages"
CHROME="C:/Program Files/Google/Chrome/Application/chrome.exe"
WINSCR=$(cygpath -w "$SCR")
MIXSCR=$(cygpath -m "$SCR")
export NODE_PATH="$WINSCR\\docxbuild\\node_modules"
for name in paper-E paper-E-supplement; do
  python -I -X utf8 method/scripts/md2html.py "drafts/$name.md" "$SCR/paperE/$name.html"
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer "--user-data-dir=$WINSCR\\chrome-profile" "--print-to-pdf=$WINSCR\\paperE\\$name.pdf" "file:///$MIXSCR/paperE/$name.html" >/dev/null 2>&1
  cp "$SCR/paperE/$name.pdf" "drafts/$name.pdf"
  node method/scripts/md2docx.js "drafts/$name.md" "drafts/$name.docx"
done
ls -la drafts/paper-E.* drafts/paper-E-supplement.*
