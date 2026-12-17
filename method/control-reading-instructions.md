# Re-reading of reported checks on officials (module K)

Version 1, 16 Nov 2026. This re-reading settles one question: when the first coding marked an event as a "letter of query or reprimand", "wealth recorded or audited" or "confiscation or sharing of wealth", what does the Arabic actually report?

## What you are given

A file `analysis/focal/in/K<NN>.jsonl`. Each line is one event: its id, the caliph, a label and a first summary in English (both machine-made and possibly wrong), and under `reports` the Arabic text of each report with its row id, source, page and the transmitter recorded for it. **Read the Arabic. The label and summary are a guide to what to look for, not evidence.**

## What to decide for each event

Write one JSON object per event, one per line, to `analysis/focal/out/K<NN>.jsonl`, with exactly these fields:

| Field | Value |
| --- | --- |
| `event_id` | as given |
| `kind` | one of: `wealth of a named official` (the caliph records, counts, audits, shares, takes or returns the wealth of a named governor, tax official, commander or judge, because of his office); `query or reprimand to a named official` (the caliph questions or rebukes a named official, by letter or face to face, about his conduct in office or his way of life as an official); `general rule for officials` (a standing rule, condition of appointment or instruction addressed to officials in general, with no named case); `not a check on an official` (anything else: booty or land decisions, orders on campaigns or building, dealings with private persons, the caliph's own wealth, and so on) |
| `official` | the official's name in plain Latin letters, or "" |
| `post` | his office and province as the text gives them, or "" |
| `kinship_stated` | the words of the text, in English, if it says the official is a relative of the caliph; otherwise "" |
| `what` | in one sentence, what the caliph is reported to have done |
| `trigger` | one of: `complaint or report from others`; `caliph's own initiative`; `not stated` |
| `outcome` | one of: `wealth taken or shared`; `wealth returned or official cleared`; `official removed`; `official rebuked only`; `no outcome reported`; `not applicable` |
| `chain_first_names` | the first two or three names of the chain as the Arabic prints them, in Latin letters (for example "Sayf from Muhammad and Talhah"; "al-Waqidi"; "no chain") for the report you quote |
| `key_quote_arabic` | a verbatim Arabic quotation, 8 to 40 words, copied exactly from one report, that shows the act you describe |
| `key_quote_row` | the row id of the report the quotation is copied from |
| `key_quote_translation` | a faithful English translation of the quotation |
| `machine_summary_ok` | `true` if the first summary is right in every point that matters, else `false` |
| `cautions` | anything a reader should know: reports that disagree, a doubtful reading, a different person meant, or "" |

## Rules

1. Decide from the Arabic only. If the reports of one event disagree, choose the kind that the fullest report supports and say so under `cautions`.
2. A check on wealth counts only when it is the official's own wealth or gain in office (his property is listed before appointment, counted after it, halved, taken, or he is asked where it came from). The division of booty, the fifth, land tax or conquered land is `not a check on an official`, even when a governor is addressed.
3. A reprimand counts only when a named official is told he has done wrong or is asked to account for his conduct. An order to do something new is not a reprimand.
4. The quotation must be copied character for character from the text of the row you name: it will be checked by script. Do not add vowel marks, do not correct the text, do not join words from different sentences.
5. Do not judge the persons. Report what the text says.
6. Write every event of the input, in the same order. Then run `python -I method/scripts/validate_control.py analysis/focal/in/K<NN>.jsonl analysis/focal/out/K<NN>.jsonl` and correct what it reports until it prints `OK`.
