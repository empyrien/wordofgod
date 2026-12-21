# How much of the double midpoint can a number predict?

[Read the two prayers first](two-prayers.md). We can select a known word from a constrained vocabulary. We cannot yet select the order of nine words, nor predict a new word in another composition by the proposed average.

## A ledger of choices

The [original plan](nine-by-nine-plan.md) and [additional controls](nine-controls-plan.md) list arithmetic observed in BB00299 before evaluating other passages. In the longer expansion the 11 opening letters سبحانك اللهم weigh 247, the eight-letter portion of the verse 158 and the eleven-letter closing 678. The intervening groups have six unchanging letters of value 88 and three letters that vary.

| Three letters | سجد | قنت | خشع | خضع | رجو | سبح | قدس | وحد | كبر |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Abjad | 67 | 550 | 970 | 1,470 | **209** | 70 | 164 | 18 | 222 |

The last four total 474, three times 158. All nine total 3,740, twenty times [187](balance.md). The entire expansion has value 5,368 = 61 × 88. With 836 = 4 × 209, the numbers are interdependent. The middle 209 remains the same in the short prayer even though 5 × 19 would be 95. The three variable parts there total 376. This is **two above** 374. Changing نسئل to نسأل under our normalization gives 367. Neither is 374. The suggestion that the product of the number of invocations and 19 is generally the middle value fails here. In the only further long run eligible for the last-four prediction, BB00130, the target was 1,497 and the observed value was 1,380.

All 362,880 permutations of these nine units have the same total. Specifying 209 in the middle leaves 40,320. Only one set of four of the nine sums to 474. Requiring that it come last, **and** keeping the correct center, still leaves **576** orders. Supplying the exact verbal order of the last four leaves 24. In particular no such test distinguishes نخشع نخضع from نخضع نخشع. See [exact order counts](nine-keys.json).

The [dictionary test](nine_dictionary.py) starts with four-letter forms beginning in ن. This includes nouns, Persian spellings and less relevant forms. We join detached conjunctions as elsewhere in this series. The literal pool excludes forms with an extra initial و. A separate test admits them.

* With BB00299 excluded, there are 498 literal forms. Removing the two other exposed lists too leaves 498. For the three values 208, 209 and 210 they give zero, one (نرجو) and one (نصنع). The most frequent form is نفسه. The other pools return 209 in Bahá’u’lláh and the historical prayer books, but not in the collection attributed to ‘Abdu’l-Bahá. Supplying the other eight words and requiring a multiple of 187 leaves three possible forms, divisibility of the expansion by 88 leaves five and imposing both gives just one.
* If we give only 3,740 and nine different items, the literal BB vocabulary offers **1,225,111,669,514,126 unordered sets**. Most are ungrammatical. It lacks two of the actual spellings, نقدس and نكبر. Even supplying the actual last five words, including those missing forms, leaves **107,200** possible sets of four different forms. These figures measure how much arithmetic alone leaves to language. The [result file](nine-dictionary.json) gives counts for five values either side of every sum. For each form we multiply the generating polynomial by (1 + y x^v), where v is the value without ن. The coefficient of y^k x^s counts k distinct forms totaling s. Smaller pools are checked by direct enumeration.
* With no gap limit, the other BB material has 263 different ordered sequences of nine distinct consecutive eligible forms in a work. Only **one** remains with all eight gaps capped at 20 words. Neither specification supplies a second center worth 209. In BH the respective counts are 972 and zero. These are weak controls. There is no large sample of comparable prayers here. The analysis includes a separate window of nine eligible words following a common cue, and checks stride two there. It also samples arbitrary lists without replacement as an arithmetic diagnostic.

## Changing the key

Out of 99,999 draws per column we used one common shuffled abjad assignment for all the words, seed 1274187. The second column of draws shuffles separately inside units, tens and hundreds and keeps 1,000 fixed. The third holds ا ل ه و ي fixed. Values in the table are numbers of draws, not tail probabilities for the entire project.

| Relation after the shuffle | All | Within magnitude | Five held fixed |
|---|---:|---:|---:|
| Middle equals 209 | 136 | 1,232 | 420 |
| Middle equals one quarter of the recomputed verse | 12 | 38 | 10 |
| Any of the nine equals a quarter | 114 | 95 | 162 |
| Any contiguous block of one to four equals one to four times either outside part, or the whole verse divided by one to four | 3,892 | 10,163 | 5,988 |
| Any tested unit equals a product of 10–12 and 17–20 | 16,054 | 43,126 | 18,606 |

The first two rows look unusual under these particular changes of key. We selected this verse, direction, grammar, unit, position and operation after seeing the arithmetic. Different Arabic letter assignments are also a poor model of how someone chooses words for a prayer. Even the broader controls omit many possible discoveries. These are **exploratory checks**. A fresh prediction does more work than any one of these ratios. [Key generator and statistics](nine_keys.py) · [all counts](nine-keys.json).

## Where we looked again

We searched 651 BB records, 11,658 BH, 10,902 AB and [ten older prayer collections](prayer-sources.json) (IT), joining paragraphs within one work. Records may overlap. There are 17 exact pairs of opening and closing expressions in BB within the search distances, 15 with no intervening words and the two expansions. BH and AB have zero such pairs. Of 19 in IT, 13 are uninterrupted, and none of the rest fit the required repetition. The latter pair counts can include overlapping occurrences. [Source and frame search](nine_frame.py) · [results](nine-frame.json).

The [tolerance plan](witness-tolerance-plan.md) addresses both copying and counting. We keep near cases in the record, with **no score improvement for a hypothetical edit**.

* [Allowing five edits](near_address.py) across both ends of Q 1.5, with a separate error allowance on each inner address, gave 41 different start and end spans, all BB. Of these, 27 and 10 are alternate segmentations around the known two occurrences. In BB00008, BB00018, BB00041 and BB00145 the loose alignment takes text from a neighboring phrase in a direct quotation. The [full record](near-address.json) also gives the two-verb and interrupted-address checks. The unexpected ان in BB00654 ¶4 prompted a [separate inquiry](hamd-transfer-plan.md).
* Across 47 distinct 19-letter sources, [all possible cuts](near_letters.py) were tried at 27 and 81 inserted letters and ±5. The list distinguishes letter, word, leading و and whole-unit boundaries. At word boundaries the two genuine examples each enter twice, once after letter eight and again after the next واياك. Another BB case allows 29 letters in units of 8–10. In [BB00007 ¶612](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=612&lang=original) the quotation about fire being cool and safe is followed by its application to war. The repeated words straddle the supposed endpoints. IT07 ¶275 has a repeated invocation with different directions. None presents the same inner address structure. The six BH cases with whole word cuts have no division into the requisite near-uniform units. Four led to the [test of openings](nineteen-openings-plan.md). [Distances and all candidates](near-letters.json).

## A different source must give a different answer

[Plan](verse-average-plan.md) · [forecasts frozen before scoring](https://github.com/empyrien/wordofgod/commit/ea2a1c7) · [word lists and locations](average-calls.json) · [score](average-score.json).

We recorded all 5,134 distinct 19-letter, four-word sequences from the lists, whole Qurʾanic verses and four-word windows within a verse. In 4,551 at least one source required no leading و removal. Of 1,293 integral means, 244 gave a unique BB spelling and 288 a unique BH spelling. Only 91 returned the same unique answer in both. These totals are candidate sources, **not** 5,134 trials on prayers. Q 1.5 and the three already examined works were withheld from transfer scoring. The forecast digest is verified before the scan.

There were no further instances of the required repeated pairs, even allowing initial و to vary. We then permitted **any** insert of odd length through 171 written letters between the first two and last two words of a source. A call requires just one candidate in the BB pool, the primary dictionary regardless of the target author. It is right only if the three letters beginning the second half are the predicted suffix of the whole four-letter word starting with ن.

| Target | Odd-length gaps | Integral mean | Unique BB call | Right | Correct value alone at that spot |
|---|---:|---:|---:|---:|---:|
| BB | 103 | 30 | 9 | 0 | 0 |
| BH | 50 | 15 | 4 | 0 | 0 |
| AB | 3 | 1 | 0 | 0 | 0 |
| IT | 348 | 82 | 5 | 0 | 0 |

No new BB or BH span had an eligible four-letter word exactly at the cut. After removing even single adjacent copies of the source, 66 BB and 46 BH spans remain and only six and three calls. No integer-mean near miss at the exact position changes that result. The scoring script reports both the central verb position of an odd number of pairs and the lone middle token of an odd number of words. These are distinct from the primary letter test. Its positive check recovers both known words.

### Checking close cases on the page

| Case | Reason to check | What the witness supports |
|---|---|---|
| [BB00542 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00542&paragraph=2&lang=original), Q 59.24 fragment | 25 added letters, two short of 27. Expected 102, observed 100. | The [Princeton volume](https://catalog.princeton.edu/catalog/99131595489406421) has the passage on [image 218, left page marked 211](https://iiif-cloud.princeton.edu/iiif/2/3c%2F10%2Fc8%2F3c10c836dec6408c865137dfbeb2a5ad%2Fintermediate_file/full/full/0/default.jpg). Check this side against [image 219](https://iiif-cloud.princeton.edu/iiif/2/a8%2F91%2F28%2Fa891284aa1e4454f83ca2318b69094fe%2Fintermediate_file/full/full/0/default.jpg) before relying on the recto/verso description. The reading around والامثال الملكي gives لمل inside الملكي. The only predicted BB form was نصيب. |
| [BH02465 ¶6](https://portlandiator.github.io/PI_browser/?id=BH02465&paragraph=6&lang=original), Q 3.126 fragment | The center كمو weighs 66. Moving one or two places gives موس and وسم, both 106 as predicted numerically. | [Printed p. 69](https://bahai-library.com/bahailib/282.pdf#page=76) and [printed p. 200](https://bahai-library.com/bahailib/282.pdf#page=212) in **one volume** both read بحبكم وسمع. The first offset crosses two words. The second begins the next word including its conjunction. Neither gives ناقة, the unique BB call. BH allows five options. |
| [BB00003 ¶2907](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=2907&lang=original) | Moving four places produces 147. | زقم spans يرزق من. Neither dictionary supplies a forecast word. |

A number close by is a reason to look again. Here the witnesses preserve the obstacles to a word reading. The search has no positive result on a second source. It leaves the compositional question in the two prayers open.
