# Rule for the reception tests (O, S, P): written and frozen before any result is seen

29 Nov 2026, night. The user asked how the paper should treat the Sunni reception of the two caliphs: the open ranking of Umar above Uthman, and the unspoken restraint about Uthman. Three things are fixed here before any hit is read or any count is made:
- test O (omissions by the compilers);
- test S (symmetry of the modern grading);
- part P (the tradition's own stated position).

The one probe run before this rule was written (scratchpad `omit_probe.py`, 48 hits filtered by the presence of «عمر» or «عثمان») showed that al-Tabari states omissions three times in Uthman's reign. That is why this rule exists. Those 48 hits are re-found and coded under this rule like any other; their outcome was not counted.

## Test O: do the compilers say they left things out, and about whom?

**Population.** Every place in the 27 texts of `sources/corpus-openiti/` where the author (or the compiler's own voice) says that he leaves out, holds back from, or will not mention something. Phrases searched (after removing diacritics and tatweel; any suffix allowed):
- كره ذكر / كرهت ذكر / كرهنا ذكر / أكره ذكر / نكره ذكر;
- أعرضت عن / أعرضنا عن / اعرضت عن / اعرضنا عن;
- تركت ذكر / تركنا ذكر / أترك ذكر / نترك ذكر;
- أمسكت عن / أمسكنا عن / امسكت عن / امسكنا عن / نمسك عن / الإمساك عن;
- أضربت عن / أضربنا عن / اضربنا عن;
- لا يحسن ذكر / لا يحتمل / لا يليق / لا ينبغي ذكر / لا أحب أن أذكر / لم أحب أن أذكر;
- طويت / طوينا / سكت عن ذكر / سكتنا عن;
- لبشاعته / لشناعته / شنيعة / شنيع / قبيحة لا;
- الكف عن / نكف عن.

A hit counts only if the sentence is the author's statement about his own text (not a speaker in a report saying he will be silent, and not a hadith about restraint). The phrase list above is final. A phrase met while reading that is not on it is noted under "missed forms" and **not** counted.

**Coding of each hit** (main session; the reason for every code is written down):
- `kind`: omission of report matter / omission of poetry, genealogy or a list / statement of a general rule of restraint / not an omission (false hit);
- `reason`: sensitivity (dislike, ugliness, the standing of those concerned, "reasons that called for it", God forgive him) / length or repetition / fame ("well known") / unreliability ("no basis", "false") / none stated / other;
- `matter`: Prophet's lifetime / Abu Bakr / Umar's reign (13–23) / Uthman's reign and the siege (24–35) / Ali's reign and the civil wars (35–40) / Umayyad or later / other;
- `persons`: the persons whose standing the omitted matter touches, if the text says;
- `elsewhere`: if the text names the source of what it omits (e.g. "al-Waqidi reported many things"), whether that source's account of the same affair stands elsewhere in our corpus (yes / no / not checked).

**Measures.**
- O1: the number of sensitivity omissions of report matter about Uthman's reign, against Umar's reign, by work, with the number of paragraphs naming each caliph in the same work as the base (from `thesis_b_test2.py`).
- O2: the same for Ali's reign, as a second sensitive period for comparison.

**Fixed in advance.**
- If sensitivity omissions about Umar's reign are as many as or more than those about Uthman's reign (raw count), the paper **does not** claim that the compilers' restraint fell on Uthman's reign.
- If sensitivity omissions about Uthman's reign are fewer than three outside al-Tabari, the paper says the stated omissions are al-Tabari's (and whoever copies him), not a general practice.
- Whatever the result, the paper says that an omission shows that harsher accounts circulated and were judged unfit to repeat, not that they were true.

## Test S: does the modern grading follow the chain, or the direction of the report?

**Population.** Every numbered report in al-Barzanji, *Sahih wa-da'if Tarikh al-Tabari* (Dar Ibn Kathir, 2007), in his sections «صحيح تاريخ عمر» / «صحيح تاريخ عثمان» (page ids 906–1150) and «ضعيف تاريخ عمر» / «ضعيف تاريخ عثمان» (page ids 2857–about 3320). The pages are read through the turath page service (an approved reading source) and saved as data. Al-Barzanji is used because he grades every chained report of al-Tabari for the two reigns, both directions alike. al-Ghabban grades only the fitna reports and is checked by hand where he treats the same report.

**Extracted by script** (no judgement):
- `part`: sound / weak;
- the al-Tabari reference;
- the footnote verdict text;
- `content_remark`: the verdict text contains نكارة / منكر / متنه / المتن / مخالف / يخالف / شاذ / باطل / لا يصح متنا;
- `chain_class`: the first named transmitter after al-Tabari's own teacher, classed as Sayf / al-Waqidi / Abu Mikhnaf / Ibn al-Kalbi / al-Mada'ini (Ali ibn Muhammad) / Ibn Ishaq / other named / no chain. The class list is fixed here.

**Direction, read blind.** Each report text **without** its footnotes, its part heading, its number or al-Barzanji's name is given to readers. The readers are lean sessions (`claude -p`) given only a sheet and the texts. They code:
- `about`: Umar / Uthman / both / neither;
- `direction` toward that caliph or his officials: critical (it tells of or voices a fault, complaint, charge or objection) / favourable (it praises, defends, answers a charge, or tells of a merit) / neutral.

The sheet is written and frozen before the first reader runs. A tenth of the batches is read twice by a seed written down beforehand; agreement is reported.

**Measures.**
- S1: within each chain class, the share placed in the weak part, for critical against favourable reports about Uthman. Same for Umar.
- S2: the share of content remarks among critical against favourable reports, each caliph.
- S3: reports whose chain class would predict the other part (a named reliable chain placed weak; a Sayf, al-Waqidi or Abu Mikhnaf report placed sound), listed with direction.

**Fixed in advance.**
- If, within chain classes, critical reports about Uthman are placed in the weak part at the same rate as favourable ones (difference under 10 points, or not clear by Fisher's test), and content remarks are not concentrated on critical reports, the paper says: **the grading follows the chain; no sign that criticism was graded harsher.**
- If critical reports are placed weak clearly more often within the same chain class, or content remarks fall mainly on them, the paper reports it plainly as a limit of the established layer.
- Either way, the test is of one grader. It shows nothing about the truth of the reports.

## Part P: the tradition's own position, read and cited

To be read on the page and logged in `analysis/sunni-anchors.md`; nothing cited from memory:
1. The ranking of the Companions and its ground in the sound texts (the ranking in Ibn Umar's report in al-Bukhari; the Companions' choice of Uthman, Ibn Mas'ud «خيرنا ذا فوق», Ibn Sa'd 3/63 and Ibn Shabba 3/957).
2. The restraint about what passed among the Companions, and the sorting of reports into lies, distorted and true-with-excuse: a creed text (Ibn Taymiyyah, *al-Wasitiyyah*, if the wording is found) and *Minhaj* 5/81–83 (already logged).
3. The genre that lists the charges against Uthman and answers them: Ibn al-Arabi, *al-Awasim min al-qawasim*; al-Muhibb al-Tabari, *al-Riyad al-nadirah* 3/89–90; and its first sound form, Ibn Umar answering a man who lists charges against Uthman (al-Bukhari).
4. That the early Sunni scholars once differed on ranking Uthman or Ali, and how it was settled (only if a text says it).

## What the paper may say from these tests
- What the compilers said they left out, and about whom (O).
- Whether one modern grader's verdicts follow the chain (S).
- How the tradition states its own handling of the two reputations (P).

It may not infer from any of this what Uthman did or did not do.
