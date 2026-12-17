# Amendment 2 to the reception-tests rule (29 Nov 2026, night): written before any direction was coded

While the parser for test S was being tested on al-Barzanji's first 137 pages (Umar's reign, sound part), it showed that his two "parts" do not separate sound chains from weak ones. His sound part holds many reports he grades «إسناده ضعيف», kept because their content is supported elsewhere: «إسناده ضعيف إلا أن متنه صحيح»; «وسنذكر ما يقويه»; «وله شاهد». He judges the chain and, separately, the content.

So the verdict used in test S is the footnote verdict of each report, not its part. The verdict classes are fixed here, by these words, before any direction has been coded:

- `chain_sound`: the verdict says the chain is sound or acceptable («إسناده صحيح», «إسناده حسن», «رجاله ثقات», «رجال إسناده رجال الصحيح», «صحيح», «حسن») and has no word of weakness.
- `weak_content_upheld`: the chain is called weak (ضعيف, مرسل, منقطع, معضل, متروك, مجهول, انقطاع ...) **and** the content is upheld or said to be supported («متنه صحيح», «وهو صحيح», «صحيح لغيره», «حسن لغيره», «يقويه», «شواهد», «يشهد له», «شاهد», «يؤيده», «يعضده», «متابعات»).
- `weak`: the chain is called weak, and nothing upholds the content.
- `content_rejected` (a flag, beside the class): the verdict judges the content false or objectionable (نكارة, منكر, باطل, مخالف, يخالف, شاذ, لا يصح متنا).
- `none_other`: no verdict, or one that fits none of the above (counted, and left out of the tests).

**Measures** (replacing S1 and S2 of the rule; S3 is unchanged):
- S1: within each chain class, the share left `weak` (neither sound nor upheld) among critical against favourable reports about Uthman, and the same for Umar.
- S2: the share of `weak_content_upheld` among weak-chain reports, critical against favourable. This is where content can lift a report.
- S2b: the share flagged `content_rejected`, critical against favourable.

The outcomes fixed in advance in the rule apply to S1, S2 and S2b alike.
