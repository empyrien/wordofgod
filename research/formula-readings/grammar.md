# Fourteen positions, seven terms

**The Báb explicitly maps a lesson in Arabic grammar to seven stages.** The connection is already discussed in the published [Partial Inventory, volume 6, p. 141](https://bahai-library.com/pdf/p/phelps_inventory_vol_06_The-Bab-Late-writings-of-the-first-period-%28Shiraz-ca.-June-August-1845%29.pdf#page=154). The question for us was whether the same table could determine the grammatical forms of a sequence in another text. Claude Code suggested looking for that correspondence independently of the order of the nouns.

Read [BB00677 ¶¶42–48](https://portlandiator.github.io/PI_browser/?id=BB00677&paragraph=42&lang=original) beside Berlin Ms. or. oct. 3655, [first page, bottom](https://content.staatsbibliothek-berlin.de/dc/1737970457-0114/full/full/0/default.jpg) and [next page, top](https://content.staatsbibliothek-berlin.de/dc/1737970457-0115/full/full/0/default.jpg). The [preceding passage](food.md) had brought us here by a different route, via the end of Q 2:255 and the image of a tree.

## Read the table down each side

The illustration uses “give” to make the differences audible in English. The glosses describe roles. They are not an authorized translation. A dual is a special grammatical form for two.

| Stage | Hidden · غيب | Manifest · شهادة |
|---|---|---|
| Will · مشيّة | he gave | you gave, one male |
| Purpose · إرادة | they two gave, masculine | you two gave, masculine row |
| Measure · قدر | they gave, masculine plural | you gave, masculine plural |
| Decree · قضاء | she gave | you gave, one female |
| Permission · إذن | they two gave, feminine | you two gave, feminine row |
| Term · أجل | they gave, feminine plural | you gave, feminine plural |
| Book · كتاب | the speaker alone | the speaker with another |

The last row describes the speaking positions. It does not require two further written forms of the same verb. There are fourteen **positions** here, fewer than fourteen distinct strings. The two second-person duals coincide. Without short-vowel signs, وهبت can also be read several ways. Therefore some of the information in the table comes from the explanation itself.

**Textual caution.** At the lower edge of the first image, a separate Claude Code reading found an apparent initial alif in each of the first three forms, اوهب، اوهبا، اوهبوا. The inventory word divisions at this point are difficult. The next page shows forms without this initial alif. The important evidence for person, gender and number is in the accompanying words, which distinguish the dual, plural and feminine positions. We have not silently regularized the written forms in the corpus.

## Where could this be tested?

[Before searching](grammar-plan.md) we required four or more of the terms within 100 consecutive words. To inspect candidate glosses systematically we required at least four definite terms, or one of eleven grammatical labels as well as four terms. A positive case must associate a term with the *form being taught*, not simply use a verb whose subject contains that term. In ambiguous forms the gloss would have to resolve which slot was intended.

| Set | Works with words | With ≥4 terms | Merged regions | With ≥4 definite terms, regions | With a grammar label, regions |
|---|---:|---:|---:|---:|---:|
| Báb | 651 | 55 | 92 | 46 | 7 |
| Bahá’u’lláh | 11,658 | 5 | 6 | 2 | 0 |

The teaching passage passed. It contains both labels for the speaker and descriptions of number. Two more regions in the same work include [the active participle](https://portlandiator.github.io/PI_browser/?id=BB00677&paragraph=63&lang=original) and enumeration of weekdays. In the other works [BB00008](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=254&lang=original), [BB00042](https://portlandiator.github.io/PI_browser/?id=BB00042&paragraph=18&lang=original), [BB00067](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=15&lang=original) and [BB00175](https://portlandiator.github.io/PI_browser/?id=BB00175&paragraph=11&lang=original), forms of “two” or “gathering” also have ordinary numerical, calendrical and non-grammatical uses. None supplies a second unambiguous example of this assignment in that set.

There were just **two** candidate regions of the stipulated kind in the BH collection. A separate Claude Code assessment of both passages also found no verb lesson.

* [BH00610 ¶13, the Súriy-i-A‘ráb](https://www.bahai.org/r/419866980). “Beauty” and “temple” head the expressions containing Will and Purpose. The latter two are genitives. In the next clauses Measure tears the garment of patience and Decree is prevented from Ratification. These are ordinary predicates. They do not display the predicted plural and feminine forms for those places.
* [BH01636 ¶6](https://portlandiator.github.io/PI_browser/?id=BH01636&paragraph=6&lang=original). The repeated “goes back to” traces dependence in reverse order. It does not change number according to the proposed sequence. Its context is unusually useful for another question. **The timing of a Tablet’s dispatch is distinguished from the timing of its revelation.** [Separate investigation](mail-plan.md)

Both lists had already appeared in the [earlier study of direction](../order/stages.md#what-fixes-the-direction). Neither warrants a permutation test here. Other regions include the two established lists in [BH00634](../the-last-two/counts.md). The narrower lexical rule misses Persian مشیت as a variant of مشیّة, and the lists do not have the required definite articles. They do not associate a full set of verbal forms with the stages either. This screen can miss other suffixed or paraphrased examples. No claim of a general absence follows.

[Counts](data/grammar-counts.csv) · [All 98 merged neighborhoods](data/grammar-regions.csv) · [Code](grammar.py). Each digit in the order column refers to the corresponding row of the table. Order covers the full merged neighborhood. The maximum counts refer to individual 100-word windows and need not occur in the same window. Use the [inputs for the food study](food.md#repeat-the-comparison).

```sh
python3 -B research/formula-readings/grammar.py "$RAW" "$OUT" "$PRIVATE"
```
