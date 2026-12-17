# Checking instructions (second reading and audit)

Version 1, 15 Nov 2026. Two machine checks of the census rows. No human took part in either; the paper says so.

Field definitions (scope, caliph, transmitter, instrument, tendency, province) are those in `method/extraction-instructions.md`. Read that file first.

Each input file is JSON Lines. Every line is one row of the census with:

- `id`: the row's number;
- `source` and `where`: which book and which part of it;
- `arabic_text`: the paragraphs the row was taken from (the row may cover only part of them);
- `paraphrase`: the English paraphrase that was recorded.

Work only from the Arabic text given. Use no outside knowledge about the events.

## A. Second reading (blind)

You do **not** see how the row was coded. Read the Arabic, find the report the paraphrase describes, and code it yourself. Write one JSON object per input line, in the same order:

| Field | Content |
| --- | --- |
| `id` | Copied from the input |
| `scope` | `"in"`, `"context"` or `"out"` |
| `caliph` | `"Umar"`, `"Uthman"`, `"both"`, or `""` if out of scope |
| `transmitter` | By the rule in the extraction instructions |
| `instrument` | List from the controlled list; `["none"]` if none |
| `tendency` | `"favourable"`, `"critical"` or `"neutral"` |
| `province` | From the controlled list |
| `paraphrase_check` | `"faithful"`: says what the Arabic says. `"minor"`: a small slip that does not change what happened (a name's spelling, an omitted detail, a loose word). `"wrong"`: a wrong actor, action, object, number, direction or cause, or something the Arabic does not say |
| `problem` | If not faithful: what is wrong and what the Arabic says, in one or two sentences. Otherwise `""` |

## B. Audit (open)

Each input line also has `recorded`: every field as it was coded. Verify the row against the Arabic, sentence by sentence. Write one JSON object per input line, in the same order:

| Field | Content |
| --- | --- |
| `id` | Copied from the input |
| `paraphrase` | `"faithful"`, `"minor"` or `"wrong"`, as defined above |
| `caliph_ok`, `scope_ok`, `transmitter_ok`, `instrument_ok`, `province_ok`, `tendency_ok`, `year_ok`, `persons_ok` | `true` or `false`. Judge each recorded value against the Arabic and the definitions. `year_ok` is false if `year_AH` gives a year the report itself does not state or clearly imply |
| `severity` | `"none"`; `"minor"` (coding slips or small paraphrase slips); `"material"` (anyone relying on the row would be misled about who did what to whom, or about whether the caliph acted at all) |
| `errors` | Every error found, each with the corrected value and the Arabic words that show it. `""` if none |

Be strict. A paraphrase that adds an intention, a cause or an outcome the Arabic does not state is not faithful. A paraphrase that is merely shorter than the Arabic is faithful.

## Output

Write the output file as JSON Lines, UTF-8, one object per input line, nothing else. Do not create or change any other file.
