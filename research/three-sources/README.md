# Can one passage supply a number and another the letters?

**The rule selected a recognizable Arabic fragment. It did not reliably distinguish the proposed reading locations from comparison passages.** In 3,222 comparisons, the number and letters matched 29 times near the name and 34 times farther away. We fixed the rule again for later occurrences and found 26 near matches and 19 farther away. Neither difference met its statistical threshold.

[Original protocol](protocol.md) · [Later occurrences](later.md) · [All matching positions](matches.json) · [Reproduction and data](reproduce.md)

## A fragment we can trace

Start with **السميع**, the All-Hearing, from the [Báb’s Book of Names, ¶505](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=505&lang=original). Counting its written letters including the article gives **211**. In a [different work, ¶196](https://portlandiator.github.io/PI_browser/?id=BB00014&paragraph=196&lang=original), the next three names are البصير الحكيم العزيز. Take their initials after removing the articles. They give **ب ح ع**.

Now take the first occurrence of السميع in [BH00098, ¶17](https://portlandiator.github.io/PI_browser/?id=BH00098&paragraph=17&lang=original). Of five ways to choose three separated words in the next 95 that pass the total and distinctness rules, only one contains all three letters.

| Word in the record | Place in the paragraph | Word as normalized | Abjad |
| ---: | --- | --- | ---: |
| 910 | ¶17, word 53 | علي | 110 |
| 925 | ¶17, word 68 | ما | 41 |
| 951 | ¶18, word 6 | نحب | 60 |
| | | **Total** | **211** |

A working gloss of **على ما نحبّ** is “according to what We love.” The words are separated in the source, and the third comes from [the next paragraph](https://portlandiator.github.io/PI_browser/?id=BH00098&paragraph=18&lang=original). The **ع** is in the first word, and **ح** and **ب** are both in the last. The separate test requiring the three initials in order failed.

We found these same three words **together** in [BH00027, ¶92, beginning at word 104](https://portlandiator.github.io/PI_browser/?id=BH00027&paragraph=92&lang=original), in the expression ونؤيّدهم على ما نحبّ ونرضى. We looked for this parallel **after** scoring. The ranking program had learned word pairs from a different group of records. It had no lookup table of complete phrases. The calculation shows how an ordinary expression can pass several tests at once.

### How much weight should it carry?

- **The source repeats a quotation.** The same initials won the vote in three records. [BB00014 ¶196](https://portlandiator.github.io/PI_browser/?id=BB00014&paragraph=196&lang=original), [BB00023 ¶59](https://portlandiator.github.io/PI_browser/?id=BB00023&paragraph=59&lang=original) and [BB00128 ¶14](https://portlandiator.github.io/PI_browser/?id=BB00128&paragraph=14&lang=original) share the same 22 normalized words around the name. The first explicitly introduces a tradition attributed to Imam Jaʿfar al-Ṣādiq. Compare [al-Kāfī, Book of Divine Unity, chapter on the origination of the names](https://thaqalayn.com/ar/chapter/1/3/15). Three inventory identifiers here supply one repeated sequence.
- **The fragment did not repeat as predicted.** It occurred in just one of 70 original pairs after السميع, and in none of the nine additional pairs at later occurrences of that name. The latter sample is small. The 33 comparable first-occurrence pairs in the training group also yielded none in an exploratory check.
- **Familiar phrases can occur in the comparisons too.** Across the first sample, 28 distinct near readings and 26 far readings passing the sum and distinctness rules appeared verbatim in other records. Adding the letters left one such reading near and none far. In the later sample, the letters left none near and two far, both in one comparison window. We never required a fragment to be a known sentence.

This was the only nearby selection in the first sample with two positive word-pair scores. We did not specify this particular name, record or wording in advance. It would be misleading to calculate its odds as though we had.

## How the comparison worked

We extracted [73 labels](../name-fragments/README.md) from a repeated heading in the Book of Names. In the Báb’s other inventory records we took the initials of the next three words after the same label, skipping standalone و and removing one leading article for initials only. The most widely attested eligible triple won, with a fixed rule for ties. Of 54 labels with a clue, just 19 had support from multiple records. Only 31 of the 54 combinations are possible with 8–12 distinct letters drawn from the basic 28. The search retained the original spelling variants allowed by the project.

In Bahá’u’lláh’s records we took the next 95 words after the name, then the following 95 as a comparison. The words had to occur in order, with at least one intervening word at each step, contain 8–12 letters without repeats and total the value of the name. We asked whether all three specified letters appeared anywhere. Separately, we required that both neighboring pairs in the extracted fragment occur more often than expected in the training data. This is a measure of familiarity. It cannot establish grammar, meaning or intent.

| Sample and requirement | Pairs | Near | Far | One-sided p |
| --- | ---: | ---: | ---: | ---: |
| First occurrence, total and distinctness | 3,222 | 706 | 698 | Descriptive |
| Also all three letters | 3,222 | 29 | 34 | .7844 |
| Also both pairs favored | 3,222 | 1 | 1 | .7500 |
| Later occurrence, total and distinctness | 1,180 | 169 | 158 | Descriptive |
| Also all three letters | 1,180 | 26 | 19 | .1943 |
| Also both pairs favored | 1,180 | 0 | 2 | 1.0000 |

Each cell counts windows with a match, regardless of how many ways the words could be chosen. No selection matched both the number and the three required initials in the specified order under the strict rules. The later test excluded the original search spans, including those of other names. The two samples can still share authorship, documents and ordinary expressions. See [paired counts](pairs.csv), [later counts](later.csv) and [statistical details](reproduce.md).

## Three specific textual links

**The nineteen temples.** The Báb’s [last entry](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1527&lang=original) supplies المستغيث, worth 2,041. [Bahá’u’lláh’s explanation](../constraints/commentary.md) follows حق, طرز and شيدود in the same column. We used **ح ط ش** to search [a separate tablet, ¶88](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668664/1#463278222). One selection totaled 2,041. Forty-three selections contained the letters. None did both. Including هو gives 2,052, again with no strict joint match. The tablet cautions against reading alchemy and *jafr* into the Book of the Temple. The three-word test is our conjecture.

**The circle and the opening formula.** [Six names](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=25&lang=original) connected to the *basmala* total 800. The [first three names in another passage](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=67&lang=original) give **ب س م** after removing the articles. These letters repeat the opening itself. We excluded the formula. Only six eligible pairs remained. There were zero near and one far match, with no positive pair matches on either side. Both p values were 1. This sample tells us very little.

**The fourteen disconnected letters.** The [worked example](../word-steps/sources.md) gives 693. The first three terms of [an ordered list](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=255&lang=original) supply **م ا ق**. That same passage already contains the familiar mnemonic, so it cannot serve as a blind answer. Across 79 fixed blocks in [Bahá’u’lláh’s commentary](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=1&lang=original), 8,535 ways of choosing four separated words used 14 distinct standard letters. None totaled 693. There was no candidate on which the additional letters could discriminate.

## Can the method detect anything when a fragment really is present?

A separate agent made pairs of 95-word copies. In one copy, it replaced three separated words with an authentic three-word fragment **chosen to fit both clues**. The scorer ranked each copy separately, without comparing changed positions. We [saved the decisions](https://github.com/empyrien/wordofgod/commit/70c792131f4dd04ad01cbf4d6579aa8ba12cfe34) before opening the answers.

| In 37 deliberately favorable trials | Total and distinctness | Also the three letters |
| --- | ---: | ---: |
| Chose the altered copy | 35 | 37 |
| Recovered the first word | 30 | 35 |
| Recovered all three words in order | 28 | 33 |
| Located all three exact positions | 7 | 9 |
| Found any candidate in the untouched copy | 24 | 6 |

Repeated words make very different position choices sound identical. The method recovered the words much more often than it recovered the route.

We then [replayed 120 earlier cases](recheck.md) that fit a name value without requiring a clue from another passage. The total and distinctness alone recovered **94**. Three letters sampled from the answer recovered **106**. With the fixed initials from the Báb’s other texts, **83** cases had a clue, **seven** answers contained it and **six** were recovered. These artificial insertions had no intended historical link to the second source. The replay measures the cost of imposing an unrelated clue.

The next useful evidence would be a passage that specifies how to select a second source or where to start reading. The numerical fit, a familiar phrase and multiple copies of the same quotation are insufficient to establish that relationship.
