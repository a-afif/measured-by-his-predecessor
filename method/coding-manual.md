# Coding manual: the source census

Version 1, approved by the user on 15 Nov 2026. It defines what we record from the sources, how, and how it is checked. Anything changed later is logged at the end with a date.

## 1. What we are building

A census of the early reports about how Umar and Uthman led and controlled the state, and four tables derived from it. The census replaces "episodes chosen from the secondary literature", so that the paper's claims, including claims that something is *not* reported, rest on a search of the whole early corpus.

## 2. Which sources, and how they count

| Tier | Sources | Treatment |
| --- | --- | --- |
| **A. Early narrative, read in full** for the two reigns | al-Tabari (13–35 AH), al-Baladhuri (*Ansab*: Umar and Uthman sections; *Futuh*), Ibn Sa'd (Umar, Uthman, and every governor, treasurer, inspector and critic), Ibn Shabba (Umar and Uthman sections), Khalifah (13–35 AH), Ibn Abd al-Hakam, al-Kindi, al-Ya'qubi, Sayf ibn Umar | Every report in range is recorded |
| **B. Early legal and administrative collections, keyword-selected** | Abu Yusuf, Abu Ubayd, Ibn Zanjawayh, Yahya ibn Adam, Abd al-Razzaq, Ibn Abi Shaybah, Waki', al-Jahshiyari | Only reports that name either caliph together with an administrative term |
| **C. Other early histories** | al-Dinawari, Ibn A'tham, al-Mas'udi, pseudo-Ibn Qutaybah | Read for reports absent from Tier A; tendency noted (several are pro-Alid or of doubtful authorship) |
| **D. Later compilers** | Ibn Asakir, Ibn al-Athir, al-Dhahabi, Ibn Kathir, Ibn Abd al-Barr | **Never counted as independent witnesses.** Used for variants, and Ibn Asakir for early material lost elsewhere |
| **E. Outside the tradition** (second stage) | Dated papyri and inscriptions; Sebeos; John of Nikiu | External check on specific points only |

Translations and scans in `sources/primary/` are used to check and to quote, not to count.

## 3. The unit: one report

A **report** is one account with its own chain of transmitters, or one unattributed statement by the compiler. A long narrative under one chain is one report. The same event told by two chains is two reports, linked as parallels.

## 4. Table 1: reports (`evidence/evidence-table.csv`)

The first fourteen columns are those fixed in CLAUDE.md. The rest are added.

| Column | Content | Rule |
| --- | --- | --- |
| id | R00001… | Never reused |
| caliph | Umar / Uthman / both | Whose conduct the report describes |
| domain | 1–6 (may be several) | 1 state governed; 2 leadership style and consultation; 3 appointment; 4 oversight; 5 financial control; 6 dissent |
| event | Short neutral label | Same label for all parallels, e.g. "Removal of al-Walid from Kufa" |
| year_AH | Year, or range, or "undated" | As the source gives it; conflicts go in `notes` |
| source_key | INDEX key or corpus file prefix | |
| volume_page | As printed | Marked `(corpus)` until confirmed in Shamela or the scan, then `(confirmed)` |
| transmitter | The key transmitter | The earliest named collector of the chain: Sayf, al-Waqidi, Abu Mikhnaf, al-Mada'ini, al-Zuhri, Ibn Ishaq, etc.; "none" if the compiler gives no chain |
| quote_or_paraphrase | English paraphrase, 1–3 sentences | Only what the report says |
| contested (y/n) | y if sources disagree on fact or it bears on a disputed matter | Appointments of kin, gifts, treatment of critics, the Fitna are always y |
| opposing_view_source | id of the conflicting report or study | |
| lens | shura / amanah / adl / hisbah-muhasabah / maslahah / none | **Our reading unless the source uses the term**; if it does, add `(in source)` |
| our_inference | What we take from it | Kept separate from the paraphrase; may be empty |
| checked_by | Initials of the human who checked it against the source, or "unchecked" | "read via Shamela" where that applies |
| *chain* | Full chain as written (Arabic) | |
| *arabic_snippet* | 10–25 words copied exactly from the corpus | Must be found verbatim by script at the cited place (section 8) |
| *province* | Madinah / Makkah / Kufa / Basra / Syria / Egypt / Jazirah / Yemen / Bahrain-Oman / Persia-Khurasan / general | |
| *persons* | Named officials and critics | Standard spellings from a fixed list |
| *instrument* | Control or leadership instrument, from the list in section 5 | |
| *parallel_group* | Shared id for versions of the same account | |
| *tendency* | favourable / critical / neutral, towards the caliph | Of the report, not our judgement |
| *grade_hadith* | Grading by al-Ghabban or al-Barzanji where they give one | With reference; else empty |
| *bears_on* | Which explanation(s) in section 6 it bears on, and for or against | May be empty |
| *flag* | topos / Sayf-only / single-source / late-only / chronology conflict | See section 7 |
| *notes* | Anything else | |

## 5. Instruments (controlled list)

Appointment terms and written conditions · consultation before a decision · letter of instruction · letter of query or reprimand · inspection or envoy sent · complaint heard · summons to Madinah · Hajj-season accountability session · wealth recorded or audited · confiscation or sharing of wealth · removal · punishment · rotation · separation of military and fiscal posts · revenue target or remittance · stipend or grant decision · land grant or reserved pasture · public address · handling of a critic (dialogue, restriction, exile, punishment) · none.

## 6. The explanations each report is tested against

| Code | Explanation | Evidence that would support it |
| --- | --- | --- |
| E1 | Scale and complexity | Strain on Umar's own monitoring late in his reign; trouble concentrated in distant, fast-growing provinces; a shift from watching conduct to setting revenue targets |
| E2 | Personal style | The difference appears in every province and from Uthman's first year |
| E3 | Kinship and elite politics | Enforcement differs for kinsmen; opposition follows who was appointed rather than where |
| E4 | Fiscal change | Disputes centre on surplus revenue, stipends and land as conquest income slows |
| E5 | Source bias | The contrast shrinks when Sayf-only, single-source or weakly graded reports are removed |
| E6 | Substitution of control (our idea, to be tested) | Kin or trusted appointees placed where monitoring was hardest |

Coders tag `bears_on`; they do not decide which explanation wins. That is done in the analysis, on the whole table.

## 7. Rules that protect the result

1. **Independence.** Two reports are independent only if their chains do not share a transmitter. A Tier D text repeating al-Tabari adds nothing.
2. **Sensitivity runs.** Every finding is computed three ways: all reports; without Sayf-only reports; reports graded acceptable only.
3. **Topoi.** Caliphs' letters, "he was the first to…" statements and round numbers are recorded but flagged `topos`; a finding may not rest on flagged reports alone.
4. **Silence.** "No report says X" may be written only after the full Tier A–C search for X, with the search terms stated.
5. **Neutral wording.** Paraphrases use the source's own verbs. No evaluative adjectives. Honorifics are left to the paper.
6. **Not planned unless shown.** Do not write that a caliph "intended", "designed" or "monitored" unless the report says so.

## 8. Checking

| Check | How | Coverage |
| --- | --- | --- |
| Quotation exists | A script confirms each `arabic_snippet` occurs at the cited place in the corpus | Every row; a failed row is deleted or redone |
| Coded fields | A second, separate reading re-codes caliph, domain, transmitter, instrument, tendency | 25% random sample; extended to all rows if disagreement exceeds 5% on any field |
| Page numbers | Confirmed in Shamela or the scan | Every row cited in the paper |
| Human audit | Team members compare rows with the Arabic | 250 rows, random within source; error rate reported in the paper |
| Contested matters | Read in full by a team member, with the opposing account | Every row with contested = y that is cited |

## 9. Tables derived from the reports

- **Table 2, province-year panel:** province, year, governor, relation to caliph, posts separated (y/n), complaints, inspections, removals, sources.
- **Table 3, officials:** person, post, province, clan, relation to caliph, early convert (y/n), appointed by, start, end, how he left, sources.
- **Table 4, control events:** one row per use of an instrument, with date, province, caliph, target, outcome, report ids.
- **Table 5, scale indicators:** provinces, garrison towns, distance from Madinah, registered fighters, revenue figures, at about 13, 23, 30 and 35 AH, each with its source and reliability note.

## 10. How the machine work is staged, and what it costs

Measured on the corpus on 15 Nov 2026: the early texts hold about 192,000 paragraphs. al-Tabari for 13–35 AH is 673 printed pages. A keyword filter leaves about 11,800 candidate paragraphs across all early texts.

| Stage | Done by | Size |
| --- | --- | --- |
| Cut the texts into chunks; keyword filter for Tier B | Script, no AI | Whole corpus |
| **Pilot:** extract three chunks (al-Tabari year 30; forty pages of Ibn Shabba; one Tier B batch) | Mid-tier model, 3 runs | Then stop and report rows per chunk, error rate and cost |
| Extraction, Tier A | Mid-tier model | About 45 chunks |
| Extraction, Tier B and C | Small model to screen, mid-tier to extract | About 20–25 chunks |
| Quotation check | Script, no AI | Every row |
| Second reading of coded fields | Mid-tier model | 25% sample |
| Parallels, conflicts, gradings, Tables 2–5, analysis, writing | Top model, main session | – |

Nothing beyond the pilot runs without the team's go-ahead, and the full extraction needs the user's explicit request to run agents in parallel.

## 11. Disclosure

The paper's method section will state that reports were located and first coded with an AI model, name the model, describe the checks above, and report the audit error rate. The census and this manual are published as a supplement.

## Change log

- 15 Nov 2026: draft 1.
- 15 Nov 2026: approved by the user without changes. Pilot started (three chunks). Extraction instructions are in `method/extraction-instructions.md`; scripts in `method/scripts/`.
- 15 Nov 2026, after the pilot (3 chunks, 204 rows; every snippet found verbatim; 19 rows read against the Arabic with no misstatement found; 2 of the 19 had a wrong `instrument`):
  - **Unit.** One row per chain *per event* (section 3 said one row per chain). Rows split from one narrative share `chain_group`, so independent reports can still be counted.
  - **Scope.** A third value, `context`, for reports on the period that describe no act by the caliph.
  - **Years.** `annal_year` (where the compiler placed the report) is now separate from `year_AH` (the event's own date).
  - **`bears_on` and `lens` are no longer coded during extraction.** The pilot's tags were inconsistent between runs. Both are assigned later, centrally, on the in-scope rows.
  - **Instruments.** Added `fiscal or legal ruling`; instruments are restricted to what the caliph did or ordered.
  - **Provinces.** Added `Armenia-Adharbayjan` and `Ifriqiya`.
  - **Tier B chunks** now carry the preceding paragraph as context, because keyword selection cut some reports off from their chains; the keyword filter now ignores Umar ibn Abd al-Aziz, Ibn Umar and similar names.
- 15 Nov 2026, stage 1 complete (74 chunks, 6,261 rows, none rejected by the snippet check):
  - **No human audit.** The user decided that neither he nor the team will check rows by hand. Section 8's "human audit" is replaced by an **open machine audit**: the same 254-row random sample is verified against the Arabic by a top-tier model, following `method/check-instructions.md`. `checked_by` therefore stays `unchecked` (meaning: not checked by a person) unless a person later checks a row. The paper must say plainly that verification was by machine.
  - **Contested rows** are no longer "read in full by a team member"; every contested row that is cited in the paper is re-read against the Arabic by the top model before it is cited.
  - **Futuh al-Buldan** (listed under Tier A) and the Umar part of **Ibn A'tham** were keyword-selected like Tier B, because they are mostly conquest narrative. Negative claims must take this into account.
  - **Ibn Sa'd.** The entries of about sixty officials and critics were chosen by name; very long entries were cut at 60,000 characters.
  - **Ibn Abd al-Hakam.** The section on the settlement plots of Fustat was left out.
- 15–16 Nov 2026, four-period design (approved by the user on 15 Nov 2026):
  - **Annal years that are not dates.** Al-Tabari files each caliph's lineage, description, conduct, sermons and elegies under the year of his death, and Khalifah files his lists of governors there. `method/scripts/assign_periods.py` no longer treats those paragraph ranges as dating a report (88 rows, 68 events). The ranges are listed in that script.
  - **Four periods.** Umar 13–17 and 18–23 AH, Uthman 24–29 and 30–35 AH. An event whose span of years lies at least three quarters in one period is given to it; otherwise it is left out of period counts. Dating tiers: stated in a report; filed in a narrative annal; placed by a quoted cue; none.
  - **Placement by cue.** A chronology card (`method/chronology-card.md`) is built by script from the years the reports themselves give. A mid-tier model read 1,059 undated events in Arabic and placed each, where the text allowed, against the card; 120 annal-dated events were mixed in without their year to measure agreement (`analysis/cue-calibration.md`).
  - **Focal re-readings.** Five further modules were read in Arabic under `method/focal-instructions.md`: consultation (243 events) and paired acts (292) by the mid-tier model; explicit comparisons (138), decisions on expansion (71) and accession (76) by the top-tier model. Every Arabic quotation was checked word for word by `method/scripts/validate_focal.py`. Five batches were read a second time, blind, by the top-tier model (`analysis/focal-agreement.md`).
  - **Selection of events for the modules** is by the fixed rules in `method/scripts/make_focal_batches.py`. The rules over-select; the reader's first field says whether the event belongs.
  - **Classes of adviser** are in `method/persons-lookup.csv`: the six of the council, Banu Hashim, kin of the caliph, and officials (by `evidence/officials.csv`).
  - **Literature search.** Run in OpenAlex with fixed strings (`method/search-log.md`), in place of the Scopus and Web of Science search. Titles and abstracts were screened by the lead AI model.
