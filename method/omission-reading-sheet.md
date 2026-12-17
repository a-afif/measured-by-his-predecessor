# Sheet: statements of omission in early Arabic histories (version 1.0)

You are given passages from Arabic works of history, biography, law and hadith, written between the 2nd and 8th centuries AH. In each passage a word or phrase has been found that **may** be the author saying that he leaves something out, holds back from it, or will not mention it. The found phrase begins at the mark ⟦.

Your task is to code each passage. Work only from the passage. Bring nothing from memory.

## For each passage, write one JSON line with exactly these fields

```
{"hit": "...", "kind": "...", "reason": "...", "matter": "...", "persons": "...", "quote": "...", "note": "..."}
```

**hit**: the id at the head of the passage (for example O0123).

**kind**: what the found phrase is.
- `report`: the author (or compiler, in his own voice) says he leaves out, will not tell, or holds back from **reports, accounts, words or details** of events or persons. Example: «ذكر في ذلك أمورا كثيرة كرهت ذكرها».
- `poetry_list`: the author says he leaves out verses, a genealogy, a list of names, or a long text that he does not copy.
- `rule`: the author states a general rule of holding back (for example, that one should keep silent about what happened among certain people), not an omission from his own book at this point.
- `not_omission`: anything else. Examples: a person inside a report says he will be silent; a hadith or saying about restraint; the word describes a deed («فعل فعلة شنيعة»), a smell, an illness or a legal case; «لا يحتمل» means "cannot bear" or "does not allow" in a ruling; «طويت» means folded; «الكف عن» is an order to stop fighting. **If the speaker is not the author talking about his own book, it is `not_omission`.**

**reason**: only for `report` and `poetry_list`; otherwise write `-`.
- `sensitivity`: the author gives a reason of dislike, ugliness, shame, the honour or standing of those concerned, "reasons that called for it", "God forgive him", or that it is not fit to repeat.
- `length`: because it is long, or repeated, or to be brief.
- `fame`: because it is well known.
- `unreliability`: because it is false, has no basis, or its narrators are not trusted.
- `none`: no reason is given.
- `other`: a reason not in this list (say it in the note).

**matter**: what the omitted thing is about, judged from the passage.
- `prophet`: the life of the Prophet, before the hijrah or after;
- `abu_bakr`: the reign of Abu Bakr (11–13 AH);
- `umar_reign`: the reign of Umar ibn al-Khattab (13–23 AH), including his conquests and governors;
- `uthman_reign`: the reign of Uthman ibn Affan (24–35 AH), including the siege and his killing;
- `ali_reign`: the reign of Ali and the wars of his time (35–40 AH);
- `later`: the Umayyads or anything after 40 AH;
- `other`: before Islam, or not tied to a period (e.g. a legal question);
- `unclear`: the passage does not show it.

Code `matter` for every passage, including `not_omission`.

**persons**: the persons named in the passage whose words or deeds are the omitted thing. Use plain English transliteration, separated by "; ". If none, write `-`.

**quote**: 6 to 25 Arabic words in a row, copied exactly from the passage (without vowel marks), that contain the found phrase.

**note**: one plain sentence saying what is left out and why, or why it is not an omission.

## How to write

- One line for every passage, in the order given. No line may be left out.
- Write all lines of your batch with one Write call to the output file you are given, one JSON object per line, and nothing else in the file.
- Then reply with one short paragraph: how many passages, and how many you coded `report`.
