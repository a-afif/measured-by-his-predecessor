# Reading the two collections of sound reports for acts of leading (module S)

Version 1.0, frozen 29 Nov 2026 after the pilot. Nothing below is changed from here on. What the pilot changed is listed at the end.

## What this job is

Two books by one compiler gather the reports he holds to be sound about two caliphs: Umar ibn al-Khattab and Uthman ibn Affan (may God be pleased with them). You are given some pages of one book as images. For every numbered report that begins on those pages you write one line saying whether the report shows the caliph **leading**, what kind of act it is, and what the footnote says about where the report is found and how it is graded.

You record what the page says. You do not judge the two men, you do not judge the grading, and you add nothing from memory.

## What you are given

A batch file (JSON): the book (`umar` or `uthman`), the batch name, a list of parts and a list of pages. Each page has its PDF page number, its printed page number, the part it belongs to and one image of its printed area. Most pages are the batch's **own pages**. A page marked `"tail": true` is not an own page: it is the next page of the book after a run of own pages, given only so that you can finish the last report of that run. The pages of a batch need not follow one another in the book; where there is a break, the page before it has a tail page.

- Read every image of the batch with the Read tool. **Ask for all of them in one message** (many Read calls at once), then work from what you see.
- The body of a report is in larger print. The footnotes, in smaller print under a rule, say where the report is found and how it is graded. In the book on Uthman each footnote carries the number of its report. In the book on Umar the footnotes are numbered (1), (2), (3) afresh on every page, and the mark in the body tells you which belongs to which report.
- A footnote that is not finished at the foot of a page ends with `=` and goes on at the foot of the next page. Read it to its end.
- **Log a report only if it begins on one of the batch's own pages. Never log a report that begins on a tail page.** A report that began before the first page of a run is not yours.
- Some pages are blank or carry only a title. They need no line.
- Do not open any other file of the project, and do not look for another reader's output.

## What you write

One JSON object per line (JSONL), UTF-8. One line for **every** numbered report that begins on the batch's own pages, in the order of the book.

The batch file gives each part of the batch an output name. Write the lines of each part to its own file, in the folder you are told: **one Write call for each part, each in a message of its own**, part 1 first. A report belongs to the part of the page on which it begins.

- Where a chapter opens with items in a numbering of their own (1, 2, 3 ...) beside the book's running numbers, write `report_no` as the printed page, a dot and the number: `277.1`.
- A passage with no number is logged only if it reports an act of the caliph and names its source; give it the number of the report before it followed by `+`. The compiler's own headings and comments are not logged.

### A report that is an act of leading: the full line

| Field | What to write |
|---|---|
| `batch` | the batch name |
| `volume` | `umar` or `uthman` (the book) |
| `pdf_page` | the PDF page on which the report begins (a number, from the batch file) |
| `printed_page` | the printed page number (a number, from the batch file; check it against the number printed on the page) |
| `report_no` | the report's number as printed, in Western digits, as a string |
| `caliph` | `Umar` or `Uthman`: the caliph whose act the report shows. Usually the caliph of the book; a report about the other one, wherever it stands, takes his name |
| `while_caliph` | `yes` if what is reported happened while he was caliph; `no` if before (in the Prophet's lifetime, or under an earlier caliph); `unclear` where nothing shows it, as with a saying that carries no occasion |
| `act` | one value from list A |
| `person_kind` | only when `act` is `responding to a person`: one value from list B. Otherwise `""` |
| `matter` | only when `act` is `responding to a person`: one value from list C. Otherwise `""` |
| `response` | only when `act` is `responding to a person`: one value from list D. Otherwise `""` |
| `objection_recorded` | `yes` if the report shows anyone, a Companion or not, objecting to, advising against or differing from something the caliph did or decided, whether or not it reaches him; otherwise `no` |
| `objector` | who objects, advises against or differs (names as on the page, in English letters), followed by `(Companion)` or `(not stated to be a Companion)`; `""` if none |
| `summary` | one plain English sentence, two at most, 35 words at most: who does what to whom, and why if the report says why. Name advisers and officials |
| `quote_arabic` | up to 30 words copied from the body of the report, exactly as printed, without the vowel marks: the words that show the act |
| `source_named` | copy from the footnote where the report is found, as printed, up to the first three sources (for example `رواه مسلم (817)، وأحمد في المسند (232)`); keep words such as `واللفظ له`. `""` if the page gives none |
| `grading_text` | copy from the footnote every sentence that gives a verdict on the report or its chain, as printed, **with the words that say who is judging** (for example `وصححه د. عبد السلام في دراسة نقدية (650)`, or `قلت: رجاله ثقات سوى منصور بن أبي الأسود صدوق، فالأثر حسن`, or a bare `«صحيح»`). Several verdicts are separated by ` \| `. What is said of single narrators need not be copied unless the verdict sentence itself contains it. If the footnote gives no verdict, write `none` |
| `occasion_key` | a short key for the happening, lower-case English words joined by hyphens (letters a to z, digits and hyphens only), so that two reports of one happening can be joined later (for example `umar-letter-kufa-wronged-by-commander`) |
| `cautions` | `""`, or what a user of this line must know, in 25 words at most: a word you could not read, a footnote whose quoted chain does not fit the report, a doubt about the act. Begin with these tags where they apply: `also: <act>` if the report clearly shows a second act of list A; `fixed penalty` if the response is a penalty the law fixes (for example for wine); `comparison` if the report sets the two caliphs, or a caliph and the one before him, side by side |

Values of the lists are written exactly as they stand below, with their article (`a petitioner`, not `petitioner`).

### A report that is not an act of leading: the short line

Write only `batch`, `volume`, `pdf_page`, `printed_page`, `report_no`, `caliph` (the caliph of the book), `act` (`not an act of leading`) and a `summary` of at most 15 words. Leave the other fields out.

Two kinds of such report get the full line, so that they are not lost:

- a `comparison` (see `cautions`): fill `quote_arabic`, `source_named`, `grading_text` and `cautions`;
- an **objection made away from the caliph**: people object to a measure of his or to one of his officials, and nothing in the report reaches him. Set `objection_recorded` to `yes`, name the `objector`, and fill `quote_arabic`, `source_named` and `grading_text`.

In both cases the remaining fields are `""` and `while_caliph` is filled.

## List A: the act

An act of leading is something the caliph does or says **as the one in charge of the people's affairs**. Read the act from the report itself, not from the compiler's heading or the sentence that introduces it. A narrator's description of what the caliph used to do counts as the act it describes. An act named only in passing, as the setting of what other people say or do ("Uthman had sent Sa'id over Kufa, and the people of Kufa went out ..."), does not make the report an act of leading. Choose one:

1. `responding to a person`: a particular person or group, named or described, puts something to the caliph (an objection, a criticism, a complaint about an official, a piece of advice, a request), or errs and the matter is brought before him. The report gives their words or their act, and says what the caliph did or said in answer, or gives no answer. **The matter must reach the caliph in the report:** it is said to him, written or sent to him, done before him, or reported to him. It stays this act even when his answer is a grant, an appointment or a ruling.
2. `consulting`: he asks others what should be done in a public matter, or is given advice on one that he asked for or takes up, and the report shows the exchange.
3. `appointing or removing`: he appoints, keeps, checks, calls back or removes a particular office-holder, or the report states his practice in doing so (for example asking a delegation how their governor behaves). Asking about an official's conduct belongs here, not under consulting.
4. `giving or withholding`: he grants, shares out or refuses wealth, land or stipends, or states the rule by which they are shared.
5. `deciding a public measure`: he lays down something for the community as a whole that is not the sharing of wealth (an arrangement, a building, a text, a practice), or the report shows him holding to it, or how it was received.
6. `instructing`: he tells officials, commanders or the people what to do, in a letter, an order or an address.
7. `seeing to the people himself`: with no one asking and no order given, he goes among the people, asks after their condition (their news, their prices, their needs), or does a service with his own hands.
8. `a saying about leading`: he says what rule, office or the care of the people requires, without doing any of the above.
9. `not an act of leading`: everything else. A legal opinion on worship or on private matters, a report of his virtue, his piety, his family, his words in the Prophet's lifetime, a report about someone else, a report of what others said of him or did against him away from him.

Rules for choosing:

- **If two apply, take the one that comes first in this list** and put `also: <the other>` at the start of `cautions`.
- A ruling on worship or private law is `not an act of leading` unless it is a measure for the community as a whole (a further call to the Friday prayer; gathering the night prayer behind one reciter), an order to an official, or his answer to someone who objects to it.
- The act must be the caliph's own. If the book's caliph is only an adviser or a witness under another caliph, the `caliph` is the one ruling, and `act` is read from what that ruler does.
- When in doubt between an act and `not an act of leading`, choose the act and say why in `cautions`.

## Lists B, C and D: only for `responding to a person`

**B, who the person is:** `an official` | `a Companion who objects or advises` | `a critic from the provinces` | `a petitioner` | `other`

**C, what the matter is:** `a measure of the caliph` | `an alleged fault of an official` | `a criticism of the caliph himself` | `a request` | `other`

**D, what the caliph does:** `accepts and changes` | `explains or persuades` | `lets pass or pardons` | `declines` | `rebukes` | `penalises or exiles` | `removes from office` | `no response reported`

- `accepts and changes`: he grants what is asked or gives way to the objection.
- `explains or persuades`: he answers with his reason, whether he then holds to his course or refuses a request.
- `lets pass or pardons`: he hears it and takes no step against the person, or forgives a fault.
- `declines`: he refuses a request or does not act on advice, with no reason given and no rebuke.
- `no response reported`: the matter reaches him and the report gives no answer.

Whose treatment the response describes:

- When the matter is `an alleged fault of an official`, the response is what the caliph does about that official (removes, penalises, rebukes, keeps and so lets pass, defends and so explains).
- When the matter is `a measure of the caliph`, `a criticism of the caliph himself` or `a request`, the response is what he does or says to the one who objects or asks.

Take the response the report itself shows, not what a later narrator says about his character. **If he does two things, take the one that comes later in list D** and name the other in `summary`.

## Manners

Both men are Companions and Rightly Guided Caliphs. Write the summaries plainly and respectfully: say what the report says was done, never that it was wrong or right. Do not use words of blame of your own.

## When you have written the files

Reply with: the number of lines written in each part, how many are acts of leading, every word, name or number in a footnote that you could not read with confidence (with its report), and anything on the pages that the sheet did not foresee. Do not run any check: it is run for you.

## What the pilot changed (28–29 Nov 2026)

The pilot read three batches of ten pages twice under a first draft of this sheet (85 reports), then twenty of those pages once more under a second draft, in the form used for the full reading. On the first draft two readers agreed on whether a report is an act of leading in 98% of reports, on the act in 87%, and on the tier that follows from the copied footnote in all 59 reports that both took as acts. The changes below answer the disagreements and the gaps the readers reported. They were made before the full reading and before any count by caliph was drawn up.

1. Form: one image a page (the printed area, 1,000 pixels wide) instead of two halves; batches written in parts of about ten pages; the reader no longer runs the check; a short line for a report that is not an act of leading; limits of length on `summary` and `cautions`.
2. Tail pages: a report that begins on one is never logged.
3. Report numbers for a chapter's own numbering (`277.1`) and for an unnumbered passage (`439+`).
4. List A: `responding` needs a particular person or group whose matter reaches the caliph in the report, and stays the act whatever the answer is; asking about an official's conduct is `appointing or removing`; a rule for sharing wealth is `giving or withholding`; a described practice counts as the act; the act is read from the report, not from the heading; an act named only in passing does not count.
5. List A: `seeing to the people himself` added, because a reader found no place for the caliph asking the people about their news and prices.
6. List D: `declines` added, because both readers found no place for a plain refusal; what each value means, and whose treatment the response describes, are spelled out.
7. `objection_recorded` covers anyone who objects, whether or not it reaches the caliph; `objector` says whether a Companion; an objection made away from the caliph is kept on a full line even though it is not an act.
8. `while_caliph` is `unclear` for a saying with no occasion.
9. The tag `comparison` in `cautions`.
