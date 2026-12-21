# What a single hamza changes for a reader

**30 of 30 with the hamza, 23 of 30 without it.** This tests the way we present Arabic to a reader. It does not test a numerical relation in the Writings.

In an [earlier continuous control](../explanations/fragment.md), a cut fell between “We read” and “his letter”. The search program had turned قرأنا into قرانا. Both readers missed the verb. Was that simply an unlucky passage?

| What the readers received at the right edge | Identified the verb | Uncertain | Selected a different category |
|---|---:|---:|---:|
| قرأنا | 30 | 0 | 0 |
| قرانا | 23 | 7 | 0 |

Each eligible excerpt ended at the verb, preserving the same seven preceding normalized tokens. Twenty separate AI readers worked in ten matched pairs. One reader in each pair saw the hamza on the three central items and the other did not. Each also received six other endings. The motivating example stayed out, and the full-clause checker confirmed the sense of reading for all 30. The one additional item قرآنا, with madda, was a noun and both of its readers identified a noun.

All 53 definite verb judgments included “we read” or “we read or recited”. The seven uncertain readings all included the correct possibility too. Several offered “our villages” or a form meaning that someone taught us to read. This is a difference in **certainty of parsing**. The unmarked version did not induce seven confident false translations.

## How strong is that difference?

The changes in the number recognized per packet were 0, 0, 0, 0, **2**, 0, **3**, **2**, 0, 0. The apparent seven-word improvement therefore rests on just three pairs of readers. We randomized by packet, so the analysis must also use packets. In **128 of 1,024** possible exchanges the difference is at least seven. The [prespecified test](plan.md) gives a one-sided **p = .125**. The size condition of at least six is met. The .01 threshold is missed. Treating the thirty items as independently assigned would exaggerate the strength of the evidence.

The six filler endings were identical for each pair. Of 60 filler judgments on each side, the groups gave 21 and 18 verb readings respectively, 20 and 20 nominal readings, 18 and 22 uncertain and 1 and 0 other. We did not use the fillers to exclude any readers. Closely related texts, recurring formulas and shared model behavior further limit interpretation.

**Practical decision.** Save search forms and source spellings at the same coordinates. Preserve the written form for readers because the mark is available and can distinguish readings. The evidence here does not quantify what happens with other spellings, longer texts, human readers or the full historical language.

## Audit and reproduction

[Plan](plan.md) · [Prompt](prompt.md) · [Eligibility](eligibility.csv) · [Allocation](assignment.csv) · [All endpoint judgments](readings.csv) · [Full contexts by ID](full-key.csv) · [Full-clause readings](reference.csv) · [Blocks](blocks.csv) · [Exact randomization distribution](result.json)

In [eligibility.csv](eligibility.csv) the column *seen* flags the held-out initiating work BH00286. We counted the Báb's two additional ambiguous occurrences when checking coverage. The comparison table includes only Bahá’u’lláh. A repeated occurrence in the same work cannot create another test passage. Each full context includes up to fourteen tokens on each side. The full-clause reader was asked to check whether قرأنا or قرآنا referred to a first-person plural verb of reading. This reader knew the distinction being checked. The excerpt readers saw only the grammatical alternatives, the other items in their packet, and their own version.

Use the [pinned original collection](../when-four-hundred/reproduction.md#replay-from-original-sources), Python 3.12 and the other folders in the project. From this folder, the first command reproduces the assignments and all numerical results from the archived judgments. The second optionally regenerates the private reading packets for a further study.

~~~sh
python3 -B score.py "$COLLECTION"
python3 -B packets.py "$COLLECTION" "$OUT"
~~~

[Assignment code](packets.py) · [Scoring code](score.py) · [Word alignment](../explanations/original.py) · [Reading guide](../../READING.md)

All qualitative decisions are from separate AI assignments. The role of packet order and shared model training deserves attention in a larger replication.
