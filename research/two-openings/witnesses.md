# What the manuscripts change

[Two previous openings](../open-passages/README.md) · [Scope before retesting](witness-plan.md) · [Replay](replay.md)

## The Book of Names, IX.1

We compared three handwritten presentations at the gate heading, invocation and distinctive surrounding clauses. Matching copies can descend from a shared exemplar. The number of copies alone cannot establish the original reading.

| Label | Where to look | What matters for the count |
|---|---|---|
| A | [INBA 29, pp. 155–156, PDF 79](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=79) | Shorter invocation and praise. سا and جدون cross a line. |
| B | [Kitáb-i-Asmá’, scans 115–116](https://archive.org/download/Kitabul-Asma/kitabiasma_manuscript.pdf#page=115) | Seven extra words after the invocation, then two in the praise. |
| C | [Bayanic, set D, image 473](https://bayanic.com/lib/scan/sacred/Point/Asma/three/ASMA-D-473.jpg) and [474](https://bayanic.com/lib/scan/sacred/Point/Asma/three/ASMA-D-474.jpg) | Supports the two local additions and the longer wording after the reading. |

The first difference in B and C is **الله لا اله الا هو الارهب الارهب** before قل (before inventory word 216084). It matters if we count from the head of the gate. The second is **من في** before الأرض (216150). In one form it is “whoever is in the heavens and the earth”; in the other, “whoever is in the heavens and **whoever is in** the earth”. Compare the nearby parallel about prostration. [Searching the inventory](data/parallels.csv) found the short praise in 19 paragraphs and the longer one in 104. Both are ordinary ways to express the idea.

The [local replay](copies.py) projects those changes of count onto the inventory. It leaves equal-length spelling differences alone. We have not produced a diplomatic edition. The occurrence of القوة or القدرة, spelling around لترهبنكم and the division of كل شيء require care. We checked both divisions of the last expression. The older [space inside ساجدون](../open-passages/README.md#one-word-across-a-line-break) shifts the ordinal start but precedes the chosen word له.

### Does it rescue the reading?

Keep five words every nineteen, eight times. At the same له in the longer version the double “and” goes away. But the new first join is **له من في السموات و | إله إلا هو له الملك**. The cut loses لا from لا إله إلا هو. Another join leaves a preposition separated from its complement. Fixing one conspicuous bump makes the beginning worse.

* We kept the raw division, the short text with the broken word rejoined, and two long divisions. For each we compared starting on له, starting on the 66th gate word and starting from the gate itself, counting detached و separately and also attached. [All 24 local projections](data/local.csv) report the break at the middle. These checks do not establish a new global starting coordinate.
* For masked full readings we took the raw selection, the two long divisions aligned on له, the long version from ordinal 66, and the earlier seven-position alternative. Both panels gave each 1 out of 3. The continuous comparison from the same word received 3 and 3. Of six other continuous excerpts four passed. Of three additional cuts and three continuous readings in a parallel paragraph, only the continuous ones passed. [Packet key](data/variant-key.csv) · [Scores](data/variant-grades.csv)
* Paragraphs 2389, 3442 and 3830 share [72 consecutive normalized words](data/reused.csv), including the whole input for the first 20 selected words. Across 15 possible within-row starts in each, a doubled و occurred at the middle in 6 of 45 cut versions and 0 of 45 continuous controls. These are overlapping windows, not independent trials. [Word-by-word symptoms](data/literal.csv)

### A larger difference just beyond the selection

The last selected word in the original run is 216282. Fourteen source words later, after **كل ما عملتم** (through 216296), A goes straight to لله. B and C include a passage beginning **من أول الذي لا أول له إلى آخر الذي لا آخر له**, roughly “from the beginning that has no beginning to the end that has no end”, then a warning and a return to **كل ما عملتم**. Depending on divisions, the difference is about 22 words. A verb in the intervening line remains uncertain. The time expression occurs in [31 paragraphs](data/parallels.csv) in this work.

An eye could have skipped from the first occurrence of the same phrase to the second. A longer expansion is also possible. Dating and comparing the witnesses would be necessary to settle priority. This difference could displace **later** word counts. It cannot produce the earlier break. No doubtful words were supplied to fill a selection.

## The epistle catalogued as BH02252

[Inventory entry and manuscript references](https://bahai-library.com/inventory/BH%2A%26sort%3Dinventory-asc%26start%3D2000/) · [Original transcription at ¶2](https://portlandiator.github.io/PI_browser/?id=BH02252&paragraph=2&lang=original)

The listed sources are **Or 15700.253 and Or 15711.183**. We have not located usable photographs of this letter. Everything below concerns its digital text and parallels in other works. The letter speaks in the voice of the servant (الخادم) and explicitly ends two reported utterances with انتهى in ¶¶3 and 5. The opening in ¶2 is less securely attributable as a direct quotation.

Here the source itself gives a remarkably clear explanation. At words 29, 35, 42 and 49, the named letters are **م ح م د**. They spell Muḥammad, written explicitly at 58. A salutation at 70 leads to “upon him” at 78 and his family and companions at 81 and 83. The four jumps each use a separate و. The initial jump crosses a heading. The rest discard the other three letters, the name, the salutation and the people behind the plural verb. [The original diagram of cuts](../open-passages/README.md#four-jumps)

Two sections on either side of one jump have precise parallels. The first nine-word sequence (69–77) occurs in BH01149 ¶4, [INBA 31, PDF 69, left at top](https://www.datocms-assets.com/74307/1659043611-inba_v031.pdf#page=69). The following seven words (78–84) have 18 matches, including BH02257 ¶2, [INBA 28, p. 427, PDF 225](https://www.datocms-assets.com/74307/1659043758-inba_v028.pdf#page=225). These are other occurrences of a salutation. They cannot verify the spelling of this letter. [233 maximal matches of five or more words](data/passage-links.csv)

### Could a single word have gone missing?

We held the first jump at word 6 and used the same earliest eligible subsequent jumps within the first two paragraphs. For each insertion or replacement, the algorithm tests every distinct normalized word already present plus a representative of all new words, because only equality enters the selection. It tracks the original positions so inserting a copy of a name never counts as recovering the original one.

| Change within the first 116 words | Trials | Complete four-jump paths | Original opening preserved | Retained original name | Retained family or companions |
|---|---:|---:|---:|---:|---:|
| One deletion | 116 | 31 | 19 | 0 | 0 |
| One insertion | 10,179 | 3,055 | 1,833 | 0 | 3 |
| One substitution | 9,976 | 9,272 | 7,898 | 0 | 0 |

Of 20,271 cases, 9,750 preserved the opening. All retained the same first three jump sites and none restored both the name and the people. Three insertions retained a family reference. Dropping the heading or attaching free conjunctions also removes the original starting opportunity. This narrow check cannot decide whether a manuscript contains different wording or whether multiple changes would matter.

[Edit counts](data/letter-edit.csv) · [Three exceptions](data/letter-exceptions.csv) · [Heading and conjunction counts](data/letter-boundary.csv)
