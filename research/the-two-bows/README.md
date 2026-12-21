# Which word comes first?

Two Arabic words for humility, **خضوع** (*khuḍūʿ*) and **خشوع** (*khushūʿ*), differ in one consonant. They are often translated with overlapping words such as submission, humility and reverence. Their related forms can also be paired. In the [Long Obligatory Prayer](https://www.bahai.org/r/160860038) Bahá’u’lláh places **خاضعاً** before **خاشعاً**. A [passage about a mountain](exceptions.md) has precisely those two forms in the opposite order.

![The consonant ḍād comes first in 30 of 39 first pairs in the Báb’s works and 274 of 278 in Bahá’u’lláh’s. The remaining pairs run in the other direction.](order.svg)

## What was at stake

The [previous comparison](../the-middle-number/README.md) began with a difference of 500. If two words have identical spellings except for ض (800) and ش (300), the difference is guaranteed. Anyone can verify it by subtracting the two letters. **Which letter comes first** is a separate question. So is whether the two words that follow each member of the pair can also be anticipated.

The [plan published before the count](https://github.com/empyrien/wordofgod/blob/98293a118cc9986ac4d086bcd359e8cc7a3587d8/research/the-two-bows/plan.md) set aside the nine works behind the examples and the two exact verb forms, then predicted ض before ش in other spellings. A separate implementation agreed on the main counts. The first eligible pair in each remaining work gave the following results.

| Works attributed to | ض first | ش first | Share in predicted order | One pair per distinct spelling pattern | One-sided fair-order reference |
|---|---:|---:|---:|---:|---:|
| The Báb | 30 | 9 | 76.9% | 13/17 | 0.000533 |
| Bahá’u’lláh | 274 | 4 | 98.6% | 20/21 | 5.09 × 10⁻⁷⁶ |
| ‘Abdu’l-Bahá, separate comparison | 322 | 9 | 97.3% | 23/25 | 2.77 × 10⁻⁸³ |

Both Authors met the planned direction criterion. The final column asks how often independent fair coin flips would produce at least as many in the predicted order. The .025 cutoffs apply only to the two planned comparisons. Prayers, quotations and familiar turns of phrase have histories. Treating every work as an independent fair coin would give a misleading measure of the evidence for a numerical intention. The other corpus shows the same strong habit, and [earlier texts already pair the roots](exceptions.md).

## How much is habitual phrasing?

The following checks were prompted by the results. The first three rows retain the first qualifying pair and then filter those pairs. They never promote a later pair to replace one that was removed.

| First pairs in the expected order | The Báb | Bahá’u’lláh | ‘Abdu’l-Bahá |
|---|---:|---:|---:|
| Joined only by “and”, separate or attached | 8/8 | 214/215 | 182/186 |
| All other constructions | 22/31 | 60/63 | 140/145 |
| Exclude both “and” pairs and every spelling containing خضوع or خشوع | 19/28 | 50/52 | 135/140 |
| Keep one per surrounding context | 29/38 | 273/277 | 318/327 |
| Rerun with ة treated like ه in the letter filter | 31/40 | 276/281 | 341/352 |

The looser spelling check admits a further reversal in [BH00478 ¶13](https://www.bahai.org/r/160777022). In the main count, the direction also holds for 53 of 56 Arabic, 13 of 13 Persian and 208 of 209 mixed-language works of Bahá’u’lláh. Those are catalogue labels for whole works. A Persian work may quote Arabic. Neither spelling nor a catalogue entry settles the function of a single word.

**What the result lets a reader do.** Given a matching pair with the two distinguishing consonants covered up, there is a very good first guess in these works of Bahá’u’lláh. It helps much less in the Báb’s works. A conventional order alone does not tell us which pair to choose or what comes next. The specified combinations with Lordship, Godhead and eternity occur only in the three starting works. The joint clues جعلتني and مشرق or مغرب in the preceding nineteen positions occur with a matching pair only in the Long Obligatory Prayer. There is no new four-part example and no additional sentence.

## Reproduce the result

Use Python 3.12. Run `python3 -B verify.py /path/to/PI_browser/data/collection` in this directory with the [pinned inventory](../partial-inventory/snapshot.json) and sibling research directories in place.

* The [search](order.py) uses one [representative](../text-families/components.csv) per family and the same [comparison collection](../order-clues/commentary.py). It marks spellings, including possible false positives, on the 28-letter chart. It takes successive marked words in the same paragraph at most 19 positions apart and disregards at most one initial و or ف in each for the comparison. A written conjunction still contributes to the value of the full token. The gap of 500 refers to the matched forms.
* [All opposite pairs](pairs.csv) include initial examples, unequal shapes and later reversals. [First pairs](first.csv) use one-based paragraph and token positions. Across all eligible matched pairs the counts are 46/59, 313/319 and 350/364. Retaining one per masked context gives 45/58, 311/317 and 345/359. Context includes two words on either side and all the intervening words.
* [Totals and controls](directions.csv) · [Coverage and exclusions](corpora.json) · [Additional checks](checks.csv) · [Spellings and additions](forms.csv) · [Sensitivity code](spelling_checks.py) · [Independent arithmetic checks and file replay](verify.py) · [Who reverses the order?](exceptions.md)
