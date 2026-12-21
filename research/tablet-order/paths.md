# Two six-Tablet paths, word by word

[Summary](README.md) · [Distance rule fixed before looking at the words](spacing-plan.md) · [Spelling checks](divisions-plan.md) · [Search against other alphabets](fragment-plan.md) · [Published texts](published-plan.md)

## How a name points across a boundary

Place two normalized texts end to end. If a name is at word 10 of a 30-word Tablet, 21 words remain including the name. If the same name occurs at word 6 of another, five words precede it. Its start-to-start distance would be 26. A name is a vote only when this distance equals its written abjad value exactly. Keep the article. A single attached و counts toward the word but does not change the recognized name. The letter version starts at the first letter of the name itself. The term “name” here refers to a [fixed vocabulary of 191 forms](../order-clues/bridge-titles.txt). These forms also occur as nouns or adjectives.

Every qualifying name gives at most one vote per ordered pair. Find a unique best destination, stop on ties, absent evidence or return, and require at least two different supporting names per step for the stronger test. These equations share the same works and often come from related formulas. Their probabilities cannot simply be multiplied.

We tried all 11,117 unmarked main records. 10,613 had a recognized form. By **letters** 95 directed pairs met the double requirement. The longest uniquely chosen chain had three different works. By **words** 2,784 directed pairs met the double requirement. Nine met three. 1,232 sources had a unique winner with at least two. The longest chain had six. Across 999 restricted alternatives the mean was 6.07 works, with 733 alternatives reaching six or more. The number of doubly supported links had a raw upper-tail p of .150 and Holm-adjusted p of .600. [Counts](spacing.json) and [every supporting witness for multi-name or uniquely chosen links](spacing-traces.json.gz)

## Reading rule

Use the first supporting occurrence in the destination, then the earliest source occurrence if needed. At the first work, read next to that departure. In every later work read next to the selected arrival. Try one word before and one after, separately, stopping at a missing neighbor within the paragraph. Never insert a new word, skip an awkward word or read a different location to rescue an interpretation. A following departure can use a different occurrence or a different name.

In the tables, each sum is **words remaining including the source occurrence + words preceding the destination occurrence**. The first match in each row supplies the reading position. Both tables are in path order. Priorities and all alternative matches are in the linked files.

### Inventory word divisions

| From → to | First match | Second match | Further match |
| --- | --- | --- | --- |
| BH07509 → BH01880 | الملك 22 + 99 = 121 | الامر 63 + 209 = 272 | |
| BH01880 → BH01204 | الامر 212 + 60 = 272 | العليم 29 + 152 = 181 | |
| BH01204 → BH00737 | الامر 42 + 230 = 272 | المقتدر 451 + 324 = 775 | |
| BH00737 → BH04054 | الاعظم 979 + 63 = 1,042 | العظيم 965 + 86 = 1,051 | |
| BH04054 → BH00493 | القيوم 184 + 3 = 187 | العزيز 97 + 28 = 125 | المقتدر 3 + 772 = 775 |

There is a genuine repeat in this table. In BH01880 the second match arrives at the same occurrence of الامر that supplies the first match on departure. That text is 421 words long. Position 210 is 209 from the beginning and 212 from the end under this convention. The next occurrence in BH01204 is **different** from the one used on departure. The step does not repeat throughout the chain.

| [1](https://portlandiator.github.io/PI_browser/?id=BH07509&paragraph=3&lang=original) | [2](https://portlandiator.github.io/PI_browser/?id=BH01880&paragraph=2&lang=original) | [3](https://portlandiator.github.io/PI_browser/?id=BH01204&paragraph=2&lang=original) | [4](https://portlandiator.github.io/PI_browser/?id=BH00737&paragraph=3&lang=original) | [5](https://portlandiator.github.io/PI_browser/?id=BH04054&paragraph=2&lang=original) | [6](https://www.bahai.org/r/599730972) |
| --- | --- | --- | --- | --- | --- |
| في | المناد | علي | هذا | الله | المهيمن |

The first pair of readers agreed on words 4–6, roughly “This is God, the Guardian.” In the sixth source الله and المهيمن already occur together. The fifth word taken from BH04054 precedes الأعظم. In the third source علي follows قام and precedes الأمر. Its use in that sentence strongly favors a preposition. There is no secure reading through the middle. An additional pair agreed only on words 3–4. The after stream stops early. [Coordinates](spacing-loci.json.gz), [original verdicts](spacing-readings.json), [full walk statistics](spacing-walks.json)

[INBA 34 p. 148](https://www.datocms-assets.com/74307/1659036841-inba_v034.pdf#page=77) starts BH01880 and [p. 273](https://www.datocms-assets.com/74307/1659036841-inba_v034.pdf#page=140) starts BH04054. The [published BH00493](https://www.bahai.org/r/599730972) has the same four opening words and the same joined-word length, 1,378. Only this last work of the six qualified for whole-work substitution. It has two equally strong candidates as successors with two names each, so the rule stops. Several other manuscript witnesses remain unchecked.

### Separating الذين هم wherever the transcription has الذينهم

This follow-up was motivated by a [manuscript count](witnesses.md). It changes 2,160 occurrences in 849 unmarked main records. It is a word-division choice. The letters are the same. We also tried the observed Persian split موجودی را separately and together with it. The Persian change occurred only twice in these records. [Variants and controls](divisions.json)

| From → to | First match | Second match |
| --- | --- | --- |
| BH06424 → BH01710 | الاعلي 44 + 98 = 142 | العزيز 19 + 106 = 125 |
| BH01710 → BH07576 | العزيز 109 + 16 = 125 | المنيع 94 + 107 = 201 |
| BH07576 → BH11278 | المهيمن 104 + 72 = 176 | المقتدر 105 + 670 = 775 |
| BH11278 → BH02122 | الامر 196 + 76 = 272 | المقتدر 616 + 159 = 775 |
| BH02122 → BH02879 | العزيز 21 + 104 = 125 | القدير 218 + 127 = 345 |

None of the four intermediate Tablets sends the reader onward from the **same occurrence** at which either equation arrived. The last work has 133 alternative successors matching one equation and none matching two. There is no seventh word licensed by the rule. [Terminal candidates](window-search.json.gz)

| Reading | [1](https://portlandiator.github.io/PI_browser/?id=BH06424&paragraph=3&lang=original) | [2](https://portlandiator.github.io/PI_browser/?id=BH01710&paragraph=3&lang=original) | [3](https://portlandiator.github.io/PI_browser/?id=BH07576&paragraph=2&lang=original) | [4](https://www.bahai.org/r/509435929) | [5](https://portlandiator.github.io/PI_browser/?id=BH02122&paragraph=4&lang=original) | [6](https://portlandiator.github.io/PI_browser/?id=BH02879&paragraph=3&lang=original) |
| --- | --- | --- | --- | --- | --- | --- |
| Before | الافق | القلم | المهيمن | هو | الامر | الله |
| After | المقام | وعن | الحكيم | القيوم | لله | الحميد |

**Assembled fragment, no attribution** · القلم المهيمن هو الامر

The first two masked readers both understood “the sovereign Pen is the command” or similar. The normalized form الامر can also obscure a distinction between الأمر and الآمر. In BH02122 the context is قد اتى الامر والامر لله. The word we pick precedes the second occurrence with attached و. One cannot make a possessive “the command of God” just by appending الله to a noun already bearing the definite article. The first and last words remain unresolved. The after stream produced a shorter prepositional phrase. [First verdicts F0B502 and 1C97F3](divisions-readings.json)

We found no exact instance of the full four words in one normalized paragraph in the staged Báb, Bahá’u’lláh or ‘Abdu’l-Bahá texts. The first two bigrams were also absent. هو الامر occurred 148 times, or 227 allowing attached و. This exact-string test says nothing about synonyms, Arabic inflection or originality in the literature. [Concordance](window-audit.json) and [conjunction check](published.json)

### Two links break under the published text

The third work has the name sequence in [INBA 49 p. 332](https://www.datocms-assets.com/74307/1659043036-inba_v049.pdf#page=334) and [INBA 51 p. 387](https://www.datocms-assets.com/74307/1663876254-inba_v051.pdf#page=390). The last source has the relevant ending in [51 p. 498](https://www.datocms-assets.com/74307/1663876254-inba_v051.pdf#page=501). These checks establish the local forms. They cannot authenticate every intervening count.

In the fourth work, the [official text](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668204/1#525709713) prints اتدعون where the inventory separates ا تدعون. Counting these as one moves the start of المقتدر one place earlier. The 176 match remains. The other match becomes **105 + 669 = 774** against 775. Replacing the two works with whole official texts leaves 90 one-name choices and no unique winner. Replacing all 596 aligned works leaves 89. At the outgoing join, other differences leave 195 + 76 = 271 against 272, and the corresponding المقتدر gives 613 + 159 = 772 against 775. The two texts contain 1,934 and 1,932 joined words before the division experiment.

We substituted both available official works, then all 596 closely matching whole works out of 787 unambiguous candidates. The first path survives both runs. The second loses both links surrounding BH11278 in both runs. For each path only one of the six works had a qualifying whole-text substitution. [Edition alignment and tests](published.json), [all graphs and replacement list](published-traces.json.gz)


### Where does the fourth Tablet begin and end?

The [inventory entry for BH11278](https://portlandiator.github.io/PI_browser/?id=BH11278&paragraph=1&lang=original) also identifies a handwritten copy in NLAI BH1. Two dividers matter. They can be checked without deciding how to divide all the words in the manuscript.

* At [handwritten p. 256, PDF image 282](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=282), a horizontal divider precedes the invocation بسم الله الحي القائم القيوم الفرد المقتدر القدوس. The ten words starting هذا كتاب وصيتي that precede it in both electronic versions are absent at this boundary.
* At [p. 269, image 295](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=295), the Arabic closes at ساجدون. A horizontal divider separates a new Persian text beginning ای کنیز خدا. The [official edition](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668204/1#925141751) continues for 39 joined words. The inventory gives the same length for its final two paragraphs.

A second AI reader given the images without the numerical results also identified these boundaries. The interior is harder to collate. At [p. 260, image 286](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=286) the reader rendered the disputed expression as اتدعون. The spacing after a non-connecting alif is weak evidence for a word break. The reader's interpretation of other words on this and nearby pages differs from the printed text. We do not use this as a count of the manuscript. The catalogue URL uses HTTP. The PDF inspected has SHA-256 `d52bb933ca9752e68012dc537a278d85a107cb0ebdd6e3f11e4a749b4988dfef`.

**Boundary experiment.** Keep each electronic text's interior fixed, apply the same split of الذينهم, then change only the limits. Each cell below counts distinct names that still give the exact required distance on that particular join. Both must reach two and beat every competing destination.

| Limits on BH11278 | Inventory words | Into / out of fourth work | Official words | Into / out of fourth work |
| --- | ---: | --- | ---: | --- |
| Both electronic limits | 1,940 | **2 / 2** | 1,938 | 1 / 0 |
| Begin at invocation | 1,930 | 0 / 2 | 1,928 | 0 / 0 |
| End at ساجدون | 1,901 | 2 / 0 | 1,899 | 1 / 0 |
| Both manuscript limits | 1,891 | 0 / 0 | 1,889 | 0 / 0 |

The first intervention shortens both incoming counts by ten. The second shortens the outgoing counts by 39. We checked every alternative occurrence on each join as well. No replacement restored the lost votes. This makes the dependence on the electronic text's limits measurable. It does not determine which recension is earlier or whether a heading should be counted. [Audit plan](boundary-witness-plan.md) · [Recount](boundary_witness.py) · [All eight results and ties](boundary-witness.json)

## Give chance the full search

For each alternative alphabet we searched all start points again, with the same two-name threshold, both sides, both units and the four word treatments. We preserved every six-work window, even on longer chains. Of 1,000 keys including the original, 870 had some complete output. Across them there were 6,973 distinct six-word strings when counted once per key. A model of adjacent words trained on Arabic and Persian from the Báb and ‘Abdu’l-Bahá scored the best complete window and its best four consecutive words. The best automated score under the real key came from the **first** path. The model cannot determine meaning.

| Best per key | As high, including original | Conditional on an output | Holm p for two comparisons |
| --- | ---: | ---: | ---: |
| Four words | 109/1,000 | 109/870 | .136 |
| Six words | 68/1,000 | 68/870 | .136 |

The specific shape of three words with the article around هو in position three appeared under 48 of the 1,000 keys. We defined that shape after observing the clause. That frequency is descriptive.

For a second masked assessment, we mixed the three actual strings, 18 high-scoring results from other keys, 21 shuffles and 21 spans of intact text. Two fresh AI sessions marked their strongest contiguous reading independently. The numbers below are word-span intersections. We also checked whether the interpretations agree.

| Source | At least four consecutive words in common | All six |
| --- | ---: | ---: |
| Actual | 0/3 | 0/3 |
| Other keys | 1/18 | 0/18 |
| Same words shuffled | 2/21 | 1/21 |
| Intact prose | 16/21 | 11/21 |

On the Pen candidate, one fresh reader recovered the earlier clause and the other understood only “the Overseer is the one commanding.” Both readers took a comparison key’s fragment وبالسجن عرش ربك as placing the throne of the addressee’s Lord in prison. Even a shuffle could be read as a sentence, with differing interpretations of علي. The controls show why shared grammar and a shared meaning are separate requirements. The intact samples also show real limits to sensitivity. No one here was a human adjudicator.

[Every search window](windows.json.gz) · [Language scores](window-search.json.gz) · [All 63 strings and paired readings](window-readings.json) · [Reproduction](reproduction.md)

[Check just the two paths from the staged text](trace_paths.py). This short implementation rebuilds every competing destination from the two selected starting points. It also reproduces the loss of a unique winner after the third work when using the two available official texts. It does not test the significance of selecting these starts.
