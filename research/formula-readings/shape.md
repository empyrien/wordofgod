# Do selected phrases connect?

**No pass on the Íqán or on 507 further works.** A separate criticism from Claude Code exposed a limitation of the scoring method. Below, two radically different readings have numerically identical results, including every possible ordering.

## From one word to a selection of phrases

In the Báb’s [explanation of one word](five.md), the outer letters are identical and dark and the central alif luminous. Claude Code proposed an extension to **phrases** and wrote [the selector and score](bab_seams.py). The extension is our hypothesis. There is no textual instruction here to extend the description to prose.

In a unit of text, keep the first two to seven words in succession that have matching outer letters from that dark set and one central alif. Take the earliest start, then the shortest qualifying length. Skip the following unit. The only test of intelligibility concerns the last word of one piece meeting the first of another. Words copied together already belong together. The comparison score estimates how often such a pair occurs relative to its separate frequencies in the first four fifths of the *Epistle to the Son of the Wolf*. It keeps the 80 commonest words and reduces the others to an ending and a possible article.

## Two stages

[First plan](shape-plan.md) · [Positions](data/shape-positions.csv) · [Results](data/shape-results.json)

The *Kitáb-i-Íqán* gave 102 pieces and 510 words. We required a one-sided p ≤ .01 against 1,999 orders shuffled within successive groups of six pieces. The result was **.021**. The genuine control, an untouched part of the reference cut into the same lengths, gave .0005. Changing the letter class, making the outer letters unequal or requiring a different centre gave .656, .215 and .1145. These separate p values do not establish a difference between the tests. The rule stopped before asking readers to interpret any selected lines.

[Transfer plan](shape-other-plan.md) · [All eligibility decisions](data/shape-status.csv) · [Single works](data/shape-single.csv) · [Long-work coordinates](data/shape-other-positions.csv) · [All per-work scores](data/shape-by-work.csv) · [Totals and controls](data/shape-pool.csv)

We repeated the frozen method in other inventory families, retaining one representative per family. A second, pooled test kept all representatives with at least six pieces and permuted each work separately 9,999 times. No passage crossed from one work to another.

| Collection | Works pooled | New joins | Target p | Real prose p | Long works tested separately | Passes |
|---|---:|---:|---:|---:|---:|---:|
| Bahá’u’lláh | 507 | 5,174 | .1087 | .0001 | 17 | 0 |
| Báb | 110 | 4,468 | .6463 | .0001 | 22 | 0 |
| ‘Abdu’l-Bahá | 79 | 1,055 | .8347 | .0001 | 5 | 0 |

For Bahá’u’lláh, 1,086 shuffles tied or beat the observed score. There were 264 works above their own shuffle mean. Excluding the largest contributor, BH00044, gave .1422. Even before adjustment, the smallest p of the 17 long works was .051. Six failed the genuine-prose check. One additional long work of the Báb, BB00003, was too long for that individual check and appears only in the pool. In the pooled control the reference prose is reused, dropping the four joins across restarts in the first row. Thus the very small control p values have a limited interpretation. The reference is familiar and the samples overlap. This is a check that the procedure can recognize ordinary continuity under favourable conditions.

## How to fool the score

In the following **invented** example, one clause reads “I walked by the heart’s light alone.” Replace it in the source with “I planted the grape seeds alone.” Both bold pieces pass the same selection rule. After selection the verbs governing those phrases have disappeared.

| Start retained | Next selected piece | Informal reading |
|---|---|---|
| دخلت البلد | **بنور القلب** | I entered the town by the heart’s light … |
| دخلت البلد | **بذور العنب** | I entered the town grape seeds … |

Both intervening pieces have nine letters with ب at the ends and ا in the middle. The first words end in ر. The last words begin with ال and end in ب. The judge cannot tell which piece it got. Claude suggested this counterexample. [Checking it against the actual reference](shape_check.py) produced ten distinct scores across 24 arrangements, with **zero differences** between corresponding scores.

Language, local repetition, editorial punctuation and the frequency of attached particles such as ب can all influence this test. Its failure rules out advancement under this particular procedure. The example is also a reason to assess actual grammatical dependencies and sustained sense across new joins on a known secondary reading.

## Reproduce

Use the same [raw collection](../partial-inventory/snapshot.json) in `.work/collection` and [prepared RAW](../numbered-copies/README.md#reproduce-the-tables), Python 3.12 and NumPy 2.3.5. Use a fresh output directory. This writes intermediate texts only into the private directories.

```bash
D=research/formula-readings
OUT=$(mktemp -d)
python3 -B "$D/shape_run.py" .work/collection "$OUT" "$OUT/first"
python3 -B "$D/shape_other.py" .work/collection "$RAW" "$OUT" "$OUT/other"
python3 -B "$D/shape_check.py" .work/collection
for f in "$OUT"/shape-*.csv "$OUT"/shape-results.json
do
    cmp "$f" "$D/data/$(basename "$f")"
done
```
