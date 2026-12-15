# Does a number select the next word?

[The 121 reading](README.md) · [Reproduction](reproduce.md)

## The fixed test

The [previous trial](../two-names/README.md) had two hits in 178 continuations. This time the first word was given. In the [361 entries](../two-names/names.csv), 49 values have exactly two different noun spellings in exactly two rows after excluding ten, the example that motivated the rule. On seeing the earlier noun followed by a conjunction, supply the later one with matching article status. The [protocol](protocol.md) was pushed before the count. The alternatives below were explored afterward. These texts have been used in other experiments.

| Reserve | Exact forward | Most common training continuation | Exact reverse, on its own opportunities |
| --- | ---: | ---: | ---: |
| Báb inventory | 0 / 418 | 123 / 418 | 0 / 70 |
| Bahá’u’lláh inventory | 0 / 568 | 138 / 568 | 0 / 232 |

The forward rule also had no training hits in 1,909 and 2,366 opportunities respectively. The only reverse training match, [BB00081 ¶7](https://portlandiator.github.io/PI_browser/?id=BB00081&paragraph=7&lang=original), spans a clause boundary. The rule treats any initial و as a possible conjunction. It can consequently split an ordinary word. Opportunities include readable mismatched article and repeated forms. A prediction must match exactly. The training baseline keeps the most frequent continuation in each author for each written first word, breaking ties by Unicode order. These are mechanical opportunities, not a hand-parsed sample of grammatical noun pairs. [Every dictionary entry, count and comparison](results.json)

## Are equal pairs more common than expected?

Discard the dictionary. Count unique, unordered, different spellings joined by و with matching article status. Remove automatic equalities, including anagrams. Remove the known حب and ود pair. Keep the same text and compare the real letter values to 9,999 shuffled alphabets, retaining the units, tens and hundreds bands. The planned decision required both reserves to reach p ≤ .005. Neither did.

| New reserve pairs | Tested | Equal | Median shuffled | One-sided p |
| --- | ---: | ---: | ---: | ---: |
| Báb inventory | 8,604 | 13 | 12 | .4448 |
| Bahá’u’lláh inventory | 15,876 | 28 | 20 | .0752 |

New means absent from the training sets of both authors in either order. [All equalities](equal.csv) include the training examples. One formula can create several nominally different successes. The spellings محبة and مودة both add 45 to the known pair, and محبت and مودت both add 440. Neither is an independent discovery of the same relationship.

### What produced the strongest exploratory score?

In the Báb training records, pairs with two apparent articles gave 19 equalities in 3,937 types, versus a median of six (p = .0003). The reserve gave two of 758 (p = .3077). In the training set, removing four works selected after viewing the matches reduced the number to 13 of 3,858 (p = .0156). Collapsing equivalent linear constraints up to sign and scale left 11 of 3,619 (p = .0453). Neither later calculation is an adjusted significance test. [Influence check and list counts](chains.json)

Two of those works explicitly relate these four spellings. Count the letters once, without ال.

| Word | Approximate sense | Arithmetic |
| --- | --- | --- |
| وهّاب | Bestower | 6 + 5 + 1 + 2 = 14 |
| وجه | face | 6 + 3 + 5 = 14 |
| جواد | generous | 3 + 6 + 1 + 4 = 14 |
| يد | hand | 10 + 4 = 14 |

[BB00031 ¶52](https://portlandiator.github.io/PI_browser/?id=BB00031&paragraph=52&lang=original) gives this order. [BB00090 ¶18](https://portlandiator.github.io/PI_browser/?id=BB00090&paragraph=18&lang=original) starts from face, then names generous, bestower and hand. [¶22](https://portlandiator.github.io/PI_browser/?id=BB00090&paragraph=22&lang=original) also brings the four together. [BB00657 ¶¶26–28](https://portlandiator.github.io/PI_browser/?id=BB00657&paragraph=27&lang=original) explicitly pairs hand with face and generous with bestower. [Rádmihr, pp. 42–43](https://oceanoflights.org/file/bab-shuruh-13-fa-notes.pdf#page=5) explains the values. The grouping is meaningful in the texts. Its order changes.

The other two excluded works are [BB00067 ¶21](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=21&lang=original), which connects terms worth 170, and [BB00017 ¶71](https://portlandiator.github.io/PI_browser/?id=BB00017&paragraph=71&lang=original), where hand and face occur in a longer list. Their exclusion is a sensitivity check.

## Do longer runs cross between authors?

For this [follow-up](followup.md) we restored all accessible records in the pinned inventory, including openings. We scanned 651 BB records with 1,639,670 tokens and 11,661 BH records with 4,516,307 tokens. A record can quote other speakers. These are catalogue partitions, not two sets of exclusively authorial words.

| Distinct unordered lists joined by و | Equal triples | Equal quadruples |
| --- | ---: | ---: |
| BB | 3 / 11,085 | 1 / 4,715 |
| BB without the four works | 1 / 10,912 | 0 / 4,667 |
| BH | 0 / 28,187 | 0 / 7,488 |

All BB hits come from the same four words, including the remaining triple in [BB00022 ¶80](https://portlandiator.github.io/PI_browser/?id=BB00022&paragraph=80&lang=original). The full BB descriptive key comparisons give .0004 for triples and .0003 for quadruples, with dependence through the shared list. The numerical words were known when this follow-up began. These are positive controls for finding explicit symbolism.

**Relaxing adjacency.** Within 25 tokens of one paragraph, all four appear in four BB paragraphs and zero BH paragraphs. [BH00291 ¶28](https://portlandiator.github.io/PI_browser/?id=BH00291&paragraph=28&lang=original), a passage introduced in ¶26, is the only BH paragraph with even three. It has وهّاب, وجه and يد across eleven tokens, or ten with the separate conjunction joined. There is no جواد. Substituting كريم on semantic grounds would change the rule. Six BH paragraphs have those three at any distance, none with the fourth. See [locations and spans](steps.json).

## Can the same increment predict a third name?

[Bahá’u’lláh discusses three differences between Qā’im and Qayyūm](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/583992646/1). [The project’s earlier source note](../order/guidance.md) records the spelling choices. Treating the seated hamza as 1 gives a step of 14. Treating it as 6 or as yāʾ gives steps of 9 or 5.

| Position in [the Báb’s list, p. 61](https://oceanoflights.org/file/bab-shuruh-13-fa-notes.pdf#page=24) | Word without article | Value | Change |
| --- | --- | ---: | ---: |
| 1 | قائم | 142 | |
| 2 | قيوم | 156 | +14 |
| 3 | قدوس | 170 | +14 |
| 4 | قديم | 154 | −16 |

The first three fit. A continued rule predicts 184 at the fourth and fails. The Báb’s other records supply three definite, four-letter qāf spellings worth 170 under this calculation, قدوس, قساط and قليل. Their frequencies are 99, two and two. One could prefer the familiar word, but the number does not force it. The other steps lead to 165 or 161 and miss the written third term.

[Bahá’u’lláh’s published invocation](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668204/1) reads **بسم اللّه الحیّ القائم القیّوم الفرد المقتدر القدّوس**. After القيّوم comes الفرد. Selecting only qāf words skips الفرد and المقتدر. Both examples were known before [the unbroken test](steps.md). Across eleven occurrences of the starting pair in the BH inventory, this is the only one with a further article word in the same run. Consequently the qāf-only reading has no second eligible example there.

* **No skips.** Zero of 14,192 distinct BH article triples have successive steps of +14. After removing the inspected BH work there were 14,175. Zero of 200 BH triples of four-letter words sharing a first letter showed any nonzero arithmetic progression.
* **Check attribution.** The only other +14 triple among 8,753 BB triples outside the initial example is مليح, محمدي, علوي (88, 102, 116) in [BB00040 ¶49](https://portlandiator.github.io/PI_browser/?id=BB00040&paragraph=49&lang=original). [¶7](https://portlandiator.github.io/PI_browser/?id=BB00040&paragraph=7&lang=original) introduces eight testimonies. [¶44](https://portlandiator.github.io/PI_browser/?id=BB00040&paragraph=44&lang=original) marks the eighth. The [catalogued excerpt, INBA 64 pp. 30–33](https://www.datocms-assets.com/74307/1659042201-inba_v064.pdf#page=33), does not establish the reading of ¶49. The inventory match gives a descriptive shuffled-key p = .0325. Excluding that record leaves zero of 8,515. We cannot credit this match as an independent example of the Báb’s own composition.
* **Calls.** In the later [unbroken address test](address.md), neither two steps of +14 nor two steps of zero appeared among 261 BB and ten BH distinct triples of the form يا X يا Y يا Z. The BH sample in particular is too small to support a general conclusion.

## How many strings fit the square?

[All counts and alternatives](address.json) follow the earlier pair key. In adjacent two-token strings in the BB inventory, 593 distinct forms total 121. Requiring an alif and two yāʾs leaves 26, then a total length of five letters leaves six. The corresponding BH counts are 770, 42 and seven. With يا fixed at the beginning, see [the resulting addresses](README.md). Five letters is an additional condition taken from the proposed answer. It is not a demonstrated instruction to use a five-letter address.

As a check independent of vocabulary, the three specified letters use 21. Exactly 100 must remain for the last two letters. The pairs of values 20 + 80, 30 + 70, 40 + 60 and 50 + 50 allow 210 ordered five-letter strings, including 21 starting with يا. The combination 10 + 90 would introduce a third yāʾ. Most strings are not words.

The literal search for a nearby هو and a self-multiplication phrase found the quoted verses in [BB00015 ¶103](https://portlandiator.github.io/PI_browser/?id=BB00015&paragraph=103&lang=original) and [BB00003 ¶5286](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=5286&lang=original), the commentary and a different object in [BB00041 ¶22](https://portlandiator.github.io/PI_browser/?id=BB00041&paragraph=22&lang=original). It found no BH parallel under that wording. The visibly different reading of [BB00079 ¶42](https://portlandiator.github.io/PI_browser/?id=BB00079&paragraph=42&lang=original) illustrates what a literal search misses. Multiple copies of one poem give no independent predictions.

All secondary comparisons are descriptive. No adjustment has been made for the many exploratory choices in this archive. A shuffled alphabet tests dependence on the particular key. It does not model theology, ordinary lexical choice or the probability of intentional encryption.
