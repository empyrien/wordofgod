# Why ruby and the human realm both total 548

In [the Súriy-i-Haykal §22](https://www.bahai.org/r/944369815), Bahá’u’lláh draws five rhyming nouns into one passage. The Báb often uses them in a different order. In both examples **the word for ruby comes just before the human realm among the five**, and the two have exactly the same numerical value. The equality helps identify a possible partner in a dictionary. It has not told us when to read that partner in a text.

![The Báb’s order is Malakūt, Jabarūt, Lāhūt, ruby, Nāsūt. In Bahá’u’lláh the order is Lāhūt, Jabarūt, ruby, Nāsūt, Malakūt. Ruby and Nāsūt each total 548.](comparison.svg)

[The Báb, Book of Names ¶86](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=86&lang=original) · [Bahá’u’lláh, Arabic](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/summons-lord-hosts/3) · [Authorized English](https://www.bahai.org/library/authoritative-texts/bahaullah/summons-lord-hosts/3) · [Corresponding inventory ¶24](https://portlandiator.github.io/PI_browser/?id=BH00007&paragraph=24&lang=original)

The Arabic includes **بأنامل الياقوت لعلّ أهل الناسوت**. Ruby describes fingers. Nāsūt occurs in a phrase about the people of this world. The nouns are separated by two words and have different grammatical roles. The [earlier project comparison](../twenty-eight-relations/five.md) had already identified the different order, 3 2 4 5 1. The equality and the following tests extend that work. We have no basis to claim historical priority for noticing the arithmetic or to say why the authors chose these words.

## The arithmetic

Count written letters in eastern abjad. Ignore vowels and shadda, keep the article, and remove one prefixed conjunction when present. The letters common to these two forms, in order, are ا ل ا و ت. Their values add to 1 + 30 + 1 + 6 + 400 = **438**.

| Word | Two changing letters | Their values | With the five shared letters |
| --- | --- | ---: | ---: |
| الياقوت | ي and ق | 10 + 100 | **548** |
| الناسوت | ن and س | 50 + 60 | **548** |

Dropping ال from both gives **517** twice. The two changing letters also have the value of علي (110). But there are **ten** ordered pairs of single letters summing to 110. They run from 10 + 100 through 100 + 10 in steps of ten. In the abjad alphabet their ordinal positions all sum to 29 for the very same reason. It would be double counting to treat these as independent confirmations. Neither equality gives a direction.

## How much choice is there?

Use one main representative per [text family](../text-families/components.csv). Keep normalized forms starting ال and composed only of the 28 abjad letters. This mechanical rule admits joined spellings and apparent errors. These counts describe the archived inventory. They do not describe the whole Arabic or Persian language.

| Distinct forms retained | Báb (617 representatives) | Bahá’u’lláh (11,417 representatives) |
| --- | ---: | ---: |
| All forms | 9,288 | 5,023 |
| Value 548 | 14 | 7 |
| Value 548 with five letters after ال | 3 | 4 |
| Ending وت, any value | 89 | 27 |
| Same pattern الـ□ا□وت, any value | 8 | 6 |
| Ending وت and value 548 | **2** | **2** |

Both are the original two nouns. If one is supplied and the other must be different, the value and the ending select one partner. We selected this example after seeing the words, so this is a description of the vocabulary. [Candidate list](vocabulary.csv) · [Fixed tests](number-plan.md) · [Primary counts](numerical.json)

## Does the other word actually follow?

After the first ruby in each representative, look for the next different definite term with five letters after ال, an alif second and the ending وت. Stay within 19 written words of the paragraph. Forecast الناسوت. A missing term counts as a miss. Count the reverse search from the first الناسوت separately. Repeat with only the ending held fixed. The first-example hit counts are the same at either level of spelling detail.

| Starting word and direction | All Báb families with a start | Outside prior examples and four-realm families | All Bahá’u’lláh families with a start | Outside prior examples and four-realm families |
| --- | ---: | ---: | ---: | ---: |
| Ruby, look ahead | 50/86 | 6/35 | 1/34 | **0/31** |
| Nāsūt, look back | 50/82 | 6/17 | 1/28 | **0/20** |

The one hit in Bahá’u’lláh's main representatives is the passage we started from. [BH00004 ¶722](https://portlandiator.github.io/PI_browser/?id=BH00004&paragraph=722&lang=original) also has both nouns in order. It belongs to a mixed component represented by BB00060 and was set aside from the outset. It remains in the [all-copy ledger](rubies.csv). After the exclusions, **all 31 first forward searches lacked a same-pattern answer**. With later occurrences included, 35 of 36 still lacked one. In [BH00181 ¶21](https://portlandiator.github.io/PI_browser/?id=BH00181&paragraph=21&lang=original), الهاهوت intervenes instead. Under the looser ending requirement, eight of those 36 have a different answer. None yields the predicted word.

The Báb’s six further hits are especially instructive. [All six](outside.csv) are recognizable versions of the same prayer list. A joined token, a transposition or a contracted spelling can hide an otherwise familiar run. Two short versions really do pass from Jabarūt to ruby without a Lāhūt clause. [See the page evidence](witnesses.md).

## Can the rule predict a different pair?

Withhold the two original words. Build a dictionary from the Báb’s texts alone. For each five-letter term after ال with second letter ا, leave the final two letters fixed and require **both** other letters to change. Compare the unique equal-value term, where there is one, with the most frequent eligible alternative by family. None of the 190 starting forms was tuned to the other author's answers. Of these, 145 have a possible alternative and six have a unique equal-value partner. All six are reciprocal.

| Pair in this vocabulary | Changing letters sum to | Total |
| --- | ---: | ---: |
| الساقين and العاصين | 160 | 252 |
| العالين and الكافين | 100 | 192 |
| الفانيه and النافيه | 130 | 177 |

Only three starting forms occur in the test set. The numerical and frequency methods disagree at all 125 starts in 116 representatives of Bahá’u’lláh. **No eligible second form** follows any of them in the specified reach. Both methods score zero. There is no informative comparison of their relative accuracy. [Dictionary](choices.csv) · [Every forecast](transfer.csv)

To check that the rule allows actual word pairs at all, a [separate follow-up](opportunity-plan.md) selected all qualifying pairs from the text itself before comparing sums. It includes terms absent from the training vocabulary. Overlapping positions are allowed. These are occurrences of a few repeatable pairs.

| Main texts | Qualifying occurrences | Equal sums | Different ordered pairs |
| --- | ---: | ---: | ---: |
| Báb | 725 | 318 | 20 |
| Bahá’u’lláh | 24 | 1 | 10 |
| Báb, omit the original pair and the named example families | 407 | 0 | 18 |
| Bahá’u’lláh, same omissions | 22 | 0 | 9 |

**Every equality is the same two nouns.** The 318 Báb occurrences are spread across 56 representative records, often repeating the same formula. Selecting a comparison after seeing the example, repeated quotations and very few distinct alternatives all limit what can be inferred. No chance probability or claim about intent follows. A general reading rule would have to tell us where else to apply it and yield language beyond the familiar passage.

[Occurrences](opportunities.csv) · [Counts](opportunities.json) · [Spacing and reproduction](README.md#reproduce) · 21 December 2026
