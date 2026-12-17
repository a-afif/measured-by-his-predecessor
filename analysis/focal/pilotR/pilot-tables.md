# Module R: the readings made so far (pilot)

Built by `method/scripts/response_pilot_tables.py`. It measures the reading. It holds no count of responses and nothing by caliph except the make-up of the batches.

## What was read

| Batch | Events | of Umar | of Uthman | of both | Arabic characters | Readings |
|---|---:|---:|---:|---:|---:|---|
| R01 | 13 | 8 | 5 | 0 | 38,932 | read1, read2 |
| R02 | 18 | 10 | 8 | 0 | 20,301 | read1, read2 |
| R03 | 16 | 7 | 9 | 0 | 28,052 | read1, read2 |

## What each reading found

| Batch | Reading | Events | With an encounter | Encounters | Quotations exact | near | not found |
|---|---|---:|---:|---:|---:|---:|---:|
| R01 | read1 | 13 | 11 | 31 | 31 | 0 | 0 |
| R01 | read2 | 13 | 11 | 25 | 25 | 0 | 0 |
| R02 | read1 | 18 | 13 | 19 | 19 | 0 | 0 |
| R02 | read2 | 18 | 13 | 19 | 19 | 0 | 0 |
| R03 | read1 | 16 | 15 | 22 | 22 | 0 | 0 |
| R03 | read2 | 16 | 15 | 18 | 17 | 1 | 0 |

## Events with an encounter, by what marked the event

An event may be marked by several sources. The share is of the events of that source that were read.

| Marked by | Events read | With an encounter, reading 1 | reading 2 |
|---|---:|---:|---:|
| critic | 14 | 12 of 14 (86%) | 12 of 14 (86%) |
| complaint | 13 | 13 of 13 (100%) | 13 of 13 (100%) |
| objection to an act | 8 | 7 of 8 (88%) | 7 of 8 (88%) |
| oversight occasion | 14 | 11 of 14 (79%) | 11 of 14 (79%) |
| critic or complaint (oversight reading) | 3 | 2 of 3 (67%) | 2 of 3 (67%) |
| contrary advice | 7 | 5 of 7 (71%) | 5 of 7 (71%) |
| request to advance | 4 | 4 of 4 (100%) | 4 of 4 (100%) |
| (all events) | 47 | 39 of 47 (83%) | 39 of 47 (83%) |

## What the runs took

Tokens of a run: what the reader held at the end (everything it was sent, counted once) plus what it wrote. Cache reads are the same material read again on later turns and are listed apart.

| Batch | Reading | Model | Tokens | of which written | Cache reads | Turns | Seconds | List price, USD |
|---|---|---|---:|---:|---:|---:|---:|---:|
| R01 | read1 | claude-sonnet-5-5 (claude -p, a session of its own) | 134,527 | 49,784 | 121,297 | 6 | 330 | 0.85 |
| R01 | read2 | claude-sonnet-5-5 (claude -p, a session of its own) | 132,202 | 48,572 | 121,735 | 6 | 330 | 0.83 |
| R02 | read1 | claude-sonnet-5-5 (claude -p, a session of its own) | 67,075 | 22,117 | 67,823 | 6 | 155 | 0.41 |
| R02 | read2 | claude-sonnet-5-5 (claude -p, a session of its own) | 60,627 | 19,613 | 66,623 | 6 | 137 | 0.37 |
| R03 | read1 | claude-sonnet-5-5 (claude -p, a session of its own) | 80,442 | 26,881 | 83,780 | 6 | 182 | 0.49 |
| R03 | read2 | claude-sonnet-5-5 (claude -p, a session of its own) | 65,638 | 19,493 | 77,729 | 6 | 138 | 0.39 |
| **all 6 runs** | | | **540,511** | | 538,987 | | | 3.34 |

## What the full reading would take, scaled from these runs

The whole of module R: 555 events, 962,678 Arabic characters, 35 batches. Read once, and a fifth of the batches read a second time.

| | |
|---|---:|
| Tokens for 1,000 Arabic characters | 3,096.2 |
| Tokens for one event | 5,750.1 |
| The full reading, scaled by characters | 3,576,821 |
| The full reading, scaled by events | 3,829,578 |
| List price of these runs for 1,000 characters, USD | 0.019 |
| List price of the full reading, scaled by characters, USD | 22 |
