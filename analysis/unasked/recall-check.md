# Did the selection of 555 events miss cases of Uthman taking up an official's conduct? (1 Dec 2026)

Asked by the second review of paper-C (R2). Done in the main analysis session, by script and reading; no readers.

## What was counted (`recall-count.txt`)

Events in which the caliph acts, outside the 555 read in module R, that name one of his own officials (officials.csv)
and carry an instrument of oversight or penalty in the census coding (inspection or envoy, punishment, confiscation or
sharing of wealth, summons, removal, letter of query or reprimand):

- Uthman: 18 (of 347 events outside the 555 in which he acts).
- Umar: 89 (of 1,399). Not read: a missed case on Umar's side could only widen the difference.

## What the 18 of Uthman hold (labels read, then the Arabic of the two that could count)

- 16 are not an official's conduct taken up by the caliph: envoys sent during the siege and to the Egyptians, the
  Hajj of 35, the fifth of Rhodes, Cyprus and Sicily divided in Madinah, the Qur'an copies, governors sent back after
  the meeting, appointments, the scout's report on Makran, the case of Ubayd Allah ibn Umar, and Hakim ibn Jabalah
  (complained of by others, and not an official).
- **Humran** (Ibn Shabba 3/1028–1029): Abd al-Rahman ibn Awf tells Uthman that Humran disclosed the covenant
  («عزمت عليك، أحمران أخبرك؟ قال: نعم»). Someone named brought it; not a case with no complainant named.
- **Ibn Amir** (Ibn Sa'd, *al-Tabaqat*, Khanji edition 7/51; the corpus mark "5/34" is the page of another edition;
  no chain given): after he entered ihram from Khurasan
  «فكتب إليه عثمان يتوعده ويضعفه ويقول: تعرضت للبلاء». The passage does not say how it reached Uthman (answer 4 of
  the rule). **A missed case:** an official taken up with no complainant named, answered firmly. The same affair is
  told with a strong chain in a work outside the census (Ibn Hajar, *Taghliq al-ta'liq* 3/61–62; `analysis/sunni-anchors.md` Part 15),
  and through al-Hasan in Ibn Abi Shaybah (ed. al-Shathri) no. 13120: «فعاب ذلك عليه عثمان بن عفان وغيره وكرهه».
  Pages confirmed 1 Dec 2026: `analysis/sunni-anchors.md` Part 22.

## Result

- No complainant named: **Umar 25, Uthman 3** (with Ibn Amir). Against Uthman's share of the events in which a caliph
  acts (expected 7.7 of 28), one-sided p 0.030; against his years of rule (expected 14.9), p < 0.0001.
- Seen or asked by the caliph himself: unchanged, **Umar 15, Uthman 1** (p 0.041 and 0.0001).
- The check covers only the pool in which a missed case of Uthman was most likely, and reads it by labels first; it is
  not a measure of recall over the whole census.

## Added 16 Dec 2026, after the two reviews of paper-D

- **The count is now reproduced by a saved tool,** `method/scripts/oversight_recall.py` (`count`, `list <caliph> <out.tsv>`, `show <event>`). It gives the same 18 candidates for Uthman. Its other counts differ a little from those written above, because the count of 1 Dec had no saved tool and matched names more loosely: outside the reading and naming one of his officials, 162 of 347 for Uthman (was 163) and 659 of 1,399 for Umar (was 708); with an instrument of oversight or a penalty, 18 and 82 (was 18 and 89). The figures of the saved tool are the ones to use.
- **All 18 candidates were read in Arabic** (on 1 Dec only two had been; the rest had been set aside by their labels). No further case was found. The list, with a line on each, is in `analysis/sunni-anchors.md` Part 23, F.
- **Ibn Sa'd's page goes on** (Khanji 7/51): after the reproof for the pilgrim state, two further matters "reached Uthman" about Ibn Amir, both about gifts he gave in Madinah at Uthman's bidding, neither about his province, no one named as bringing them. With the reproof counted as one case the tally is 25 against 3; with the first gift matter counted too, 25 against 4 (one-sided p 0.067 against his share of the events). Part 23, C.
- **By unit.** Three of Umar's 25 cases are one report (the night visits, Ibn Shabba 3/832–835) and two are one story told of two commanders; the 25 concern 18 officials. Counts by case, report, story and official, against each baseline: `analysis/unasked/units-results.md`, by `method/scripts/paperE_oversight_units.py` under `method/oversight-units-rule.md`.
- The Ibn Amir case is not in the strict count: its census row (R05143) names no transmitter. The route with a strong chain is outside the census.

## Added 16 Dec 2026, later: both caliphs read, under frozen rules. This supersedes the results above

The user asked that Umar's 82 candidates be read too. What was done, in order:

1. **A rule was frozen before any of Umar's 82 was read in Arabic** (`method/oversight-recall-umar-rule.md`, SHA-256 beside it). It asks of each event whether it holds a case of the official row, whether the reading already holds that case, and, if new, how the matter came before the caliph, the response, and its report, story and official. Doubt is settled against a difference: a doubtful event of Umar is not counted; a doubtful event of Uthman is counted as borderline.
2. **Umar's 82 were read** by the main session: 4 cases with no complainant named (NU1 to NU4), 3 borderline (BU1 to BU3), 3 with a named teller, 4 events that retell 3 cases the reading already holds, 3 checks that found nothing amiss, 63 others (7 of them left out in doubt). A first tally gave 29 against 2.
3. **Uthman's 18 were then read a third time, under the same questions.** The two earlier readings (1 and 16 December) had no written rule and had kept only Ibn Amir's case. The third found a case that had been passed over: al-Ya'qubi's chainless telling in which the besieged Uthman reproves his governor of Syria for coming ahead of the troops he had asked for (NT1). So the 18 hold 1 case, 1 borderline (Ibn Amir, the rite), 1 with a named teller (Humran), 1 check that found nothing amiss and 14 others. **The statement above that no further case was found among the 18 is withdrawn.** The tally became 29 against 3.
4. **A hole in the net.** NT1 had been missed twice, and an event of Umar met by chance (his letter to Mujashi' ibn Mas'ud, coded only as a letter of instruction) showed that an official's conduct taken up by letter can lie outside the first net. A second rule was frozen before any further event was read or its label seen (`method/oversight-recall-wider-rule.md`): every event outside the 555 that names one of the caliph's officials, is coded with a letter of instruction and is not a candidate; Uthman's 40 read whole with doubt counted; if they held three or more cases, borderline ones included, a random sample of 60 of Umar's 252 (seed 20261216) read with doubt not counted.
5. **Uthman's 40 were read:** no clear case; three doubtful ones, counted as borderline (BW1 the gifts of Ibn Amir in Madinah; BW2 Ibn Abi Sarh's request for leave to punish Ammar; BW3 a restraint on Abd al-Rahman ibn Rabi'ah, through Sayf); 2 events retell NT1; 4 retell cases the reading holds; 31 others. The threshold was reached.
6. **The sample of 60 of Umar's 252 was drawn and read:** one clear case (NUW1, Hurqus ibn Zuhayr, through Sayf), three doubtful events left out by the rule, one event that retells NU2, 55 others.
7. **A correction.** The "further matters of Ibn Amir" (the gifts) had been called "outside the census" in paper-E and in `analysis/sunni-anchors.md` Part 23. They are census row R05144, event EV-UTH-FIS-01-E09, which lay outside the first net only because its event carries no instrument of oversight. It is case BW1.

**Results** (`analysis/unasked/recall-umar-results.md`, by `method/scripts/oversight_recall_umar.py`; the Arabic in `analysis/sunni-anchors.md` Part 24):

- No complainant named, cases: 25 against 2 selected (one-sided p 0.010 against Uthman's share of events); **29 against 3** with the cases found outside (0.012); 32 against 4 with the borderline ones (0.016); 29 against 4 at the least favourable to a difference (0.030). Officials: 18 against 2 (0.057); 20 against 3 (0.087); 21 against 4 (0.141); 20 against 4 (0.168).
- Found for each hundred events read in the first net: 5 and 6 (9 and 11 with the borderline ones). In the wider net, clear and doubtful together: 4 of 60 and 3 of 40. The rates cannot be told apart.
- One-sided bound, Uthman's wider net counted and nothing of Umar's: 29 against 7 (0.186); officials 20 against 6 (0.399). By the rule no conclusion is drawn from it alone.
- "25 against 3", "18 against 3" and "25 against 4" are withdrawn.
- None of this was read blind; every count is a floor on both sides; 192 of Umar's 252 events of the wider net were not read.
