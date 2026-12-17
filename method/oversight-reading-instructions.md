# Re-reading of the instruments of oversight (module M)

Version 1, 16 Nov 2026. The first coding marked these events with "complaint heard", "removal", "summons to Madinah", "inspection or envoy" or "punishment". Those codes do not say *who* was complained of, removed, summoned, inspected or punished. This re-reading settles, from the Arabic, whether the caliph is dealing with **one of his own officials**, and how.

## What you are given

A file `analysis/focal/in/M<NN>.jsonl`. Each line is one event: its id, the caliph (Umar ibn al-Khattab or Uthman ibn Affan), a label and a first summary in English (both machine-made and sometimes wrong), the first codes, and under `reports` the Arabic text of each report with its row id, source, page and recorded transmitter. **Read the Arabic. The label and summary are a guide to what to look for, not evidence.**

## What to write

One JSON object per event, one per line, in the same order, to `analysis/focal/out/M<NN>.jsonl`, with exactly these fields:

| Field | Value |
| --- | --- |
| `event_id` | as given |
| `concerns_official` | `yes` if the caliph is dealing with a named governor, deputy governor, army commander, tax or alms official, treasurer or judge who holds (or is being relieved of) office under him, in respect of that man's conduct or post; otherwise `no` |
| `official` | his name in plain Latin letters without diacritics, in its usual full form (for example "Sa'd ibn Abi Waqqas", "al-Walid ibn Uqbah", "Abu Musa al-Ash'ari", "Amr ibn al-As", "al-Mughirah ibn Shu'bah", "Ammar ibn Yasir", "Khalid ibn al-Walid", "Sa'id ibn al-As", "Abd Allah ibn Amir", "Abd Allah ibn Sa'd ibn Abi Sarh", "Mu'awiyah ibn Abi Sufyan"); "" when `concerns_official` is `no` |
| `post` | his office and province as the text gives them, or "" |
| `kinship_stated` | the words of the text, in English, if it says the official is a relative of the caliph; otherwise "" |
| `acts` | a list, possibly empty, of the acts the Arabic reports the caliph doing to that official, each one of: `complaint against him heard` (a complaint or accusation about the official reaches the caliph and he attends to it); `inspector or envoy sent` (the caliph sends someone to examine the official or his province, or to ask the people about him); `summoned to answer` (the caliph calls the official to him to answer for something); `removed` (the caliph takes the post from him); `punished` (a legal penalty, a beating, a fine or a public humiliation is carried out on the official by the caliph's order) |
| `removal_ground` | only when `acts` contains `removed`, one of: `complaint or fault alleged`; `he asked to be relieved`; `no fault stated: policy, transfer or another man preferred`; `not stated`. Otherwise "" |
| `complaint_from` | only when `acts` contains `complaint against him heard`, one of: `people of his province`; `another official or a Companion`; `not stated`. Otherwise "" |
| `if_not_official` | only when `concerns_official` is `no`, one of: `legal penalty on a subject` (someone who holds no office is punished); `dealing with a critic or opponent of the caliph` (including exile, beating or confinement of such a person, and the events of the siege); `complaint against the caliph himself`; `envoy or message not about an official` (to rebels, to an enemy, to deliver something, on a campaign); `an appointment or removal with no report about the official's conduct` is NOT this: a bare removal still counts as `concerns_official: yes` with `acts: ["removed"]`; `other`. Otherwise "" |
| `occasion` | when `concerns_official` is `yes`: "<official>: <the matter in three to seven plain words>", for example "Sa'd ibn Abi Waqqas: Kufans complain of his prayer"; "al-Walid ibn Uqbah: wine, flogged"; "Abu Musa al-Ash'ari: removed from Basra for Ibn Amir". The same happening must get the same wording wherever you meet it. Otherwise "" |
| `chain_first_names` | the first two or three names of the chain as the Arabic prints them, in Latin letters ("Sayf from Muhammad and Talhah"; "al-Waqidi"; "no chain"), for the report you quote |
| `key_quote_arabic` | a verbatim Arabic quotation, 6 to 40 words, copied exactly from one report, that shows what you have recorded |
| `key_quote_row` | the row id of the report the quotation is copied from |
| `key_quote_translation` | a faithful English translation of the quotation |
| `machine_summary_ok` | `true` if the first summary is right in every point that matters, else `false` |
| `cautions` | anything a reader should know: reports that disagree, a doubtful reading, or "" |

## Rules

1. Decide from the Arabic only. If the reports of one event disagree, record what the fullest report says and note the disagreement under `cautions`.
2. An official is a man who holds office from the caliph at the time. A Companion or notable without office, a critic, a rebel, a private person, a soldier, a poet, the people of a town as a body, an enemy or the caliph's own family are not officials for this purpose.
3. Record only what the caliph does. If the townspeople expel a governor and the caliph then appoints another, `acts` is `["removed"]` with ground `complaint or fault alleged`, and say in `cautions` that the people acted first.
4. A punishment of an official counts only when the text says it was carried out or ordered by the caliph on a man in office (or just removed from it for the same matter).
5. The quotation must be copied character for character from the text of the row you name: it is checked by script. Do not add vowel marks, do not correct the text, do not join words from different sentences.
6. Do not judge the persons. Report what the text says, including reports that later scholars reject; whether a report is sound is decided elsewhere.
7. When you have written every event, run `python -I method/scripts/validate_oversight.py analysis/focal/in/M<NN>.jsonl analysis/focal/out/M<NN>.jsonl` and correct what it reports until it prints `OK`.
