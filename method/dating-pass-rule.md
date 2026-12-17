# Dating pass on Uthman's undated critic episodes: the rule

Written 29 Nov 2026 (late night), after the user's "start then", **before any of the episodes was placed**. Frozen with this file's SHA-256 in `method/dating-pass-rule.frozen`; a change after that is made only as a dated amendment at the end, with its reason, and both results are shown.

## What had been seen before this rule was written (disclosed)

The labels of the 52 episodes; that module R's blind case joining places 12 of them (11 late, 1 early) and gives 4 dated tellings that differ; that 13 of them name one of five Companions whose deaths Khalifah files under 32 or 33; the dated events that name Abu Dharr, Ammar, Ibn Mas'ud and Ibn Awf; and the tipping point of the test (10 or 11 of the 52 early turn the order of the two steps). None of the episodes had been read one by one or given a year.

## The episodes

The events of `evidence/events.csv` in which Uthman acts (`caliph_acted` true), whose first coding marks *handling of a critic*, and which at dating level D (stated, annal, cue-firm, cue-probable, cue-weak) carry no date or a date that does not fall inside one of his two halves (24–29, 30–35). There are 52. `python -I method/scripts/dating_pass.py . list` prints them in a fixed order.

## Anchors (only these)

Each anchor is logged in `analysis/dating-pass/decisions.csv` with its type, its source (census row, card landmark, or work with volume and page), and the words that carry it.

- **A1, the same affair dated elsewhere.** Another event of the census that tells the same affair and carries a date at level C or better (stated, annal, cue-firm, cue-probable). Same affair means the same named person or persons in the same roles, doing the same thing. A telling joined to the episode in one case by module R's blind case readers counts. Any other match is made by the lead from the labels, the persons and, where needed, the Arabic, and the reason is logged. In doubt, it is not the same affair.
- **A2, a landmark the episode itself names or presupposes in its own words.** A landmark of `method/chronology-card.md` (for example "after he had sent them to Syria", "while he was besieged"), or an official shown in post in the episode, placed by the card's tenures (B01–B14) or, where the card has none, by `evidence/officials.csv`. The core range is used; the wide range is kept for a check.
- **A3, a death.** A person who acts or is acted on alive in the episode (speaks, is spoken to, is visited, is struck) bounds it by his death. The year is the card's where it has the death (K42 Abu Dharr, K44 Abd al-Rahman ibn Awf); otherwise it is read in the local texts of the census works, each statement logged with work, volume and page (by the page marks), and the card's rule is applied to the years given (a year given by one source only is dropped when it lies more than two years from the median). An episode that is the death itself (the last illness, the burial) takes the death year.
- **A4, the reign.** 24–35. An episode with no other anchor keeps this range.

**Not anchors:** a modern study; my own knowledge of when something happened; the tone or theme of a report; the death year of a narrator; the order of reports inside a work that is not arranged by years (Ibn Sa'd's lives, al-Baladhuri's *Ansab*, Ibn Shabba's chapters); the year-35 sections of al-Tabari and Khalifah on Uthman's conduct and life (set aside already by `assign_periods.py` for the same reason).

## Combining and placing

- The episode's range is the intersection of the ranges its anchors give. An empty intersection is a **conflict**: both ranges are logged and the episode is not placed.
- A state that lasts (a confinement, a quarrel kept up) is bounded by the span of the state.
- **Early** if the range lies inside 24–29; **late** if inside 30–35; **on the cut** if the range has an anchor beyond the reign and holds both 29 and 30; **no anchor** if only A4 applies.

## The tests (fixed now)

1. **The order of the two steps** (distance between the shares of the seventeen instruments, level D, first coding): the step at the handover (Umar 18–23 against Uthman 24–29) against the step inside Uthman's reign (24–29 against 30–35). Placed episodes go to their half. **Worst case:** every episode on the cut, with no anchor, or in conflict goes to the first half. The other 204 undated or crossing events of Uthman are shown four ways, as in `explore_thesis.py` part `tip`: left out, spread as his dated events are, all late, all early. Where the worst case turns the order: the share of 2,000 draws in which it turns when each unplaced episode falls in the first half with the chance its range gives (its years in 24–29 over its years), the other undated events spread as the dated ones are.
2. **Critic episodes a year**, first half against second (30–34, and 30–35), the dated ones and the placed ones counted, with the lowest and highest values the unplaced ones allow.

## What follows (fixed now)

- If **ten or more** of the 52 are placed early, thesis A as worded in `analysis/thesis-options.md` 4.5 falls, and the paper is thesis B.
- If fewer are placed early and the worst case of test 1 keeps the order, the weak point is mended.
- If fewer are placed early but the worst case turns the order, A is **not settled**: the paper may not rest on the order of the two steps, and may rest on test 2 only if its highest value for 24–29 stays below its lowest for 30–34.
