# Amendment 3 to the reception-tests rule (29 Nov 2026, night): written before any direction was coded

The first run of `method/scripts/parse_barzanji.py` on all four sections (page ids 906–1148 and 2857–3311) was checked by script and by reading samples. **No report had been given to a reader and no direction had been coded.** The check found faults in the script, not in the rule. They are mended as follows; the classes of amendment 2 and the measures are unchanged.

**Units.**
1. Al-Barzanji numbers some reports as sub-units («٩٠ / أ-», «٩٢ / أ-»). The first run did not split them, so they ran on into the unit before. They are now separate units.
2. A unit's text ends at its last al-Tabari reference «(٤: ٢٢٦)». What follows it in the body (al-Tabari's headings, al-Barzanji's own headings or notes) is not given to the readers; its length is recorded.
3. HTML tags are removed from text and footnotes.
4. **Readers get a neutral id** (R0001 …), never the unit id, because the unit id shows al-Barzanji's part (s = sound, w = weak). The key is kept apart from the batches.

**Verdict class (amendment 2's words, applied as written).**
5. The class is read from the footnote's first sentence (to the first full stop or line end, at most 220 characters). Support for the content and the content flag are read from the footnote's first paragraph (to the first line end, at most 300 characters), since al-Barzanji often states them in a second sentence («إسناده ضعيف. ولبعضه شواهد»).
6. Weakness words are matched as whole words. The first run matched «واه» inside «رواه». Amendment 2 ends its list with "...". The following are added as words that call a chain weak in hadith criticism: «مجاهيل», «مبهم», «كذبه», «منكر الحديث», «لم يوثقه», «لم نجد له ترجمة», «لم نقف له على ترجمة», «في حفظه شيء», and a verdict that names al-Waqidi, Sayf, Abu Mikhnaf or al-Kalbi as the point of the chain («في إسناده الواقدي»). The first run read «في إسناده الواقدي، ولكن متنه صحيح» as a sound chain.
7. The content flag uses only amendment 2's list (نكارة, منكر, باطل, مخالف, يخالف, شاذ, لا يصح متناً). The first run also flagged any «متنه», so «متنه صحيح» counted as rejected. «منكر الحديث» describes a narrator, not the content, and does not set the flag.

**Chain class (rule: the first named transmitter after al-Tabari's teacher, by the fixed list).**
8. Names are matched as whole words in the first 200 characters. The first run read «السيف» (the sword) as Sayf. When more than one listed name stands there, the earliest counts.
9. «قال سيف», «رجع الحديث إلى حديث سيف», «المدائني قال» and «قال علي:» at the head of a unit are now classed by the name they give. The first run called them "no chain".
10. A unit that names no transmitter and opens as a continuation («وعن فلان», «قالوا:», «قالا:», «قال:») continues the chain of the unit before it in al-Tabari's text. It takes that unit's class and is flagged `chain_inherited`. A unit with neither a name, a transmission verb nor a continuation opening is "no chain" (al-Tabari's own statement).

These corrections are checked by the parser's self-test (`--test`) and by a printed sample of 40 units, kept in `analysis/reception/barzanji-parse-check.txt`.
