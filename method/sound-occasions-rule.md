# Module S: how reports are joined into occasions

Version 1.0, written 29 Nov 2026, **before any count by occasion was made**. The counts seen so far were counts of
reports (`evidence/sound/counts-read1.md`). Tool: `method/scripts/join_sound_occasions.py`.

## Why

The two collections repeat a report under several chapters, give one happening in several wordings, and the Uthman
volume holds reports of Umar's acts in which Uthman takes part. A count of reports counts such a happening two or
three times. The unit of the paper is the occasion (design, section 8).

## What enters

Every line of `evidence/sound-leading.csv` that is an act of leading, or that records an objection made away from
the caliph, unless its `while_caliph` is `no`. The caliph of a line is its `caliph` field, whichever volume it is in.

## The two relations

**same**: two reports tell one happening. They become one occasion.

- For `responding to a person`: one exchange between the caliph and one person or group on one matter. Two exchanges
  with different people about one decision are two occasions.
- For every other act: one decision, appointment, removal, gift, measure, instruction, consultation, or one saying
  on one occasion. A later address in which the caliph explains a decision belongs to the decision.
- A different wording, a different chain, a shorter or longer telling: still the same happening.
- Two readers may have filed one happening under two acts (one logs the letter as `instructing`, the other the same
  scene as `responding to a person`). That is still one occasion.
- A general practice ("he used to ...") is not the same as one instance of it.

**about**: report A is an exchange with an objector, or an objection made away from the caliph, and it concerns the
decision that report B tells as an act of its own. They stay two occasions; B is marked as having an objection
recorded through the link. If the collection does not tell the decision as an act of its own, A stands alone.

## What an occasion takes from its reports

- tier: the best tier among its reports (1, 2, 3, weak, none).
- act: the act of its best-tier report; if several share the best tier, the act that stands first in list A.
- who the person is, the matter, the response: from the best-tier report that is a response to a person, and only
  when the occasion's act is `responding to a person`. If several reports of the best tier are responses, one that
  reports the caliph's response comes before one that is silent on it; otherwise the first in the order of the book.
  (This tie-break was written on 29 Nov 2026 after the lists of occasions had been read and before any count of
  responses by occasion was made.)
- an objection: `own` if one of its reports records one; `linked` if an occasion that is `about` it records one or is
  itself an objection.
- fixed penalty, comparison: yes if one of its reports carries the tag.
- A report that is not an act (an objection made away from the caliph) and is `about` nothing forms an occasion of
  its own, counted apart from the acts.

## Who decides, and from what

1. Reports of one caliph in one batch that a reader gave the same occasion key are joined by the script, and the
   groups are listed for the lead to check. The same key in two batches joins nothing by itself.
2. The script lists candidate pairs: the same source reference, a like Arabic quotation, a like summary.
3. The lead (the main session, not a reader) reads both lines of each candidate, and the page image where the lines
   do not settle it, and writes one of `same`, `about`, or kept apart, with a reason:
   `evidence/sound/occasion-joins.csv` (relation, volume_a, report_a, volume_b, report_b, reason; for `about`, A is
   about B) and `evidence/sound/occasion-not-joined.csv`.
4. As a second net the lead reads the whole list of occasions of each caliph once, in an order that sets like next
   to like (`--list`).

The decision is made from what the happening is: who, what, when. It is made without regard to the codes of
response or to which way a count would move.

## Limits to state in the paper

- The joining is one reading by one reader, the lead; it was not done twice.
- A pair the script did not list and the read-through did not catch stays counted twice. The Umar volume is the
  longer and repeats more, so a missed pair is more likely there.
- A report that holds an exchange is filed as a response even when it is also the only telling of a decision
  (`also:` in the reader's note). The decision is then not counted among the public measures.

## Amendment of 29 Nov 2026 (step 7), made after the first counts by occasion had been seen

The first counts by occasion were drawn up on 29 Nov 2026 (515 occasions; responses in tiers 1 and 2: Umar 69,
Uthman 20). The lead then read on the page the reports marked for reading, and set every tier-1 report beside the
text of the Sahih its footnote names. Three things were changed. Each is recorded so that the counts before and
after can both be given; `evidence/sound/counts-occasions.md` prints them side by side and lists every occasion
whose tier or codes moved.

1. **The response of an occasion told by reports that differ.** Where the best-tier reports of one exchange give
   different responses, the occasion now takes the response that stands later in list D. This is the coding sheet's
   own rule for a single report in which the caliph does two things ("take the one that comes later in list D");
   two tellings of one exchange that each give a part of what he did are the same case. A report that gives no
   response is taken only when no best-tier report gives one. Before, the occasion took the first such report in the
   order of the book, which made the result depend on where the compiler had placed a telling. Who the person is
   and what the matter is are taken from the same report as the response. Six occasions changed (U123, U598, U655,
   U663, U743, T377); three of them are in tiers 1 and 2 as first built (U598, U655, U663).
2. **Values settled by the lead on the page.** `evidence/sound/lead-settled.csv` holds, with the reason and what was
   read: scope `report` (a tier, or the footnote as it stands on the page where the reader had none or the wrong
   one; applied by `build_sound_table.py`, the reader's value kept in the column `as_read`); scope `occasion` (who
   the person is, where two readers filed one named person differently; applied by `join_sound_occasions.py`, the
   value built by rule kept in `as_built`); scope `note` (a caution or an outside verdict, changing no code). A
   reader's own file is never changed.
3. **The tier rule** (`method/scripts/sound_common.py`) was mended in two places found on the page: the title of a
   commentary on a Sahih is not the Sahih (Uthman volume, the unnumbered passage after no. 382), and the title of a
   printed part of al-Baladhuri that holds the word for "the two shaykhs" is not the two Sahihs (Umar volume,
   no. 799).

What settles a tier, for both volumes alike: tier 1 means that the act as coded stands in the wording of al-Bukhari
or Muslim. A report whose footnote names a Sahih for another part of the story takes the tier that the rest of its
footnote gives. A report whose quotation is found in a Sahih that its footnote does not name is raised, after the
Sahih's text has been read beside it. Both searches were run by script over every report of both volumes
(`match_sahih.py`, `find_in_sahih.py`). A verdict found outside the two collections is written as a note and does
not change a tier, because such verdicts were not looked for in the same way for every report.

Further limits to state in the paper:

- The settling is one reading by the lead, who knows what the paper asks; it was not done twice, and it was done
  after counts had been seen. Both counts are therefore given.
- The search for a Sahih's wording finds a report only when the reader's quotation is close to that wording. A
  report that stands in a Sahih in other words, under a footnote that does not name it, is missed, in both volumes.
