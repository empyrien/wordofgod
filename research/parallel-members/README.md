# A Persian line that can be composed twice

**A rule made the same seven Persian words appear in two works by Bahá’u’lláh.** Each time the first three words were the beginning of one exclamation and the next four were the middle of the next. Both sources already put these expressions in the same places. In each case **all six** ways of doing the experiment received a passing mark. The test showed why hearing good Persian twice, even in apparently new wording, can be misleading.

[Method fixed before screening](plan.md) · [Screening code from Claude](stair.py) · [All marks](data/ratings.csv) · [Follow-up](wine.md)

## A rule that has to earn its order

Read the opening of one statement, the middle of a second and the end of a third. A program picks the boundaries from the words shared across the three statements. Carry over word order within a piece. Compare with all five other ways of using each statement once. The following are **constructed fragments** of the two trial readings. The labels A and B refer to the sources. The vertical strokes mark cuts.

| | Opening from 1 | Middle from 2 | Start of ending from 3 |
|---|---|---|---|
| A | چه لطیف است | این خمر طهور از | حنجر روحا |
| B | چه لطیف است | این خمر طهور از | کأوس کافور |

A rough sense of the common beginning is “How delicate is this pure wine from …”. Neither source begins its wine statement that way. The endings differ. Compare the second exclamations in [the first Tablet](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/583990268/1) and [The Four Valleys §38](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/call-divine-beloved/9). In A the throat belongs with a song. In B the cups belong with food. The cuts give the wine a different source each time. Ordinary grammar permits both. We found no independent instruction to prefer either.

## Did the rule work more generally?

Claude designed and implemented the rule. I ran it on the inventory, prepared the study and scored Claude's masked readings. Each card went into its own session in the same model family, without the identity, cuts or key. The reader had to state the meaning before assigning 1 or 0. Recognizable language, data already seen elsewhere and the same model providing both rule and judgements limit independence. No human panel has rated these lines.

The [original screen](data/initial.json) left 22 BB and BH groups plus 8 AB in the trial half. The [one planned relaxation](data/shorter.json) gave 15 Báb groups, 15 Bahá’u’lláh and 11 ‘Abdu’l-Bahá. These are **41** observations for group comparisons. The **287** readings are seven versions of each observation. One is an intact member. The other half remains closed to reading in this test. The complete index, including that half, helped count word frequencies and reject copies.

| Group | Families | 123 | 231 | 312 | 321 | 213 | 132 | Intact |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Báb and Bahá’u’lláh | 30 | 11 | 14 | 12 | 12 | 15 | 13 | 17 |
| Arabic | 20 | 7 | 10 | 9 | 9 | 11 | 8 | 11 |
| Persian | 4 | 2 | 2 | 1 | 1 | 2 | 1 | 3 |
| Mixed or unclassified | 6 | 2 | 2 | 2 | 2 | 2 | 4 | 3 |
| ‘Abdu’l-Bahá | 11 | 4 | 5 | 5 | 6 | 6 | 5 | 6 |

The first row sums the next three. [Breakdown](data/marks.csv) · [All predeclared statistics](data/ratings.json). The first three combinations each use all three beginnings, middles and endings once between them. The second three do the same. Their difference for the main group was (37 − 40) / 30 = **−0.10**. Both groups fell below 100 and even the intact pieces were below 70% each. Some pieces are fragments of longer sentences. The trial is **uninformative about a general effect**. We will not open the other half with this rule.

In the main group the proposed order **never passed alone**. In ten families none passed, and in five all six passed. Four had a single pass in a different order. For the other eleven families used as a comparison, the proposed order also never passed alone. [All combinations of results](data/wine-pattern.csv). A passage that allows any rearrangement is a particularly poor witness to a required order.

## Reproduce

Use Python 3.12, standard library. From this directory, the first command reproduces the ratings summary from the published coordinate key and marks. It needs neither a model nor the source corpus. Each recorded answer is linked to its exact prompt and stripped response by SHA-256. Model runs themselves are not deterministic.

```sh
python3 -B ratings.py data
python3 -B sample.py "$RAW" data
python3 -B wine.py "$RAW" "$PREPARED" "$OLDER_TSV" data
python3 -B third.py "$RAW" data
```

For the source runs use the prepared inventory and the 53 transcribed companions described in [the adjoining studies](../nineteen-rivers/), plus the earlier texts prepared with [older.py](../nineteen-rivers/older.py). The optional private importer in [ratings.py](ratings.py) checks the words of all 287 prompts against a fresh reconstruction. The released scores were also reproduced with the public key alone. No manuscript images, whole works or model translations are distributed here.
