# Joining exchanges into cases (module K)

Version 1.0, 29 Nov 2026. Written before any count had been drawn up.

## What this job is

You are given a list of **exchanges** between one caliph, Umar ibn al-Khattab or Uthman ibn Affan (may God be pleased with them), and persons. In each exchange a person or group puts something to the caliph (an objection, a complaint, advice, a request), or the person's conduct is taken up before the caliph; and the entry says what the caliph is told to have done or said. Each exchange has already been put together from the passages that tell it.

One **case** is often still spread over several exchanges of the list, because the early books tell its stages apart: in one passage the complaint reaches the caliph, in another he hears the witnesses, in a third he gives his decision. A much-told case would then be counted several times.

Your job is to find the exchanges that belong to **one case with one person**, and to write them down as groups. You judge nothing else. You add nothing from memory beyond what is needed to see that two names are one person.

## What you are given

The part files of the list. Read every part with the Read tool, **all in one message**, then work from what you read. Open no other file.

An exchange looks like this:

```
[OT045] al-Walid ibn Uqba, governor of Kufa
  brought to the caliph by: men of Kufa
  told: Men of Kufa testify that he drank wine. The caliph sends for him ...
  told also: ...
```

- The code in square brackets is the id of the exchange.
- **The first line names the person the exchange is with.** `brought to the caliph by` is there only when someone else complained of that person or reported him; that someone is not the person of the exchange.
- `told` and `told also` are what different passages tell of this exchange.

The list is sorted so that names that look alike stand near each other. The same person can still stand in two places (under his name and under a description), so look through the whole list.

## The rule

A case is **one person, one matter, one proceeding**. Join two exchanges only when all three hold.

1. **One person.** The first lines name the same person, or the same group of people. This is the first test, and nothing overrides it. The only exception: one names a group and the other the man who speaks for that group.
2. **One matter.** The same charge against him, or the same complaint, demand, advice or request of his.
3. **One proceeding.** From the time the matter reaches the caliph to what he does about it. These are stages of one proceeding, and are joined even when each exchange tells only one of them:
   - the complaint or report about a person; the inquiry, the summons or the hearing of witnesses; the decision (he is punished, removed, cleared or let be);
   - a demand or request that one person or group presses on the caliph during one coming to him, with his answer, told in pieces;
   - the same exchange told once more in other words, which the list still holds apart.

**Do not join:**

- exchanges whose persons differ, even in one episode: the official complained of and the people who complain of him; a man reported and the governor who reports him; a man and the Companion who speaks up for him; a man and the bystanders; two men who each speak for himself;
- a new proceeding: a later complaint on another charge; a second coming after the first was settled; a second punishment at another time; the same request made again in another year;
- the person's own objection to the caliph's decision, or his request after it (for pardon, for his stipend, to be relieved of his post): these are exchanges of their own;
- another matter of the same person;
- cases that are merely alike (two governors, each complained of by his province).

When you are not sure, do not join. You may record the doubt (see below).

## How to work

Go through the list person by person. For each person with two or more exchanges, ask of each pair: is it the same matter, and one proceeding? Before you write a group, read the first line of each of its exchanges again. If they do not name the same person (or a group and its spokesman), it is not a group.

## What you write

One file, named for you in the task: one JSON object per line (JSONL, UTF-8).

- For each set of two or more exchanges that are one case: `{"person": "al-Walid ibn Uqba", "group": ["OT045", "OT046", "OT051"], "why": "..."}`. `person` is the one person (or one group) of the case. `why` says in 15 words at most what the case is.
- For exchanges you thought of joining and did not: `{"maybe": ["OT044", "OT049"], "why": "..."}`. `why` says in 15 words at most what holds you back.

An exchange may stand in one `group` at most. An exchange that is a case by itself is written nowhere. If no two exchanges are one case, write an empty file.

## When you have written the file

Reply with the number of groups, the number of exchanges in them, and the number of doubts. Do not run any check: it is run for you.
