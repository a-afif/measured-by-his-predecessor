# Reception tests O, S and P: results (29 Nov 2026, night)

Rule: `method/reception-tests-rule.md` (frozen) with amendments 1–3, each written before the codes it governs were made. The question, from the user: Sunni scholarship respects both caliphs and ranks Umar above Uthman, and keeps an unspoken restraint about Uthman. Could that restraint have shaped the compilers and the modern graders, and so the paper's two layers?

## O. The compilers' own statements that they left things out

**What was read.**
- 632 places in the 27 OpenITI texts where a frozen list of phrases occurs, each coded by blind readers (Claude Sonnet 5.5, `claude -p`; frozen sheet `method/omission-reading-sheet.md`).
- The main session read on the page every hit coded as an omission of reports for sensitivity (19), every omission touching a reign (12), the "not an omission" hits near the caliphs' names (61), and a 10% sample of the rest (61, seed 20261130).
- Settled codes: `analysis/reception/O-decisions.csv`.
- Measures: `analysis/reception/O-measures.md` (`method/scripts/omission_measures.py`).

**Agreement of two blind readings** (O01, O07; 116 passages; `O-agreement.md`):
- omission or not 98% (kappa 0.91);
- reason 98% (0.91);
- matter 93% (0.91);
- sensitive report 99% (0.88).

**Misses.** One sensitive omission was coded by the reader as "no reason given" and was corrected on the page (al-Tabari 4/283). None was found in the 10% sample.

**Result.** The compilers say they left matter out for sensitivity in 17 affairs:

| Period | Affairs (own / copies) | Where |
|---|---|---|
| Umar's reign | 0 / 0 | |
| Uthman's reign | 3 / 1 | al-Tabari 4/283 and 4/286 (Abu Dharr's removal from Syria: «كرهت ذكر أكثرها», «أمورا شنيعة، كرهت ذكرها»); 4/356 (al-Waqidi's account of why the Egyptians marched: «أعرضت عن ذكره كراهة مني لبشاعته»); 4/365 (the pretexts his killers gave: «فأعرضنا عن ذكر كثير منها لعلل دعت إلى الإعراض عنها»). Copy: Ibn al-Athir 2/483–484 on Abu Dharr |
| Ali's reign | 4 / 1 | Khalifah; al-Tabari 4/557 (the letters of Muhammad ibn Abi Bakr and Mu'awiya, «مما لا يحتمل سماعها العامة»); Ibn Abd al-Barr (Hudhayfa on Abu Musa); Ibn Kathir (Ammar on Ali, possibly al-Haytham's voice). Copy: Ibn al-Athir |
| Prophet's lifetime, later, other | 2 / 0, 3 / 1, 2 / 0 | |

All four of al-Tabari's statements on Uthman's reign were read on the printed page (Dar al-Turath edition).

**Outcomes fixed in advance.**
1. Umar's reign 0, Uthman's reign 4. The rule allows the claim that the stated restraint fell on Uthman's reign.
2. Outside al-Tabari, Uthman's reign has one affair, and it is a copy of al-Tabari. **So the paper says: the stated omissions are al-Tabari's (and whoever copies him), not a general practice.**
3. An omission shows that harsher accounts circulated and were judged unfit to repeat, not that they were true.

**What else the reading shows.**
- **Where the omitted accounts survive.** The matter al-Tabari held back is not lost. Al-Waqidi's account of the Egyptians stands in al-Baladhuri's *Ansab* (through Ibn Sa'd, nos. 1412–1414) and in Ibn Sa'd. The harsh telling of Abu Dharr's removal stands in al-Ya'qubi («احمله على قتب بغير وطاء»; page marks of al-Ya'qubi cannot be cited) and in *Ansab* nos. 1390–1393.
- **Ibn al-Athir names and answers what al-Tabari left out.** He names the matter (Mu'awiya's insults and threat, the journey without a saddle cloth, the exile «على الوجه الشنيع») and says «لا يصح النقل به، ولو صح لكان ينبغي أن يعتذر عن عثمان». So the restraint is joined to a verdict on the reports and to an excuse given in advance.
- **The omission is partial.** At 4/365, right after saying he left out many of the pretexts, al-Tabari gives several through al-Waqidi (the alms camels given to the Banu al-Hakam; Jabalah's insult).
- **The same restraint covers Ali's reign.** There the omitted matter touches Companions on both sides of the civil war.
- **Al-Tabari's base.** He names Umar in 1,178 paragraphs and Uthman in 739. Yet all three of his own sensitive omissions about the two reigns fall in Uthman's. If omissions fell evenly by naming paragraph, the chance of that is about 0.06 (a rough guide only).
- **Not counted** (the frozen rule takes the author's voice only):
  - a transmitter's «تكلم بكلمة أكره ذكرها» on the siege (Ibn Shabba);
  - the creed formula «الكف عن مساوئ أصحاب رسول الله», set beside the ranking «أبو بكر ثم عمر ثم عثمان ثم علي» (Ibn Asakir, the Ibn Ukkashah creed; his standing to be checked before any use);
  - Ibn Abi Shaybah's chapter heading «ما ذكر في الكف عن أصحاب النبي».

## P. The tradition's own stated position

Read on the page and logged in `analysis/reception/part-P-tradition.md`:

- **P1. The ranking and its ground.**
  - Ibn Umar's ranking in al-Bukhari no. 3655.
  - Ibn Mas'ud on the choice of Uthman: «أمرنا خير من بقي ولم نأل». Al-Haythami, *Majma'* 9/88: «رواه الطبراني بأسانيد، ورجال أحدها رجال الصحيح».
  - Ibn Taymiyyah, *al-Wasitiyyah*, grounds the ranking in the Companions' choice at the pledge, and records that early Sunnis once differed over Uthman and Ali, and that this is not a matter for which a dissenter is called astray.
- **P2. Restraint and the sorting of reports.**
  - *al-Wasitiyyah*, Ashraf Abd al-Maqsud's edition, pp. 120–121: lies; altered reports; the true, in which they are excused.
  - Al-Ghabban, 1/8–9, states that he writes to clear Uthman's image of the false reports.
- **P3. The genre of charges and answers.** Its first sound form is Ibn Umar answering a man from Egypt (al-Bukhari no. 3698): the charges are conceded as facts and answered with their excuses. Ibn al-Arabi's list of charges measures Uthman by Umar (the dirra and the stick; the pulpit step).
- **P4. Restraint inside the Sahih** (new).
  - In al-Bukhari's two tellings Usamah is asked to speak to «فلان» / «هذا» (nos. 3267, 7098). Muslim's telling names Uthman (no. 2989). Usamah answers that he speaks to him in private, without opening a door he would not be the first to open.
  - Ibn Hajar, *Fath* 13/51–52, gives his commentators:
    - al-Muhallab: it was al-Walid's case, and the door is «باب الإنكار على الأئمة علانية خشية أن تفترق الكلمة». Ibn Hajar rejects the identification.
    - al-Kirmani: «فيما أنكره الناس على عثمان من تولية أقاربه وغير ذلك مما اشتهر».
    - Qadi Iyad: counsel in private «أجدر بالقبول».
  - The tradition thus states its own restraint and grounds it in a sound text: the matter is known, it is named by some commentators, and it is handled out of public view. The paper reports their difference and does not choose.

## S. Does the modern grading follow the chain, or the direction of the report?

**What was read.**
- All 902 numbered reports in al-Barzanji's grading of al-Tabari for the two reigns (729 pages, 888,371 characters). Parsed by `method/scripts/parse_barzanji.py` under amendment 3. Every parser fix was made before any direction was coded.
- The verdict class and the chain class come from al-Barzanji's own footnote, by script (amendments 2 and 3).
- Whether a report is critical of a caliph, favourable or neutral was coded by blind readers (Claude Sonnet 5.5, `claude -p`, frozen sheet `method/direction-reading-sheet.md`). They saw only the text, under neutral ids shuffled by seed 20261129: no verdict, no part, no chain class.
- 18 runs, none failed.
- Results: `S-results.md` (first count) and `S-results-mended.md` (second count, see below).

**Agreement of two blind readings** (S01, S07; 126 reports):
- whom the report is about 94% (kappa 0.90);
- direction 90% (0.86);
- direction where the two agree on whom it is about 93% (0.89).

**Result: Uthman** (103 reports coded critical or favourable: critical 53, favourable 50).

| Measure | Critical | Favourable | Fisher p |
|---|---|---|---|
| S1 left weak (all chains) | 50/53 (94%) | 46/50 (92%) | 0.71 |
| S1 Sayf | 12/14 | 36/40 | 0.64 |
| S1 al-Waqidi | 20/20 | 4/4 | 1.00 |
| S1 other named chains | 13/14 | 4/4 | 1.00 |
| S1p placed in his weak part | 49/53 | 46/50 | 1.00 |
| S2 content upheld, among weak chains | 1/51 | 4/50 | 0.21 |
| S2b content rejected | 10/53 | 4/50 | 0.15 |

- The three critical reports he does not leave weak are:
  - al-Walid's wine: a Sayf chain, upheld by a witness in Abu Dawud;
  - al-Walid and the sorcerer: Sayf, «إسناده صحيح»;
  - the pasture: «إسناده صحيح».
- The four favourable reports he does not leave weak are all Sayf's, upheld by witnesses. In three of them he rejects a part. In the third, B0242, the words are «إلا ما سنوضح بطلانه», which the script's word list did not catch (see "Disclosed").

**Result: Umar** (167 reports: critical 16, favourable 151).
- Left weak: critical 16/16, favourable 124/143 (87%). The difference is 13 points but not clear (p 0.22).
- Criticism of Umar is rare in this material. The critical cell is small.
- Al-Barzanji leaves weak many favourable reports about Umar with named chains: 29 of 39.

**Outcomes fixed in advance.**
1. **Chain verdicts.** Within each chain class, critical and favourable reports are left weak at the same rate (Uthman +2 points, p 0.71; Umar not clear). So the paper says: **the grading follows the chain; no sign that criticism was graded harsher.**
2. **Content remarks fall mainly on critical reports** (Uthman: 10 of the 14 rejections of content). By the rule, the paper reports this plainly as a limit of the established layer. Three facts go with it:
   - **All 14 rejections fall on reports that are already weak by their chain.** No report with a sound chain, about either caliph, is rejected for its content. This was checked on all 902, with the frozen word list and with the looser one of "Disclosed". The content remarks therefore move no critical report out of the established layer that its chain would have put in.
   - **The ten critical ones come from three sources.**
     - Five from one family of chains: Ja'far ibn Abd Allah al-Muhammadi ← Amr ibn Hammad. Al-Barzanji: «مجهول الحال إن لم يكن مجهول العين»; he cites al-Saji, «يتهم في عثمان وعنده مناكير», and Abu Dawud, «كان من الرافضة».
     - Four from al-Waqidi.
     - One from Abd al-Aziz («متروك»).
   - **He also rejects parts of four favourable Sayf reports.** One of them (4/392–393) he blames on Shu'ayb, Sayf's transmitter.
3. The test is of one grader and shows nothing about the truth of the reports.

**Cross-check against al-Ghabban, where he grades the same report** (main session, read on the page):

| Report (al-Tabari) | al-Barzanji | al-Ghabban | Agree? |
|---|---|---|---|
| Amir ibn Abd Qays sent to Uthman (4/333–334) | weak; «خبر منكر ... وفي متنه نكارة شديدة» | no. 19, 2/676: «إسناده ضعيف بما فيه من مجاهيل وبعمرو بن حماد، فإنه رمي بالرفض؛ وفي هذا الخبر ما يدعو إلى هذه البدعة» | chain and content |
| The governors consulted; Amr's «فاعتدل أو اعتزل» (4/334–335) | weak; «في متنه نكارة شديدة وطعن في عدالة الصحابي الجليل عمرو بن العاص» | no. 20, 2/677: «إسناده ضعيف بما فيه من مجاهيل، وبعمرو بن أبي المقدام؛ فهو ضعيف رمي بالرفض، وفي الخبر ما يدعو إلى بدعة الرفض» | chain and content |
| The Madinah Companions' letter to the frontiers (4/367) | weak; «وهو خبر منكر» | no. 21, 2/679: «إسناده ضعيف، فيه عنعنة ابن إسحاق، وجعفر مجهول، وعمرو صدوق رمي بالرفض، وعبد الرحمن لم يتابع» | chain; al-Ghabban makes no content remark |
| Musa ibn Talhah on gifts returned (4/344–345) | «إسناده ضعيف» | 2/631–632: «إسناده ضعيف: إسحاق ضعيف، وعبد الله بن أحمد. وباقي رجاله ثقات» | chain |
| Wathab on al-Ashtar's three demands (4/371–372) | «في إسناده وثاب مجهول الحال» | no. 123, 1/513–515: «إسناده صحيح: إلى وثاب، ولم أجد له ترجمة», with witnesses for the refusal to abdicate | the same finding on Wathab; al-Ghabban supports parts by witnesses |
| The pasture (4/353–355) | «إسناده صحيح» | no. 43, 1/401 (Khalifah's telling): «إسناده حسن» | sound against acceptable; al-Albani grades it weak (Part 19) |

- Links: shamela.ws/book/12047/593–594, 634–639, 482–485.
- The two graders, both of the Islamic University, agree on the chain in every report checked.
- Where they judge content, both give the same ground for the Ja'far reports: the transmitter is accused over Uthman, or of Rafd, and the report supports that doctrine.

**What test S cannot see.**
- The test takes the critics' verdicts on narrators as given.
- Some of those verdicts are themselves about the narrator's stance toward Uthman («يتهم في عثمان»; «رمي بالرفض»). If such verdicts were shaped by the same reverence, the test cannot detect it.
- The paper should say so in one sentence.

**Disclosed.**
- *Parser repairs before any coding* (amendment 3): sub-units, the cut at the last al-Tabari reference, weakness words as whole words, names as whole words.
- *Duplicate ids:* two reports carried the same id ("902 of 900"). They were given a suffix and the batches split again; the batches were identical.
- *Found after the results were seen:* 12 reports open with «قال محمد:» (al-Tabari continuing al-Waqidi) but had been classed "other named".
  - They are mended in `S-chain-mended-after-results.csv` and counted again in `S-results-mended.md`, labelled as a second count.
  - No conclusion changes: Uthman, al-Waqidi 25/25 against 6/6; other named 8/9 against 2/2.
  - One more of the kind, B0806 (4/365–366, «حدثني محمد»; al-Barzanji: «والواقدي متروك»), is still "other named" in both counts. It is weak and critical in either class, so no measure across all chains changes.
- *Also found after the results:* a looser word scan (بطلان, لا يصح, الطعن, and others) over the verdicts of all directional reports found content rejections that amendment 2's list does not catch.
  - Uthman, favourable: B0242, «إلا ما سنوضح بطلانه».
  - Umar, favourable: B0206, «وفيه كذلك من الغمز والطعن في الصحابة السابقين ... والروايات التأريخية الصحيحة تثبت عكس ذلك».
  - Uthman, critical: B0804, «والخبر لا يصح». This is doubtful, since it may refer to the chain.
  - With them, the content rejections on Uthman are 10 or 11 critical against 5 favourable. The outcome is unchanged: they fall mainly on critical reports, and all on weak chains.
  - The counts in `S-results*.md` are left as the frozen list made them.

## What the three tests mean for the paper

1. **The told layer.**
   - The only places where a compiler says he held matter back about Uthman's reign are al-Tabari's (and Ibn al-Athir copying him). It was not a general practice.
   - The accounts he held back survive in al-Baladhuri and al-Ya'qubi. *Ansab al-Ashraf* is among the census texts; whether each of those accounts is in the counts has not been checked one by one.
2. **The established layer.**
   - The modern grading of al-Tabari follows the chain. Criticism of Uthman is not graded harsher.
   - Content judgements fall mostly on critical reports, but only on reports already weak by their chain.
   - The limit: the narrator verdicts are taken as given.
3. **The tradition's restraint is stated, not hidden.**
   - It is grounded in a sound text (Usamah's counsel in private, Muslim no. 2989).
   - It is stated as doctrine (*al-Wasitiyyah*).
   - It is practised with an excuse given in advance (Ibn al-Athir).
   - The paper can describe it in the tradition's own words. This answers the user's question of how to handle the unspoken view of Uthman: name it as the tradition names it, and show where it touches the evidence and where it does not.
4. **For the writing:**
   - about 600 words in the section on sources;
   - one limitation (narrator verdicts taken as given; the test is of one grader);
   - the pasture's three verdicts;
   - P4 as the textual instance of the restraint.

**Usage.**
- Test O readers: 1,918,639 tokens (13 runs).
- Test S readers: 2,700,771 tokens (18 runs).
- Reception tests together: 4,619,410 tokens, 31 runs, none failed.
- Running total of the project: about 73.7 million.
