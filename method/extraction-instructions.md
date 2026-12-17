# Extraction instructions (given to every extraction run)

Version 2, 15 Nov 2026 (revised after the three-chunk pilot; the changes are listed in the coding manual's change log). These apply the approved coding manual (`method/coding-manual.md`) to one chunk of Arabic text.

## Your task

You are given one chunk file. Each line is one paragraph: `¶<number> [volume/page] text`. A line whose text starts with `##` is a heading. Read the whole chunk and write one JSON object per **report** to the output file, one object per line (JSON Lines, UTF-8, no other text).

A **report** is one account with its own chain of transmitters (isnad), or one unattributed statement by the compiler. Write **one row per chain per event**: if a long narrative under one chain covers two clearly separate events, write two rows and give them the same `chain_group` label. The same event told through two different chains is two rows with the same `event` label. If one paragraph holds two chains, that paragraph may appear in two rows; take each snippet from its own part. Headings are not reports, but use them for context (year, section). A line starting `c¶` is **context only** (the paragraph before a selected one): read it to recover a chain or the start of a report, and cite it in `paras` if the report starts there, but do not write a row for it alone.

The subject of the study: how the caliphs Umar ibn al-Khattab (r. 13–23 AH) and Uthman ibn Affan (r. 23–35 AH) **led** (set direction, consulted, guided and motivated people) and **controlled** (appointed, monitored, corrected and removed governors and officials; controlled money; handled critics and dissent).

## Three kinds of row

**In scope** (`"scope": "in"`): the report bears on leading or controlling under either caliph. Fill every field below.

**Context** (`"scope": "context"`): the report is about the people or events of the two reigns (a critic's words, a governor's own conduct, opinion in a province) but describes **no act, decision or statement by the caliph**. Fill every field, with `instrument` as `["none"]`.

**Out of scope** (`"scope": "out"`): any other report in the chunk (pure battle narrative, obituaries, ritual or legal rulings with no administrative side, reports about other rulers such as Umar ibn Abd al-Aziz, other men named Uthman, Ibn Umar). Fill only: `paras`, `volume_page`, `scope`, `event`, `transmitter`, `arabic_snippet`. This keeps the census complete.

When unsure between "in" and "context", choose "context"; between "context" and "out", choose "context". Say why in `notes`.

## Fields

| Field | Content |
| --- | --- |
| `paras` | List of the ¶ numbers the report covers, e.g. `[9772, 9773]` |
| `volume_page` | From the bracket of the first paragraph, e.g. `"4/271"`; `"?"` if the chunk shows none. If the paragraph starts with a report number (e.g. `1902 -`), add it: `"no. 1902"` |
| `scope` | `"in"`, `"context"` or `"out"` |
| `chain_group` | A short label shared by rows that were split from one narrative under one chain; `""` otherwise |
| `caliph` | `"Umar"`, `"Uthman"` or `"both"`: whose conduct the report describes |
| `domain` | List from 1–6: 1 the state governed (size, provinces, conquests as they change what must be governed); 2 leadership style and consultation; 3 appointment of governors and officials; 4 oversight of governors and officials; 5 financial control; 6 handling of dissent and critics |
| `event` | Short neutral English label, e.g. `"Removal of al-Walid ibn Uqbah from Kufa"` |
| `year_AH` | The year of the **event**, only if the report itself states or clearly implies it (for example "in the second year of Uthman's rule" is 25); `"undated"` otherwise |
| `annal_year` | The year heading under which the compiler placed the report, if the chunk has one; `""` otherwise. Do not copy it into `year_AH` |
| `transmitter` | The key transmitter. If the chain contains one of these, use exactly this spelling: `Sayf ibn Umar`, `al-Waqidi`, `Abu Mikhnaf`, `al-Mada'ini`, `al-Zuhri`, `Ibn Ishaq`, `Abu Ma'shar`, `Hisham ibn al-Kalbi`, `Umar ibn Shabba`, `Ibn Sa'd`. In al-Tabari, "كتب إلي السري عن شعيب عن سيف" is Sayf ibn Umar; "محمد بن عمر" is al-Waqidi; "علي بن محمد" (often through عمر بن شبة) is al-Mada'ini. Otherwise give the compiler's direct informant (the first name in the chain), transliterated. `"none"` if the compiler gives no chain |
| `chain` | The chain exactly as written, in Arabic; `""` if none |
| `arabic_snippet` | **8 to 20 consecutive words copied exactly** from one of the cited paragraphs, taken from the distinctive part of the report (not the chain). No omissions, no "…", no corrections, keep the vowel marks as they are. A script will search for this string; if it is not found exactly, the row is rejected |
| `paraphrase` | English, 1–3 sentences, only what the report says. Use the source's own verbs. No evaluative adjectives. Do not write that someone "intended", "planned" or "monitored" unless the text says so |
| `contested` | `"y"` if the chunk gives a conflicting version, or the report concerns appointment of the caliph's kinsmen, gifts or grants from public money, treatment of critics, or the revolt against Uthman; else `"n"` |
| `province` | One of: `Madinah`, `Makkah`, `Kufa`, `Basra`, `Syria`, `Egypt`, `Jazirah`, `Yemen`, `Bahrain-Oman`, `Persia-Khurasan`, `Armenia-Adharbayjan`, `Ifriqiya`, `general` |
| `persons` | List of named officials, critics and envoys, transliterated without diacritics (e.g. `"Sa'id ibn al-As"`) |
| `instrument` | What **the caliph did or ordered**, not what others did. `removal`, `appointment` and `punishment` refer to officials or named persons. A spoken saying is not a letter. List from: `fiscal or legal ruling`, `appointment terms`, `consultation`, `letter of instruction`, `letter of query or reprimand`, `inspection or envoy`, `complaint heard`, `summons to Madinah`, `Hajj accountability session`, `wealth recorded or audited`, `confiscation or sharing of wealth`, `removal`, `punishment`, `rotation`, `separation of military and fiscal posts`, `revenue target or remittance`, `stipend or grant decision`, `land grant or reserved pasture`, `public address`, `handling of a critic`, `appointment`, `none` |
| `tendency` | `"favourable"`, `"critical"` or `"neutral"` towards the caliph, as the report itself reads |
| `flag` | List (may be empty) from: `topos` (a caliph's letter quoted in full, "he was the first to…", round numbers), `chronology conflict`, `no chain` |
| `notes` | Anything a checker should know; `""` if nothing |

## Rules

1. Cover the whole chunk. Every `¶` paragraph that is not a heading must belong to at least one row.
2. Work only from the chunk. Add nothing from memory: no dates, names or outcomes the text does not give.
3. Record what the report says. Do not interpret it or say what it shows; interpretation is done later, centrally.
4. If two paragraphs give two versions of one event through different chains, write two rows with the same `event` label.
5. Write valid JSON Lines. Arabic stays in Arabic script inside the JSON strings.

## When you finish

Reply with: the number of rows written (in scope and out of scope), and up to five places where you were unsure, each in one line with its ¶ number.
