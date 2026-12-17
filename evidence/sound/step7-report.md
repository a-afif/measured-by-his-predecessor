# Module S, step 7: the reports read on the page, and what the reading changed

29 Nov 2026. This closes task 3 of `analysis/round4-leading-plan.md`. It follows `stage2-report.md`, whose counts
(sections 5 and 6) are those of the first build; the counts that now stand are here and in `counts-occasions.md`.
No reader agents were used in this step: the lead (the main session) read the pages and the texts.

## 1. What was done

1. **Pages read on their images** (about thirty): in the Umar volume, printed pp. 142, 229–230, 243, 251, 253, 272,
   294–295, 380, 393, 406–407; in the Uthman volume, pp. 104, 126, 162, 173, 255, 269, 305, 311–312, 314, 316. What
   each holds, with the Arabic and the footnotes, is in `analysis/sunni-anchors.md`, Part 15.
2. **Every tier-1 report set beside the Sahih its footnote names** (`method/scripts/match_sahih.py`, the Arabic text
   of al-Bukhari and Muslim with standard numbers; result `sahih-match.csv`). Of 112 tier-1 acts, 19 had less than
   half of the reader's quotation in the Sahih's text, or no number that could be read; each of the 19 was read.
   Fourteen stand (the collection gives another book's wording of the same report, or cites Muslim by volume and
   page); five do not.
3. **The same search the other way round** (`find_in_sahih.py`; result `found-in-sahih.csv`): every report that is
   not tier 1 was looked for in the whole text of the two Sahihs. Three were found and read: one whose footnote the
   reader had missed, two whose footnote names another book.
4. **Five passages of Ibn Hajar and two histories read** for reports whose meaning or grade depends on them
   (*Fath al-Bari* 2/571, 5/45, 6/177 and 6/215; *Taghliq al-ta'liq* 3/61–62; al-Tabari and Ibn Sa'd on one
   report).
5. **The occasions whose reports were coded differently** (21, of which 11 in tiers 1 and 2) were gone through
   against the frozen coding sheet.

## 2. Faults found, and how each was mended

| Fault | Where | Mended by |
|---|---|---|
| The tier rule read the title of a commentary on a Sahih as the Sahih | Uthman volume, the passage after no. 382 | the rule (`sound_common.py`), with tests |
| The tier rule read a book's title that holds "the two shaykhs" as the two Sahihs | Umar volume, no. 799 | the rule, with tests |
| The footnote names a Sahih for the opening of the story only | Umar nos. 598 and 704 (Qudamah) | settled: tier 3 |
| The footnote cites a chapter heading of al-Bukhari, where the saying has no chain | Umar no. 628 | settled: tier 2 (Ibn Hajar) |
| The reader gave a report the footnote of the one before it | Umar no. 1055 | settled: its own footnote, tier 2 |
| The footnote stood beyond the reader's pages | Umar no. 1054 | settled: its footnote, tier 1 |
| The report stands in a Sahih that its footnote does not name | Umar nos. 584 and 1046 | settled: tier 1 |
| Two tellings of one exchange give different responses, and the occasion took whichever stood first in the book | six occasions | the rule of the occasion (amendment in `method/sound-occasions-rule.md`) |
| Two readers filed one named Companion under two kinds of person | occasions U373 and U655 | settled |

All settlements are in `lead-settled.csv`, each with its reason and what was read. A reader's own file was not
changed. Tests: `test_sound_tier.py` 46 cases, `test_validate_sound.py` 21 cases, all pass.

All of this was done **after** the first counts by occasion had been seen, by one reader who knows what the paper
asks. So both counts are given.

## 3. The counts before and after

| Occasions that are acts of leading | Umar, first build | Umar, now | Uthman, first build | Uthman, now |
|---|---:|---:|---:|---:|
| all | 402 | 402 | 104 | 104 |
| tier 1 | 62 | 59 | 15 | 15 |
| tier 2 | 112 | 114 | 23 | 23 |
| tier 3 | 186 | 188 | 44 | 44 |
| weak | 15 | 15 | 9 | 9 |
| none | 27 | 26 | 13 | 13 |
| **tiers 1 and 2** | **174** | **173** | **38** | **38** |
| responses in tiers 1 and 2, fixed penalties left out | 69 | 70 | 20 | 20 |
| accepts and changes | 15 | 15 | 1 | 1 |
| explains or persuades | 28 | 27 | 11 | 11 |
| lets pass or pardons | 5 | 4 | 2 | 2 |
| declines | 1 | 1 | 2 | 2 |
| rebukes | 14 | 16 | 2 | 2 |
| penalises or exiles | 4 | 4 | 0 | 0 |
| removes from office | 0 | 1 | 0 | 0 |
| no response reported | 2 | 2 | 2 | 2 |

Twelve occasions moved in tier, act or code (U123, U373, U459, U598, U628, U655, U663, U743, U1051, U1054, T377,
T382+); `counts-occasions.md` lists each. Nothing moved on Uthman's side in tiers 1 and 2 except the act of one
occasion: the consultation on the copies of the Qur'an is now a tier-2 report inside an occasion whose tier-1 act
is the decision, so **no occasion of Uthman in tiers 1 and 2 has consulting as its main act**; seven of his 38
hold a consultation in one of their reports (Umar: 17 of 173).

## 4. What the counts can and cannot carry (this replaces section 6 of the stage-2 report where they differ)

- **The established layer is thin on Uthman's side: 38 occasions in tiers 1 and 2 against 173**, about 3 a year
  against about 17.
- **No like-for-like comparison of manner can rest on the sound reports.** No cell (who the person is by what the
  matter is) has eight occasions for each caliph in tiers 1 and 2.
- Pooled, the gentler responses (accepts, explains, lets pass) are 46 of 70 for Umar (66%) and 14 of 20 for Uthman
  (70%); the firmer ones (rebukes, penalises, removes) are 21 of 70 and 2 of 20. **These describe two unequal
  records, not two men:** 13 of Umar's 21 are in the cell `other / other`, mostly corrections of ordinary people
  in matters of worship and conduct, a kind of report the Umar volume holds in number and the Uthman volume hardly
  at all.
- Where the matter is an alleged fault of an official (tiers 1 and 2, fixed penalties apart): Umar has five
  occasions (Sa'd removed; reproofs of Utbah ibn Farqad, of Abu Musa over his scribe and of Muti' ibn al-Aswad; one
  let pass), Uthman one (Ali's sheet on the alms, declined). Too few to compare. Among the fixed penalties, the one
  tier-1 occasion of Uthman is the penalty for wine on al-Walid ibn Uqbah, his governor of Kufa and his kinsman
  (Muslim no. 1707); the like case of Umar, Qudamah, is tier 3 in this module. Outside the counts there is one
  reproof by Uthman with a chain Ibn Hajar calls strong (of Abd Allah ibn Amir, his governor and kinsman, over a
  rite).
- The sound layer does not show the gap in recorded objections that the told layer shows, and with 17 occasions on
  Uthman's side it cannot show that the gap closes.

## 5. What the reading on the page shows (texts in `analysis/sunni-anchors.md`, Part 15)

1. **The standard, and Umar as the measure, are established.** Uthman's own answer to the Egyptians on the reserved
   pasture: Umar reserved it before him for the alms camels, and he enlarged it as the alms camels grew (tier 2:
   Ibn Hajar; Wasi Allah Abbas). Ibn Umar: "You have faulted Uthman for things that, had Umar done them, you would
   not have faulted" (tier 3, two routes). **The pasture is the one measure with sound reports on both sides of the
   succession** (Part 15, G; added after this report was first written, no count changed): Umar reserved
   al-Rabadhah for the alms livestock (tier 2, a chain Ibn Hajar calls sound) and charged its keeper to be easy on
   the Muslims, to let in the man with few animals and to keep out the herds of Ibn Awf and Ibn Affan, saying
   himself that the people of that land held he had wronged them (al-Bukhari no. 3059, tier 1). The paper may say
   that Umar knew the measure was felt as a wrong; it may not say that an objection was made to him.
2. **Growth as the reason for what Uthman changed** is stated in the sound reports for the pasture, the copies and
   the further Friday call. For the four units at Mina it is one of the reasons the scholars give, in routes that
   Ibn Hajar says strengthen one another; his own preferred reason is another. The objection to Mina by Ibn Mas'ud
   is in both Sahihs and must be reported.
3. **On manner the sound texts are about Umar and by Umar, not about the pair.** His answer when people asked that
   he be gentler ("I was gentle with them until I feared God for it, then firm until I feared God for it") is good
   by a named scholar. **A correction:** that Uthman was among those who asked, and the words "Where is the way
   out?", stand only in a broken route; the notes that said otherwise are corrected. The saying "strong without
   harshness, gentle without weakness" in Umar's mouth is disputed between two named verdicts.
4. **Sound reports of Uthman answering people** are few and are now read: the choice he offered Abu Dharr
   (al-Bukhari; no telling in the collection has an order of exile); "spare us it" to Ali's sheet on the alms
   (al-Bukhari, with Ibn Hajar's readings); Usamah's word that he had spoken to him in private (both Sahihs); his
   answers to the Egyptians; two reproofs.
5. **Sound reports of Umar with officials and senior Companions** that the paper can quote: the summons and removal
   of Sa'd, with his own word that it was for no fault; the letter to Utbah ("fill the Muslims in their dwellings
   with what you fill yourself with in yours", Muslim); his reproof of Uthman for coming late to the Friday prayer,
   and Uthman's plain answer (both Sahihs); his household warned before the people; "you overruled me".
6. **The collection itself marks as weak in chain** the report of the envoys sent to the garrison towns (it is
   Sayf's), the change of governors asked by the delegations, and the striking of Ammar.

## 6. Limits

- One reading by the lead, not blind, made after counts had been seen. The settled values are few (seven reports,
  two occasions, one rule) and all are listed.
- The search for a Sahih's wording finds a report only when the reader's quotation is close to it; a report that
  stands in a Sahih in other words under a footnote that does not name it is missed, in both volumes alike.
- A verdict found outside the two collections (al-Barzanji on Qudamah; Al Isa on several reports of Umar; Ibn
  Hajar on Ibn Amir) is written as a note and does not change a tier, because such verdicts were not looked for in
  the same way for every report.
- The wording of the Six Books was read in a digital text. It is to be checked in a printed edition before the
  paper quotes it.
- Reports not yet read on the page stay as the readers logged them. Any further report the paper quotes is read on
  the page first.

## 7. Cost

No agents in this step. Step 3 as a whole: 7.11 million agent tokens, 45 runs (`run-log.csv`).
