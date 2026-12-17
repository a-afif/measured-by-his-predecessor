# Objections in distinct acts: rule (written 29 Nov 2026, before any event was assigned to an act)

Approved by the user on 29 Nov 2026 as part of step 2 of the revision of paper-B. Its SHA-256 is in `method/distinct-acts-rule.frozen`. Amendments are dated, written below the line at the end, and written before the decisions they govern.

**Disclosure.** This recount is made **after** the counts by event were seen (`analysis/thesis-b-tests/results.md`, test 3: an objection is told for 34 of Umar's 99 events and 41 of Uthman's 63). It answers a reviewer's point that those counts are of tellings, not of acts. The paper says that the recount was made after the event counts were seen.

## 1. What is counted

The paired acts of module P (`analysis/paired-acts.csv`; one line an event, with `act_type`, `act`, `target`, `reaction`), of Umar and of Uthman (the `caliph` of `evidence/events.csv`; events of both are left out), of the four kinds that have at least eight events for each caliph and are alike for the two:

- punishing a named person;
- keeping or removing a governor under complaint;
- a land grant;
- the reserved pasture.

"Wealth to the caliph's kin or himself" is reported apart, as a difference of practice (Umar's acts of that kind are nearly all refusals, Uthman's gifts), and is not pooled.

## 2. When two events are one act

Two events are one act if all of these hold:

1. the same caliph;
2. the same kind of act;
3. the same object: the same person punished for the same deed; the same measure (the same pasture or reserve, enlarged or made, in the same place); the same grant (the same land to the same grantee); the same governor's case (the same governor, the same complaint or the same removal).

A telling of the act in a list of charges brought against the caliph, or in his answer to a charge, is the same act as the deed it names. Two deeds of the same kind against the same object at clearly different times (a governor complained of twice for different things, a man punished twice) are two acts. Where the passages do not show whether two events are one deed or two, they are **one** act (this errs towards fewer acts, against the counts by event).

The decisions are made from the fields `act`, `target`, `summary` and `key_quote_arabic` of module P and the event label, by the main session, one by one, each with its reason, in `analysis/distinct-acts/decisions.csv`. Where those do not settle it, the Arabic of the event is read.

## 3. What is reported

For each caliph, each kind and the four pooled, in each of the three ways of counting (all; no Sayf; strict, by `ways.py`):

- the number of distinct acts;
- the acts with an objection told: an act counts as objected to if any of its events records an objection (`objection at the time`, `both approval and objection`, `objection later, among the charges`);
- the subset with an objection **at the time** (`objection at the time` or `both approval and objection` in any of its events).

An act survives in a way of counting if any of its events survives in it. A Fisher exact test, two-sided, is given as a rough guide. No rule of pass or fail is set: the recount is descriptive.

## 4. What the paper says

If the gap holds in distinct acts, the paper says so, with the counts. If it does not, the paper says that objections to Uthman's acts of these kinds are **told** far more often, which is a fact about the record.

---

Amendments (dated, each written before the decisions it governs):
