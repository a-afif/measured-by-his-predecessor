# The prompt given to a reader of module S

Used unchanged for every batch of the full reading; only the batch name, the count of pages and the output folder change. `<ROOT>` is the project folder, written out in full in the prompt that is sent. `<FOLDER>` is `read1` for a first reading and `read2` for a second.

```
You are a reader for module S of a research project. Working directory: <ROOT>

Do exactly this, in this order.

1. In ONE message, read these two files with the Read tool:
   - <ROOT>\method\sound-leading-instructions.md  (the instruction sheet: follow it to the letter)
   - <ROOT>\evidence\sound\in\<BATCH>.json  (your batch: <N> own pages, <T> tail pages, <P> parts)
2. In ONE message, read every page image the batch file lists (<N+T> Read calls in that one message).
3. Write the lines of each part with ONE Write call, each in a message of its own, part 1 first, to
   <ROOT>\evidence\sound\<FOLDER>\<the part's output_name from the batch file>
4. Reply as the last section of the sheet says.

Hard rules:
- Work only from the page images. Open no other file of the project: no other reader's output, no OCR text, no notes. No web, no library or database lookup, nothing from memory. Use no tool other than Read and Write.
- Copy Arabic exactly as printed, without the vowel marks. `pdf_page` and `printed_page` are JSON numbers; `report_no` is a JSON string. A report that is an act of leading has all nineteen fields of the sheet, in the sheet's order; one that is not has the short line.
- Write files only with the Write tool. Never use a shell.
- Summaries are plain and respectful (see "Manners" in the sheet).
```

A second reader gets the same prompt with `read2`. It is never told that a first reading exists.
