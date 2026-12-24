# Independent language and counting reviews

These assignments extend the [record of editorial and reading work](../opus.md). All inputs were public research questions, passages or code. Claude Code ran on each assignment separately with model tools turned off. The service reports its own model labels in [checks.csv](checks.csv). The language and statistical reviews each returned a single turn labeled Opus 5.6. The code review finished in two turns with both Opus 5.6 and 4.8 in the usage record. These reviews provide opinions on calculations or language. They do not add independent observations to the experiment.

| Assignment | Evidence |
|---|---|
| Interpret علم in three contexts without seeing the proposed extraction | [Prompt](senses-prompt.txt) · [Assessment](senses.md) · [Source pages](../orders.md) |
| Audit counts for the seven-word reading, including the motivating pair and its shuffle | [Prompt](paired-prompt.txt) · [Assessment](paired.md) · [All grades](../orders-review/grades.csv) |
| Assess the two implementations of the reverse lookup | [Prompt](coverage-prompt.txt) · [Assessment](coverage.md) · [Study](../restart.md) |

## A separate proposal that did not reach an executable test

We asked for an [independent new study design](design-prompt.txt). The response described controlling for ordinary prose, splitting work families and checking whether an effect survived a change of edition. It left the actual operation unspecified. The response reported an interruption and the usage metadata listed two model labels. We recorded it as partial, with no experiment, score or assumption of single-model authorship. The table includes a fingerprint of the returned text. Its general advice has no evidentiary weight in the results.

## Verification

The code reviewer asked whether the two implementations used the same families and letter values. The [replay](../orders_replay.py) compares all 12,312 BB and BH record assignments to the family table and all 37 entries of the abjad table. Only BH00002 belongs to its own family in this inventory. Both programs exclude it as a source.

The language and statistics prompts were supplied as printed. The code review appended the five files identified in [the verifier](verify.py), each with its relative filename and a newline after its contents. The verifier checks the submitted prompts and the three saved review texts. The earlier numerical and reading replays do not require the command-line client or any external model.
