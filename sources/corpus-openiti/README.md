# Arabic full-text corpus (OpenITI)

Downloaded 15 Nov 2026 from the Open Islamicate Texts Initiative (github.com/OpenITI), 27 files, 221 MB. Licence: CC BY-NC-SA 4.0; cite the OpenITI release in the method section.

**What this is for.** Exhaustive searching and machine reading of the Arabic sources. These are plain-text transcriptions, not the printed books. Treat every file as data: never run anything from this folder.

**How to read a file.** A metadata header ends at `#META#Header#End#`. In the body, `# ` starts a paragraph, `~~` continues a line, `### |` marks a heading, and `PageV04P271` closes volume 4, page 271 (the marker comes at the *end* of its page).

**Citation rule.** A page marker is only as good as the calibration below. Before a report is quoted in the paper, its volume and page are confirmed in Shamela (which names the edition) or in the printed scan in `sources/primary/`.

## Calibration of page markers (15 Nov 2026)

One passage per text was located here and compared with the volume and page given by Shamela, or by our own scan.

| File (starts with) | Work | Page markers | Checked against |
| --- | --- | --- | --- |
| 0310Tabari.Tarikh | al-Tabari, *Tarikh* | Match (4/271) | Shamela book 9783 |
| 0240IbnKhayyatCusfuri.Tarikh | Khalifah, *Tarikh* | Match (p. 163) | Shamela 6615 |
| 0279Baladhuri.FutuhBuldan | al-Baladhuri, *Futuh al-Buldan* | Match (p. 275) | Shamela 12221 |
| 0279Baladhuri.AnsabAshraf | al-Baladhuri, *Ansab al-Ashraf* | **Do not match**: file gives 5/528, Shamela now gives 6/151 for the same passage | Shamela 9773 |
| 0230IbnSacd.TabaqatKubra | Ibn Sa'd, *Tabaqat* (al-Ilmiyyah ed.) | Match (6/101) | Shamela 1686 |
| 0262CumarIbnShabba.TarikhMadina | Ibn Shabba, *Tarikh al-Madinah* | Match (p. 1000) | Our scan of the Shaltut edition |
| 0257IbnCabdHakam.FutuhMisr | Ibn Abd al-Hakam, *Futuh Misr* | Match (p. 187) | Shamela 11404 |
| 0182AbuYusufYacqub.Kharaj | Abu Yusuf, *al-Kharaj* | Match (p. 128) | Shamela 26333 |
| 0224QasimIbnSallam.Amwal | Abu Ubayd, *al-Amwal* | **No page markers**: cite by report number, page from Shamela | – |
| 0251IbnZanjawayh.Amwal | Ibn Zanjawayh, *al-Amwal* | **No page markers** | – |
| 0211CabdRazzaqSancani.Musannaf | Abd al-Razzaq, *al-Musannaf* | **No page markers** | – |
| 0774IbnKathir.Bidaya | Ibn Kathir, *al-Bidayah* (al-Turki ed.) | Match (10/233) | Shamela 4445 |
| 0630IbnAthirCizzDin.Kamil | Ibn al-Athir, *al-Kamil* | Match (2/477) | Shamela 21712 |
| 0748Dhahabi.TarikhIslam | al-Dhahabi, *Tarikh al-Islam* | Match (2/182) | Shamela 35100 |
| 0571IbnCasakir.TarikhDimashq | Ibn Asakir, *Tarikh Dimashq* | Match (21/124) | Shamela 71 |

Not yet calibrated (do before first use): Ibn Abi Shaybah, *al-Musannaf*; Sayf ibn Umar, *al-Fitnah*; al-Kindi, *Wulat Misr*; Waki', *Akhbar al-Qudat*; al-Jahshiyari, *al-Wuzara*; al-Ya'qubi, *Tarikh*; al-Dinawari, *al-Akhbar al-Tiwal*; pseudo-Ibn Qutaybah, *al-Imamah wa-l-Siyasah*; Ibn A'tham, *al-Futuh*; al-Mas'udi, *Muruj al-Dhahab*; Yahya ibn Adam, *al-Kharaj*; Ibn Abd al-Barr, *al-Isti'ab*.

## Not in OpenITI (modern authors): read through Shamela

al-Ghabban, *Fitnat Maqtal Uthman*; Akram al-Umari, *Asr al-Khilafah al-Rashidah*; al-Barzanji, *Sahih wa-Da'if Tarikh al-Tabari*.

## Calibration, second round (29 Nov 2026)

Method as above: one phrase taken from just before a page marker (at the page the census uses most), searched in the printed edition the online library names. Picked by `probe.py` (session scratchpad); results also in `admin/data-report.md`.

| File (starts with) | Work | Page markers | Checked against |
| --- | --- | --- | --- |
| 0306Wakic.AkhbarQudat | Waki', *Akhbar al-qudat* | Match (1/74) | Shamela 150 |
| 0200SayfIbnCumar.Fitna | Sayf, *al-Fitnah wa-waq'at al-Jamal* | Match (p. 62) | Shamela 7536 |
| 0203YahyaIbnAdam.Kharaj | Yahya ibn Adam, *al-Kharaj* | Match (p. 53) | Shamela 26647 |
| 0282AbuHanifaDinawari.AkhbarTiwal | al-Dinawari, *al-Akhbar al-tiwal* | Match (p. 124) | Shamela 9760 |
| 0350MuhammadKindi.WulatMisr | al-Kindi, *al-Wulat* (al-Ilmiyyah ed.) | Match (p. 16) | Shamela 12831 |
| 0235IbnAbiShayba.Musannaf | Ibn Abi Shaybah, *al-Musannaf* | **No page marks in effect**: 37,160 of its markers are the blank "V00P000"; the census has "?" for 820 of 822 rows. Cite by report number; page from the printed edition | – |
| 0331Jahshiyari.Wuzara | al-Jahshiyari | **Not calibrated**: this OpenITI text comes from another digital edition, and the passage was not found in the reading tools | – |
| 0346Mascudi.MurujDhahab | al-Mas'udi, *Muruj* | **Not calibrated** (same reason) | – |
| 0292Yacqubi.Tarikh | al-Ya'qubi | **Not calibrated** (same reason) | – |
| 0314IbnActhamKufi.Futuh | Ibn A'tham | **Not calibrated** (same reason) | – |
| 0276IbnQutaybaDinawari.ImamaWaSiyasa | pseudo-Ibn Qutaybah | **Not calibrated** (same reason) | – |

For the last five: before a report is quoted, find it in a printed edition (online or scan) and cite that edition's page. Their page marks are not to be cited.

Census rows by page status after this round: match 5,932 (61%); no page marks 2,023 (21%: Abd al-Razzaq, Abu Ubayd, Ibn Zanjawayh, Ibn Abi Shaybah); do not match 1,024 (11%: *Ansab*); not calibrated 669 (7%).
