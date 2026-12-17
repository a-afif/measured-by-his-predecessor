# How the cases "taken up with no complainant named" are read (written 1 Dec 2026, before any of them is read)

## Why

In paper-C an official accused of a fault is "taken up unasked" when no telling kept of the case names who brought the
matter to the caliph (the readers' field `brought_by` is empty in every telling). That says only that no one is named.
It does not say that the caliph found the matter out himself. Two reviews of paper-C (30 Nov 2026) asked that these
cases be read and listed. Umar has 28 such cases and Uthman 3 (cases: the first joining reading, then the first case
reading; all reports; the firmest telling; `method/scripts/response_cell_detail.py`).

## What is read

The Arabic of every telling kept of each of the 31 cases, as the readers had it (`analysis/focal/in/R*.jsonl`). The
main analysis session reads them. It knows the paper's argument; that is said wherever the result is used.

## The question, and the four answers

How, by what the passage says, did the matter of the official's conduct come before the caliph?

1. **Seen or asked by the caliph himself.** The passage has the caliph see it, go to the official, find it, or ask about
   it on his own; or the official, or his messenger, brings the matter itself before him (money, a gift, booty, a
   letter of his own, his own words spoken to the caliph).
2. **Reached him, no one named.** The passage says it reached him, he heard, he learned, it was told him, or it was
   written to him, and names or describes no one who told him.
3. **Someone named or described told him.** The passage names or describes who told him or complained (a person, a
   group, the people of a place, the writer of a letter), in any telling kept of the case.
4. **Not said.** The passage does not say how the matter came before him.

Where tellings of one case differ, the case takes the lowest-numbered answer that any telling gives under 3, else
under 1, else 2, else 4: that is, a named teller in any telling makes the case 3; otherwise a telling in which the
caliph sees or asks himself makes it 1.

## What is not read here

The response is not re-coded; nor is the kind of person or the matter. A case that proves not to be an official
accused of a fault is noted, and stays in the count as the reading coded it; the note is reported.

## How the result is used

The four answers are counted for each caliph and every case is listed (caliph, official, matter, how it came before
him, the words that show it, the response as coded). The comparison of the two caliphs is reported for answer 1 alone
and for answers 1 and 2 together, against the two baselines of paper-C (each caliph's share of the events in which a
caliph acts; his years of rule). Nothing else in the paper is changed by it.
