# Does the Báb’s rule of two oceans predict Bahá’u’lláh’s explanations?

The Báb gives a [rule for reading all sacred books](../missing-days/README.md). What they say of God “in the ocean of names” is to be understood “in the ocean of creation” of His Manifestation in each age. Bahá’u’lláh often says outright what a word means. I turned the Báb’s rule into a table and tested it on those explanations.

**Result: no.**

- **The rule does no better than a plain reading.** In 95 places each is right 35 times. They differ only for words about God and the Last Day, and there each is right three times.
- **Words about God are seldom explained as the Manifestation.** This happens in 3 of 41 places. For words that have nothing to do with the rule it is 16 of 271, about the same share.
- **Quoted verses of the Qur’an give the same answer.** The rule alone is right in 4 places and the plain reading alone in 7.
- The rule therefore cannot be used to supply a meaning where Bahá’u’lláh gives none. The teaching itself, that God is known through His Manifestation, is not in question. Both authors state it.

## The test

[BB00654](https://portlandiator.github.io/PI_browser/?id=BB00654&paragraph=5&lang=original) works the rule through on the first surah. That gives this table, fixed in the [protocol](protocol.md) before any explanation was read:

| A word about | The rule predicts | A plain reading predicts |
| --- | --- | --- |
| God, His names and acts | the Manifestation himself | God |
| the Last Day | the day of his appearance | a day to come |
| worship | obedience to him | the same |
| the path | what is revealed through him | the same |
| believers | those who believed in him | the same |
| unbelievers | those who did not accept him | the same |

The explanations come from places with a formula such as «مقصود از … » (“what is meant by …”) or «يعني» (“that is”). One group of model readers cut out the term and the explanation. Two others coded the terms, and two more the explanations. Nobody who coded one list saw the other, the author or the question ([instructions](coder-instructions.md)).

| | First sample | Second sample | Qur’an verses |
| --- | ---: | ---: | ---: |
| Places found | 500 | 287 | 182 |
| Explanations | 136 | 254 | 78 |
| Places the rule covers | 15 | 80 | 34 |
| Agreement on terms (kappa) | .93 | .84 | .89 |

The first sample was too small by its own rule, which asked for 20 places. The second was fixed before any explanation had been coded, and the two were pooled. Kappa for the explanations was .90 in the pooled sample and .94 for the verses.

## Results

| Test | Result | p | Adjusted p |
| --- | --- | ---: | ---: |
| 1. Is the rule right more often than when explanations are dealt out at random? | 35 of 95, against 11.2 | .00001 | .00002 |
| 2. Is it better than the plain reading where they differ? | right alone in 3, the plain reading alone in 3 | .66 | .66 |
| Are words about God explained as the Manifestation more often than other words? | 3 of 41, against 16 of 271 | .47 | – |
| Verses: better than the plain reading? | 4 against 7 | .89 | 1 |
| Verses: more often the Manifestation? | 3 of 17, against 7 of 38 | .66 | 1 |

A hit needed both of the first two tests, so this is a miss. The first passes only because he explains “believers” as believers and “unbelievers” as unbelievers, and a plain reading predicts that too. I wrote this weakness down before the explanations were coded.

The main sample was large enough. Had the rule been right for 30% of the words about God, the third comparison would have shown it 98 times in 100. The share could still be as high as 18%. The sample of verses is weaker. It would have found a rule that is right half the time only 54 times in 100.

Leaving out the Kitáb-i-Íqán or taking one place from each text changes nothing ([`result-both.json`](result-both.json), [`result-quran.json`](result-quran.json)).

## What his explanations look like

**Where the rule is right.** In the Tablet to Sarráj, reaching “the presence of the matchless Beauty of the Lord of glory” means “the presence of the Manifestation of His Self” ([BH00006 ¶52](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=52&lang=original)). In the Íqán the coming of God in the clouds (Qur’an 2:210) is the Qá’im and his appearance ([¶153](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=153&lang=original)). But there he is reporting how the Imáms explained the verse. That reading is older than the Báb’s rule.

**Where it is wrong.**

| Words | His explanation | Place |
| --- | --- | --- |
| “the dye of God” (2:138) | adorning pure hearts, and freeing souls from the colours of the world | [BH06094 ¶1](https://portlandiator.github.io/PI_browser/?id=BH06094&paragraph=1&lang=original) |
| “His hands are spread wide” (5:64) | the hands of God’s power are always open | [BH00002 ¶148](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=148&lang=original) |
| “the hosts of God” | righteousness and the fear of God | [BH11697 ¶7](https://portlandiator.github.io/PI_browser/?id=BH11697&paragraph=7&lang=original) |

**The same verse in both authors.** “Guide us to the straight path” belongs to the surah that the Báb uses to teach his rule. There the path is what God has revealed in the Book of the age. In the Seven Valleys Bahá’u’lláh quotes an explanation by Khwája ‘Abdu’lláh: honour us with the love of Thine Essence, so that we are free of ourselves and of all but Thee ([BH00047 ¶39](https://portlandiator.github.io/PI_browser/?id=BH00047&paragraph=39&lang=original)). This is one place, noticed afterwards. I found no other explanation of that surah’s words in a search for four of its phrases.

**One thing noticed afterwards.** If “his appearance” also counts as right for words about God, the rule has 7 of 41 against 20 of 271 (p = .047, not corrected). Three of the seven concern the names «المستغاث» and «قيوم», which he links to the dates of a new revelation, and two of these stand in one Tablet. The verses, where this count was fixed in advance, do not repeat it.

## Limits

- **Formulas only.** An explanation without one of these words is not in the sample. Some well-known long explanations in the Íqán are missing for that reason, among them “the meeting with God” in verses that were quoted too far from the word for “meaning”.
- **Mostly his own phrases.** Most of the 95 places explain Bahá’u’lláh’s own wording. That is why the verses were added.
- **The rule was made mechanical.** The table allows one meaning for each kind of word. The Báb may have meant the rule as a way of meditating on a verse, with other meanings beside it.
- **Model readers.** All splitting and coding was done by Claude Opus 5.5, and agreement between two copies of one model is not agreement between two people. I checked 50 of the 787 places in the first two samples and the cited places in context. One of the rule’s four successes among the verses was a wrong split (Q114b), so three is the better number. It was left in the count.
- **Typed texts.** No manuscript was consulted. The spelling of a single word hardly affects these codes.
- The translations are the model’s. No person has checked them.

## What to check next

A cross-author test of this rule is no longer worth repeating with formulas. Two things could change the answer: people who read Arabic and Persian coding [`tested.csv`](tested.csv) and [`tested-quran.csv`](tested-quran.csv), or a list, made by someone who does not know the rule, of every verse the Íqán explains.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 extract.py COLLECTION
python3 extract_more.py COLLECTION
python3 extract_quran.py COLLECTION quran.json
python3 score.py --power
python3 score_both.py
python3 after.py
python3 score_quran.py
python3 extra.py
```

The three `places` files hold every place found, the three `split` files the terms and explanations, and the `terms` and `meanings` files the codes of each reader. [`frozen.sha256`](frozen.sha256) has the hashes of each script before it was used, and of the protocol at each stage. The addenda were added to the protocol, so only its earlier stages differ from the file here.
