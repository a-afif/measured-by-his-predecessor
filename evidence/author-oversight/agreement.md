# The cases of oversight: the two authors' own reading

Built by `method/scripts/score_author_oversight.py` (what is scored is set out at its head, written with the sheets
and before either came back). 59 matters: the cases of the official row in which the readers named no one who
brought the matter (Umar 28, Uthman 3), the cases found outside the selection (Umar 11, Uthman 6) and the
doubtful matters of Umar's wider net (11). "The readings" below are the codes of the key: for the selected cases
the reading of 1 December and the response of the exchange reading; for the others the searches of 16 December.

**What this is and is not.**

- The authors know the results of the study, and the sheets were made after every count had been seen. This is
  not a blind coding.
- The sheets hold the matters the counts rest on, not the census. An author's reading can take a matter out of a
  count or move it between classes; it cannot add a matter that the readings and the searches did not find.
- The sheets do not say which group a matter is from and do not show the readings' codes. Case numbers follow the
  order of sheet 1; sheet 2 has the same matters in another order.
- No code of the readings is changed by this.

Checked before anything was scored: counted as the tally counts, the key gives all 32 lines of
`analysis/unasked/recall-umar-results.json` (both counts, four units, the selected cases and the three lines).

| File | SHA-256 |
| --- | --- |
| sheet 1: `reading-sheet-author-1complete.xlsx` | `f0dffa139053502a086d3b041569ab124c67e0d3bdf7aa4d28dc79a36a2efb22` |
| sheet 2: `reading-sheet-author-2-completed.xlsx` | `c91bbda354dc6375ea76f93759d578530101739f92b8d39eeff1f8d61308fc32` |
| key | `000b8adeb5397f6aafcceba64a6907444a9d182f7e14a0853057fc15fcd8f770` |

## 1. How far each sheet is filled

| | Author 1 | Author 2 |
| --- | --- | --- |
| Matters filled | 59 of 59 | 59 of 59 |
| marked yes | 32 | 42 |
| marked doubtful | 25 | 10 |
| marked no | 2 | 7 |
| With a note | 59 | 24 |

## 2. Agreement

Share alike and Cohen's kappa. A pair is counted where both sides give a value. The readings class every matter of
the sheet as a case or as doubtful, so an author's "no" is always a difference from them.

| | Author 1 with the readings | Author 2 with the readings | The two authors |
| --- | --- | --- | --- |
| Class (yes / doubtful / no) | 42 of 59 (71%), kappa 0.42 | 41 of 59 (69%), kappa 0.33 | 37 of 59 (63%), kappa 0.31 |
| How it came (four answers) | 54 of 57 (95%), kappa 0.91 | 46 of 52 (88%), kappa 0.82 | 42 of 51 (82%), kappa 0.72 |
| A teller named or not | 56 of 57 (98%), kappa 0.92 | 47 of 52 (90%), kappa 0.61 | 45 of 51 (88%), kappa 0.51 |
| The caliph himself or not | 54 of 57 (95%), kappa 0.89 | 48 of 52 (92%), kappa 0.85 | 44 of 51 (86%), kappa 0.73 |
| Response (list D) | 46 of 57 (81%), kappa 0.75 | 40 of 52 (77%), kappa 0.68 | 40 of 51 (78%), kappa 0.70 |
| Side of the response | 50 of 57 (88%), kappa 0.62 | 46 of 52 (88%), kappa 0.45 | 46 of 51 (90%), kappa 0.51 |

## 3. Where each author puts the readings' matters

Each cell: Umar's matters / Uthman's.

**Author 1**

| The readings | Matters | a case, no complainant named | a case, a teller named | doubtful, no complainant named | doubtful, a teller named | not a case | not filled |
| --- | --- | --- | --- | --- | --- | --- | --- |
| a case, no complainant named | 30 / 3 | 22 / 2 | 0 / 0 | 8 / 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| a case, a teller named | 6 / 2 | 0 / 0 | 4 / 1 | 0 / 1 | 2 / 0 | 0 / 0 | 0 / 0 |
| doubtful, no complainant named | 14 / 4 | 3 / 0 | 0 / 0 | 10 / 3 | 0 / 0 | 1 / 1 | 0 / 0 |

**Author 2**

| The readings | Matters | a case, no complainant named | a case, a teller named | doubtful, no complainant named | doubtful, a teller named | not a case | not filled |
| --- | --- | --- | --- | --- | --- | --- | --- |
| a case, no complainant named | 30 / 3 | 24 / 3 | 3 / 0 | 3 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| a case, a teller named | 6 / 2 | 1 / 0 | 2 / 2 | 0 / 0 | 1 / 0 | 2 / 0 | 0 / 0 |
| doubtful, no complainant named | 14 / 4 | 4 / 2 | 1 / 0 | 4 / 2 | 0 / 0 | 5 / 0 | 0 / 0 |

## 4. The three lines by each author's own coding

Umar : Uthman, with the one-sided binomial p against Uthman's share of the events in which a caliph acts (27.5%).
"Both": a matter is counted only if both authors count it. "Either": if at least one does. The lines are those of
the paper: clear cases only; with the borderline and the doubtful on both sides; least favourable to a difference
(Umar's clear cases only, Uthman's with every borderline and doubtful one).

**No complainant named**

| Count | The readings | Author 1 | Author 2 | Both | Either |
| --- | --- | --- | --- | --- | --- |
| cases, clear cases only | 30 : 3 (0.009) | 25 : 2 (0.010) | 29 : 5 (0.063) | 21 : 2 (0.028) | 33 : 5 (0.030) |
| cases, with the borderline and the doubtful | 44 : 7 (0.016) | 43 : 7 (0.019) | 36 : 7 (0.064) | 35 : 6 (0.041) | 44 : 8 (0.030) |
| cases, least favourable | 30 : 7 (0.161) | 25 : 7 (0.310) | 29 : 7 (0.186) | 21 : 6 (0.354) | 33 : 8 (0.165) |
| reports, clear cases only | 28 : 3 (0.015) | 23 : 2 (0.017) | 27 : 5 (0.090) | 19 : 2 (0.045) | 31 : 5 (0.043) |
| reports, with the borderline and the doubtful | 42 : 7 (0.023) | 41 : 7 (0.027) | 34 : 7 (0.088) | 33 : 6 (0.059) | 42 : 8 (0.042) |
| reports, least favourable | 28 : 7 (0.212) | 23 : 7 (0.389) | 27 : 7 (0.242) | 19 : 6 (0.445) | 31 : 8 (0.214) |
| stories, clear cases only | 27 : 3 (0.019) | 21 : 2 (0.028) | 25 : 5 (0.127) | 17 : 2 (0.072) | 29 : 5 (0.063) |
| stories, with the borderline and the doubtful | 40 : 7 (0.032) | 39 : 7 (0.039) | 32 : 7 (0.120) | 31 : 6 (0.083) | 40 : 8 (0.059) |
| stories, least favourable | 27 : 7 (0.242) | 21 : 7 (0.478) | 25 : 7 (0.310) | 17 : 6 (0.545) | 29 : 8 (0.273) |
| officials, clear cases only | 21 : 3 (0.071) | 19 : 2 (0.045) | 21 : 4 (0.141) | 16 : 2 (0.091) | 22 : 4 (0.118) |
| officials, with the borderline and the doubtful | 28 : 6 (0.134) | 28 : 6 (0.134) | 26 : 6 (0.182) | 25 : 5 (0.127) | 28 : 7 (0.212) |
| officials, least favourable | 21 : 6 (0.354) | 19 : 6 (0.445) | 21 : 6 (0.354) | 16 : 5 (0.460) | 22 : 7 (0.432) |

**Seen or asked by the caliph himself**

| Count | The readings | Author 1 | Author 2 | Both | Either |
| --- | --- | --- | --- | --- | --- |
| cases, clear cases only | 19 : 2 (0.045) | 15 : 1 (0.041) | 19 : 2 (0.045) | 13 : 1 (0.070) | 21 : 2 (0.028) |
| cases, with the borderline and the doubtful | 28 : 3 (0.015) | 25 : 4 (0.067) | 23 : 3 (0.046) | 20 : 3 (0.087) | 28 : 4 (0.037) |
| cases, least favourable | 19 : 3 (0.107) | 15 : 4 (0.367) | 19 : 3 (0.107) | 13 : 3 (0.319) | 21 : 4 (0.141) |
| reports, clear cases only | 17 : 2 (0.072) | 13 : 1 (0.070) | 17 : 2 (0.072) | 11 : 1 (0.117) | 19 : 2 (0.045) |
| reports, with the borderline and the doubtful | 26 : 3 (0.024) | 23 : 4 (0.098) | 21 : 3 (0.071) | 18 : 3 (0.130) | 26 : 4 (0.055) |
| reports, least favourable | 17 : 3 (0.157) | 13 : 4 (0.478) | 17 : 3 (0.157) | 11 : 3 (0.434) | 19 : 4 (0.199) |
| stories, clear cases only | 16 : 2 (0.091) | 12 : 1 (0.090) | 16 : 2 (0.091) | 10 : 1 (0.150) | 18 : 2 (0.057) |
| stories, with the borderline and the doubtful | 25 : 3 (0.030) | 22 : 4 (0.118) | 20 : 3 (0.087) | 17 : 3 (0.157) | 25 : 4 (0.067) |
| stories, least favourable | 16 : 3 (0.189) | 12 : 4 (0.538) | 16 : 3 (0.189) | 10 : 3 (0.500) | 18 : 4 (0.234) |
| officials, clear cases only | 12 : 2 (0.214) | 11 : 1 (0.117) | 14 : 2 (0.141) | 11 : 1 (0.117) | 14 : 2 (0.141) |
| officials, with the borderline and the doubtful | 18 : 3 (0.130) | 17 : 4 (0.274) | 16 : 3 (0.189) | 15 : 3 (0.227) | 18 : 4 (0.234) |
| officials, least favourable | 12 : 3 (0.374) | 11 : 4 (0.601) | 14 : 3 (0.270) | 11 : 3 (0.434) | 14 : 4 (0.421) |

## 5. The matters on which an author differs from the readings

A matter is listed if an author's class, his answer on a teller (named or not), his answer on the caliph himself
(answer 1 or not) or the side of his response differs from the readings', or if he left it unfilled. Each code is
given as class; how it came; response.

| Case | Matter | Caliph | Official | The readings | Author 1 | Author 2 | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V01 | DUW5 | Umar | Abu Ubaydah ibn al-Jarrah and the army of Syria | doubtful; himself; rebukes | yes; himself; rebukes | yes; himself; rebukes | Author 1: Abu Ubaydah's own letter reports the withdrawal from Hims to Damascus; Umar writes that he disliked their return. Mild: words of disapproval only, addressed to the commander and army together (plural). Close to doubtful. |
| V03 | DUW2 | Umar | Amr ibn al-As | doubtful; himself; explains or persuades | doubtful; himself; explains or persuades (as the readings) | no | Author 1: Two matters in Amr's own letters: (1) asks leave to raid the rest of Ifriqiya; Umar refuses with a reason (no fault). (2) Muslims laid out al-Jiza across the Nile; Umar undoes it with a reason ('do not put water between me and you'). Coded (2): an act undone with no word of fault.; Author 2: A request for permission to campaign receives an instruction/refusal; no fault by Amr is alleged. |
| V04 | OU188 | Umar | Yazid ibn Abi Sufyan | yes; himself; rebukes | doubtful; reached him; rebukes | yes; himself; rebukes (as the readings) | Author 1: 'Balagha Umar' that Yazid eats many dishes; Umar then goes himself to see and warns him ('food after food?... you will be turned from their path'). The rebuke is clear, but the conduct is his own table, not plainly conduct in office: hence doubtful. If counted as office conduct: yes. |
| V05 | OU011 | Umar | Khalid ibn al-Walid | yes; reached him; removes from office | yes; reached him; removes from office (as the readings) | yes; teller named; removes from office | Author 1: R00744: it was written to him from Syria of the 10,000 given to al-Ash'ath, writer not named (if 'from Syria' counts as describing the writer, B=3). R00101/R06008 (Ibn Ishaq) give another cause (Khalid's words; Malik ibn Nuwayra) and say nothing of how. Also halves/assesses his wealth (penalises) - removal is later in list D. |
| V06 | OU038 | Umar | a judge of Syria | yes; himself; removes from office | doubtful; himself; removes from office | doubtful; himself; removes from office | Author 1: The judge tells Umar his own dream (with the moon against the sun); Umar: 'you will never work for me again'. The judge holds office, but the matter is a dream, not conduct in office: hence doubtful.; Author 2: The judge's expressed side in a dream is doubtfully conduct in office; Umar nevertheless bars him from further service. |
| V07 | OU228 | Umar | al-Walid over the Taghlib | yes; reached him; removes from office | yes; reached him; removes from office (as the readings) | doubtful; reached him; removes from office | Author 1: His verses threatening the Taghlib 'reached Umar' (no teller named); Umar feared he would fall on them and removed him. The fault is a threat toward those he governs.; Author 2: Umar removes him to avert anticipated provocation; no completed misconduct by the official is described. |
| V09 | DUW10 | Umar | Utbah ibn Farqad | doubtful; reached him; explains or persuades | doubtful; reached him; explains or persuades (as the readings) | no | Author 1: It reached Umar (no teller) that 'they' broke the fast on seeing the crescent late in the day; he writes the rule to Utbah, with no word of blame. Utbah's own part is not stated ('they' saw and broke fast): the act is undone for the future, no fault named.; Author 2: This is a legal instruction on how to treat a moon sighting; no fault by Utbah is alleged. |
| V10 | OU138 | Umar | the author of the verses | yes; reached him; removes from office | doubtful; reached him; removes from office | yes; reached him; removes from office (as the readings) | Author 1: His verses (drinking with companions at the ruined palace) reached Umar, who said 'yes, by God, it grieves me' and removed him. The fragment does not name him or his post ('wa-'azalahu' implies one). Removal is plain, but the conduct is his verses/drinking, doubtfully conduct in office. Rest of passage is about other men and a later caliph. |
| V11 | NU4 | Umar | Amr ibn al-As | yes; himself; rebukes | yes; himself; rebukes (as the readings) | yes; not said; rebukes | Author 1: Umar himself found the kharaj slow (istabta'a) and writes a sharp letter: Amr's excuses, his 'bad agents', 'I will not accept less', 'I have a cure for this'. Threat and blame, no penalty told in this passage. |
| V12 | NU1 | Umar | Mu'adh ibn Jabal | yes; himself; rebukes | doubtful; himself; explains or persuades | yes; himself; explains or persuades | Author 1: Mu'adh himself sends a third, then half, then all of the sadaqa. Umar objects with his reason ('I did not send you as a collector... take from the rich and return to their poor'): he queries the official's choice; no word that a fault was done. Mu'adh's defence (no one would take it) closes the passage; Umar's reply to it is not told. |
| V14 | BW3 | Uthman | Abd al-Rahman ibn Rabi'ah | doubtful; not said; explains or persuades | no | doubtful; not said; rebukes | Author 1: An instruction: Uthman writes to Abd al-Rahman to hold back and not throw the Muslims into danger, giving as reason that many of the people are pampered. No act of his is taken up. He then went on to Balanjar regardless; no response of Uthman told. Could be read as doubtful if the order forbids his habit of raiding deep.; Author 2: Uthman's letter is a prospective warning not to press forward; the account says Abd al-Rahman ignored it but gives no later caliphal response. |
| V16 | DUW11 | Umar | Utbah ibn Ghazwan | doubtful; not said; removes from office | yes; not said; removes from office | yes; not said; removes from office | Author 1: Utbah 'stayed months not raiding', so Umar sends Abd al-Rahman (or Abd Allah) ibn Sahl over his post, then writes to al-Ala' 'I have given you his post'. No word of blame; the link is the 'fa'. Both replacements died before arriving and Utbah then raided, so the removal never took effect. How Umar knew is not said.; Author 2: Utbah remained inactive for months and Umar sent a replacement; the passage does not say how Umar learned of the delay. |
| V19 | OU185 | Umar | Yazid ibn Abi Sufyan | yes; himself; rebukes | doubtful; himself; penalises or exiles | yes; himself; rebukes (as the readings) | Author 1: Umar, in Syria, is invited to Yazid's meal, sees the curtained house himself, tears the curtains down: 'do you clothe walls with what would shield people from heat and cold?'. Blame is clear, but the conduct is his house, doubtfully conduct in office (no word of public money). Tearing down his curtains (destroying his goods) taken as penalty, as in V41; otherwise rebukes. |
| V21 | DUW6 | Umar | Abd Allah ibn Mas'ud | doubtful; himself; explains or persuades | doubtful; himself; explains or persuades (as the readings) | no | Author 1: Umar hears a man recite 'atta hin' and asks himself 'who taught you this?' ('Ibn Mas'ud'). He writes to Ibn Mas'ud to teach in the tongue of Quraysh, not Hudhayl, giving the reason. No word of fault; his post is not named in the passage. If the reciter's answer counts as a teller, B=3.; Author 2: This is an instruction about Qur'anic recitation; no fault by Ibn Mas'ud is alleged. |
| V22 | TU2 | Umar | Jarir ibn Abd Allah | yes; teller named; explains or persuades | doubtful; teller named; explains or persuades | no | Author 1: Al-Muthanna (named) writes to Umar intriguing against Jarir ('yamhalu bi-Jarir'); Umar answers that he would not set him over a Companion of the Prophet, then puts both under Sa'd. An accusation is made, but its content is not given, so conduct in office is doubtful. Umar defends Jarir = explains or persuades.; Author 2: A complaint is made about Jarir, but Umar only reorganises command under Sa'd; no fault by Jarir is taken up. |
| V23 | BU1 | Umar | the leader of a foot expedition under Abu Musa | doubtful; reached him; removes from office | yes; reached him; removes from office | yes; reached him; removes from office | Author 1: It 'reached Umar' (no teller) that the foot party left a worn-out man, who called 'Ya Umarah'. Umar has Abu Musa send the leader, beats him with a spear-shaft ('Muhlik'), and writes: do not employ him while you hold office for us. Beating (penalises) and bar from office: removal is later in list D. |
| V24 | OU120 | Umar | Utbah ibn Ghazwan | yes; teller named; rebukes | yes; teller named; rebukes (as the readings) | doubtful; teller named; rebukes | Author 1: Utbah left Mujashi' (a Bedouin) over Basra; al-Mughira (named) writes of his victory, and Umar confronts Utbah with it: 'you set a man of the tents over the townsmen?'. Close to doubtful (an appointment questioned and undone). If Mughira's victory letter is not counted as telling, B=1 (Utbah's own answer). R00468: Umar sends Utbah back to his post; R09022 gives al-Mughira Basra with no word of Utbah's death (could be read as removal).; Author 2: Umar questions the interim appointment and criticizes the choice of an official from the desert; no explicit misconduct is alleged. One telling identifies al-Mughira's letter. |
| V25 | OU151 | Umar | Khalid ibn al-Walid | yes; reached him; removes from office | doubtful; reached him; removes from office | yes; reached him; rebukes (as the readings) | Author 1: R00739: 'it reached Umar' (no teller) that Khalid rubbed himself in the bath with a paste kneaded with wine; Umar writes in blame and warning; Khalid answers that it was no longer wine; Umar: 'the family of al-Mughira are afflicted with coarseness'. R08887 (al-Waqidi): for anointing with something containing wine Umar removed him - but the teller adds it is not established. Latest in list D taken (removal), per rule 7. The conduct is private (the bath), doubtfully conduct in office.; Author 2: The main telling reports a warning/rebuke. Another telling says he was removed, but expressly calls that report unestablished. |
| V27 | OU239 | Umar | Abu Musa al-Ash'ari | yes; himself; penalises or exiles | yes; himself; penalises or exiles (as the readings) | yes; teller named; penalises or exiles | Author 1: Umar himself sees the rug at his wife Atikah's and asks where it came from; she names Abu Musa. Umar strikes her head with it, has Abu Musa brought ('and tire him'), asks why he gives gifts to his wives, strikes it over his head, gives it back. A governor's gift to the caliph's household: taken as conduct in office (his post is not named in the passage). |
| V28 | TU1 | Umar | Sa'd ibn Abi Waqqas | yes; teller named; lets pass or pardons | yes; teller named; accepts and changes (as the readings) | no | Author 1: Jarir (named), sent by Sa'd, tells Umar the verses against Sa'd and his favourites Zabra' and Ibn al-Simt; Umar: 'has he done it? how do people obey him?'; on hearing they pray and pay zakat, keeps Sa'd but has Zabra' and Shurahbil sent away (one held in Medina, one sent to Syria). Toward Sa'd himself no step is taken (lets pass or pardons). Caution: al-Ash'ath had urged Jarir to speak against Shurahbil.; Author 2: The report prompts questions about obedience, but no fault by Sa'd is alleged; the later order concerns Zabra and Sharhabil. |
| V31 | TU3 | Umar | Sa'd ibn Abi Waqqas | yes; teller named; rebukes | yes; teller named; rebukes (as the readings) | yes; himself; rebukes | Author 1: Sa'd took from Zuhrah the spoil of al-Jalinus for not waiting for his leave; 'wa-takataba' (the two wrote, i.e. Sa'd and Zuhrah) - Zuhrah is named among the writers, so B=3 (if only Sa'd's own letter is meant, B=1). Umar blames Sa'd sharply ('you set out to break his horn and spoil his heart!') and orders the spoil returned plus 500 extra in his stipend. Rebuke with reversal: rebukes is later in list D than accepts and changes. |
| V32 | DUW4 | Umar | Abu Ubaydah ibn al-Jarrah | doubtful; himself; declines | doubtful; himself; explains or persuades | doubtful; himself; declines (as the readings) | Author 1: Abu Ubaydah's own letter reports that he sent troops into the lands of the Byzantine king; Umar: 'do not! it is not my view'; recall your horse and stay where you are until the year is out and we see. An act countermanded with no word of fault. Brief reason (wait and see) = explains or persuades.; Author 2: Umar forbids Abu Ubaydah's proposed advance and orders a recall, but does not expressly blame him for a completed fault. |
| V34 | DUW8 | Umar | Amr ibn al-As | doubtful; reached him; declines | doubtful; reached him; accepts and changes | no | Author 1: Some villages of Egypt (Umm Dunayn, Balhib) had a covenant; 'when Umar heard of it' (no teller) he wrote to Amr to give them the choice of Islam or to send them back to their villages. Amr's act (taking them) is implied, not stated; undone with no word of fault and no reason. 'Accepts and changes' as acting on the covenant-holders' claim; doubtful fit.; Author 2: Umar gives directions on the status of Egyptian villages and conversion; no fault by Amr is alleged. |
| V35 | BT1 | Uthman | Abd Allah ibn Amir | doubtful; not said; rebukes | doubtful; not said; rebukes (as the readings) | yes; not said; rebukes | Author 1: Ibn Amir leaves al-Ahnaf over Khurasan and enters ihram for hajj from Khurasan; Uthman writes threatening him and calling him weak ('you exposed yourself to trial'); on arrival tells him to give to his kin of Quraysh. Blame is clear, but the act (ihram from afar) is doubtfully conduct in office. How Uthman learned is not said. |
| V37 | TT1 | Uthman | Humran ibn Aban | yes; teller named; penalises or exiles | doubtful; himself; penalises or exiles | yes; teller named; penalises or exiles (as the readings) | Author 1: Humran wrote at Uthman's dictation the covenant naming Abd al-Rahman as successor, then told Abd al-Rahman. When Abd al-Rahman came, Uthman himself asked 'did Humran tell you?' (Abd al-Rahman: yes) - if that answer counts as a teller, B=3. Uthman: 'you will never live with me again', and put him out. Humran is the caliph's scribe/household man, doubtfully an office as the sheet defines it. Expulsion = sent away against his wish; it may also end his post (removal), which the passage does not state.; Author 2: Abd al-Rahman reports that Humran told him about the succession. Uthman orders Humran out of his household; formal dismissal from an office is not stated. |
| V38 | DUW1 | Umar | those addressed after the stabbing, as a group | doubtful; himself; rebukes | doubtful; himself; rebukes (as the readings) | yes; teller named; rebukes | Author 1: Umar had written to the commanders of the armies not to bring adult captives to Medina. Stabbed, he asks 'who did this?'; told al-Mughira's slave, he says 'did I not tell you... you overrode/disobeyed me'. The reproach is to many ('you', the group), to none as holder of an office. |
| V39 | DUW7 | Umar | Urwah ibn Zayd al-Khayl | doubtful; himself; lets pass or pardons | doubtful; himself; lets pass or pardons (as the readings) | doubtful; himself; no response reported | Author 1: Urwah leaves his brother in charge and comes himself with news of the victory. Umar: 'why did you not stay and send someone?'; Urwah: I left my brother and wanted to bring it myself; Umar names him al-Bashir. Leaving the post is queried, no word of fault. The 'halla' could be read as a mild rebuke (then C=rebukes).; Author 2: Umar asks why he came in person instead of sending a report; no clear blame or further action is reported. |
| V40 | OU170 | Umar | Sa'd ibn Abi Waqqas | yes; reached him; rebukes | yes; reached him; rebukes (as the readings) | yes; teller named; lets pass or pardons | Author 1: R00679: people alleged Sa'd said 'the noise is quiet now'; 'it reached Umar' with the name 'Sa'd's palace' - Umar later speaks of 'those who reported against him and whoever conveyed it to me', unnamed (the people's claim is described, but not as told to Umar; if counted, B=3). R09164: 'it reached Umar' that Sa'd hung a door. Umar sends Muhammad ibn Maslamah to burn the door, with a letter of blame ('the palace of ruin', do not bar people from their rights). Sa'd swears he did not say it and Umar believes him (lets pass on the saying). Burning the door of the governor's palace taken as undoing, not a penalty on Sa'd's own goods.; Author 2: Umar first orders the door burned, then hears Muhammad ibn Maslamah's report of Sa'd's oath and accepts Sa'd's denial. |
| V41 | DUW9 | Umar | Mujashi' ibn Mas'ud | doubtful; reached him; declines | doubtful; reached him; penalises or exiles | doubtful; reached him; rebukes | Author 1: 'It reached Umar' (no teller) that Mujashi''s wife (al-Khudayra') was adorning her house; Umar writes binding him to tear down her curtains before the letter leaves his hand, and he does so at once. No word of blame. The conduct is his wife's house, doubtfully conduct in office. Destruction of his goods taken as penalty; if not, the order fits no value well.; Author 2: The reported conduct concerns Mujashi's wife; Umar orders Mujashi to tear down furnishings, but no act by Mujashi himself is stated. |
| V44 | OU262 | Umar | Qudamah ibn Maz'un | yes; teller named; rebukes | doubtful; teller named; penalises or exiles | yes; teller named; penalises or exiles (as the readings) | Author 1: Al-Jarud and the man of Banu Riyah (named/described) come with men of Bahrain and testify that Qudamah drank wine (on the raid he led, wine found in an open house). Umar first curses and threatens the witnesses (al-Jarud: kill, confine or strike from the stipend), then hears them and orders Abu Hurayrah to flog Qudamah if it is true; the poem has Umar's lash. 'Repent to God'. The fault is drinking, doubtfully conduct in office (if the raid counts: yes). Removal not told in this passage. |
| V45 | OU054 | Umar | Khalid ibn al-Walid | yes; reached him; rebukes | doubtful; reached him; rebukes | yes; reached him; removes from office (as the readings) | Author 1: 'When what Khalid said reached Umar' (no teller): 'I shall remove Khalid, so that he knows God helps His religion, not he'. The words are not given in the fragment, so whether it is conduct in office is doubtful. A declared resolve/threat to remove; the removal itself is not told here. |
| V46 | NUW1 | Umar | Hurqus ibn Zuhayr | yes; reached him; rebukes | doubtful; reached him; explains or persuades | doubtful; reached him; rebukes | Author 1: 'It reached Umar' (no teller) that Hurqus camped on a steep hill hard for people to reach. Umar writes: come down to easy ground, do not burden a Muslim or a protected person; with counsel. Forbids his choice for the future with a reason, no word that a fault was done. Rest is about Siffin and Nahrawan.; Author 2: Umar advises him to move to an easier location and avoid hardship; no completed fault is expressly alleged. |
| V47 | BW1 | Uthman | Abd Allah ibn Amir | doubtful; reached him; rebukes | doubtful; reached him; rebukes (as the readings) | yes; reached him; rebukes | Author 1: Ibn Amir sent Ali 3,000 dirhams and a robe; Ali's remark 'reached Uthman' (no teller). Uthman: 'God make your judgement ugly! you send Ali 3,000?'; Ibn Amir: I did not want to overdo it without your view; Uthman: overdo it - he sends 20,000. Then the Ansar's words reach him and he tells Ibn Amir to guard his honour and give to them; then 'return to your post'. Gifts to his kin at Uthman's own bidding: doubtfully conduct in office.; Author 2: The text says the matter reached Uthman but does not identify who reported it. |
| V50 | BU2 | Umar | the scribe of Abu Musa | doubtful; himself; removes from office | doubtful; himself; removes from office (as the readings) | yes; himself; removes from office | Author 1: Umar himself sees the slip ('min Abu Musa') in the letter the scribe wrote to him. R09028/R03590: 'strike your scribe one lash and remove him from your work'; R03592: one lash and take another scribe. A governor's scribe is doubtfully an office under the caliph as the sheet lists them. Lash (penalises) and removal: removal is later in list D. |
| V52 | DUW3 | Umar | Utbah ibn Ghazwan | doubtful; himself; declines | no | no | Author 1: Instructions only: Umar's charge to Utbah on sending him; Utbah writes describing his camp and Umar answers 'gather the people in one place, do not scatter them'. No act of his is blamed or undone. The closing 'he stayed months without raiding' gets no response in this passage (cf. V16).; Author 2: Appointment and operational direction to consolidate the troops; no fault is reported. |
| V53 | OT213 | Uthman | al-Harith ibn al-Hakam over the market | yes; teller named; lets pass or pardons | yes; teller named; declines | yes; teller named; declines | Author 1: Jabalah ibn Amr al-Sa'idi (named) confronts Uthman: 'you gave al-Harith ibn al-Hakam the market...'; the passage says al-Harith bought imports at his own price, levied the stall-places and did wrong, and Uthman 'was spoken to about taking the market from him, and did not'. Refusal with no reason given. |
| V55 | BU3 | Umar | Mu'adh ibn Jabal | doubtful; himself; lets pass or pardons | doubtful; himself; penalises or exiles | doubtful; himself; lets pass or pardons (as the readings) | Author 1: Umar himself asks Mu'adh about the money he got from Yemen; Mu'adh: the Prophet made it lawful to him and Abu Bakr let it be; Umar leaves it. After Mu'adh tells him his dream, Umar: divide it in two and give half to the Muslims, and he does. The money comes from his earlier post; the passage does not show him holding an office under Umar at the time: doubtful. First let pass, then half taken: penalises is later in list D.; Author 2: Umar questions Mu'adh about wealth from Yemen; Mu'adh cites earlier authorisation. Umar first leaves it, then orders half distributed after Mu'adh reports a dream. The selected response follows the list-D priority rule. |
| V56 | OT230 | Uthman | Marwan ibn al-Hakam | yes; himself; rebukes | doubtful; himself; rebukes | yes; himself; rebukes (as the readings) | Author 1: A general account, not one matter: Marwan, Uthman's scribe, would dispute with the Companions in Uthman's presence and Uthman 'would turn him back from it and scold him'; he also carried people's talk to Uthman, who believed some and rejected some. A scribe is doubtfully an office as the sheet lists them, and the conduct is habitual and unspecified. People's resentment is aimed at Uthman, not at a named act of Marwan. |
| V58 | OU119 | Umar | Amr ibn al-As | yes; himself; penalises or exiles | yes; reached him; penalises or exiles | yes; himself; penalises or exiles (as the readings) | Author 1: Umar writes that 'goods, slaves, vessels and animals have spread abroad for you' (fashat laka fashiyah) that he did not have on taking Egypt - taken as hearsay reaching him, no teller (could be read as B=4: not said; the passages also say Umar recorded his governors' wealth on appointment). Amr's answer is blamed ('I think ill of you') and Muhammad ibn Maslamah is sent to halve his wealth, which he does. Not removed. |

Matters on which an author differs from the readings: author 1 23 of 59, author 2 28 of 59; on 12 both differ.
