# The seven stages and the final two actions

The two known lists in Bahá’u’lláh’s BH00634 are the only complete stage lists in his scanned originals. Both give **أجل** followed by **كتاب** and neither goes on to the predicted **أجلت** or **نزلت**. One list occurs in Bahá’u’lláh’s exposition and one in an attributed traditional saying. The only reverse spelling match uses **لأجل** in the sense “for the sake of.” [Prior study](../order/stages.md) · [Noun and action review](readings.csv)

## Fixed stage-list scan

The seven codes in the tables stand for **مشية، إرادة، قدر، قضاء، إذن، أجل، كتاب** in that order. A headword must match a whole normalized token, with optional و or ف, ب or ل, and an article or attached possessive. The first two accept final ة or ه and Persian or possessed ت. The Decree term accepts قضاء or قضا and seated hamza before a possessive. Permission, fixed term, and Book accept their bare forms and case alif. The inherited normalizer removes vowel marks and shadda, folds the initial hamza seats and alif variants, regularizes Arabic and Persian yāʾ and kāf, and retains numbered tokens. The scan records forms surviving that rule. It leaves **الاردة** and derivatives such as **امضاء** outside the fixed stage vocabulary. [Preregistered plan](plan.md) · [Scanner and spelling tables](stage_scan.py)

Within a paragraph or a Qur’án verse, consecutive occurrences of the same recognized stage form one group when each repetition is within eight token positions of the preceding occurrence. The first different recognized stage must be within eight positions of the last token of the preceding group. The scan moves one group at a time and counts every seven-group window containing all seven stage types. Unrelated words can intervene. A new head cannot displace an intervening recognized stage. Counting instead from the first token of one group to the first of the next changes none of the reported windows. These are lexical windows. In particular, a rotating window can bridge two mentions of a list and need not be a separately intended ordering. [Each window, grouped positions and continuation](stages.csv)

| Panel | Records | Nonempty paragraphs or verses | Tokens | Primary windows | All complete windows | Distinct paragraphs with any complete window |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bahá’u’lláh | 11,417 | 75,729 | 4,275,829 | 2 | 2 | 2 |
| The Báb | 617 | 27,613 | 1,611,548 | 27 | 31 | 30 |
| ‘Abdu’l-Bahá | 10,908 | 41,645 | 2,104,844 | 0 | 0 | 0 |
| Shaykh Aḥmad | 150 | 8,824 | 1,953,272 | 14 | 18 | 16 |
| Siyyid Káẓim | 149 | 13,518 | 2,431,170 | 31 | 44 | 27 |
| Qur’án | 114 | 6,236 | 77,429 | 0 | 0 | 0 |

The two BH windows are from one tablet. The Báb’s primary windows occur in 26 paragraphs across 23 records. Shaykh Aḥmad’s occur in 14 paragraphs across 11 records and Siyyid Káẓim’s in 27 paragraphs across 20 records. The texts come from the pinned representative inventory and the separate AB originals, the 299 Ocean of Lights school editions, and Qur’án JSON 3.1.2. A record or a paragraph is an editorial unit. Related editions and traditional formulas can repeat the same material. [Inventory snapshot](../partial-inventory/snapshot.json) · [Inventory representatives](../text-families/components.csv) · [School editions](../points-and-direction/school-sources.json) · [Qur’án JSON](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json)

### The last three stages in other orders

| Last three after Will, Purpose, Predestination, Decree | BH | BB | AB | SA | SK | Qur’án |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Permission, fixed term, Book (567) | 2 | 27 | 0 | 14 | 31 | 0 |
| Permission, Book, fixed term (576) | 0 | 0 | 0 | 2 | 0 | 0 |
| Fixed term, Permission, Book (657) | 0 | 1 | 0 | 0 | 0 | 0 |
| Fixed term, Book, Permission (675) | 0 | 0 | 0 | 0 | 0 | 0 |
| Book, Permission, fixed term (756) | 0 | 0 | 0 | 0 | 0 | 0 |
| Book, fixed term, Permission (765) | 0 | 0 | 0 | 0 | 0 | 0 |

The fifth/sixth swap within the fixed distance occurs in BB00255 ¶6. The already known swapped list in BB00029 ¶3 has an eleven-position step from **الاذن** (31) to **الكتاب** (42) and falls outside the distance rule. The Báb’s known Hidden Treasure exposition in BB00090 ¶21 prints **الاردة** in place of the second stage and also falls outside the literal rule. The fixed primary order is present in BB00064 ¶3. The two last-stage swaps in Shaykh Aḥmad are in SA002 ¶172 and SA075 ¶27. Putting Book before fixed term is already attested in the relevant chapter of *al-Kāfī*. [BB00255 ¶6](https://portlandiator.github.io/PI_browser/?id=BB00255&paragraph=6&lang=original) · [BB00029 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00029&paragraph=3&lang=original) · [BB00090 ¶21](https://portlandiator.github.io/PI_browser/?id=BB00090&paragraph=21&lang=original) · [BB00064 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00064&paragraph=3&lang=original) · [SA002](https://oceanoflights.org/shaykh-ahmad-al-ahsai-books-002-ar/) · [SA075](https://oceanoflights.org/shaykh-ahmad-al-ahsai-books-075-ar/) · [*al-Kāfī*, book 3, chapter 25](https://thaqalayn.com/ar/chapter/1/3/25)

The secondary table includes all 5,040 permutations. Twenty-four of the 95 windows are in paragraphs longer than 1,000 tokens, all in the school corpora. At more than 300 tokens, these are 15 of 18 Shaykh Aḥmad windows and 39 of 44 Siyyid Káẓim windows. Every Báb and Bahá’u’lláh window is in a paragraph of 300 tokens or fewer. Eleven of Siyyid Káẓim’s thirteen non-primary windows are rotations of the primary order. SK104 ¶59 alone supplies six rotations where one enumeration runs into a second discussion of the same terms. These windows and long DOCX paragraphs limit comparisons of counts across panels. [All order counts](permutations.csv) · [Length bands](summary.json) · [SK104](https://oceanoflights.org/sayyid-kazim-rashti-104-ar/)

### The preceding seven headwords

The scan takes the preceding 48 tokens before the start of each Will group in the same paragraph, including groups that do not continue to a complete stage list. It checks whether the window contains the seven exact bare headwords **سمع بصر كلمات ظهورات شئونات بينات مقامات** as a set and whether the selected positions preserve that order. A second pass recognizes the permitted prefixes, article and possessives on those headwords. The result is identical at the level of passages. BB00082 ¶3 is the sole unordered match in every panel and the sole ordered match. Its bare heads are at 44, 49, 54, 59, 64, 69 and 74 before **مشية** at 79. The affix pass also sees the repeated possessed token after each bare head. [Antecedent ledger](antecedents.csv) · [BB00082 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00082&paragraph=3&lang=original)

The previously documented ordering and calendar parallels account for the second seven as a familiar religious series. Within the examined sources the complete antecedent and stage list occur together only in the motivating prayer. The stage scan also surfaced partial analogues to its action grammar. BB00298 ¶8 says **ولا من أجل إلا ما قد أجل ولا من كتاب إلا ما قد نزل**. The two verbs fall in a related **إلا ما قد** frame and lack the written ت. The surrounding reference to what God willed and decreed supports an action reading, although the unvocalized forms leave the voice of **نزل** open. BB00659 ¶56 instead follows **أجل** with **بأجل صفاتك** and **كتاب** with **بأسمائك الحسنى**. These are comparisons within the Báb’s writing and give another context for the transition at the end of BB00082. [Earlier stage comparison](../order/stages.md) · [Earlier calendar comparison](../paired-invocations/README.md) · [BB00298 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00298&paragraph=8&lang=original) · [BB00659 ¶56](https://portlandiator.github.io/PI_browser/?id=BB00659&paragraph=56&lang=original)

## Do the last two nouns forecast the actions in Bahá’u’lláh?

The screen records every two-head spelling opportunity within eight positions and the same paragraph in both directions. For the first head it inspects the tokens strictly between the heads. For the second it inspects the next eight tokens, stopping at the paragraph end. The reverse comparison swaps those slots with the noun order. The literal forecasts are the complete tokens **اجلت** and **نزلت**, with the second-person singular reading checked in context. The other-form column looks for overt finite forms, including common prefixes and attached objects, and retains collisions such as اجل that could represent either a noun or a verb. The repeated-form column is separate. Unvocalized spelling alone cannot resolve a verb’s voice or grammatical person. The introducer screen records both **الا ما** and **الا ما قد** explicitly. Rates use the earliest qualifying noun opportunity per paragraph and direction. [Surface opportunities](opportunities.csv) · [Contextual readings](readings.csv)

| Direction and context | Spelling windows | Genuine noun opportunities | أجلت | نزلت | Both | Both introduced by إلا ما with optional قد | Other finite actions or repeated nouns |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| أجل → كتاب with preceding five stages | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| أجل → كتاب without preceding five | 0 | 0 | — | — | — | — | — |
| كتاب → أجل with preceding five stages | 0 | 0 | — | — | — | — | — |
| كتاب → أجل without preceding five | 1 | 0 | — | — | — | — | — |

In BH00634 ¶2, **أجل** at 30 and **كتاب** at 32 conclude an exposition that compares each stage to a deep sea. In ¶11, the positions are 43 and 45. The stage list follows **آنچه فرموده‌اند** and the statement that nothing comes to pass in heaven or earth except through the stages. The immediate continuation shifts into Persian exposition about the causes that accompany each person into the world. The attributable saying contributes one of the two observed opportunities and zero verb matches. The other is an expository use in the same tablet, giving one observed opportunity and zero verb matches outside the quotation. [BH00634 ¶2](https://portlandiator.github.io/PI_browser/?id=BH00634&paragraph=2&lang=original) · [BH00634 ¶11](https://portlandiator.github.io/PI_browser/?id=BH00634&paragraph=11&lang=original)

The reverse window in BH00886 ¶7 reads **در كتاب الهی نازل لأجل بعض امور**, referring to an ordinance revealed in the Book for certain affairs. **لأجل** introduces purpose there. **نازل** is a participle describing the ordinance and does not supply the predicted finite form. This is a false positive of the spelling screen and leaves no reverse noun-pair denominator. [BH00886 ¶7](https://portlandiator.github.io/PI_browser/?id=BH00886&paragraph=7&lang=original)

The motivating prayer BB00082 ¶3 gives **أجل** at 104, **اجلت** at 108 after **الا ما قد**, **كتاب** at 111, and **نزلت** at 114 after **الا ما**. The prayer directly addresses God, which supports the second-person reading. This positive control confirms that the windows reach both known actions. The BH denominator is two uses in one tablet in editions already familiar to this project. The result is a descriptive failure of this narrow forecast in the available examples. [Source-control row](source-control.csv) · [BB00082 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00082&paragraph=3&lang=original)

## Reproduction

Run from this directory with Python 3.12 and the pinned inventory collection, school DOCX directory, and Arabic Qur’án JSON. The verifier tests examples for spacing, repetition, affixes, reversed order, action morphology and window limits. It then checks the corpus results and compares the six generated files byte for byte using the checked-in contextual readings.

```sh
python3.12 -B verify.py PI_COLLECTION SCHOOL_DOCX QURAN_JSON
```

[Source and corpus checks](../seven-gates/counts.md) · [Scanner](stage_scan.py) · [Verifier](verify.py)
