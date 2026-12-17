# Dating pass: results

Built by `python -I method/scripts/dating_pass.py . apply` from `analysis/dating-pass/decisions.csv` under the frozen rule `method/dating-pass-rule.md`. Exploratory; the told layer; the first coding of the instruments.

## The 52 episodes

- early: 0
- late: 15
- on the cut: 21
- no anchor: 16
- conflict: 0

## Test 1: the order of the two steps (level D)

Dated events: Umar 18-23 248; Uthman 24-29 78; 30-35 299. Placed episodes: early 0, late 15. Not placed (on the cut, no anchor, conflict): 37. Other undated or crossing events of Uthman: 204.

| the other undated events | handover | Uthman early to late | order |
| --- | --- | --- | --- |
| left out | 42.9 | 25.4 | turns round |
| spread as the dated ones are (21% early), median of 300 draws | 35.5 | 18.7 | turns round in 100% of draws |
| all late | 42.9 | 26.6 | turns round |
| all early | 30.0 | 30.6 | holds |

Every episode not placed is put in the first half in this table (the worst case for thesis A).

Each episode not placed put in the first half with the chance its range gives (no anchor or conflict: one in two), the other undated events spread as the dated ones are: the order turns round in 99.1% of 2,000 draws.

## Test 2: critic episodes a year

| | lowest | highest | a year, lowest | a year, highest |
| --- | --- | --- | --- | --- |
| 24-29 | 6 | 43 | 1.0 | 7.2 |
| 30-34 | 28 | 77 | 5.6 | 15.4 |
| 30-35 | 107 | 144 | 17.8 | 24.0 |

## Checks beside the rule (added after the decisions were written; not part of the frozen rule)

- **By the census's own rule for periods** (a range goes to a half when three quarters of its years lie in it, `assign_periods.py`): early 4, late 17, not placed 31.
- **Placements that rest on a judgement of the lead** (marked y): 5 (28, 31, 33, 39, 44). With these set aside (treated as having no anchor):
  the order turns round in 99.8% of 2,000 draws (chances as in test 1).

## What follows, by the rule

Fewer than ten are placed early, but the worst case turns the order in at least one variant: thesis A is not settled, and the paper may not rest on the order of the two steps. Test 2 does not hold (the highest rate for 24-29 is not below the lowest for 30-34).

## The decisions

| No. | Event | Range | Placement | Anchors |
| --- | --- | --- | --- | --- |
| 1 | EV-BOT-ALL-01-E78 | 35-35 | late | A1, EV-UTH-DIS-Madina-04-E04 (annal 35), same case in module R, Amr calls on Uthman to repent after the Egyptians turn back |
| 2 | EV-UTH-DIS-Kufa-01-E12 | 24-35 | no anchor |  |
| 3 | EV-UTH-DIS-Kufa-01-E13 | 24-35 | no anchor |  |
| 4 | EV-UTH-DIS-Kufa-01-E28 | 24-35 | no anchor |  |
| 5 | EV-UTH-DIS-Madina-01-E09 | 24-32 | on the cut | A3, K44, death of Abd al-Rahman ibn Awf, 32, Ibn Awf sends his reproach and meets al-Walid |
| 6 | EV-UTH-DIS-Madina-01-E12 | 24-32 | on the cut | A3, K44, death of Abd al-Rahman ibn Awf, 32, Ibn Awf swears never to speak to Uthman |
| 7 | EV-UTH-DIS-Madina-01-E54 | 32-33 | late | A3, death of Ibn Mas'ud: Ibn Sa'd (local text, page mark 3/117) 32, al-Baladhuri 5/525 no. 1368 (al-Waqidi) 32, al-Baladhuri 11/225 32, Khalifah annal 32 (page mark 1/165-166), al-Baladhuri 5/525 «قبل مقتل عثمان بسنتين»  |
| 8 | EV-UTH-DIS-Madina-01-E57 | 29-33 | on the cut | A3, Ibn Mas'ud's death, core 32-33, «فلم يبرح المدينة حتى توفي قبل مقتل عثمان بسنتين، وكان مقيما بالمدينة ثلاث سنين» |
| 9 | EV-UTH-DIS-Madina-01-E62 | 25-35 | on the cut | A1, EV-UTH-OFF-genera-01-E11 (cue-probable 25-35), same case in module R, the objections listed by al-Zuhri |
| 10 | EV-UTH-DIS-Madina-01-E73 | 24-32 | on the cut | A3, K42, death of Abu Dharr, 31-32, Abu Dharr alive in Madinah |
| 11 | EV-UTH-DIS-Madina-01-E74 | 24-32 | on the cut | A3, K42, death of Abu Dharr, 31-32, Abu Dharr gives rulings |
| 12 | EV-UTH-DIS-Madina-02-E15 | 29-30 | on the cut | A1, EV-UTH-OFF-Madina-01-E49 (cue-probable 29-30), same case in module R, the talk of the people about al-Walid (K40) |
| 13 | EV-UTH-DIS-Madina-02-E20 | 24-35 | no anchor |  |
| 14 | EV-UTH-DIS-Madina-02-E24 | 32-33 | late | A3, death of al-Abbas: Ibn Sa'd (page mark 4/21) Rajab 32, al-Baladhuri (page mark 4/21, al-Waqidi) Ramadan 32, Khalifah annal 33 (page mark 1/167), core 32-33, «فما مرت جمعة حتى مات» |
| 15 | EV-UTH-DIS-Madina-02-E25 | 24-33 | on the cut | A3, death of al-Abbas, core 32-33, al-Abbas pleads with Uthman for Ali |
| 16 | EV-UTH-DIS-Madina-02-E36 | 25-35 | on the cut | A1, EV-UTH-DIS-Madina-03-E35 (cue-probable 25-35), same case in module R, the banishment of the young men and the beating of Ammar |
| 17 | EV-UTH-DIS-Madina-02-E61 | 24-35 | no anchor |  |
| 18 | EV-UTH-DIS-Madina-02-E67 | 24-35 | no anchor |  |
| 19 | EV-UTH-DIS-Madina-02-E69 | 24-33 | on the cut | A3, death of al-Abbas, core 32-33, al-Abbas carries Ali's request to Uthman |
| 20 | EV-UTH-DIS-Madina-02-E78 | 24-35 | no anchor |  |
| 21 | EV-UTH-DIS-Madina-03-E02 | 35-35 | late | A1, EV-UTH-DIS-Madina-04-E62 (cue-firm 35) and EV-UTH-DIS-Madina-05-E20 (annal 35), same case in module R, Talha comes to Uthman and is rebuked |
| 22 | EV-UTH-DIS-Madina-03-E17 | 32-33 | late | A3, death of al-Abbas, core 32-33, «فما كانت جمعة حتى هلك» |
| 23 | EV-UTH-DIS-Madina-03-E18 | 24-35 | no anchor |  |
| 24 | EV-UTH-DIS-Madina-03-E34 | 35-35 | late | A1, EV-UTH-DIS-Madina-05-E17 (annal 35), same case in module R, Uthman answers the Kufans and Basrans and declines to kill them |
| 25 | EV-UTH-DIS-Madina-03-E35 | 25-35 | on the cut | A2, K31, Amr removed from Egypt (25-27), «وكان عمرو بن العاص واجدا على عثمان لعزله إياه عن مصر» |
| 26 | EV-UTH-DIS-Madina-03-E42 | 35-35 | late | A1, EV-UTH-DIS-Madina-04-E04 (annal 35), same case in module R, Amr calls on him to repent; A2, K49, «فحملوه فأدخلوه الدار. قال أبو حبيبة: فكان آخر ما رأيته فيه» |
| 27 | EV-UTH-DIS-Madina-03-E46 | 25-30 | on the cut | A1, EV-UTH-OFF-Kufa-01-E13 and EV-UTH-OFF-genera-01-E22 (cue-probable 25-30), same case in module R, Uthman disciplines and imprisons Dabi ibn al-Harith |
| 28 | EV-UTH-DIS-Madina-03-E56 | 35-35 | late | A2, K49, the groups who came against Uthman, «كان منا رجل ممن خرج إلى عثمان رضي الله عنه ينكر عليه سيرته، فشق إداوة من ماء - أتي بها عثمان» |
| 29 | EV-UTH-DIS-Madina-03-E59 | 24-35 | no anchor |  |
| 30 | EV-UTH-DIS-Madina-03-E65 | 24-35 | no anchor |  |
| 31 | EV-UTH-DIS-Madina-03-E71 | 30-35 | late | A2, K41, K45, K46: every banishment on the card is in 30 or later, «كما سيرت خيار الناس»; A2, K37, Ibn Amir appointed 28-29, «وعبد الله بن عامر بن كريز تخيرته» |
| 32 | EV-UTH-DIS-Madina-04-E36 | 24-35 | no anchor |  |
| 33 | EV-UTH-DIS-Madina-04-E45 | 35-35 | late | A2, K49, the siege, Sa'd: «الجهاد مع عثمان واجب», sent out to the people, pelted, al-Ashtar restrains them |
| 34 | EV-UTH-DIS-Madina-04-E52 | 35-35 | late | A1, EV-UTH-DIS-Madina-05-E25 (stated 35) and other stated tellings of 35, same case in module R, «أشرف عليهم عثمان من القصر» |
| 35 | EV-UTH-DIS-Madina-05-E10 | 35-35 | late | A1, EV-UTH-DIS-Madina-02-E11 (stated 35), same case in module R, a man demands the Book of God at the Friday sermon |
| 36 | EV-UTH-DIS-Madina-05-E31 | 34-34 | late | A1, EV-BOT-ALL-01-E41 (stated 34), same case in module R, Uthman answers that they accepted the like from Ibn al-Khattab |
| 37 | EV-UTH-DIS-genera-01-E19 | 25-30 | on the cut | A1, EV-UTH-OFF-Madina-01-E11 (cue-probable 25-30), same case in module R, the summons and treatment of Ibn Mas'ud |
| 38 | EV-UTH-DIS-genera-01-E48 | 24-35 | no anchor |  |
| 39 | EV-UTH-DIS-genera-01-E82 | 31-35 | late | A2, K42, Abu Dharr's death in exile (31-32), «منعت العطاء عن الذين نفيتهم حتى ماتوا في بلاد الغربة» |
| 40 | EV-UTH-OFF-Arabia-01-E10 | 24-35 | no anchor |  |
| 41 | EV-UTH-OFF-Egypt-01-E05 | 25-35 | on the cut | A2, K31, Amr removed from Egypt (25-27), «قمل درعك مذ عزلتك عن مصر» |
| 42 | EV-UTH-OFF-Egypt-01-E21 | 34-35 | late | A1, EV-UTH-OFF-Egypt-01-E20 and EV-UTH-DIS-Egypt-01-E09 (cue-probable 34), same case in module R, Ammar sent to Egypt; A2, B11, Ibn Abi Sarh in post, Ibn Abi Sarh writes about Ammar's presence in Egypt |
| 43 | EV-UTH-OFF-Kufa-01-E08 | 26-30 | on the cut | A2, K40, al-Walid's removal (29-30), «فبعث إليه عثمان، فلما قدم أمر به سعيد ابن العاص»; A1, EV-UTH-DIS-Kufa-01-E16 (stated 26), same case in module R, the killing of the sorcerer, told first in the same report |
| 44 | EV-UTH-OFF-Kufa-01-E15 | 25-30 | on the cut | A1, EV-UTH-OFF-Kufa-01-E16 (cue-probable 25-30), Ibn Mas'ud leaves Kufa for Madinah; A3, Ibn Mas'ud's death, core 32-33, alive |
| 45 | EV-UTH-OFF-Kufa-01-E28 | 24-35 | no anchor |  |
| 46 | EV-UTH-OFF-Madina-01-E04 | 25-35 | on the cut | A1, EV-UTH-OFF-genera-01-E11 (cue-probable 25-35), same case in module R, the objections listed by al-Zuhri |
| 47 | EV-UTH-OFF-Madina-01-E06 | 24-33 | on the cut | A3, Ibn Mas'ud's death, core 32-33, Uthman visits him in his illness |
| 48 | EV-UTH-OFF-Madina-01-E15 | 29-30 | on the cut | A2, K40, the wine charge against al-Walid (29-30), «ما له أجن؟ قالوا: لا، ولكنه سكر» |
| 49 | EV-UTH-OFF-Madina-01-E16 | 29-35 | on the cut | A1, EV-UTH-OFF-Kufa-01-E17 (cue-probable 29-35), same case in module R, Ka'b ibn Abdah's letter and punishment |
| 50 | EV-UTH-OFF-Madina-01-E28 | 24-35 | no anchor |  |
| 51 | EV-UTH-OFF-Madina-01-E37 | 24-35 | no anchor |  |
| 52 | EV-UTH-OFF-Madina-01-E49 | 29-30 | on the cut | A2, K40, al-Walid's flogging and removal (29-30), «من أمر هذا الرجل الوليد بن عقبة، فسنأخذ فيه إن شاء الله بالحق، فدعا عليا وأمره بضربه» |
