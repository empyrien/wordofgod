# What the alphabet search could detect

[First plan](https://github.com/empyrien/wordofgod/blob/03e7c1ec581731cc7b9fd6114e2325308ad64ebb/research/thirty-names/plan.md) · [Second plan](https://github.com/empyrien/wordofgod/blob/915f0fd4140593731d3eeeb7c6d16acf1356b665/research/thirty-names/beyond-paragraphs.md) · [Result](README.md) · [Source comparisons](alphabets.md)

## The initial search

Keep each paragraph intact. After **يا** take the next written word. After **باسمك يا** take the next word, and for the broader **باسمك** skip an optional يا. Attached و or ف on the marker is permitted. The last marker without a response supplies no word. A fourth comparison takes the immediate next word after each occurrence of any same token of length at least two. It includes يا again. Punctuation and marks are removed, alif and yāʾ variants are normalized, and numbers retained. These are literal markers. For instance an unseparated particle and its following name could escape this search. A match to the string يا also needs reading in context to establish that it is an address.

Keep **all** responses in order. Scan every contiguous length 28 or 30 in such a list. Record exact and near matches, up to three initial differences. Also record locally maximal exact runs of eight or more within the pattern, at any offset, forward or backward. Test as written and after mechanically removing an initial ال if a letter remains. This mechanical control even cuts الله to له. It is a deliberately crude sensitivity test. Lām-alif requires **both letters**, and ordinary lām needs only the first. In the extended abjad comparison the two added positions are before yāʾ in that order, between ṭāʾ and yāʾ. This is an artificial control. [Orders](orders.json) · [Code](initials.py) · [Denominators](totals.csv)

The inventory words at [BB00038 ¶77](source.json) follow the marker exactly every four tokens, from 7 to 123. Written initials give **29 of 30**. The single change predicted before checking the manuscript gives all thirty if the rest of the inventory is retained. A second reader differed on the shape in position 28, which would give one remaining mismatch. The root sh-k-r is shared by both readings at 13. Roots were not needed to rescue this particular match. The manuscript is a check on a specific earlier prediction, not a second independent composition. A post hoc probability treating these thirty characters as uniformly random letters would have no sensible interpretation.

## What else did the detector find?

[All 19 whole-pattern rows](full.csv) represent **four places**. The marker choices, lengths and article policies overlap. Sixteen rows refer to the same sixth prayer. The remaining three come from explicit discussions of letters.

* **SA058 ¶55** yields the entire abjad sequence on taking the letter after each مرتبة and stripping the article. It is a positive control on the implementation.
* **SK005 ¶314** gives الحاء at 24 instead of الخاء. **SK082 ¶140** gives الباطن at 18 where الصاد is expected. The text has the editorial marker خل and the reading الصاد right there. Both are near matches. Entries in an edited list can be hidden by variants.
* [71 maximal runs](runs.csv) belong to 15 paragraphs. The other two in the Báb's panel, BB00005 ¶1422 and BB00029 ¶69, give respectively ten and sixteen **letter names** in abjad order. No other paragraph under a specified vocative marker produced eight consecutive initials. Bahá’u’lláh's panel includes 18 paragraphs with eight calls using يا and three using the wider باسمك rule. None has 28 using any of these address rules. The general predecessor rule has just one paragraph with enough repetitions. No match there either.

The [size and terminology check](letters.csv) gives locations within 15 tokens of counts, letter words, lām-alif or hamza. This is a retrieval aid. It includes false matches such as Persian کسی, and attached strings can escape recognition. [The earlier survey](../order-clues/two-alphabets.json) handles other inflections and identifies additional passages. [Manuscript comparison](alphabets.md)

## Beyond paragraph breaks

We then [reran](across.py) all three address rules over the whole of each work. The 29-letter and hāʾ-before-wāw variants were added at this stage. The units are digital records, with one selected inventory representative per family in the two Authors. They can be fragments. The columns give distinct records with at least the indicated number of calls, then **overlapping** 30-call windows, before applying any orders.

| Panel | ≥8 يا | ≥28 يا | ≥30 يا | Windows of 30 |
|---|---:|---:|---:|---:|
| Báb | 131 | 40 | 35 | 4,062 |
| Bahá’u’lláh | 884 | 135 | 122 | 2,893 |
| ‘Abdu’l-Bahá | 53 | 5 | 4 | 74 |
| Shaykh Aḥmad | 26 | 13 | 13 | 1,319 |
| Siyyid Káẓim | 69 | 31 | 28 | 2,448 |

[All counts](across-counts.csv) · [Results](across.csv) · [Longest exact runs in lists with at least eight calls](longest.csv)

Only the sixth prayer gave runs or a full near match. In Bahá’u’lláh's works the broad باسمك rule gives six eligible lists of at least eight and none of length 28. The specific باسمك يا occurs at most once per work. The forecast of the exact two choices in a **second complete alphabetic invocation** is consequently untested. The [ordered-pair check](pairs.csv) still has an answer. In the two Authors’ records, **بر** and **رب** in that order after يا occur in the same record twice, once in each Author. The separation is eight calls in the sixth prayer, one in [the Tablet to the Christians](../land-and-lord/plan.md). In that Tablet the first word addresses a geographical area. Other possible choices are numerous. [All bāʾ and rāʾ responses, within paragraphs](alternatives.csv) · [Across the two Authors’ records](across-choices.csv).

## Earlier examples

[Manual examples](glosses.csv) give the characteristic terms assigned to each **ordinary** letter in [SK082](https://oceanoflights.org/sayyid-kazim-rashti-082-ar/) and [SK125](https://oceanoflights.org/sayyid-kazim-rashti-125-ar/). These are selected headwords stripped of connective prefixes and articles, not an automatic root analysis or a count of proper names. At alif in SK082 we retained the cited letters الم. At lām the term introduces the formula لا إله إلا الله. For instance الفاء in SK082 introduces الفرد والفتاح والفاتح. The noun فرد occurs at slot 20. Similarity is expected because both texts are concerned with divine attributes in alphabetical groupings.

Using PI's 28 ordinary slots (1–27 and 30), **14** have an exact term in SK082 and **10** in SK125. The union has **18**. Changing only the forecast name adds one to the union. Retaining other possible readings of the page gives 17 or 18. Exact choices and exclusions are available in [the comparison table](gloss-matches.csv) and [by position](comparisons.json). Other titles and synonyms would also fit these initials. The examples were selected after the initial search. No statistical or historical claim rests on this overlap.
