# Splendour, Beauty and Perfection

In [BH11741 ¶2](https://portlandiator.github.io/PI_browser/?id=BH11741&paragraph=2&lang=original), the words **بهاء، جمال، كمال** occur in that order within seventeen words. They belong to members 16, 17 and 19 of the [paired series](echo.md). The intervening member speaks of the unseen. The first noun belongs to a phrase about a peacock. The three need not have identical grammatical roles.

[Manuscript p. 306](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=332) places the first toward the left of the fifth body line below the heading, the next on line six and the last at that line’s far left. The last is especially difficult. A reader working from the page alone could make out only ال…ال there. The comparison below depends on the inventory’s reading الكمال.

## Why these three?

An [earlier search for speech](../names-in-speech/README.md) scored this [one passage](../names-in-speech/data/positive.csv) positively at words 83, 88 and 99. The overall test failed. A separate program found the paired expressions without consulting the names. Comparing the two results suggested looking again at the [361 rows](../two-names/names.csv) of the Báb’s *Summary of the Book of Names*. The selection came **after** seeing both results and the first nineteen rows.

Compare the noun after فوق كل ذا with the first of three closing forms after كان. In the first group of nineteen, only these three rows give a match under the [existing table convention](../two-names/README.md).

| Row and source | Noun | First closing form | Match |
|---|---|---|---|
| [6 · ¶52](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=52&lang=original) | بهآء | بهآء | Literal |
| [9 · ¶55](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=55&lang=original) | جمال | جمالا | Remove final alif |
| [13 · ¶59](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=59&lang=original) | كمال | كمالا | Remove final alif |

**Only one is identical as written.** The other two require treating the final alif as a case ending. Removing vowel marks alone does not suffice. These readings come from the BB00016 transcription. This check does not establish the spelling of the Summary’s manuscript.

Across [all rows](list/choices-rows.csv), 13 match literally, 19 after ordinary letter normalization and 51 with the additional final-alif convention. In group order the last count breaks down as **3, 0, 2, 3, 5, 4, 5, 4, 3, 2, 3, 3, 2, 4, 2, 2, 1, 1, 2**. The first group is one of ten with at least three matches.

## Does it work for another group?

[The test](three-names-plan.md) required every matching noun from a group in a single paragraph within nineteen words inclusive. The definite article was optional. A repeated member inside the sequence could not be skipped. [The program](three_names.py) checked every order, then separately allowed one attached و or ف. For the five longer groups it also tried just the first three nouns. The families of the Summary and BH11741 were excluded from transfer counts.

**None of the other nine groups occurred in any order**, even in the shorter tests. [All the hits](list/choices-hits.csv) come from the first group. The [totals](list/choices-totals.csv) count the two spelling rules separately.

| Other records | In table order | Other order |
|---|---:|---:|
| Báb, article optional | 2 | 0 |
| Báb, also allowing a conjunction | 5 | 0 |
| Bahá’u’lláh, either rule | 0 | 1 |
| ‘Abdu’l-Bahá, either rule | 0 | 1 |

The examples explain why the order alone does little to predict what follows.

* [BB00404 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00404&paragraph=3&lang=original) gives the familiar opening sequence of month names. [BB00215 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00215&paragraph=5&lang=original) pairs Bahá with Jalál, Jamál with Ḍiyá and Kamál with ‘Alá, followed by Istiqlál. Weekday names occur here, but the sequence alone does not identify a complete week. A [calendar list](../calendar-turn/README.md) can already put the three target words in order.
* Allowing a conjunction adds [BB00005 ¶783](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=783&lang=original), [BB00008 ¶44](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=44&lang=original) and [BB00011 ¶230](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=230&lang=original). The first and last also include Jalál between Bahá and Jamál. The middle passage speaks of the people of glory and perfection.
* [BH00762 ¶6](https://portlandiator.github.io/PI_browser/?id=BH00762&paragraph=6&lang=original) mentions Áqá Jamál, a blessing and complete steadfastness. [AB03270 ¶1](https://portlandiator.github.io/PI_browser/?id=AB03270&paragraph=1&lang=original) brings together the light of beauty and the splendour of perfection. Both put Jamál first.
* [Allowing a paragraph break](list/choices-break.csv) adds one location under both rules. [BB00019 ¶¶139–140](https://portlandiator.github.io/PI_browser/?id=BB00019&paragraph=139&lang=original) ends a prayer passage with Bahá and Jamál, then asks for perfection of detachment in the next.

In the motivating passage, غنّا and رنّا return at words **105 and 110**, six and eleven positions after الكمال. The dual قالا follows at 114. The other examples show no comparable turn in their immediate continuations. That is a reading of the contexts, without a formal clause detector. The failed transfer and uncertain final noun leave the proposed link to the Summary open.
