# Instructions for the focal re-readings in Arabic

Version 1.1, 15 Nov 2026 (version 1 was piloted on five batches; 1.1 adds the clarifications marked *Added after the pilot*, each of which states what the pilot readers had already done, so the pilot batches stand). These jobs take the measurements for the four-period design (`analysis/findings-outline.md`, section 7). Each batch belongs to one module. Read the common rules, then only your module's section.

Each input line is one event: `event_id`, `caliph`, and its `reports` (each with `row_id`, `source`, `transmitter`, `arabic_text`). In every module except D the line also has the event's `label`, `machine_summary` and `persons_coded`. These three were written by a machine from English paraphrases and are often wrong in a detail: they tell you what to look for, not what is true.

## Common rules

1. Work only from the Arabic text given (and, in module D, the chronology card). Use no outside knowledge of these events and no web search.
2. A report may cover only part of the paragraphs given. Read all of them.
3. Keep each source's account separate. Do not merge two reports into one statement unless they say the same thing.
4. Write neutrally: no praise or blame, no evaluative adjectives, no statement of motive the Arabic does not give. Use "according to …".
5. Every Arabic quotation is copied exactly from the text, as consecutive words, with no omissions, no added marks and no "…". A script checks each quotation against the paragraph; a quotation that is not found fails the batch.
6. If the event does not belong to your module once you have read it, say so in the module's first field and fill the remaining fields with `""`, `[]`, `false` or the value the module names for that case.
7. Output: one JSON object per event, in the input order, as JSON Lines (UTF-8, nothing else in the file).

Fields shared by modules C, X, G, S and P:

| Field | Content |
| --- | --- |
| `event_id` | Copied |
| `summary` | 1–3 neutral sentences stating what the reports say, each claim attributed to its source and transmitter, with the row id in brackets |
| `machine_summary_ok` | `"yes"`, `"wrong in a detail"` or `"wrong"`; if not `"yes"`, the `summary` must make the correction plain |
| `key_quote_arabic` | The 6–25 consecutive Arabic words that matter most for your module, copied exactly |
| `key_quote_row` | The row id the quotation comes from |
| `key_quote_translation` | A close English translation |
| `cautions` | What a careful historian would flag: no chain, one transmitter behind several reports, a formulaic feature, an ambiguous pronoun, a gap, a sensitive matter needing both sides. `""` if nothing |

---

## Module D: placing undated events in time

You are given the Arabic only, and the chronology card (`method/chronology-card.md`): landmarks `K..` and tenures `B..`, each with a span of years. Decide whether the text itself lets the event be placed against the card.

| Field | Content |
| --- | --- |
| `event_id` | Copied |
| `placement` | `"stated"`: the text gives a year, or a count of years of the reign. `"at"`: the event is one of the card's landmarks or a part of it. `"during"`: the text shows a person holding a post that the card lists as a tenure, at the time of the event. `"between"`: the text places the event after one landmark and before another. `"after"` or `"before"`: the text places it relative to one landmark. `"none"`: no cue |
| `refs` | The card ids used: one `K` id for `at`, `after`, `before`; one `B` id for `during`; two `K` ids (earlier first) for `between`; `[]` for `stated` and `none` |
| `stated_year_from`, `stated_year_to` | For `stated` only: the Hijri year or range the text gives; otherwise `null` |
| `cue_quote` | The 4–25 consecutive Arabic words that carry the cue, copied exactly; `""` for `none` |
| `cue_row` | The row id the cue comes from; `""` for `none` |
| `cue_explained` | One sentence: what in the words places the event |
| `confidence` | `"firm"`: the text names the landmark itself or states the time. `"probable"`: an official is shown in post, or the sequence is clear. `"weak"`: the link is indirect. `""` for `none` |

Rules for D:

- A name is a cue only when the text shows the person **in the post at the time** ("he was then over Kufa", a governor acting as governor, the people of a town complaining of their governor). A person merely mentioned, quoted as a narrator, or spoken of in the past is not a cue.
- Do not date from what you know of the history. If the text gives nothing that maps to the card, the answer is `none`, however well known the episode is.
- Prefer the narrowest honest placement: `at` before `during`, `during` before `after`.
- *Added after the pilot.* Where two landmarks fit (Khalid's removal is K01 at the accession and K09 over his wealth), choose the one the text describes; if it does not say, use the later one and say so in `cue_explained`.
- A report set in the siege of Uthman's house, or in the days of his killing, is `at` K49.
- Expect many events to be `none`.

---

## Module C: consultation

The event was coded as one in which the caliph consults. Establish who was consulted and what became of the advice.

| Field | Content |
| --- | --- |
| `is_consultation` | `true` if in the Arabic the caliph asks for advice, or a person advises him on a decision of his; `false` otherwise (a judge's ruling quoted, a narrator's remark, advice among other people) |
| `initiated_by` | `"caliph asks"`, `"advice volunteered"`, `"council convened by others"` or `"unclear"` |
| `forum` | `"open assembly"` (the people gathered, the mosque, the pulpit), `"named group"` (two or more named persons or a named council), `"one person"`, `"by letter"` or `"unclear"` |
| `place` | `"Madinah"`, `"on a journey"`, `"province"` or `"unclear"` |
| `topic` | One of: `"war and expansion"`, `"appointment or removal"`, `"wealth and distribution"`, `"legal or ritual ruling"`, `"complaint or dissent"`, `"succession"`, `"administration"`, `"conduct of the caliph"`, `"other"` |
| `advisers` | One object per **person whose advice is asked or given**: `{"name", "name_arabic", "row", "how", "advice", "taken"}`. `name`: the canonical spelling below if the person is on the list, otherwise a plain transliteration. `name_arabic`: the name exactly as the text writes it at that point (1–6 consecutive words). `row`: the row id. `how`: `"asked by the caliph"`, `"volunteered"` or `"present in the group"`. `advice`: at most 20 words, `""` if the text does not give it. `taken`: `"yes"`, `"no"`, `"partly"` or `"not stated"` |
| `groups` | Groups consulted without names, as the text calls them, in English (for example `"the Emigrants"`, `"the people"`, `"the Companions of the Prophet"`); `[]` if none |
| `outcome` | `"follows advice"`, `"decides against advice"`, `"advisers differ and the caliph chooses"` or `"no decision reported"` |
| shared fields | as above |

Rules for C:

- List a person as an adviser only if the Arabic has the caliph ask them, or has them give him advice. People merely present, messengers, narrators and the persons the advice is about are not advisers.
- Where two reports of the same consultation name different advisers, list each adviser once and say in `cautions` which report names whom.
- *Added after the pilot.* If the caliph asks "the people" or "the Companions" at large and no gathering place is named, `forum` is `"unclear"` and the group goes in `groups`. Men appointed to choose a caliph are not advisers unless the text has them advise the caliph. If only part of the advice is followed, say so through each adviser's `taken` and use the nearest `outcome`.
- Canonical names: Ali ibn Abi Talib; Uthman ibn Affan; Umar ibn al-Khattab; Abd al-Rahman ibn Awf; Sa'd ibn Abi Waqqas; al-Zubayr ibn al-Awwam; Talhah ibn Ubayd Allah; Abu Ubaydah ibn al-Jarrah; Sa'id ibn Zayd; Mu'adh ibn Jabal; Ubayy ibn Ka'b; Zayd ibn Thabit; Abd Allah ibn Mas'ud; Abd Allah ibn Abbas; Abd Allah ibn Umar; al-Abbas ibn Abd al-Muttalib; Ammar ibn Yasir; Abu Dharr; Hudhayfah ibn al-Yaman; Muhammad ibn Maslamah; Abu Musa al-Ash'ari; Amr ibn al-As; Mu'awiyah ibn Abi Sufyan; al-Mughirah ibn Shu'bah; Khalid ibn al-Walid; Sa'id ibn al-As; Abd Allah ibn Amir; Abd Allah ibn Sa'd ibn Abi Sarh; al-Walid ibn Uqbah; Marwan ibn al-Hakam; Ka'b al-Ahbar; al-Hurmuzan; al-Ahnaf ibn Qays; Aishah; Hafsah; Abu Hurayrah; Anas ibn Malik; Jarir ibn Abd Allah; al-Nu'man ibn Muqarrin; Uthman ibn Hunayf; Salman al-Farisi.

---

## Module X: explicit comparison of the two caliphs

Find whether a report itself sets Umar and Uthman (or their practice, or their times) side by side, or uses one as the measure of the other.

| Field | Content |
| --- | --- |
| `is_comparison` | `true` or `false` |
| `speaker` | Who makes the comparison: a name, or `"narrator"` for the transmitter or compiler speaking in his own voice |
| `speaker_arabic` | The speaker's name exactly as the text writes it (1–6 words); `""` for `narrator` |
| `speaker_side` | `"Uthman himself"`, `"Umar himself"`, `"critic of Uthman"`, `"supporter of Uthman"`, `"later narrator"` or `"unclear"`, judged from this text alone |
| `when_said` | `"in Umar's reign"`, `"in Uthman's reign"`, `"after Uthman's death"` or `"unclear"` |
| `theme` | One of: `"severity and gentleness"`, `"kin and appointments"`, `"wealth and gifts"`, `"personal way of life"`, `"control of governors"`, `"handling of critics"`, `"ritual or legal practice"`, `"campaigns and expansion"`, `"the people's attitude"`, `"continuity of practice"`, `"merit or rank"`, `"other"` |
| `about_umar` | What the text says of Umar, at most 25 words |
| `about_uthman` | What the text says of Uthman, at most 25 words |
| `direction` | `"favours Umar"`, `"favours Uthman"`, `"treats them alike"` or `"contrast without judgement"` |
| `precedent_invoked` | `true` if Umar's practice (or that of Abu Bakr and Umar) is used as the standard to defend or to attack an act of Uthman |
| `precedent_used_by` | `"Uthman or his supporters"`, `"his critics"`, `"narrator"` or `""` |
| shared fields | as above |

*Added after the pilot.* An instruction from Umar to his successor is a comparison only if the text sets the two men side by side. `precedent_invoked` is also `true` when Uthman explains why he departs from Umar's practice. A report that Uthman was "the first" to do what Umar had not done is a comparison; its `precedent_invoked` is `false` unless the text passes judgement.

---

## Module G: decisions on the extent of the state

Find whether the caliph decides if forces may advance into new territory, cross the sea, or must stop.

| Field | Content |
| --- | --- |
| `is_expansion_decision` | `true` or `false` |
| `proposer` | Who asks or proposes; `"the caliph"` if the initiative is his; `""` if not stated |
| `target` | The region or objective |
| `decision` | `"authorises"`, `"authorises with conditions"`, `"refuses"`, `"orders a halt or withdrawal"`, `"delays"` or `"orders the advance himself"` |
| `reason_given` | The reason as the Arabic gives it, at most 30 words; `""` if the text gives none. Do not supply one |
| `reason_quote` | The Arabic words of the reason, copied exactly (4–25 words); `""` if none |
| `reason_type` | One of: `"safety of the troops"`, `"distance or communication with Madinah"`, `"the sea"`, `"capacity to hold or administer"`, `"enough land or wealth already"`, `"enemy threat"`, `"commander's request"`, `"outcome of consultation"`, `"religious duty or reward"`, `"none given"`, `"other"` |
| `consulted` | `true` if the text shows the caliph taking advice on it |
| shared fields | as above |

---

## Module S: accession and the predecessor

The event may concern how a caliph took office and how he stood towards his predecessor's practice and officials (Umar after Abu Bakr; Uthman after Umar).

| Field | Content |
| --- | --- |
| `relevant` | `true` or `false` |
| `aspect` | One of: `"undertaking or condition at the pledge"`, `"first address or first letters"`, `"statement on following or departing from the predecessor"`, `"predecessor's officials kept"`, `"predecessor's officials replaced"`, `"predecessor's instruction to his successor"`, `"people compare the new caliph with the old"`, `"procedure of the choice"`, `"other"` |
| `who` | Who speaks or acts |
| `what` | What is reported, at most 40 words |
| `continuity_or_change` | `"continuity affirmed"`, `"change made or announced"`, `"both"` or `"neither"` |
| shared fields | as above |

---

## Module P: acts and how they were received

The event may be an act of a kind that both caliphs are reported to have done. Record the act and the reaction the text reports.

| Field | Content |
| --- | --- |
| `act_type` | One of: `"reserved pasture"`, `"land grant"`, `"gift or stipend from public wealth"`, `"wealth to the caliph's kin or himself"`, `"appointment of a kinsman"`, `"keeping or removing a governor under complaint"`, `"enlarging a mosque or taking property for it"`, `"change in ritual or legal practice"`, `"exile, beating or confinement of a named person"`, `"restriction on leaving Madinah"`, `"the Qur'an text"`, `"none of these"` |
| `act` | What the caliph did, at most 30 words |
| `target` | The person or group who benefits or is acted against |
| `reaction` | `"none reported"`, `"approval reported"`, `"objection at the time"`, `"objection later, among the charges"`, `"both approval and objection"` or `"narrator's judgement only"` |
| `objectors` | Names or groups who object, as a list; `[]` if none |
| `objection_grounds` | At most 20 words; `""` if none |
| `justification` | What the caliph (or a defender) says for the act, at most 25 words; `""` if none |
| `appeals_to_predecessor` | `true` if the justification or the objection cites what an earlier caliph did |
| `result` | `"act stands"`, `"act reversed or amended"` or `"not stated"` |
| shared fields | as above |

Rule for P: `reaction` is what **this text** reports. Silence is `"none reported"`, not approval. A fixed legal penalty carried out on an ordinary offender is `"none of these"`.

*Added after the pilot.* A protest by the person acted against counts as an objection: list that person in `objectors`. A statement of policy with no act done is `"none of these"`. Where the person acted against is not named, use the nearest act type and say so in `cautions`.
