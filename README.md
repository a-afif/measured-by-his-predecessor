# Measured by His Predecessor: data, method and code

This repository holds the data, the method documents and the code behind the article

> Abdulrahman Mohsen Afif and Abdulrahim Mohsen Afif, *Measured by His Predecessor: Leading, Succession and
> Reputation under Umar ibn al-Khattab and Uthman ibn Affan* (manuscript, Islamic University of Madinah, 2026).

The article compares how the early Arabic tradition tells the leading of two Rightly Guided Caliphs, Umar ibn
al-Khattab and Uthman ibn Affan, may God be pleased with them. It keeps what the tradition tells apart from what is
established by reports graded sound. This repository is for a reader who wants to check a number, read the passage
behind a claim, or use the data for other work. Its release v1.0.0, the version that matches the article, is
archived at Zenodo: https://doi.org/10.5281/zenodo.25331239.

## What is here

| Folder or file | What it holds |
| --- | --- |
| `evidence/evidence-table.csv` | **The census.** 9,648 reports on the two reigns, one line a report: the work, the place in it, the transmitter, a short Arabic passage, a paraphrase and the codes. |
| `evidence/events.csv`, `evidence/officials.csv` | The reports grouped into 3,188 events, and 483 tenures of officials. |
| `analysis/focal/` | **The readings in Arabic.** The passages given to each reader (`in/`), what the readers returned (`out/`, `out2/`), the run reports and logs of the reading of the exchanges (`runR/`), its joining into cases (`join/`) and the test with the two names masked (`maskR/`). `response-selection.csv` lists the 555 events of that reading. |
| `evidence/sound-leading.csv`, `evidence/sound-occasions.csv`, `evidence/sound/` | **The established layer.** The reading of two modern collections of sound reports: 1,485 reports, joined into 515 occasions. For each report there is a short quotation and the sentences of its footnote that grade it. |
| `evidence/author-sample/`, `evidence/author-apart/` | The two authors' own coding of 145 cases: the blank sheets, the filled sheets, the keys and the agreement tables. |
| `evidence/author-oversight/` | The two authors' own reading of the 59 matters of oversight: the blank sheets, the filled sheets, the key and the agreement tables. |
| `method/` | The coding manual, the reading sheets and the rules. A `.frozen` file beside a rule holds the SHA-256 of the rule as it was fixed, before the work it governs. `search-log.md` and `search-results.csv` record the literature search; `search-strings-scopus-wos.md` gives the same strings for Scopus and Web of Science, which were not searched. |
| `method/scripts/` | The Python code that selected, joined, counted and tested the data and drew the figures. |
| `analysis/` | The result tables (see the next section), the decision files, and the logs of every text quoted: `sunni-anchors.md` for hadith, histories and gradings, `reading/` and `theory-notes.md` for modern works. |
| `analysis/paperH/` | The checks of the article's last version: `number-check.md` checks every number in the article against the data and result files; `quote-check.md` checks every quotation against the logs of the texts read. |
| `sources/INDEX.md` | The register of the works used, each with its full reference. |
| `sources/corpus-openiti/README.md` | The versions of the Arabic texts the census was drawn from, and which of them have page marks that match the printed edition. |
| `PUBLIC-FILES.csv` | Every file here with its size and SHA-256. |
| `REDACTIONS.md` | The three files that differ from the project's own copies by one thing left out, with both hashes of each. |

## Where each result of the article comes from

| In the article | Result table | Built by |
| --- | --- | --- |
| The two records; shares of consulting, appointing and granting; objections; comparisons with an earlier caliph (4.1, 4.2, 4.6) | `analysis/leading-counts.md` | `leading_tables.py evidence analysis` |
| Answers to people, by situation (4.3, Table 2) | `analysis/response-counts.md`, `analysis/paperC/stats.md` | `response_tables.py .` and `paperC_stats.py .` |
| The cases on neither side (4.3) | `analysis/paperD/neither-side.md`, `evidence/author-apart/agreement.md` | `score_author_apart.py` |
| Officials: cases with no complainant named (4.4) | `analysis/unasked/results.md`, `units-results.md`, `recall-umar-results.md` | `paperE_oversight_units.py .` and `oversight_recall_umar.py .` |
| The same cases as the two authors read them (4.4) | `evidence/author-oversight/agreement.md` | `score_author_oversight.py` |
| Objections counted by distinct act (4.5) | `analysis/distinct-acts/results.md` | `distinct_acts.py .` |
| Umar as the measure (4.6) | `analysis/thesis-b-tests/results.md`, `test1-precedent.csv`, `comparison-recall.csv` | decision files, read in Arabic |
| Two kinds of record (4.8, Figure 2) | `analysis/thesis-b-tests/results.md`, `analysis/paperC/figure2-boundary.md` | `thesis_b_test2.py` (needs the Arabic corpus) |
| Whether reverence shaped the record (4.9) | `analysis/reception/results.md` | the files of `analysis/reception/` |
| What is established (4.10) | `evidence/sound/counts-occasions.md` | `join_sound_occasions.py .` |
| The masking test (3.3) | `analysis/focal/maskR/masking-results.md` | `score_masking.py .` |
| Agreement with the authors' coding (3.3) | `evidence/author-sample/agreement.md` | `score_author_sample.py` |

The supplement of the article names the files behind its tables.

## Running the code

The scripts need Python 3.11 and, for the counts, nothing outside its standard library. Reading the authors' sheets
needs `openpyxl`. Run from the top folder of the repository, for example:

```
python -I -X utf8 method/scripts/leading_tables.py evidence analysis
python -I -X utf8 method/scripts/response_tables.py .
python -I -X utf8 method/scripts/oversight_recall_umar.py .
```

Each script says at its head what it reads and what it writes. A script that builds a table writes it again in
place; `PUBLIC-FILES.csv` holds the SHA-256 of the table as published, so a change shows.

On 17 December 2026 the twelve scripts that build the tables named above from the files here were run in a fresh
copy of this repository. Each wrote its table again byte for byte as published, and the four test suites passed
(`test_response.py`, `test_sound_tier.py`, `test_masking.py`, `test_dating_pass.py`). Where the article's Markdown is
present in a folder `drafts/`, `check_paperH_numbers.py` and `check_paperH_quotes.py` check its numbers and
quotations against the files here; their reports are in `analysis/paperH/`.

Four things cannot be run from this repository alone, because their inputs are not here: the scripts that search
the Arabic corpus (it must be fetched from OpenITI first), the scripts that read the pages of printed works, the
scripts that match a report against the wording of the Six Books (they read a database of those books), and the
readings themselves, which were made by language models.

## What is not here, and why

- **The article and its supplement.** The article is a manuscript; the files that hold its text in pieces and the
  scripts that built earlier drafts are left out with it.
- **The printed works**, their scans and the machine-read text of them: they are under copyright.
  `sources/INDEX.md` gives the reference of each.
- **The page images** of the two collections of sound reports, and the pages of a modern edition of al-Tabari as
  they were read: under copyright. The quotations and the gradings taken from them are here.
- **The abstracts** of the published works kept in the literature search: they are their publishers' text.
  `method/search-results.csv` lists every work found, with its identifier.
- **The Arabic corpus itself.** It is public at its own home (Open Islamicate Texts Initiative, 2019,
  <https://doi.org/10.5281/zenodo.3082463>). The Arabic passage of every census report is in the census.
- **The notes of the working conversation** (the record of each revision, plans, memos written for the authors'
  decisions), and files that name other people.
- **Two remarks and an address.** Two files are published with one remark each left out, and one with a third
  person's e-mail address left out. `REDACTIONS.md` says which, and gives the hash of each file before and after.

## Reading the data with care

- **Two layers.** A count from the census says what the tradition tells: it describes narrators and books. It does
  not say what happened. What is established rests on reports graded sound by the scholars named in the article.
- **The paraphrases are a first automated coding.** Checks found about one in twenty wrong in a way that matters
  (`evidence/check-results.md`). Read the Arabic before citing a report. The column `checked_by` of the census says
  "unchecked" on every line because the checks are recorded in other files.
- **Page marks.** The census gives the place of a report as the corpus marks it. Those marks match the printed
  edition for some works and not for others (`sources/corpus-openiti/README.md`). The article cites a page only where
  it was read in the edition named.
- **What was fixed in advance and what was not.** Each rule says when it was written. A rule or a count made after
  results had been seen says so, and the article reports such results as exploratory.
- **The working files are dated.** A file says what was known and decided on its date. Where a later file corrects
  an earlier one, the later one says so, and the article follows the later one.

## How the readings were made

The automated readings were made by large language models working on frozen coding sheets. The article's section
"Software and AI tools" names the models and the other tools used. The run logs (`analysis/focal/run-log-R.csv`,
`analysis/focal/run-log-J.csv`, `evidence/sound/run-log.csv`) give the model, the date and the size of each run.

Where a working file says "the user", it means the first author. The first coding of the census and its checks were
automated (`method/coding-manual.md`, `evidence/check-results.md`). The two authors afterwards coded 145 cases and
read 59 matters of oversight themselves, on sheets of their own (`evidence/author-sample/`, `evidence/author-apart/`,
`evidence/author-oversight/`), read the data and the Arabic texts, and take responsibility for the content.

The logs of the texts read (`analysis/sunni-anchors.md` and others) say where each page was read, with a link. The
pages were read in scans of the printed books where the authors held them, and otherwise in the digital texts of two
online libraries of Arabic books, al-Maktabah al-Shamilah (shamela.ws) and Turath (turath.io), which give each text
with the volume and page numbers of a named printed edition. A log that says "read via Shamela" or "read via turath"
means that. Hadith of the Six Books are cited by their standard numbers, and a grading is cited to its grader.

## Licence

Code: the MIT License. Data and documents: CC BY-NC-SA 4.0, because the census carries Arabic text from the OpenITI
corpus, which is under that licence. Material of others stays under its own terms. See `LICENSE.md`.

## How to cite

Cite the article, and this data set as `CITATION.cff` sets out. The data set is archived at Zenodo:
https://doi.org/10.5281/zenodo.25331238 for all versions; the version that matches the article is v1.0.0,
https://doi.org/10.5281/zenodo.25331239.

## Questions and corrections

Please open an issue in this repository.
