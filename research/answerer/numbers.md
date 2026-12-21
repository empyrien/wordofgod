# Does 55 then 66 supply the words?

[Manuscript note](README.md) · [First plan](plan.md) · [Second plan](which-commentary-plan.md)

## The words first

Two bare adjacent forms, in either order, were the primary test. A token boundary within a paragraph counts even across punctuation. Results concern the sampled text under the stated spelling rules. One entry represents each work family of the Báb and Bahá’u’lláh in this initial comparison.

| Collection | Answerer … God within five places | God … Answerer within five | Adjacent, either way |
|---|---:|---:|---:|
| Shaykh Aḥmad | 1 | 0 | 0 |
| Siyyid Káẓim | 1 | 1 | 1 |
| The Báb | 5 | 5 | 0 |
| Bahá’u’lláh | 3 | 1 | 0 |
| ‘Abdu’l-Bahá | 0 | 0 | 0 |
| Qur’an, within a verse | 0 | 0 | 0 |

The sole exact example in either direction is in [SK033 ¶13](https://oceanoflights.org/sayyid-kazim-rashti-033-ar/), word 1925 under these rules. In «وأنت الله مجيب دعوة المضطرين» a prayer calls on God as the One answering those in distress. No nearby letter cue supports a multiplication. [BB00003 ¶511](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=511&lang=original) has **سميع** between the two terms. Both positions in that paragraph remain in the [full list](pairs.csv). [Counts with and without attached letters](summary.csv).

The two adjacent variants in Bahá’u’lláh read **المجيب لله**, respectively 86 and 65. Check [BH00560 ¶11](https://portlandiator.github.io/PI_browser/?id=BH00560&paragraph=11&lang=original) and [BH00055 ¶16](https://portlandiator.github.io/PI_browser/?id=BH00055&paragraph=16&lang=original). Both have the same transition from **هو السامع المجيب** into **لله الحمد در اول ايام**. The break is between the two selected words. SK001 ¶63 has the same two variant forms in an account of who replies. The Báb’s one adjacent variant in the digital sample prompted the [manuscript check](README.md).

## The numbers first

For each of ten ordered ways to split eleven into positive integers, multiply both parts by eleven. Adjacent pairs with both values assigned give the denominator. The window never crosses a paragraph boundary or, for the Qur’an, a verse. Here are raw **positions**, not independent observations.

| First part | Values | The Báb | Bahá’u’lláh |
|---:|---:|---:|---:|
| 1 | 11, 110 | 135 | 1,061 |
| 2 | 22, 99 | 3 | 1 |
| 3 | 33, 88 | 0 | 0 |
| 4 | 44, 77 | 5 | 106 |
| **5** | **55, 66** | **40** | **292** |
| **6** | **66, 55** | **17** | **29** |
| 7 | 77, 44 | 3 | 10 |
| 8 | 88, 33 | 2 | 1 |
| 9 | 99, 22 | 0 | 1 |
| 10 | 110, 11 | 150 | 120 |
| Eligible positions | | 1,582,516 | 4,158,753 |

At 55 then 66, Bahá’u’lláh has **six** different pairs. Three of them are محبة الله (232), جنب الله (44) and مودة الله (2). Two words for love have the same total here because حب and ود are both 10 and the outer letters are the same. In the Báb there are eight different pairs, including 14 instances of the Persian نه بيند. At 11 then 110, **936** of Bahá’u’lláh's instances are the normalized يا علي. Treat these as spellings. Normalization maps the preposition على to the same letters as the name علي. [All positions by division](splits.csv) · [All different spellings](forms.csv).

The adjacent forms and proximity use [two_products.py](two_products.py). The edition retains separately written particles and removes digits for adjacent alphabetic comparisons. The letter table counts ة as 5 and folds initial alif variants and forms of yā. The broad context flags include the selected words, the words between them and 19 on each side. An isolated ها may be a grammatical expression. هو may be an ordinary pronoun or even the selected term. The flags measure spelling only.

## Does the multiplication appear?

[Operation candidates](operations.csv) retain digits. The broad test asks for a possible operation and both proposed inputs in a paragraph. The stricter column, **complete**, counts words suggestive of an operation with input and output markers within 36 tokens either way. Close matches can repeat inside a paragraph. The patterns include words for a square as well as the root ضرب. Both can have other senses.

* For 5, nine paragraph rows also have a possible output somewhere. None has it in a complete window. The nine include reply formulas, a discussion of the respondent and a prayer. No second demonstrated 11 × 5 → مجيب was identified.
* For 6 there are 17 paragraph rows with a complete window. In the Báb, [BB00032 ¶26](../third-word/gaps.md) explicitly gives 11 × 6. [BB00249 ¶9](https://portlandiator.github.io/PI_browser/?id=BB00249&paragraph=9&lang=original) discusses the two letters, with a fourfold rank. [BB00289 ¶10](https://portlandiator.github.io/PI_browser/?id=BB00289&paragraph=10&lang=original) mentions qāf and nūn, then adding six. [BB00008 ¶354](https://afnanlibrary.org/d/inba_v069/?page=272) relates six hours to a self-product and 300. The latter remains unexplained by ordinary squaring. No complete row occurred in the other two later panels.
* The 13 earlier rows include references to square buildings (SA032 ¶21, SK001 ¶209), squares and powers (SA058 ¶¶89, 113, SK012 ¶31, SK058 ¶16), examples or literal striking (SA058 ¶117, SK002 ¶¶28, 126), and different counts (SA126 ¶20, SK004 ¶253, SK006 ¶923, SK102 ¶57). Even SK006 ¶923 with **5 × 10** and nūn cannot supply the directed pair. The included 299 editions do not constitute a complete history of either operation.

## The later title comparison

[reference.py](reference.py) checks **all** inventory originals of the two Authors, including related records, for title and questioner language. Only [two title occurrences](titles.csv) matched, **تفسير سورة الحمد** at BB00032 ¶16 and **تفسير الحمد** at BB00076 ¶31. We also allowed alternate titles, particles and Persian endings. This counts expressions attached to the word *tafsīr* within a paragraph. A reference that only paraphrases the title can escape it.

In the Báb one pair of words for questioner and answerer occurs within 19 places. It is **للسائل … المجيب**. The attached preposition is required. In Bahá’u’lláh there are 31 such pairs with shorter spellings. No pair is adjacent. [Locations](speakers.csv) · [Controls](control.csv).

We tested the two named commentaries for [the phrases of Q 55:7](echoes.csv) in both directions, and for six-word matches against all of BB00076 ¶31. We added the short Fātiḥa commentary and separate introduction after checking alternative titles in the catalogue. The [result](comparison.json) did not change. Word matches preserve printed spaces and are sensitive to attached conjunctions. The test for arithmetic after the title includes digits, Arabic and Persian number words, multiplication terms and the explicit letter name. This secondary comparison is descriptive. We selected the reference because of what we had already seen.

## Reproduce

Use the [three recorded inputs](../the-four-birds/reproduction.md) in their listed order. Python 3.12, standard library.

```sh
python3 -B verify.py INVENTORY_DIRECTORY EARLIER_DOCX_DIRECTORY QURAN_JSON
```

[verify.py](verify.py) reruns all ten outputs in a temporary directory, checks spellings, numbers, dimensions and candidate locations, then compares each output byte for byte. Manuscript readings and grammatical assessments require separate review.
