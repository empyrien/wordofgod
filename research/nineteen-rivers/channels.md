# If every letter has nineteen rivers, do the nineteen columns read?

**Neither of these two rules produced a sustained reading.** The [Arabic text](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=42) refers to nineteen rivers in every letter of the Tablet. That gave us a reason to try nineteen. The idea of putting successive letters into rows, and the decision to let the end of each word choose its column, were ours. The Tablet does not supply those instructions.

| Column | Letters included | Whole words included |
|---|---|---|
| 1 | 1, 20, 39, 58… | Words whose final letter is at 1, 20, 39, 58… |
| 2 | 2, 21, 40, 59… | Words whose final letter is at 2, 21, 40, 59… |
| … | … | … |
| 19 | 19, 38, 57, 76… | Words ending at multiples of 19 |

Count from the first letter of the invocation. Read everything in its existing order. There were **no adjacent source words** joined by the second rule in either transcription. A break after [the blessing in §43](https://portlandiator.github.io/PI_browser/?id=BH00076&paragraph=43&lang=original) separates 4,269 words from a further 686. Keep counting right through the break. A word can be new to the reader. No predicted subject or sentence was used.

## What actually came out

The strongest twelve-word opening across all nineteen columns was **column 19**, positions 153–164, from §28 word 60 to §31 word 40. Its first word also appears among the [Há’ endings](ha.md). The source clauses are meaningful. This is the assembled sequence, with original spellings preserved here.

> بضیائها خلف فاز یرمی شطر اللّه لا الّا انّه علی اللّه انّ

At once continue the same rule, without any reordering, to §33 word 73.

> فی تکفرون علیکم تقومنّ ما فیه سفائن قد علی یا من القدم

One can read **شطر الله** locally as “toward God”. The verbal sequence before it and the particles after it do not resolve into a sentence. The next twelve do not continue the thought. When shown the best **unspaced letters** instead (column 9, positions 47–86), the readers found fragments like **بعزة لها** but no coherent reading of the passage.

Two Codex readers and one Claude reader assessed [the same sixteen masked examples](channels/ratings.csv). The [rubric and packet generator](hear.py) allowed incomplete ends and supplying spaces to letters. Each independently accepted all four intact passages across the midpoint (Arabic, Persian, with spaces and without), and rejected the two strongest selections, both selections from the other witness and all eight equally optimized controls. [Unmasking key](channels/key.csv). These readers are models and can share mistakes. These sixteen trials include selected examples only.

## What the numbers mean

[Before reading any column](channels-plan.md), we fixed a score for ordinary transitions learned from 2,104,133 words in the ‘Abdu’l-Bahá collection. One counts word pairs. The other uses triples of letters, ignoring word boundaries. Each p-value below asks how often the **best of nineteen** after disruption did as well or better. Each has 9,999 rearrangements, counting ties and adding the observation. The two disruptions were separate random permutations within streams and the same rearrangement of five-row blocks in all streams, preserving local order. A result needed to pass both tests at .00125 before further checks.

| Inventory, first part | Free permutation | Reorder blocks |
|---|---:|---:|
| Entire word column | .3796 | .4992 |
| Best twelve words | .5753 | .6290 |
| Entire letter column | .0252 | .9098 |
| Best forty letters | .1653 | .1634 |

The next forty letters after the best forty scored better than many controls (p = .0222 and .0290). That was a *secondary* check on an opening that failed, reads poorly and does not persist through the remainder. In the whole continuation, the same letter channel 9 gives .3114 and .2312, and word channel 19 gives .7786 and .8534. None of the whole-column winners passes there either.

The [second transcription](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=29) also fails. At the unchanged positions, word channel 19 gives .6211 and .8218 in the body and .6322 and .6337 in the continuation. Letter channel 9 gives .8942 and .2153 in the body and .4878 and .5229 thereafter. Re-selecting the best samples for diagnosis picks channel 8 for both. The inputs have different spacing and some different words. The first part has 15,671 letters in one text and 15,509 in the other, a **ten-column difference** modulo 19. Even the five-word invocation is 24 letters. Leaving it out would relabel columns by five. Splitting a leading wāw changes which words are available to a reader while leaving the sequence of letters unchanged. The [counts](channels/scale.csv) show the scale of that sensitivity.

## Could the test have recognized real language?

We placed actual continuous passages at random positions in one of nineteen streams and repeated the complete local search. There were 50 trials per cell, drawn from separate non-target families. A location hit requires the right column and at least half the winning window inside the insertion. The stricter column below also requires clearing both score thresholds from the unmodified search.

| Inserted | Located | Located and cleared both thresholds |
|---|---:|---:|
| 80 Arabic letters | 49 | 40 |
| 80 Persian letters | 50 | 49 |
| 24 Arabic words | 47 | 27 |
| 24 Persian words | 37 | 12 |

This test was good at locating long inserted material. Its **significance threshold misses many real word sequences**, particularly Persian. A negative result cannot exclude brief, difficult or differently constructed language. A positive language score alone would still fall short of demonstrating additional content.

[Code](columns.py) · [All scores](channels/streams.csv) · [Search maxima](channels/tests.csv) · [Fixed continuation checks](channels/return.csv) · [Insertions, including misses](channels/plants.csv). The named local runs are experimental selections. Do not quote them as sentences from the Writings.
