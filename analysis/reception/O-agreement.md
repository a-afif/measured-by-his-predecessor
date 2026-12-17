# Test O: agreement of two blind readings

Batches: O01, O07 (drawn by seed 20261129, `analysis/reception/O-samples.txt`). 116 passages.

| Field | Share alike | Cohen's kappa |
|---|---|---|
| omission_or_not | 98% | 0.91 |
| kind | 97% | 0.87 |
| reason | 98% | 0.91 |
| matter | 93% | 0.91 |
| sensitive_report | 99% | 0.88 |

`matter` is compared on all passages (a false hit still gets a matter). Passages where kind or reason differ, or matter differs on an omission:

| Hit | Reading 1 | Reading 2 |
|---|---|---|
| O0024 | rule / - / other | not_omission / - / prophet |
| O0362 | poetry_list / other / other | report / other / other |
| O0368 | rule / sensitivity / later | not_omission / - / later |
| O0386 | report / other / prophet | report / sensitivity / prophet |
