# Literature search log

Search run on 2026-11-15 by `method/scripts/openalex_search.py` in OpenAlex (api.openalex.org), an open index of scholarly works. It stands in for the Scopus and Web of Science search first planned, which the team did not run. Each string was searched in titles and abstracts. For each string the 50 most cited and the 50 most recent records were kept for screening; the full hit count is recorded. No date limit and no language limit were set.

| Id | Language | Search string | Hits | Records kept |
| --- | --- | --- | --- | --- |
| E01 | English | `"Umar" AND "Uthman" AND (leadership OR management OR administration OR governance OR accountability)` | 81 | 66 |
| E02 | English | `("Umar ibn al-Khattab" OR "Umar bin Khattab" OR "Umar bin al-Khattab" OR "Omar ibn al-Khattab" OR "Caliph Umar" OR "Caliph Omar") AND (leadership OR management OR administration OR governance OR accountability OR control)` | 340 | 100 |
| E03 | English | `("Uthman ibn Affan" OR "Uthman bin Affan" OR "Othman ibn Affan" OR "Usman bin Affan" OR "Caliph Uthman" OR "Caliph Othman") AND (leadership OR management OR administration OR governance OR accountability OR control OR governors)` | 119 | 82 |
| E04 | English | `(Rashidun OR "rightly guided caliphs" OR "rightly-guided caliphs" OR "Khulafa al-Rashidin" OR "Khulafa ar-Rashidin") AND (leadership OR management OR administration OR governance OR accountability)` | 211 | 97 |
| E05 | English | `(caliph OR caliphate) AND ("management control" OR "internal control" OR hisbah OR hisba OR "public accountability") AND (Umar OR Uthman OR Rashidun)` | 10 | 10 |
| E06 | English | `("first fitna" OR "murder of Uthman" OR "killing of Uthman" OR "assassination of Uthman") AND (governors OR administration OR opposition OR causes)` | 11 | 11 |
| E07 | English | `("Sayf ibn Umar" OR "Sayf b. Umar")` | 17 | 17 |
| E08 | English | `("early Islamic" OR "early caliphate" OR Rashidun) AND (governors OR "provincial administration" OR diwan) AND (Umar OR Uthman)` | 18 | 18 |
| E09 | English | `("leader succession" OR "leadership succession" OR "executive succession") AND (caliph OR caliphate OR Islamic)` | 62 | 58 |
| E10 | English | `("management history" OR "administrative history" OR "history of management") AND (caliph OR caliphate OR "early Islam" OR Rashidun)` | 6 | 6 |
| A01 | Arabic | `"عمر بن الخطاب" AND (الإدارة OR القيادة OR الرقابة OR الولاة OR المحاسبة)` | 39 | 39 |
| A02 | Arabic | `"عثمان بن عفان" AND (الإدارة OR القيادة OR الرقابة OR الولاة OR الفتنة)` | 24 | 24 |
| A03 | Arabic | `"الخلفاء الراشدين" AND (الإدارة OR القيادة OR الرقابة OR الولاة)` | 27 | 27 |
| T01 | Turkish | `("Hz. Ömer" OR "Hz. Osman" OR "Hz Osman" OR "Hz Ömer") AND (yönetim OR idare OR vali OR valiler OR liderlik OR denetim)` | 72 | 57 |
| I01 | Indonesian and Malay | `("Umar bin Khattab" OR "Umar bin Khatab" OR "Utsman bin Affan" OR "Usman bin Affan" OR "Khulafaur Rasyidin") AND (kepemimpinan OR manajemen OR pemerintahan OR pengawasan OR administrasi)` | 406 | 100 |

Records kept: 712 lines, 582 different works (`method/search-results.csv`). Screening decisions are recorded in the `decision` and `reason` columns of that file.

Limits. OpenAlex indexes fewer Arabic and Turkish journals than regional databases; its abstracts are incomplete for older works; and a title-and-abstract search misses studies that treat the two caliphs inside a wider work. Books central to the subject were therefore taken from the reference lists of the works already held (`sources/INDEX.md`), not from this search.
## Screening

Done on 15 Nov 2026 by the lead AI model reading titles; no person screened. Of 582 different works, 289 name a caliph or the caliphate in the title. Of these, 55 were kept for a check of abstract and full text, because the title bears on leading, controlling, governors, dissent or the sources for Umar or Uthman. The rest were set aside at title: teaching studies, economics or law alone, Umar ibn Abd al-Aziz, schools and mosques named after a caliph, and general surveys.

First reading of the titles (to be tested on abstracts and full texts before the paper says it): the works found are mostly descriptive accounts of one caliph or of all four. No title found compares Umar and Uthman on leading and controlling with counted evidence, or tests how far the size of the state explains the difference. The nearest are studies of Umar's caution over conquest (in Turkish and Arabic), of consultation under Umar, of dismissals and oversight of governors in the Rashidun period, and of the charges against Uthman.
## Abstract check

Done on 16 Nov 2026 by the lead AI model. The abstracts of the 55 kept works were fetched from OpenAlex (`method/search-kept-abstracts.json`; 5 have no abstract there) and read. None compares Umar and Uthman on leading and controlling with counted evidence, and none tests rival explanations of the difference. The division of Uthman's reign into a calm and a troubled half is already made in this literature, so that division is not ours. The works below bear most directly on the paper and are to be read in full before they are cited; the other kept works are background.

| OpenAlex id | Work | Why |
| --- | --- | --- |
| W7124153007 | Asyiqin Ab Halim (2025). Narratives of Crisis in the Final Reign of Uthman bin ‘Affan: An Evaluation. *Journal of Al-Tamaddun* https://doi.org/10.22452/jat.vol20no2.27 | divides Uthman's reign into a calm first phase and a troubled second phase and reviews the explanations |
| W4414258997 | Ömer Cide (2025). Hz. Ömer’in Fetihlere Karşı Temkinli Yaklaşımı ve Nedenleri. *Eskişehir Osmangazi Üniversitesi İlahiyat Fakültesi Dergisi* https://doi.org/10.51702/esoguifd.1683705 | Umar's efforts to limit the conquests and the reasons the early sources give |
| W3120831421 | Abdulkerim Öner (2020). HZ. ÖMER DÖNEMİNDE ŞÛRÂ UYGULAMALARI. *EKEV Akademi Dergisi* https://doi.org/10.17753/ekev1773 | consultation under Umar, described |
| W4414757527 | الباحث: حاكم كشاش عاشور (2025). المحسوبية والمنسوبية في عصر الخلافة الراشدة(11-41هـ/633-663). *لارك* https://doi.org/10.31185/lark.4647 | favour to kin and clan in appointments, compared across the four caliphs |
| W4393165195 | احمد مصطفى (2024). العزل والإقصاء الوظيفي خلال عصر الخلفاء الراشدين. *Mağallaẗ Kulliyyaẗ Al-Adāb Ǧāmiʿaẗ Aswan* https://doi.org/10.21608/mkasu.2024.259795.1248 | dismissal of officials in the Rashidun period |
| W4200254850 | طارق أبو الوفا محمد (2021). نشأة الرقابة الإداریة فی الإسلام- مراقبة العمال ومحاسبتهم إبان عصر الخلفاء الراشدین نموذجاً (11-40هـ /632-661م). *مجلة وادي النيل للدراسات والبحوث الإنسانية والاجتماعية والتربويه* https://doi.org/10.21608/jwadi.2021.205945 | oversight and calling to account of officials in the Rashidun period |
| W3133692251 | حسن بن علی بن عون الحارثی (2003). ضوابط التولیة والعزل فی إدارة الخلیفة الراشد عمر بن الخطاب رضی الله عنه 13_23هـ \634_644م. *المجلة العلمية بکلية الآداب* https://doi.org/10.21608/jartf.2003.148080 | rules of appointment and dismissal under Umar |
| W4327590980 | أمال ناجري (2022). سياسة الخليفة عثمان بن عفان رضي الله عنه مع الولاة من خلال الرسائل "23-35 هـ.". *مجلة المعيار* https://doi.org/10.46313/1707-026-007-054 | Uthman's dealings with governors through his letters |
| W3167907086 | فريد فوغالية (2012). المشروع السياسي للخليفة عثمان بن عفان ومعارضات الصحابة والقُرّاء. *دورية کان التاريخية* https://doi.org/10.21608/kan.2012.104457 | argues that Uthman's view of the caliphate differed from his predecessors'; opposition of Companions and Qur'an reciters |
| W7117832288 | Abdulkerim Öner (2025). Hz. Osman’ın Katli ile Sonuçlanan Olayların Ekonomik Boyutu. *ARTUKLU AKADEMİ* https://doi.org/10.34247/artukluakademi.1762080 | economic side of the events ending in Uthman's killing; says revenue fell in his last years |
| W4380371062 | Nurullah Fırat (2023). Hz. Osman’ın Hilafeti ve Yönetim Anlayışına Getirilen Eleştiriler. *Ondokuz Mayıs Üniversitesi İlahiyat Fakültesi Dergisi* https://doi.org/10.17120/omuifd.1268403 | criticisms of Uthman's way of governing, chiefly the second half of the reign |
| W4383499616 | Eyüp KURT (2023). Hz. Ömer’in Yönetim Anlayışında Emânet İlkesinin Önemi. *Uluslararası Yönetim Akademisi Dergisi* https://doi.org/10.33712/mana.1289421 | trust (amanah) in Umar's governing, with a centre and periphery reading |
| W4399908608 | طارق محمد فضله العزام (2012). موقف الخليفة عمر بن الخطاب من البحر والغزو فيه. *المجلة العربية للعلوم الإنسانية.* https://doi.org/10.34120/ajh.v30i120.2313 | Umar's stance on the sea and raiding by sea |
| W4388228998 | Deden Gumilang Masdar Nurulloh (2023). PERGANTIAN GUBERNUR SEBAGAI KONFLIK INTERNAL PADA MASA PEMERINTAHAN UTSMAN BIN AFFAN. *Jazirah Jurnal Peradaban dan Kebudayaan* https://doi.org/10.51190/jazirah.v3i2.81 | replacement of governors under Uthman as a source of conflict |
| W4402647308 | عبدالعزيز بن صالح الهلابي (1987). عبدالله بن سبأ : دراسة للروايات التاريخية عن دوره في الفتنة. *حوليات الأداب والعلوم الإجتماعية.* https://doi.org/10.34120/aass.v8i45.225 | critical study of Sayf ibn Umar's reports on Ibn Saba |
| W2327606121 | Ella Landau-Tasseron (1990). Sayf Ibn ’Umar in Medieval and Modern Scholarship. *Der Islam* https://doi.org/10.1515/islm.1990.67.1.1 | Sayf ibn Umar in medieval and modern scholarship |
| W2103427317 | Martin Hinds (1972). The Murder of the Caliph 'Uthmân. *International Journal Middle East Studies* https://doi.org/10.1017/s0020743800025216 | held: Hinds (1972) |
| W4242262576 | Wilferd Madelung (1996). The succession to Muḥammad: A study of the early Caliphate. *Cambridge University Press eBooks* https://doi.org/10.1017/cbo9780511582042 | held: Madelung (1997) |
| W2511971988 | عوض خلف العيساوي (2016). الرقابة الحكومية و دورها في مواجهة الفساد المالي و الإداري في خلافة عمر بن الخطاب رضي الله عنه = Government Control and Its Role in Facing Financial and Managerial Corruption in Succession of Umar Ibn Al-Khattab - May Allah Be Pleased with Him. *مجلة الجامعة الإسلامية للدراسات الاقتصادية والإدارية* https://doi.org/10.12816/0025723 | held: al-Eisawi (2016) |

## Arabic databases (18 Nov 2026)

Run by the authors through the Islamic University of Madinah library: Dar al-Mandumah (search.mandumah.com, all fields) and al-Manhal (now Kezana, full-text keyword search matching any word). Results file: `method/search-arabic-db/mandumah-manhal-results-2026-11-18.xlsx` (copy of the file supplied).

| # | String | Dar al-Mandumah hits | al-Manhal hits |
| --- | --- | --- | --- |
| 1 | عمر بن الخطاب عثمان بن عفان مقارنة | 6 | 540,864 |
| 2 | الرقابة على الولاة عهد عمر عثمان | 1 | 523,834 |
| 3 | القيادة الإدارية الخلفاء الراشدين | 27 | 283,119 |
| 4 | محاسبة الولاة الخلفاء الراشدين | 6 | 127,566 |
| 5 | سياسة عثمان بن عفان في تولية الولاة | 0 | 502,505 |

All 40 Dar al-Mandumah records were screened by title, and the first 20 al-Manhal records for each string (95 rows; al-Manhal matches any word, so its totals are not meaningful). No title compares the two caliphs' leading or controlling, and none counts reports. Closest by title, not obtained or read: al-Muritani, *al-Riqabah al-idariyyah fi al-ahd al-Rashidi* (Dar al-Kutub al-Ilmiyyah, book); al-Utaybi (2022), "Mi'yar al-jawdah wa-taqyim al-ada' al-wazifi fi ahd al-khulafa' al-rashidin", *Majallat Wadi al-Nil*; Raghib (1990), "al-Sahabi al-jalil Muhammad ibn Maslamah aw mufattish 'amm fi al-Islam", *al-Darah* 15(3); Farajallah (2018) on participative leadership of the Rashidun caliphs; Ghunaym (1980), "Hawla bay'at Dhi al-Nurayn: dirasah tarikhiyyah muqaranah".

### Follow-up web search on the closest titles (18 Nov 2026)

- al-Muritani, *al-Riqabah al-idariyyah fi al-ahd al-Rashidi*, Dar al-Kutub al-Ilmiyyah, 2010, 320 pp., ISBN 978-2-7451-6633-3 (Google Books; UAE Federation Library catalogue; also an al-Manhal e-book). Only catalogue descriptions found ("financial and administrative oversight under the Rightly Guided Caliphs"); no table of contents or text. Not obtained by the authors; not cited.
- al-Utaybi, al-Anoud Fahad Hajid (2022). Mi'yar al-jawdah wa-taqyim al-ada' al-wazifi fi ahd al-khulafa' al-rashidin 11–41 AH. *Wadi al-Nil li-l-dirasat wa-l-buhuth al-insaniyyah wa-l-ijtima'iyyah wa-l-tarbawiyyah*, 2022(33), part 3, 201–238 (al-Marefa record BIM-1393261). Abstract only read: the caliphs set criteria in appointing officials, used periodic inspection campaigns and Hajj meetings of governors, and the study finds supervisory methods developed "in the era of Omar ... in particular". The full text (journals.ekb.eg) could not be downloaded (connection reset). Not cited: abstract only, and it adds nothing the paper does not already draw from graded sources.
- Raghib (1990) on Muhammad ibn Maslamah: nothing found beyond the Dar al-Mandumah record.
- Update (18 Nov 2026, later): the authors read al-Muritani (2010) and the al-Utaybi (2022) article; both are cited in draft-v7.1 (al-Muritani without page numbers, for the work as a whole and for the juristic grounds of removing an official; al-Utaybi for its findings, DOI 10.21608/jwadi.2022.213402).

## Round 4: leading (29 Nov 2026)

Run on 29 Nov 2026 by the lead model in OpenAlex, for the paper as recentred on leading (`analysis/round4-leading-design.md`, step 5). Strings E02 to E04 above already searched each caliph and the four caliphs with "leadership"; the strings below add the two management-history journals and three narrower questions. Each string was written down before it was run. L01 was widened once (L01b) when it missed an article known to be in the journal, and both are recorded. Searched in title, abstract and keywords unless "text only" is said; no date or language limit; every hit screened by title, and the abstracts of the closest read.

Journals: *Journal of Management History* (OpenAlex S148189957, 748 works, with its archive S4210197127, 156 works) and *Management & Organizational History* (S168697966, 437 works).

| Id | Where | Search string | Hits |
| --- | --- | --- | --- |
| L01 | JMH and its archive, text only | `Islam OR Islamic OR Muslim OR caliph OR caliphate OR Quran OR Arab OR Arabic` | 4 |
| L01 | M&OH, text only | the same | 0 |
| L01b | JMH and its archive | `Islam OR Islamic OR Muslim OR caliph OR caliphate OR Quran OR Arab OR Arabic OR "Ibn Khaldun" OR "Middle East" OR Ottoman OR "North Africa" OR Persia OR Persian OR Iran OR Egypt OR Turkish` | 17 |
| L01b | M&OH | the same | 2 |
| L03 | JMH and its archive | `leadership AND (ancient OR medieval OR classical OR "pre-modern" OR antiquity OR Confucius OR Confucian OR "Sun Tzu" OR Kautilya OR Machiavelli OR Ottoman OR Roman OR Greek OR Chinese OR Indian OR African OR Persia)` | 12 |
| L04 | M&OH | the same | 5 |
| L05 | all of OpenAlex, text only | `("leadership style" OR "leadership styles" OR "style of leadership" OR "leadership qualities" OR "leadership model") AND ("Umar ibn al-Khattab" OR "Umar bin Khattab" OR "Umar bin al-Khattab" OR "Omar ibn al-Khattab" OR "Caliph Umar" OR "Uthman ibn Affan" OR "Uthman bin Affan" OR "Othman ibn Affan" OR "Usman bin Affan" OR "Caliph Uthman")` | 15 |
| L06 | all of OpenAlex, text only | `Umar AND Uthman AND (comparison OR comparative OR compared OR contrast OR differences)` | 27 |
| L07 | OpenAlex, core sources, text only | `("Islamic leadership" OR "leadership in Islam") AND (caliph OR caliphs OR caliphate) AND (history OR historical)` | 0 |
| L08 | the two journals and the archive | `(succession OR successor OR predecessor) AND (leader OR leadership OR founder OR chief executive)` | 1 |

**What the searches show.**

- *The two management-history journals.* No article in either is about a Rightly Guided Caliph, the early caliphate or any report from it. What they hold on the Muslim world: Sidani (2008) on Ibn Khaldun and Ali (2009) on motivation (both held and read, `analysis/reading/islamic-leadership.md`); and, from 2026, Safaei, Majd and Baba on Attar's *Conference of the Birds* as a source for leadership, Durmuş, Cankurt and Bayar on trustee misconduct in Ottoman endowments read through agency theory with coded court cases, and Taş on the Ottoman roots of Turkish management. The other hits of L01b are on modern Turkey, Egypt or Lebanon, or are false matches. M&OH has nothing on Islam or the caliphate.
- *Leadership before the modern period in the two journals* (L03, L04): Sun Zi and the Bhagavad Gita (Chow Hoi Hee and Gurd, 2010), Machiavelli (Mertens et al., 2023; Pereira Lopes, 2017, in M&OH, on a minister's letter to a governor about "the art of good leadership"), Augustus (Svyantek, 1999), Xenophon (King, 2013; Humphreys et al., 2011, in M&OH), Igbo management philosophy (Osiri, 2020), and the three named above. So the journals do take leading from pre-modern texts and rulers; none of these pieces counts reports or weighs them.
- *Either caliph's style of leading* (L05): fifteen works, nearly all descriptive or normative accounts of one caliph (Umar as servant leader, as transformational leader, as a model for schools) in Indonesian, Pakistani and Malaysian journals. The closest is Farrag and Sobh (2023), a chapter that builds a framework of "balanced leadership" from the Qur'an and the Sunnah and illustrates it with Umar. None compares the two caliphs.
- *A comparison of the two* (L06): none of the 27 hits compares Umar and Uthman as leaders (the matches are on Uthman dan Fodio, on the copies of the Qur'an, on economics and on education).
- *Succession in the two journals* (L08): one hit, on another subject.

**Kept, and their state.**

| Work | DOI | State |
| --- | --- | --- |
| Farrag, D. A., & Sobh, R. (2023). Balanced leadership from an Islamic perspective: Between philosophy and practice. In *What makes a balanced leader? An Islamic perspective* (pp. 63–80). De Gruyter. | 10.1515/9783110743395-004 | **held since 29 Nov 2026** (the whole book, from the user); chapter read in full; notes in `analysis/reading/oversight-and-balance.md` |
| Durmuş, G., Cankurt, C., & Bayar, Y. (2026). Trust or disloyalty in the Ottoman waqf management? Analysis of Diyarbakır waqfs from the perspective of agency theory. *Journal of Management History*. | 10.1108/jmh-11-2025-0194 | closed; abstract read; **asked of the user** |
| Safaei, B., Majd, B., & Baba, V. V. (2026). The conference of the birds: Lessons in leadership and management from 12th-century Persia. *Journal of Management History*. | 10.1108/jmh-05-2025-0086 | closed; abstract read; **asked of the user** |
| Pereira Lopes, M. (2017). Leading by fear and by love: Niccolò Machiavelli and the enlightened despotism of the Marquis of Pombal in the eighteenth century Portugal. *Management & Organizational History, 12*(4), 374–390. | 10.1080/17449359.2017.1397027 | **held since 29 Nov 2026** (from the user); read in full; notes in `analysis/reading/oversight-and-balance.md` |
| McCubbins, M. D., & Schwartz, T. (1984). Congressional oversight overlooked: Police patrols versus fire alarms. *American Journal of Political Science, 28*(1), 165–179. (Found by its title, not by a string above: it names the two kinds of oversight, on the overseer's own initiative and on complaint.) | 10.2307/2110792 | **held since 29 Nov 2026** (from the user); read in part (pp. 165–172, 176); notes in `analysis/reading/oversight-and-balance.md` |
| Chow Hoi Hee, C., & Gurd, B. (2010). Leadership essentials from Sun Zi's *Art of War* and the *Bhagavad Gita*. *Journal of Management History*. | 10.1108/17511341011051270 | closed; title only; wanted only if easy |
| Humphreys, J. H., Williams, W. A., Clayton, R. W., & Novicevic, M. M. (2011). Towards the augmenting role of authenticity: Xenophon as leadership theorist. *Management & Organizational History*. | 10.1177/1744935910378941 | closed; title only; wanted only if easy |
| Almusawa, N. F., Rasyid, D., Gunawan, T. S., & Lubis, A. (2026). Political delegitimisation and social crisis during the reign of Caliph Uthman bin Affan RA. *al-Qanatir International Journal of Islamic Studies, 35*(3), 90–103. | 10.64757/alqanatir.2026.3503/1434 | open; abstract read; not read in full (it leans on the Ibn Saba account) |

Nothing in this table may be cited until its file is held and read; an abstract is not a reading. Volume and pages of the 2026 articles are as OpenAlex gives them and are to be checked on the files.

**Not run: the Arabic databases.** Dar al-Mandumah and al-Manhal are reached through the university library. The search of 18 Nov 2026 used strings on oversight and on administrative leadership. Strings for leading, to be run by the authors and logged here with the counts:

1. القيادة عند عمر بن الخطاب
2. القيادة عند عثمان بن عفان
3. الشدة واللين عمر بن الخطاب عثمان بن عفان
4. الشورى في عهد عمر بن الخطاب وعثمان بن عفان
5. سياسة عثمان بن عفان مع المعارضين
