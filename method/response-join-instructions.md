# Joining tellings of one exchange (module J)

Version 1.1, 29 Nov 2026. Settled after one try-out on a short list (what it changed is at the end). Written before any count had been drawn up from the entries.

## What this job is

You are given a list of short entries about one caliph: Umar ibn al-Khattab or Uthman ibn Affan (may God be pleased with them). Each entry describes one **exchange between the caliph and one person** (or one group of people speaking together): the person puts something to the caliph (an objection, a complaint, advice, a request), or the person's conduct is taken up before the caliph; and the entry says what the caliph is told to have done or said.

The entries were written by different readers from passages of different early books. The same exchange with the same person is therefore often in the list more than once: with the name spelt in other ways, with more or less detail, and sometimes with a different account of what the caliph did.

Your job is to find the entries that tell **the same exchange with the same person**, and to write them down as groups. You judge nothing else. You add nothing from memory beyond what is needed to see that two names are one person.

## What you are given

The part files of the list. Read every part with the Read tool, **all in one message**, then work from what you read. Open no other file.

An entry looks like this:

```
[JT017] Abu Dharr
  brought to the caliph by: Mu'awiya, governor of Syria
  key: abu-dharr-sent-to-rabadha
  told: Mu'awiya writes that Abu Dharr is stirring up Syria. The caliph has him brought to Madinah and ...
  told also: ...
  words quoted: «...»
```

- The code in square brackets is the entry's id.
- **The first line names the person the exchange is with.** `brought to the caliph by` is there only when someone else complained of that person or reported him; that someone is not the person of the entry.
- `key` is a short label an earlier reader gave the happening. Labels for one happening often differ from reader to reader, and one label is often given to several different exchanges of one episode. A label is a hint, never a proof.
- `told` is what one passage tells; `told also` is what another passage tells of the same exchange in another way.
- `words quoted` are Arabic words from the passages.

The entries are sorted so that names that look alike stand near each other. The same person can still stand in two places (under his own name and under a description), so look through the whole list.

## The rule

A group is about **one person, one matter, one occasion**. Join two entries only when all three hold.

1. **One person.** The first lines of the two entries name the same person, or the same group of people. This is the first test, and nothing overrides it. The only exception: one entry names a group and the other names the man who speaks for that group in that exchange.
2. **One matter.** The same objection, complaint, advice or request; or the same conduct of that person taken up.
3. **One occasion.** The same meeting, letter or hearing, at the same time. A person who came before the caliph more than once has more than one exchange: a man reproved in one year and sent away in a later year is two; a governor complained of by two delegations in two years is two.

Entries of one exchange may differ in detail, in wording, in who else is named, in how full they are, and **in what the caliph is said to have done**. They are still one exchange: join them.

**Never join entries whose persons differ, even when they stand in the same episode and carry the same key.** One episode usually holds several exchanges, each with its own person, and each is counted by itself:

- the official who is complained of, and the people who complain of him: two persons, two exchanges;
- a man who is reported to the caliph, and the governor who reports him and asks leave to punish him: two;
- a man brought before the caliph, and a Companion who speaks up for him: two;
- a man, and the bystanders who say something to the caliph about him: two;
- two men who speak in the same sitting, each for himself: two.

Do not join, either:

- the same person about another matter, if the entries show it as a separate matter;
- entries that are merely alike (two governors, each complained of by his province).

When you are not sure, do not join. You may record the doubt (see below).

## How to work

Go through the list person by person. For each person with two or more entries, sort his entries by occasion and matter; each set of two or more that tells one exchange is a group. Then look once more through the entries named by a description ("a man of Kufa", "the delegation of Egypt") for tellings of one exchange under different descriptions.

Before you write a group, read the first line of each of its entries again. If they do not name the same person (or a group and its spokesman), it is not a group.

## What you write

One file, named for you in the task: one JSON object per line (JSONL, UTF-8).

- For each set of two or more entries that tell one exchange: `{"person": "Abu Dharr", "group": ["JT017", "JT203", "JT311"], "why": "..."}`. `person` is the one person (or one group) that every entry of the set is about. `why` says in 15 words at most what the exchange is.
- For entries you thought of joining and did not: `{"maybe": ["JT044", "JT045"], "why": "..."}`. `why` says in 15 words at most what holds you back.

An entry may stand in one `group` at most. An entry that tells an exchange found nowhere else in the list is written nowhere. If no two entries tell one exchange, write an empty file.

## When you have written the file

Reply with the number of groups, the number of entries in them, and the number of doubts. Do not run any check: it is run for you.

## What the try-out changed (29 Nov 2026)

Version 1.0 was tried once on a short list (56 entries of an unfinished reading; its groups were used for nothing). Of its ten groups, four joined entries about different persons of one episode (a man and the bystanders; a governor and those who complained of him; a man reported and the governor who reported him; a man and the Companion who spoke for him), and one joined two different occasions of one person. The rule of one person, one matter, one occasion was therefore put first and made absolute, the cases above were named, a way of working was given, and each group must now name its one person. No count had been drawn up.
