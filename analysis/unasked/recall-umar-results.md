# The events outside the selection, read in Arabic for both caliphs (16 Dec 2026)

Two nets were read. The first takes the events coded with an instrument of oversight or a penalty (sections 1
to 4): rule `method/oversight-recall-umar-rule.md`, written and frozen before any of Umar's events was read in
Arabic (SHA-256 `8e61314cb0b0182fa584190513b1bf4089c58df9bcd8de467ccd08609a1ff6c7`); decisions, one line for each event, in `recall-umar-decisions.csv` and
`recall-uthman-decisions.csv`. The second, wider net takes the events coded only as a letter of instruction
(section 5): rule `method/oversight-recall-wider-rule.md`, frozen before any of its events was read (SHA-256
`6241e7160df92cf10dc6a699d96aa81b49ad1f27895f237519a607361a2105b8`); decisions in `recall-uthman-wider-decisions.csv` and `recall-umar-wider-decisions.csv`.
Made by `method/scripts/oversight_recall_umar.py`, which checks that each file covers exactly the events its
net gives and that each Arabic quotation stands word for word in the census passage of its row.

The rest of Umar's wider net, the 192 events that the sample did not draw, was read afterwards (section 6):
`method/oversight-recall-wider-amendment-1.md`, written and frozen after the sample's result had been seen and
before any of the 192 or its label was seen (SHA-256 `97ca359bd96e9a29da77c8cbe9c4096609419ef05c30b85a8f425b9223391a70`); decisions in
`recall-umar-wider-rest-decisions.csv`.

- **Not blind.** Every event was read by the main analysing session, which knows the argument of the paper.
- **Uthman's 18 were gone through three times.** On 1 December by their labels, with the Arabic of two, and
  on 16 December in Arabic throughout, both times with no written rule; only Ibn Amir's case was kept.
  After Umar's 82 had been read under the frozen rule, and a first tally had been
  seen (29 cases against 2), the 18 were read again under the same questions, and one case that had been passed
  over was found (case NT1 below). The counts here use that third reading.
- **Doubt is settled against a difference on both sides:** on Umar's side a doubtful event is not counted; on
  Uthman's side it is.

## 1. What the search took and what the reading found

| | Umar | Uthman |
| --- | --- | --- |
| Events in which the caliph acts | 1666 | 633 |
| outside the 555 events of the exchange reading | 1399 | 347 |
| of these, naming one of his officials | 659 | 162 |
| of these, coded with an instrument of oversight or a penalty: read in Arabic | 82 | 18 |
| a case of an official's conduct taken up, no complainant named | 4 | 1 |
| a borderline case of that kind | 3 | 1 |
| a case in which a teller is named (enters no count) | 3 | 1 |
| events that retell a case the reading already holds | 4 (3 cases) | 0 |
| events in which the caliph checks or asks and no fault is found | 3 | 1 |
| other events that hold no such case | 63 | 14 |

Umar: cases with no complainant named 4 (in 4 events), borderline 3 (in 5), with a named teller 3 (in 3);
found for each hundred events read, 5 (9 with the borderline cases).
Uthman: cases with no complainant named 1 (in 1 events), borderline 1 (in 1), with a named teller 1 (in 1);
found for each hundred events read, 6 (11 with the borderline cases).
The two rates cannot be told apart (Fisher's exact test, two-sided: p = 1.000 for the cases, 0.663 with the
borderline ones).

**The net against what lay outside the selection.** The selection took 267 of Umar's 1666 events (16%) and 286 of
Uthman's 633 (45%), so of the 1746 events left outside it 80% are Umar's. The candidates are a like share of
what lay outside for each: 82 of 1399 (5.9%) for Umar and 18 of 347 (5.2%) for Uthman; of the events there that
name one of his officials, 82 of 659 (12.4%) and 18 of 162 (11.1%). The cases found follow the same proportion:
4 of the 5 are Umar's, and 7 of the 9 with the borderline ones. They are too few to show whether the cases
the selection missed lean to one caliph as the selected ones do.

## 2. The cases found

| Case | Caliph | Official | Matter | How it came before him | Response | Census row | Strict count |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NU1 | Umar | Mu'adh ibn Jabal | the alms of his district sent on to Madinah | seen or asked by the caliph himself (answer 1) | rebukes (firmer) | R06638: Abu Ubayd, Kitab al-Amwal ? (corpus) | yes |
| NU2 | Umar | Uthman ibn Abi al-As | a force sent by sea | seen or asked by the caliph himself (answer 1) | rebukes (firmer) | R09088: al-Baladhuri, Futuh al-Buldan 1/416-417 (corpus) | yes |
| NU3 | Umar | Amr ibn al-As | food promised by sea in the year of the famine: his letter of excuse | seen or asked by the caliph himself (answer 1) | rebukes (firmer) | R05840: Ibn Abd al-Hakam, Futuh Misr 1/192-193 (corpus) | yes |
| NU4 | Umar | Amr ibn al-As | the slow land tax of Egypt | seen or asked by the caliph himself (answer 1) | rebukes (firmer) | R05819: Ibn Abd al-Hakam, Futuh Misr 1/185-186 (corpus) | yes |
| BU1 | Umar | the leader of a foot expedition under Abu Musa | a worn-out man left behind on the march | reached him, no one named (answer 2) | removes from office (firmer) | R01957: Ibn Shabba, Tarikh al-Madinah 3/812 (corpus) | yes |
| BU2 | Umar | the scribe of Abu Musa | an error of language in the governor's letter | seen or asked by the caliph himself (answer 1) | removes from office (firmer) | R03592: al-Baladhuri, Ansab al-Ashraf 10/320 (corpus) and 2 more | yes |
| BU3 | Umar | Mu'adh ibn Jabal | the wealth he brought from Yemen | seen or asked by the caliph himself (answer 1) | lets pass or pardons (gentler) | R03802: al-Baladhuri, Ansab al-Ashraf 10/369 (corpus) | yes |
| TU1 | Umar | Sa'd ibn Abi Waqqas | a verse against him and two of those close to him | someone named told him (answer 3) | lets pass or pardons (gentler) | R01966: Ibn Shabba, Tarikh al-Madinah 3/819 (corpus) | yes |
| TU2 | Umar | Jarir ibn Abd Allah | al-Muthanna's letter against him | someone named told him (answer 3) | explains or persuades (gentler) | R00196: al-Tabari, Tarikh 3/472 (corpus) | no |
| TU3 | Umar | Sa'd ibn Abi Waqqas | the spoils taken from Zuhrah | someone named told him (answer 3) | rebukes (firmer) | R00387: al-Tabari, Tarikh 3/567-568 (corpus) | no (Sayf only) |
| NT1 | Uthman | Mu'awiyah ibn Abi Sufyan | he comes ahead of the troops Uthman had asked for | seen or asked by the caliph himself (answer 1) | rebukes (firmer) | R06165: al-Ya'qubi, Tarikh 2/175 (corpus) | no |
| BT1 | Uthman | Abd Allah ibn Amir | entering the pilgrim state in Khurasan | not said (answer 4) | rebukes (firmer) | R05143: Ibn Sa'd, al-Tabaqat 5/34 (corpus) | no |
| TT1 | Uthman | Humran ibn Aban | a covenant he was told to keep secret | someone named told him (answer 3) | penalises or exiles (firmer) | R02401: Ibn Shabba, Tarikh al-Madinah 3/1028 (corpus) | yes |

N: a case with no complainant named. B: a borderline case. T: a case with a named teller. The second letter is
the caliph (U Umar, T Uthman). The page marks are those of the census text and are not confirmed on a printed
page; a mark given as "corpus" is never cited.

- BU1 is taken as a second telling of the story already counted as OU039 (the next report in the same work, the
  same steps, a man of whom the text does not say that he was the commander): it adds a case and a report, and
  neither a story nor an official. Kept apart it would add one of each.
- BU2 stands in three events and three census rows; it is one case, one report and one official.
- BU3: the wealth was gained before Umar's rule, and the telling names no office under him at the time.
- BT1 concerns a rite, not conduct in office; its passage does not say how the matter reached Uthman, and it is
  counted with the cases in which no complainant is named.
- NT1 is told without a chain; the words of the reproach are not quoted anywhere in the paper.
- Cases the events of Umar retell, already in the reading: OU011 (among the 25), OU114 (among the 25), OU161 (a named teller there).

## 3. The counts with the cases found outside the selection, in each unit

One-sided binomial test against Uthman's share of the events in which a caliph acts (27.5%): the chance of
so few cases of Uthman, or fewer. The selected counts are the headline; the lines below them add what the
reading of the candidates found on both sides. The last line of each unit is the least favourable to a
difference that this two-sided reading allows: Umar's borderline cases left out, Uthman's kept. The wider net
is not in this section (section 5).

**No complainant named**

| Count | Umar : Uthman | Expected for Uthman | One-sided p |
| --- | --- | --- | --- |
| cases, selected | 25 : 2 | 7.4 | 0.010 |
| cases, with the cases found outside | 29 : 3 | 8.8 | 0.012 |
| cases, with the borderline cases too | 32 : 4 | 9.9 | 0.016 |
| cases, least favourable: Umar's without his borderline cases, Uthman's with his | 29 : 4 | 9.1 | 0.030 |
| reports, selected | 23 : 2 | 6.9 | 0.017 |
| reports, with the cases found outside | 27 : 3 | 8.3 | 0.019 |
| reports, with the borderline cases too | 30 : 4 | 9.4 | 0.024 |
| reports, least favourable: Umar's without his borderline cases, Uthman's with his | 27 : 4 | 8.5 | 0.045 |
| stories, selected | 22 : 2 | 6.6 | 0.022 |
| stories, with the cases found outside | 26 : 3 | 8.0 | 0.024 |
| stories, with the borderline cases too | 28 : 4 | 8.8 | 0.037 |
| stories, least favourable: Umar's without his borderline cases, Uthman's with his | 26 : 4 | 8.3 | 0.055 |
| officials, selected | 18 : 2 | 5.5 | 0.057 |
| officials, with the cases found outside | 20 : 3 | 6.3 | 0.087 |
| officials, with the borderline cases too | 21 : 4 | 6.9 | 0.141 |
| officials, least favourable: Umar's without his borderline cases, Uthman's with his | 20 : 4 | 6.6 | 0.168 |

**Seen or asked by the caliph himself**

| Count | Umar : Uthman | Expected for Uthman | One-sided p |
| --- | --- | --- | --- |
| cases, selected | 15 : 1 | 4.4 | 0.041 |
| cases, with the cases found outside | 19 : 2 | 5.8 | 0.045 |
| cases, with the borderline cases too | 21 : 2 | 6.3 | 0.028 |
| cases, least favourable: Umar's without his borderline cases, Uthman's with his | 19 : 2 | 5.8 | 0.045 |
| reports, selected | 13 : 1 | 3.9 | 0.070 |
| reports, with the cases found outside | 17 : 2 | 5.2 | 0.072 |
| reports, with the borderline cases too | 19 : 2 | 5.8 | 0.045 |
| reports, least favourable: Umar's without his borderline cases, Uthman's with his | 17 : 2 | 5.2 | 0.072 |
| stories, selected | 12 : 1 | 3.6 | 0.090 |
| stories, with the cases found outside | 16 : 2 | 5.0 | 0.091 |
| stories, with the borderline cases too | 18 : 2 | 5.5 | 0.057 |
| stories, least favourable: Umar's without his borderline cases, Uthman's with his | 16 : 2 | 5.0 | 0.091 |
| officials, selected | 10 : 1 | 3.0 | 0.150 |
| officials, with the cases found outside | 12 : 2 | 3.9 | 0.214 |
| officials, with the borderline cases too | 13 : 2 | 4.1 | 0.174 |
| officials, least favourable: Umar's without his borderline cases, Uthman's with his | 12 : 2 | 3.9 | 0.214 |

Ibn Amir's case (BT1) does not say how the matter reached Uthman, so it joins only the first table.

**In the strict count** (a case is kept only if one of its reports names a transmitter, and neither that name
nor its chain names Sayf ibn Umar, al-Waqidi or Abu Mikhnaf): selected, Umar 18 and Uthman 0; with the cases
found outside, 22 and 0; with the borderline cases too, 25 and 0. The census rows of Uthman's two cases
outside the selection name no transmitter.

**Inside the row itself** (the share of each caliph's cases, or officials, on a side that have no complainant
named; Fisher's exact test, two-sided). The cases found outside join both the count and its base; a case with
a named teller joins the base only.

| Inside the row | Umar | Uthman | difference, points (95%) | Fisher p |
| --- | --- | --- | --- | --- |
| by case, selected | 25 of 54 (46%) | 2 of 24 (8%) | +38 (+16 to +52) | 0.002 |
| by case, with the cases found outside | 29 of 61 (48%) | 3 of 26 (12%) | +36 (+15 to +50) | 0.001 |
| by case, with the borderline cases too | 32 of 64 (50%) | 4 of 27 (15%) | +35 (+14 to +50) | 0.002 |
| by official, selected | 18 of 35 (51%) | 2 of 14 (14%) | +37 (+7 to +56) | 0.024 |
| by official, with the cases found outside | 20 of 38 (53%) | 3 of 15 (20%) | +33 (+3 to +52) | 0.037 |
| by official, with the borderline cases too | 21 of 39 (54%) | 4 of 15 (27%) | +27 (-2 to +49) | 0.126 |
| by case: Umar's selected and found; Uthman's all, with the wider net (one-sided) | 29 of 61 (48%) | 7 of 30 (23%) | +24 (+3 to +41) | 0.039 |
| by official: Umar's selected and found; Uthman's all, with the wider net (one-sided) | 20 of 38 (53%) | 6 of 16 (38%) | +15 (-13 to +39) | 0.379 |

The dispute of Uthman's last years fills his side of the row with complaints that others brought, which lowers
his share with no complainant named even if nothing else differed (`units-results.md`, section 4).

## 4. Events of the first net that hold no case

| What the event tells | Umar | Uthman |
| --- | --- | --- |
| an order or instruction | 11 | 6 |
| a ruling or sharing of wealth | 12 | 2 |
| a question or consultation | 9 | 1 |
| an appointment | 6 | 3 |
| private persons | 6 | 1 |
| a son of the caliph | 5 | 0 |
| not an official | 4 | 1 |
| a check that found nothing amiss | 3 | 1 |
| an objection to the caliph's own act | 2 | 0 |
| a Companion's personal conduct | 1 | 0 |
| a collective reproach | 1 | 0 |
| a gift shared out | 1 | 0 |
| a query with no fault stated | 1 | 0 |
| a summary of practice | 1 | 0 |
| a view rejected | 1 | 0 |
| the caliph's household | 1 | 0 |
| the caliph's own affairs | 1 | 0 |
| all | 66 | 15 |

**Left out in doubt on Umar's side (7 events).** By the rule, where it is doubtful whether an event of Umar
holds a case, it is not counted. They are listed so that the choice can be seen:

- EV-UMA-FIS-02-E33: Anas, who brought al-Hurmuzan, objects to his being killed. Umar asks whether he was given something and demands a witness on pain of punishment, then lets the captive go. The matter is the caliph's own intended act, not a fault found in the envoy.
- EV-UMA-LEAD-03-E44: The same affair as event 7: Anas tells Umar that he may not kill the captives after saying that no harm would come to them; Umar demands proof on pain of punishment.
- EV-UMA-OFF-Arabia-01-E03: The governor of al-Janad sends musk as a gift. Umar asks whether all the Muslims anoint themselves with the like and shares it out among the Companions. The question implies a scruple, but no word to or about the governor is told.
- EV-UMA-OFF-Egypt-01-E10: A letter reproaching the army with its commander for the slow conquest of Egypt. No fault of the commander in particular.
- EV-UMA-OFF-Egypt-01-E12: Amr reports that Alexandria was taken by force; Umar condemns his view and tells him to go no further. One clause; no act of his is faulted.
- EV-UMA-OFF-Madina-01-E26: The chest of al-Nakhirajan in another telling: al-Sa'ib tells Umar of it in private; after a dream Umar exclaims that he had wished to bring him to the Fire, and orders it sold and shared. The disposal faulted was the caliph's own.
- EV-UMA-OFF-Syria-01-E40: A letter asking Iyad ibn Ghanm why he sent back the reinforcements, on word that had reached Umar. His conduct is queried; no fault is stated and no answer of the caliph is told.

**The caliph checks or asks and no fault is found (Umar 3 events, Uthman 1).** They tell of the caliph
looking; no fault is found, so they are not cases of an official accused of a fault:

- EV-UMA-OFF-Persia-01-E12: Umar has al-Hurmuzan look through the chest Abu Musa sent. Only the gem Abu Musa had declared is missing.
- EV-UMA-OFF-genera-02-E58: Umar sends money to Abu Ubaydah and to Mu'adh and tells the messenger to watch what each does with it. Both give it away, and he praises God.
- EV-UMA-OFF-genera-02-E72: Umar has Ziyad write three times to his deputy, to test him. No fault.
- EV-UTH-OFF-Syria-01-E05: Uthman asks the messenger whether a captive girl sent with the fifth of Cyprus is part of the fifth; told that she fell to the governor's own share and is his gift, he accepts and divides the fifth.

## 5. A wider net: events coded only as a letter of instruction

**Why.** The first net takes an event only if the first coding gave it an instrument of oversight or a penalty.
Two things showed a hole in it: case NT1 was found only on a third reading, and an event of Umar met by chance,
his letter to Mujashi' ibn Mas'ud about the curtains of his wife's house (Ibn Shabba; row R01965, event
EV-UMA-LEAD-04-E39), is coded only as a letter of instruction. The seed did not draw that event for the sample
below; it was read with the rest of Umar's wider net (section 6), where it is a doubtful matter (DUW9).

**What was read.** Every event of Uthman outside the 555 that names one of his officials, is coded with a letter
of instruction and is not among his 18 candidates: 40 events, all read. The rule set a threshold beforehand: if
these yielded 3 or more cases with no complainant named, borderline ones included, a random sample of 60 of
Umar's such events was to be drawn with seed 20261216 and read under the same questions. They yielded 3, all
borderline, so the sample was drawn and read (`recall-umar-wider-sample.csv`).

| | Umar | Uthman |
| --- | --- | --- |
| Events outside the 555 that name one of his officials and are not candidates | 577 | 144 |
| of these, coded with a letter of instruction: the wider net | 252 | 40 |
| read in Arabic | 60 (a random sample) | 40 (all) |
| a clear case of an official's conduct taken up, no complainant named | 1 | 0 |
| a doubtful one (Uthman's side: counted as borderline; Umar's side: left out) | 3 | 3 |
| a case in which a teller is named | 0 | 0 |
| events that retell a case found by the reading of sections 1 to 4 | 1 | 2 |
| events that retell a case the reading of the 555 already holds | 0 | 4 |
| other events that hold no such case | 55 | 31 |

Events coded only as a letter of instruction are a larger share of Umar's such events than of Uthman's: 252 of 577
(44%) against 40 of 144 (28%); Fisher's exact test, two-sided, p = 0.0006. The census holds many more letters of
Umar to his officials than of Uthman to his.

**Three classes, applied alike to both sides.** A clear case: of an official's conduct in office the caliph
uses words of blame or warning, or penalises or removes him for it. A doubtful one: the caliph undoes, forbids
for the future or queries something the official himself chose to do in his office, with no word that a fault
was done; or he blames a proposal and not an act; or the conduct is doubtfully conduct in office; or the
reproach is to many. Not a case: orders, rulings on points of law or of shares that the official referred,
appointments, questions answered, letters to the people. By the rule a doubtful event is counted on Uthman's
side (as borderline) and left out on Umar's; here both are shown.

**Rates for each event read.** Clear cases: Umar 1 of 60, Uthman 0 of 40 (Fisher's exact test, two-sided,
p = 1.000). Clear and doubtful together: Umar 4 of 60 (6.7%), Uthman 3 of 40 (7.5%); p = 1.000. The two
sides cannot be told apart.

**The cases and the doubtful events of the wider net**

| Case | Caliph | Official | Matter | How it came before him | Response | Census row | Strict count |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NUW1 | Umar | Hurqus ibn Zuhayr | a seat on a height that people reach only with hardship | reached him, no one named (answer 2) | rebukes (firmer) | R00778: al-Tabari, Tarikh 4/78-79 (corpus) | no (Sayf only) |
| BW1 | Uthman | Abd Allah ibn Amir | the gifts he gave in Madinah | reached him, no one named (answer 2) | rebukes (firmer) | R05144: Ibn Sa'd, al-Tabaqat 5/35 (corpus) | no |
| BW2 | Uthman | Abd Allah ibn Sa'd ibn Abi Sarh | his request for leave to punish Ammar | seen or asked by the caliph himself (answer 1) | rebukes (firmer) | R03251: al-Baladhuri, Ansab al-Ashraf 5/540-541 no. 1387 (corpus) | no |
| BW3 | Uthman | Abd al-Rahman ibn Rabi'ah | pressing the raids beyond al-Bab | not said (answer 4) | explains or persuades (gentler) | R01332: al-Tabari, Tarikh 4/304 (corpus) | no (Sayf only) |

W marks the wider net. None of the four is in the strict count.

- BW1 is the "further matter of Ibn Amir" of the earlier drafts. It is in the census (row R05144) and was only
  outside the first net, since its event carries no instrument of oversight. It is a second report and a second
  story of an official already counted with BT1.
- BW2: what is blamed is a proposal, not an act. The like event on Umar's side (EV-UMA-OFF-Egypt-01-E12, a view
  rejected) was left out in doubt in the first net.
- BW3: a restraint with a reason given and no word that a fault was done; the passage does not say how the
  matter came to Uthman, and it is counted with the cases in which no complainant is named.
- Doubtful events in the sample of Umar's side, left out by the rule:
  - EV-UMA-LEAD-02-E35 (a collective reproach): Umar used to write to the commanders of the armies not to bring adult captives to Madinah; stabbed by the slave of al-Mughirah, he says to those present, and in one telling to al-Abbas, that he had told them not to. Al-Mughirah had asked leave for the man and been given it. A reproach to many, of none as holder of an office: left out in doubt.
  - EV-UMA-LEAD-03-E27 (a correction with no fault stated): Al-Ya'qubi's telling: the army lays out al-Jizah, Amr reports it, and Umar tells him to put no water between them and himself. The same row has Amr asking leave to raid the rest of Ifriqiyah and Umar refusing, a decision on expansion. Something the official chose is undone with no word that a fault was done: left out in doubt; the like event on Uthman's side is counted as borderline (BW3).
  - EV-UMA-OFF-Basra-01-E17 (a correction with no fault stated): Utbah ibn Ghazwan describes where he has settled; Umar writes to him to gather the people in one place and not to scatter them. The rest is his dispatch and counsel. Something the official chose is corrected with no word that a fault was done: left out in doubt; the like event on Uthman's side is counted as borderline (BW3).
- Events of the wider net that retell a case found in sections 1 to 4: EV-UMA-OFF-Arabia-01-E13 (NU2); EV-UTH-DIS-Madina-04-E22 (NT1); EV-UTH-DIS-Syria-01-E14 (NT1). They add nothing in any unit.
- Events of Uthman's wider net that retell a case the reading of the 555 holds: EV-UTH-DIS-Kufa-01-E18 (OT069), EV-UTH-OFF-Egypt-01-E04 (OT135), EV-UTH-OFF-Egypt-01-E11 (OT001), EV-UTH-OFF-Kufa-01-E27 (OT003).

| What the other events tell | Umar (sample) | Uthman |
| --- | --- | --- |
| an order or instruction | 28 | 18 |
| a ruling or sharing of wealth | 17 | 4 |
| an appointment | 8 | 2 |
| a letter to the people | 1 | 4 |
| a correction with no fault stated | 2 | 0 |
| a question or consultation | 1 | 1 |
| a collective reproach | 1 | 0 |
| an objection to the caliph's own act | 0 | 1 |
| private persons | 0 | 1 |
| all | 58 | 31 |

**A bound against the difference, one-sided by its making (as reported before the rest of Umar's side was
read; section 6 takes its place).** Uthman's wider net was read whole and Umar's only
in a sample, so the two cannot be added as counts. The lines below add to Uthman's side every case and every
doubtful one found anywhere, and to Umar's side nothing from the wider net. By the rule no conclusion is drawn
from them alone.

| Count, no complainant named | Umar : Uthman | Expected for Uthman | One-sided p |
| --- | --- | --- | --- |
| cases: Umar's selected and found, without his borderline ones; Uthman's all, with the wider net | 29 : 7 | 9.9 | 0.186 |
| cases: the same with Umar's borderline cases of the first net | 32 : 7 | 10.7 | 0.120 |
| reports: Umar's selected and found, without his borderline ones; Uthman's all, with the wider net | 27 : 7 | 9.4 | 0.242 |
| reports: the same with Umar's borderline cases of the first net | 30 : 7 | 10.2 | 0.161 |
| stories: Umar's selected and found, without his borderline ones; Uthman's all, with the wider net | 26 : 7 | 9.1 | 0.275 |
| stories: the same with Umar's borderline cases of the first net | 28 : 7 | 9.6 | 0.212 |
| officials: Umar's selected and found, without his borderline ones; Uthman's all, with the wider net | 20 : 6 | 7.2 | 0.399 |
| officials: the same with Umar's borderline cases of the first net | 21 : 6 | 7.4 | 0.354 |

| Count, seen or asked by the caliph himself | Umar : Uthman | Expected for Uthman | One-sided p |
| --- | --- | --- | --- |
| cases: Umar's selected and found, without his borderline ones; Uthman's all, with the wider net | 19 : 3 | 6.1 | 0.107 |
| officials: Umar's selected and found, without his borderline ones; Uthman's all, with the wider net | 12 : 3 | 4.1 | 0.374 |

**What the sample implied for Umar's side, as an estimate and not a count (as reported before the rest was
read; the count is in section 6).** Scaled from the 60 events read to
all 252, the sample points to about 4 clear cases (95% interval 0 to 23) and about 17 clear and doubtful
together (5 to 41). With the doubtful ones of both sides counted everywhere, that would be about 49
for Umar (37 to 73) against 7 for Uthman: a share for Uthman of about 13% (9% to 16%), against
27.5% of the events in which a caliph acts. The interval is Clopper and Pearson's for the sample share, carried
to the 252 events; it is wide, since it rests on 4 events of the sample.

## 6. Umar's wider net read whole (amendment 1)

**Why and how.** The frozen rule of the wider net had 60 of Umar's 252 events read as a random sample and left
the other 192 unread, so that section 5 could give only an estimate for his side and a one-sided bound. On
16 December 2026 the rest was read as well, under `method/oversight-recall-wider-amendment-1.md`, written and
frozen after the sample's result had been seen and before any of the 192 or its label was seen. The questions
are those of the sample, and the three classes of section 5 were fixed in their words before the reading. The
amendment also fixed beforehand how the result would be used: the three lines below, and what would be said of
the two rates whichever way they came out. The reading is not blind. For each doubtful event the official, the
way the matter came before the caliph, the response and the units were recorded; for the three doubtful events
of the sample they are supplied in `recall-umar-wider-doubt-units.csv`, from the notes written at the time.

| | Umar: the sample | Umar: the rest | Umar: all | Uthman: all |
| --- | --- | --- | --- | --- |
| Events read in Arabic | 60 | 192 | 252 | 40 |
| a clear case of an official's conduct taken up, no complainant named | 1 | 0 | 1 | 0 |
| a doubtful event (Uthman's side: counted as borderline; Umar's side: in no count of cases) | 3 | 9 | 12 | 3 |
| a case in which a teller is named | 0 | 0 | 0 | 0 |
| events that retell a case found by the reading of sections 1 to 4 | 1 | 1 | 2 | 2 |
| events that retell a case the reading of the 555 already holds | 0 | 6 | 6 | 4 |
| events in which the caliph checks or asks and no fault is found | 0 | 4 | 4 | 0 |
| other events that hold no such case | 55 | 172 | 227 | 31 |

The 12 doubtful events of Umar's side are 11 matters: EV-UMA-LEAD-01-E95 (DUW1) tells again a matter already recorded, and adds nothing in any unit.

**Rates for each event read, with both sides read whole.** Clear cases: Umar 1 of 252, Uthman 0 of 40 (Fisher's
exact test, two-sided, p = 1.000). Clear and doubtful events together: Umar 13 of 252 (5.2%), Uthman 3 of 40
(7.5%); p = 0.467. By distinct matters Umar's side has 12 of 252 (4.8%); p = 0.442. The sample had given 4 of 60
(6.7%) against the same 3 of 40.
By the amendment (point 6) what is said of this outcome was fixed beforehand: the two records yield such
events alike in the wider net, as the sample showed.

**The estimate beside the count.** From the sample, Umar's 252 events were expected to hold about 4 clear
cases (95% interval 0 to 23) and about 17 clear and doubtful events (5 to 41). Read whole they hold
1 and 13.

**The doubtful matters of Umar's wider net.** By the rule they are in no count of cases; they are counted only
in the second of the three lines below, with the borderline cases of both sides.

| Matter | Official | What it concerns | Why doubtful | How it came before him | Response | Census row | Strict count |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DUW1 | those addressed after the stabbing, as a group | grown captives brought to Madinah against what he had said | a collective reproach | seen or asked by the caliph himself (answer 1) | rebukes (firmer) | R02078: Ibn Shabba, Tarikh al-Madinah 3/892 (corpus) and 1 more | yes |
| DUW2 | Amr ibn al-As | the army settled with water between it and the caliph | a correction with no fault stated | seen or asked by the caliph himself (answer 1) | explains or persuades (gentler) | R06078: al-Ya'qubi, Tarikh 2/156 (corpus) | no |
| DUW3 | Utbah ibn Ghazwan | the people settled in scattered places | a correction with no fault stated | seen or asked by the caliph himself (answer 1) | declines (neither) | R00457: al-Tabari, Tarikh 3/590 (corpus) | no |
| DUW4 | Abu Ubaydah ibn al-Jarrah | forces sent on into the lands held by the Roman king | a correction with no fault stated | seen or asked by the caliph himself (answer 1) | declines (neither) | R09560: Ibn A'tham al-Kufi, Kitab al-Futuh 1/171 (corpus) | no |
| DUW5 | Abu Ubaydah ibn al-Jarrah and the army of Syria | the withdrawal from Homs to Damascus | a collective reproach | seen or asked by the caliph himself (answer 1) | rebukes (firmer) | R06013: al-Ya'qubi, Tarikh 2/141 (corpus) | no |
| DUW6 | Abd Allah ibn Mas'ud | the Qur'an taught in the dialect of Hudhayl | a correction with no fault stated | seen or asked by the caliph himself (answer 1) | explains or persuades (gentler) | R02345: Ibn Shabba, Tarikh al-Madinah 3/1010 (corpus) | yes |
| DUW7 | Urwah ibn Zayd al-Khayl | he brings the news himself and does not send it | a query with no fault stated | seen or asked by the caliph himself (answer 1) | lets pass or pardons (gentler) | R09002: al-Baladhuri, Futuh al-Buldan 1/309 (corpus) | no |
| DUW8 | Amr ibn al-As | captives taken from villages under covenant | a correction with no fault stated | reached him, no one named (answer 2) | declines (neither) | R05719: Ibn Abd al-Hakam, Futuh Misr 1/108 (corpus) | yes |
| DUW9 | Mujashi' ibn Mas'ud | the curtains of his wife's house | a correction with no fault stated | reached him, no one named (answer 2) | declines (neither) | R01965: Ibn Shabba, Tarikh al-Madinah 3/819 (corpus) | yes |
| DUW10 | Utbah ibn Farqad | the fast broken on a new moon seen late in the day | a correction with no fault stated | reached him, no one named (answer 2) | explains or persuades (gentler) | R07760: Ibn Abi Shaybah, al-Musannaf ? (corpus) | yes |
| DUW11 | Utbah ibn Ghazwan | months at his post without a raid; another man is sent over it | a replacement with no fault stated | not said (answer 4) | removes from office (firmer) | R05350: Khalifah, Tarikh 1/127 (corpus) | yes |

The page marks are those of the census text and are not confirmed on a printed page; a mark given as "corpus"
is never cited. The notes written for each:

- DUW1, EV-UMA-LEAD-02-E35 (the sample): Supplied under amendment 1 from the note written for the sample. Umar, stabbed, says to those present that he had told them not to bring grown captives to Madinah. He speaks of what he himself had said (answer 1). A reproach to many and to none as the holder of an office, so the official unit is the group.
- DUW1, EV-UMA-LEAD-01-E95 (the rest): Further tellings of the doubtful event of the sample (EV-UMA-LEAD-02-E35, DUW1): the same two reports of Nafi' in al-Baladhuri, and a third through Aslam in Ibn Sa'd. Umar had written to the commanders of the armies not to bring adult captives to Madinah; stabbed, he says to those present, and in one telling to al-Abbas, that he had forbidden it. A reproach to many, of none as holder of an office. The same affair: it adds nothing in any unit.
- DUW2, EV-UMA-LEAD-03-E27 (the sample): Supplied under amendment 1 from the note written for the sample. Amr reports where the army has settled and Umar tells him to put no water between them and himself. The official's own report puts the matter before the caliph (answer 1); the order gives its ground in its own words.
- DUW3, EV-UMA-OFF-Basra-01-E17 (the sample): Supplied under amendment 1 from the note written for the sample. Utbah describes where he has settled and Umar writes to him to gather the people in one place. The official's own letter puts the matter before the caliph (answer 1); what he chose is undone with no reason and no blame.
- DUW4, EV-UMA-FIS-01-E85 (the rest): Ibn A'tham's telling, with no chain: Abu Ubaydah reports that he has sent his horsemen into the lands where the Roman king is; Umar shares out the fifth and writes back not to do so, since it is not his view, and to recall the horsemen and stay where he is until the year is out. Something the official chose is undone with no word that a fault was done: left out in doubt. His own letter puts the matter before the caliph (answer 1).
- DUW5, EV-UMA-LEAD-01-E20 (the rest): Al-Ya'qubi, no chain: Abu Ubaydah falls back from Homs to Damascus before the Roman gathering and writes to Umar, who writes to them that he disliked their falling back. Doubtful: the words state dislike of what was done and are written to the commanders together; no person is blamed, no fault is named, and nothing is ordered undone.
- DUW6, EV-UMA-LEAD-01-E59 (the rest): Umar hears a man recite a word of Surat Yusuf in the dialect of Hudhayl and asks who taught him; told Ibn Mas'ud, he writes to him that the Qur'an came down in the tongue of Quraysh and that he is to teach the people in it. Doubtful: his way of teaching, which was his charge at Kufa, is forbidden for the future with its reason and with no word that a fault was done.
- DUW7, EV-UMA-LEAD-03-E02 (the rest): Umar orders Ammar to send Urwah ibn Zayd al-Khayl against al-Rayy. After his victory Urwah leaves his brother in command, asks Ammar to send him and brings the news himself; Umar asks why he did not stay and send word, hears his answer and names him the bearer of good news. Doubtful: his leaving his command is queried with no word that a fault was done, and nothing follows. Through Abu Mikhnaf.
- DUW8, EV-UMA-LEAD-03-E21 (the rest): Amr takes captive the people of several villages of Egypt that had a covenant, and the first of them reach Madinah; when Umar hears of it he writes to Amr to give them the choice of Islam or to return them to their villages, and Amr returns those he finds (three tellings). Doubtful: what the commander did is undone, with no word that a fault was done. No one is named as telling Umar.
- DUW9, EV-UMA-LEAD-04-E39 (the rest): The event met by chance earlier and recorded then in no count. Umar appoints Mujashi' ibn Mas'ud over a post; it reaches him that his wife is hanging her rooms, and he writes to him, adjuring him not to put the letter down until her hangings are torn down, which he does at once before his guests. Doubtful: the furnishing is his wife's, not an act of his office, and the letter is an order with no word of blame. The like luxury seen by Umar himself in Yazid's house is a case of the reading (OU185). Al-Baladhuri tells the story with the letter sent to the governor Abu Musa about a woman of the Banu Sulaym (event EV-UMA-LEAD-01-E47), where no official is faulted.
- DUW10, EV-UMA-LEAD-05-E90 (the rest): Ibn Abi Shaybah, through Ibrahim: Utbah ibn Farqad and those with him in the Sawad break the fast on seeing the new moon late in the day; it reaches Umar, who writes him the rule for the future. No word of blame; a rite, and doubtfully conduct in office. Doubtful, so not counted.
- DUW11, EV-UMA-OFF-Basra-01-E16 (the rest): Mostly tellings of Utbah ibn Ghazwan's sending to Basra. In Khalifah's row (al-Mada'ini) he stays some months without raiding, and Umar then sends another man over his post, who dies on the way, and then writes to al-Ala to take it, who dies on the way too. No word of fault is told, and the telling of that letter which the reading read (Ibn Sa'd, event EV-UMA-OFF-Arabia-01-E12) has Umar say he does not replace him for any fault. Doubtful, so not counted.

**Other events of the rest that bear on the count**

- Retell a case the reading of the 555 already holds: EV-UMA-FIS-05-E63 (OU250), EV-UMA-LEAD-01-E22 (OU193), EV-UMA-LEAD-02-E44 (OU219), EV-UMA-LEAD-06-E23 (OU071), EV-UMA-OFF-Basra-01-E07 (OU193), EV-UMA-OFF-Egypt-01-E09 (OU090).
- Retell a case found in sections 1 to 4: EV-UMA-LEAD-03-E34 (NU3). They add nothing in any unit.
- The caliph checks or asks and no fault is found (not cases of an official accused of a fault):
  - EV-UMA-LEAD-01-E42: Abu Musa, then in Yemen, writes about a woman found with child; Umar has her and men of her people brought and asks him, like one angry, whether he has already done anything in her matter. He has not; Umar hears her, clears her and commends her to her people.
  - EV-UMA-LEAD-01-E53: Umar writes to Abu Musa to look into the judgements of the judge Abu Maryam; Abu Musa answers that he does not suspect him. No fault is stated and nothing more is told. (The reading's case OU029 is another affair of the same judge.)
  - EV-UMA-LEAD-04-E03: Ibn A'tham, no chain: Iyad ibn Ghanm explains why he sent back the reinforcements under Busr ibn Artah, and Umar answers that it was right and praises him. The query itself is the first net's event EV-UMA-OFF-Syria-01-E40, left out in doubt there because no answer of the caliph was told; here the answer is told, and it finds nothing amiss.
  - EV-UMA-OFF-genera-01-E69: Ibn Sirin: what Umar wrote in his appointees' letters, and Hudhayfah's arrival at al-Mada'in on a donkey. Later Umar calls him back and watches from a hidden place how he comes; seeing him as he had left, he embraces him. A look by the caliph himself that finds nothing amiss.

| What the events that hold no case tell | Umar: the sample | Umar: the rest | Uthman |
| --- | --- | --- | --- |
| an order or instruction | 28 | 86 | 18 |
| a ruling or sharing of wealth | 17 | 54 | 4 |
| an appointment | 8 | 20 | 2 |
| a question or consultation | 1 | 7 | 1 |
| a correction with no fault stated | 2 | 5 | 0 |
| a letter to the people | 1 | 0 | 4 |
| a check that found nothing amiss | 0 | 4 | 0 |
| a collective reproach | 1 | 2 | 0 |
| private persons | 0 | 1 | 1 |
| a Companion's personal conduct | 0 | 1 | 0 |
| a query with no fault stated | 0 | 1 | 0 |
| a replacement with no fault stated | 0 | 1 | 0 |
| a son of the caliph | 0 | 1 | 0 |
| an objection to the caliph's own act | 0 | 0 | 1 |
| not an official | 0 | 1 | 0 |
| the caliph's own affairs | 0 | 1 | 0 |
| all | 58 | 185 | 31 |

On Umar's side this table holds his doubtful events too, under the ground of the doubt; on Uthman's side the
doubtful events are counted as borderline cases and are not in it.

**Three lines with both nets read on both sides** (amendment, point 4). One-sided binomial test against Uthman's
share of the events in which a caliph acts (27.5%). *Clear cases only:* each caliph's selected cases, the cases
found in the first net and the clear cases of his wider net. *With the borderline and the doubtful on both
sides:* the same, with each caliph's borderline cases of the first net and the doubtful events of his wider net
(a doubtful matter counts as one). *Least favourable to a difference:* Umar's clear cases only, Uthman's with
every borderline and doubtful one.

**No complainant named**

| Count | Umar : Uthman | Expected for Uthman | One-sided p |
| --- | --- | --- | --- |
| cases, selected | 25 : 2 | 7.4 | 0.010 |
| cases, clear cases only | 30 : 3 | 9.1 | 0.009 |
| cases, with the borderline and the doubtful on both sides | 44 : 7 | 14.0 | 0.016 |
| cases, least favourable: Umar's clear cases only, Uthman's with every borderline and doubtful one | 30 : 7 | 10.2 | 0.161 |
| reports, selected | 23 : 2 | 6.9 | 0.017 |
| reports, clear cases only | 28 : 3 | 8.5 | 0.015 |
| reports, with the borderline and the doubtful on both sides | 42 : 7 | 13.5 | 0.023 |
| reports, least favourable: Umar's clear cases only, Uthman's with every borderline and doubtful one | 28 : 7 | 9.6 | 0.212 |
| stories, selected | 22 : 2 | 6.6 | 0.022 |
| stories, clear cases only | 27 : 3 | 8.3 | 0.019 |
| stories, with the borderline and the doubtful on both sides | 40 : 7 | 12.9 | 0.032 |
| stories, least favourable: Umar's clear cases only, Uthman's with every borderline and doubtful one | 27 : 7 | 9.4 | 0.242 |
| officials, selected | 18 : 2 | 5.5 | 0.057 |
| officials, clear cases only | 21 : 3 | 6.6 | 0.071 |
| officials, with the borderline and the doubtful on both sides | 28 : 6 | 9.4 | 0.134 |
| officials, least favourable: Umar's clear cases only, Uthman's with every borderline and doubtful one | 21 : 6 | 7.4 | 0.354 |

**Seen or asked by the caliph himself**

| Count | Umar : Uthman | Expected for Uthman | One-sided p |
| --- | --- | --- | --- |
| cases, selected | 15 : 1 | 4.4 | 0.041 |
| cases, clear cases only | 19 : 2 | 5.8 | 0.045 |
| cases, with the borderline and the doubtful on both sides | 28 : 3 | 8.5 | 0.015 |
| cases, least favourable: Umar's clear cases only, Uthman's with every borderline and doubtful one | 19 : 3 | 6.1 | 0.107 |
| reports, selected | 13 : 1 | 3.9 | 0.070 |
| reports, clear cases only | 17 : 2 | 5.2 | 0.072 |
| reports, with the borderline and the doubtful on both sides | 26 : 3 | 8.0 | 0.024 |
| reports, least favourable: Umar's clear cases only, Uthman's with every borderline and doubtful one | 17 : 3 | 5.5 | 0.157 |
| stories, selected | 12 : 1 | 3.6 | 0.090 |
| stories, clear cases only | 16 : 2 | 5.0 | 0.091 |
| stories, with the borderline and the doubtful on both sides | 25 : 3 | 7.7 | 0.030 |
| stories, least favourable: Umar's clear cases only, Uthman's with every borderline and doubtful one | 16 : 3 | 5.2 | 0.189 |
| officials, selected | 10 : 1 | 3.0 | 0.150 |
| officials, clear cases only | 12 : 2 | 3.9 | 0.214 |
| officials, with the borderline and the doubtful on both sides | 18 : 3 | 5.8 | 0.130 |
| officials, least favourable: Umar's clear cases only, Uthman's with every borderline and doubtful one | 12 : 3 | 4.1 | 0.374 |

**In the strict count:** clear cases only, Umar 22 and Uthman 0; with the borderline and the doubtful on both
sides, 31 and 0.

**Inside the row itself, both nets** (the share of each caliph's cases, or officials, on a side that have no
complainant named; Fisher's exact test, two-sided). A case or a doubtful matter joins the count and its base
only if its response is on a side; a case with a named teller joins the base only.

| Inside the row | Umar | Uthman | difference, points (95%) | Fisher p |
| --- | --- | --- | --- | --- |
| by case, clear cases only, both nets | 30 of 62 (48%) | 3 of 26 (12%) | +37 (+16 to +51) | 0.001 |
| by case, with the borderline and the doubtful on both sides | 40 of 72 (56%) | 7 of 30 (23%) | +32 (+11 to +48) | 0.004 |
| by case, least favourable, both nets | 30 of 62 (48%) | 7 of 30 (23%) | +25 (+4 to +42) | 0.025 |
| by official, clear cases only, both nets | 21 of 39 (54%) | 3 of 15 (20%) | +34 (+4 to +53) | 0.034 |
| by official, with the borderline and the doubtful on both sides | 27 of 43 (63%) | 6 of 16 (38%) | +25 (-3 to +48) | 0.139 |
| by official, least favourable, both nets | 21 of 39 (54%) | 6 of 16 (38%) | +16 (-12 to +40) | 0.375 |

## 7. What this means

- The reading of the first net adds cases on both sides: 4 and 3 borderline for Umar, 1 and 1 borderline for
  Uthman. By case the asymmetry is about where it was: 25 against 2 selected (p = 0.010); 29 against 3 with the
  cases found outside (p = 0.012); 32 against 4 with the borderline ones (p = 0.016); 29 against 4 at the least
  favourable (p = 0.030).
- By official it is within chance, and the reading does not strengthen it: 18 against 2 selected (p = 0.057);
  20 against 3 (p = 0.087); 21 against 4 (p = 0.141); 20 against 4 at the least favourable (p = 0.168). Two of the four
  cases found for Umar are of a man already counted (Amr ibn al-As); the two found for Uthman in the first net
  are both of men not counted before.
- Outside the selection the record yields such cases at rates that cannot be told apart for the two caliphs,
  in the first net (5 and 6 of each hundred events read) and in the wider one, now read whole on both sides
  (clear and doubtful events together, 13 of 252 and 3 of 40; p = 0.467). So far as these readings can see, the
  selection did not leave Uthman's cases outside more than Umar's: outside it the two records yield such
  cases alike, event for event. Umar's record holds more such events (82 and 252 against 18 and 40): the
  candidates in proportion to what the selection left outside (80% of it is Umar's), the letters of
  instruction beyond that proportion.
- The clear cases found outside are too few to say whether what the selection missed leans as the selected
  cases do: 4 of 5 are Umar's in the first net and 5 of 6 with the wider one, where the selected cases have
  25 of 27.
- Added after the result was seen, and not among the uses fixed in the amendment. With every borderline case
  and doubtful matter the two nets found 19 matters of Umar and 5 of Uthman outside the selection (clear cases
  alone: 5 and 1). Uthman's 5 of 24 (21%) is about his share of the events outside the selection (347 of
  1,746, 20%; 4.8 expected, one-sided p = 0.662) and above his share of the events that the two nets read (58 of
  392, 15%). Against his share of all the events in which a caliph acts (27.5%) 6.6 would be expected
  (one-sided p = 0.316). So what the nets found outside the selection is in proportion to the events there, and
  the asymmetry of the three lines is that of the selected set (25 against 2), lowered by what was found
  outside. The selected set holds the events that the earlier codings had marked, among them the occasions of
  oversight: it is where such cases were looked for first, on both sides.
- With both nets read whole on both sides, the cases with no complainant named are 30 against 3 where only
  clear cases are counted (p = 0.009), 44 against 7 with every borderline case and doubtful matter of both sides
  (p = 0.016), and 30 against 7 at the least favourable to a difference, Umar's clear cases against all of
  Uthman's (p = 0.161). By official the same three lines are 21 against 3 (p = 0.071), 28 against 6 (p = 0.134) and
  21 against 6 (p = 0.354). In the narrower count, in which the caliph himself sees or asks, they are 19 against
  2 (p = 0.045), 28 against 3 (p = 0.015) and 19 against 3 (p = 0.107).
- These counts take the place of what the earlier tally gave while Umar's wider net was read only in a sample:
  the one-sided bound (29 against 7 by case, p = 0.186; 20 against 6 by official, p = 0.399) and the scaled estimate
  (about 17 clear and doubtful events on Umar's side, 5 to 41). The count that the estimate stood for is 13.
- None of Umar's four cases of the first net is a visit or an inspection. In three the official's own letter or
  sending puts the matter before him (NU1, NU2, NU3); in the fourth he finds the land tax slow in coming (NU4).
  The one clear case of his wider net is a letter on what reached him (NUW1), in a report of Sayf's. Of the 11
  doubtful matters of his wider net, 7 came before him by his own seeing or asking or by the official's own
  letter, 3 reached him with no one named, and 1 does not say how.
- Every count here is a floor on both sides. The nets take only events that name an official on the list of
  tenures, and the first coding marked them. Within the two nets every event has now been read on both sides.
- Nothing here touches the established layer: every case found is told, and none has been graded, apart from
  the strong chain for Ibn Amir's reproof that stands outside the census.
