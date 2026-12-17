// Convert the paper's Markdown draft to a Word file. Usage: node md2docx.js <in.md> <out.docx>
// Handles: # title, ## and ### headings, paragraphs, **bold**, *italic*, pipe tables, numbered lists, the reference list.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell, WidthType,
  BorderStyle, Footer, PageNumber, LevelFormat, ImageRun,
} = require("docx");

const [, , inPath, outPath] = process.argv;
const md = fs.readFileSync(inPath, "utf8").replace(/\r\n/g, "\n");
const FONT = "Times New Roman";
const SIZE = 24; // 12 pt
const CONTENT_W = 9026; // A4 with 1 inch margins, in DXA

function runs(text, base = {}) {
  // split on `code`, **bold** and *italic*
  const out = [];
  const re = /(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), font: FONT, size: SIZE, ...base }));
    const tok = m[0];
    if (tok.startsWith("`")) {
      // paper-E: a file name or hash, in a fixed-width face a little smaller than the text around it
      const sz = Math.max(14, Math.round(((base.size || SIZE) * 0.84) / 2) * 2);
      out.push(new TextRun({ text: tok.slice(1, -1), ...base, font: "Consolas", size: sz }));
    }
    else if (tok.startsWith("**")) out.push(new TextRun({ text: tok.slice(2, -2), bold: true, font: FONT, size: SIZE, ...base }));
    else out.push(new TextRun({ text: tok.slice(1, -1), italics: true, font: FONT, size: SIZE, ...base }));
    last = m.index + tok.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), font: FONT, size: SIZE, ...base }));
  return out;
}

const lines = md.split("\n");
const children = [];
let i = 0, inRefs = false, inAppendix = false, firstBlockAfterTitle = 0;
const thin = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
const none = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };

function table(rows) {
  const ncol = rows[0].length;
  // first column wider for text tables
  let widths;
  const isSearch = ncol === 3 && /^String$/i.test(rows[0][1]);
  const isExpl = ncol === 3 && /^Explanation$/i.test(rows[0][0]);
  const isSteps = ncol === 3 && /^Step$/i.test(rows[0][0]);
  const isOcc = ncol === 4 && /^Official$/i.test(rows[0][0]);
  // revision 1: the procedure (5 columns), the gradings (5 columns) and the measures of growth (4 columns)
  const isProc = ncol === 5 && /^Step$/i.test(rows[0][0]);
  // paper-E: the comparisons read in Arabic (No., Event, Use, ...) and those found by a word search (six columns)
  const isCmp = ncol === 5 && /^No\.$/i.test(rows[0][0]) && /^Use$/i.test(rows[0][2]);
  const isRecall = ncol === 6 && /^No\.$/i.test(rows[0][0]);
  const isGrad = ncol === 5 && /^No\.$/i.test(rows[0][0]) && !isCmp;
  const isGrow = ncol === 4 && /^Sense of growth$/i.test(rows[0][0]);
  // paper-F: the cases found outside the selection (seven columns of text, Table S13b)
  const isFound = ncol === 7 && /^Case$/i.test(rows[0][0]);
  // paper-G: the doubtful matters of Umar's wider net (seven columns of text, Table S13f) and the wider net
  // read whole (a long first column and four counts, Table S13e)
  const isDoubt = ncol === 7 && /^Matter$/i.test(rows[0][0]);
  const isNet = ncol === 5 && /^Events of the wider net$/i.test(rows[0][0]);
  const isLeft = isProc || isGrad || isGrow || isCmp || isRecall || isFound || isDoubt;
  // paper-C: evidence at a glance (Layer), answers by situation (Situation...), results in two layers (Result)
  const isLayer = ncol === 6 && /^Layer$/i.test(rows[0][0]);
  const isSit = ncol === 5 && /^Situation/i.test(rows[0][0]);
  const isRes = ncol === 4 && /^Result$/i.test(rows[0][0]);
  // paper-D: the cases with no complainant named (Case, Caliph, Official, How, Words)
  const isCase = ncol === 5 && /^Case$/i.test(rows[0][0]);
  if (isCase) widths = [812, 812, 2166, 2166, 3070];
  else if (isFound) widths = [722, 812, 1354, 1895, 1354, 903, 1986];
  else if (isDoubt) widths = [722, 1354, 1805, 1534, 1173, 903, 1535];
  else if (isNet) widths = [3972, 1264, 1264, 1263, 1263];
  else if (isCmp) widths = [451, 2888, 903, 722, 4062];
  else if (ncol === 4 && /^Document$/i.test(rows[0][0])) widths = [3250, 2347, 1715, 1714];
  else if (isRecall) widths = [451, 3069, 1173, 1986, 632, 1715];
  else if (isLayer) widths = [1354, 2437, 1083, 722, 722, 2708];
  else if (isSit) widths = [3250, 1444, 1444, 1986, 902];
  else if (isRes) widths = [1444, 2618, 2798, 2166];
  else if (isProc) widths = [1080, 1620, 3436, 1170, 1720];
  else if (isGrad) widths = [450, 2080, 1720, 2796, 1980];
  else if (isGrow) widths = [1720, 1720, 3786, 1800];
  else if (isSearch) widths = [700, 7526, 800];
  else if (isExpl || (ncol === 3 && /^Lens$/i.test(rows[0][0]))) widths = [1500, 3900, 3626];
  else if (isSteps) widths = [5800, 1613, 1613];
  else if (isOcc) widths = [2700, 4826, 850, 650];
  else if (ncol === 2) widths = [6318, 2708];
  else if (ncol === 3) widths = [3700, 2726, 2600];
  else { const first = Math.round(CONTENT_W * (ncol > 6 ? 0.2 : 0.34)); const rest = Math.floor((CONTENT_W - first) / (ncol - 1)); widths = [CONTENT_W - rest * (ncol - 1), ...Array(ncol - 1).fill(rest)]; }
  return new Table({
    width: { size: CONTENT_W, type: WidthType.DXA },
    columnWidths: widths,
    rows: rows.map((cells, r) => new TableRow({
      tableHeader: r === 0, cantSplit: true,
      children: cells.map((c, k) => new TableCell({
        width: { size: widths[k], type: WidthType.DXA },
        margins: { top: 50, bottom: 50, left: 80, right: 80 },
        borders: { top: r === 0 ? thin : none, bottom: (r === 0 || r === rows.length - 1) ? thin : none, left: none, right: none },
        children: [new Paragraph({ spacing: { before: 0, after: 0 }, keepNext: rows.length <= 13 && rows.flat().join('').length <= 1800 && r < rows.length - 1, alignment: (isLeft || k === 0 || (ncol === 3 && !(isSteps && k > 0)) || (isOcc && k === 1)) ? AlignmentType.LEFT : AlignmentType.CENTER,
          children: runs(c, { size: isSearch ? 17 : (isLeft ? 18 : (isOcc ? 19 : 20)), bold: r === 0 }) })],
      })),
    })),
  });
}

while (i < lines.length) {
  const line = lines[i];
  if (line.trim() === "<!-- keep -->") { i++; continue; }
  if (!line.trim()) { i++; continue; }
  if (line.startsWith("# ")) {
    children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 200 }, children: [new TextRun({ text: line.slice(2), bold: true, font: FONT, size: 30 })] }));
    firstBlockAfterTitle = 2; i++; continue;
  }
  if (line.startsWith("## ")) {
    inRefs = /^## References/.test(line);
    if (/^## Appendix/.test(line)) inAppendix = true;
    // revision 2: an appendix carried in the paper starts on a new page
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: /^## Appendix/.test(line), children: [new TextRun({ text: line.slice(3), bold: true, font: FONT, size: 26 })] }));
    i++; continue;
  }
  if (line.startsWith("### ")) {
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: line.slice(4), bold: true, italics: true, font: FONT, size: SIZE })] }));
    i++; continue;
  }
  // APA caption: "**Figure 1**" or "**Table 1**" on its own line, then the title in italics on the next line
  if (/^\*\*(Figure|Table) [A-Z]?\d+[a-z]?\*\*\s*$/.test(line)) {
    children.push(new Paragraph({ alignment: AlignmentType.LEFT, spacing: { before: 200, after: 20 }, keepNext: true,
      children: [new TextRun({ text: line.trim().replace(/\*/g, ""), bold: true, font: FONT, size: SIZE })] }));
    i++;
    if (i < lines.length && /^\*[^*].*\*\s*$/.test(lines[i])) {
      children.push(new Paragraph({ alignment: AlignmentType.LEFT, spacing: { before: 0, after: 100 }, keepNext: true,
        children: runs(lines[i].trim().slice(1, -1), { italics: true }) }));
      i++;
    }
    continue;
  }
  // figure: ![alt text](path/to/fig.svg) ; the PNG of the same name is placed in the Word file
  const img = line.match(/^!\[(.*?)\]\((.*?)\)\s*$/);
  if (img) {
    const p = path.resolve(path.dirname(inPath), img[2]).replace(/\.svg$/i, ".png");
    const data = fs.readFileSync(p);
    const pw = data.readUInt32BE(16), ph = data.readUInt32BE(20);
    const width = 602, height = Math.round(602 * ph / pw);
    children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 80 }, keepNext: true,
      children: [new ImageRun({ type: "png", data, transformation: { width, height },
        altText: { title: path.basename(p), description: img[1], name: path.basename(p) } })] }));
    i++; continue;
  }
  if (line.startsWith("|")) {
    const rows = [];
    while (i < lines.length && lines[i].startsWith("|")) {
      if (!/^\|\s*-{3}/.test(lines[i])) rows.push(lines[i].replace(/^\|/, "").replace(/\|\s*$/, "").split("|").map(s => s.trim()));
      i++;
    }
    children.push(table(rows));
    children.push(new Paragraph({ spacing: { before: 0, after: 120 }, children: [] }));
    continue;
  }
  const num = line.match(/^(\d+)\.\s+(.*)$/);
  if (num && !inRefs) {
    children.push(new Paragraph({ numbering: { reference: "lessons", level: 0 }, spacing: { before: 0, after: 80 }, alignment: AlignmentType.JUSTIFIED, children: runs(num[2]) }));
    i++; continue;
  }
  // paragraph (may be followed by a second line, e.g. the affiliation)
  let text = line; i++;
  if (firstBlockAfterTitle > 0) {
    // author line and affiliation, centred
    const parts = [text]; while (i < lines.length && lines[i].trim() && !lines[i].startsWith("#")) { parts.push(lines[i]); i++; }
    parts.forEach(p => children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 60 }, children: runs(p) })));
    firstBlockAfterTitle = 0; continue;
  }
  if (inRefs) {
    children.push(new Paragraph({ indent: { left: 720, hanging: 720 }, spacing: { before: 0, after: 60 }, children: runs(text, { size: 20 }) }));
    continue;
  }
  const isCaption = /^\*\*Table \d+\.\*\*/.test(text);
  const isNote = /^\*Note\.\*/.test(text);
  children.push(new Paragraph({
    alignment: (isCaption || isNote) ? AlignmentType.LEFT : AlignmentType.JUSTIFIED,
    spacing: { before: isCaption ? 160 : 0, after: isCaption ? 80 : 140 }, keepNext: isCaption,
    children: runs(text, isNote ? { size: 20 } : {}),
  }));
}

const doc = new Document({
  creator: "Authors",
  // the document's title property is the first heading of the Markdown (it was a fixed early title until 16 Dec 2026)
  title: ((lines.find(l => l.startsWith("# ")) || "# ").slice(2).replace(/[*_`]/g, "").trim()) || "Untitled",
  styles: {
    default: {
      document: { run: { font: FONT, size: SIZE } },
      heading1: { run: { font: FONT, size: 26, bold: true }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true } },
      heading2: { run: { font: FONT, size: SIZE, bold: true, italics: true }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true } },
    },
  },
  numbering: { config: [{ reference: "lessons", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 }, pageNumbers: { start: 1 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 20 })] })] }) },
    children,
  }],
});
Packer.toBuffer(doc).then(buf => { fs.writeFileSync(outPath, buf); console.log("written", outPath, buf.length, "bytes;", children.length, "blocks"); });
