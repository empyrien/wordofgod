# A jump of 361 words lands on the word that gave the number

17 December 2026 · [Earlier title matches](bridge.md) · [Seven rules fixed before extraction](traverse-plan.md) · [Full tests and replay](traverse-evidence.md)

**One exact match is worth checking.** In a passage of the *Lawḥ-i-Aḥbáb*, the expression كلّشيء (“all things”) gives a step of 361. In another text attributed to Bahá’u’lláh, that step ends at the same expression. The surrounding words also match. **We have one example. The sequence of retrieved words does not sustain an intelligible passage.**

## Follow the count

We used two titles as addresses. In the [source, BH00130 ¶38](https://portlandiator.github.io/PI_browser/?id=BH00130&paragraph=38&lang=original) the phrase ends with العلّام. In the [destination, BH00125 ¶17](https://portlandiator.github.io/PI_browser/?id=BH00125&paragraph=17&lang=original) it ends with المنّان. Both have a written value of 172 under the project's convention. Both are preceded by ان ربك لهو العزيز. Ten locations fit the shorter frame. Only one matched the longest stretch of words immediately before it. This choice was made in the [previous study](bridge-ledger.json.gz), before these distances were considered.

Start counting after the final title in each work. In the source take one word at a time and add its abjad value. In the destination advance that many words from the last landing. There is no restart. The word after the title is one step away. All positions use the [pinned text and spelling rules](traverse-evidence.md).

| Step | Source word | Advance | Destination position | Word reached |
| ---: | --- | ---: | ---: | --- |
| 0 | العلّام | — | 1,401 | المنّان |
| 1 | لا | 31 | 1,432 | از |
| 2 | يعزب | 89 | 1,521 | الحصاة |
| 3 | عن | 120 | 1,641 | حقّ |
| 4 | علمه | 145 | 1,786 | ویشاهد |
| 5 | شيء | 311 | 2,097 | الأمر |
| 6 | عنده | 129 | 2,226 | الهی |
| 7 | علم | 140 | 2,366 | از |
| **8** | **كلّشيء** | **361** | **2,727** | **کلّشیء** |
| 9 | في | 90 | 2,817 | روشن |
| 10 | الكتاب | 454 | 3,271 | ذلک |
| 11 | قد | 104 | 3,375 | خلعتیکه |

The word's letters give 20 + 30 + 300 + 10 + 1 = **361**, or 19 squared. We counted hamza as one and ignored the doubling mark. The first seven jumps total 965. So the count from the title to the match is **1,326**, with 361 as the final jump.

~~~text
1,401  ───── first seven jumps, +965 ─────▶  2,366  ───── +361 ─────▶  2,727
title                                        previous landing         match
~~~

Look at the words **already on the page** around the match. Spelling is normalized here.

| Passage | Shared words in their ordinary order | Next word |
| --- | --- | --- |
| [Source, INBA 34, p. 80, left, line 11](https://www.datocms-assets.com/74307/1659036841-inba_v034.pdf#page=42) | عنده علم **كلشيء** في | الكتاب |
| [Destination, INBA 28, p. 460, right, line 1](https://www.datocms-assets.com/74307/1659043758-inba_v028.pdf#page=242) | عنده علم **كلشيء** في | كتاب |

The phrase means roughly “with Him is the knowledge of all things in …”. Only **one** word was recovered in common by the jumping rule. The next source word, في, advances the cursor another 90 words. It lands on روشن, well past the neighboring في. The full extracted sequence, preserved in the table, switches between Arabic and Persian. The two masked readings of the continuation gave different interpretations around the match.

## What makes the match fragile?

* **One opportunity.** Among 602 candidate source slots, this was the only one with كلشيء among the next 16 words. The four-word phrase occurs in 30 works. The choice to look for a word pointing to itself came after seeing the results, even though the jumps were fixed beforehand.
* **Word division matters.** [Ocean of Lights, *Lawḥ-i-Aḥbáb*](https://oceanoflights.org/bahaullah-st-022-ar/) prints كلّ شيء with a space. Counting the two words separately gives 50 and 311. Together they still reach the start of the expression when the same split is made in both records. The one-step return disappears. Counting standalone و separately moves the landing 119 words short of the expression. [Manuscript and spacing checks](traverse-evidence.md#what-the-witnesses-support)
* **The endpoint cannot establish order.** Any ordering of the first seven instructions lands in the same place before the eighth jump. The match could at most support a cumulative address. It gives no way to distinguish the 5,040 permutations of those seven words.
* **No independent repeat yet.** We relaxed the address to the final title alone and removed both records. Only four equal-value paths were long enough. None had the required word anywhere after the destination title. That leaves replication open. [All transfer cases](traverse-transfer.json)

## Did any of the seven rules recover a passage?

Across 619 distinct eight-word paths, none of the 29 planned statistical comparisons passed. Two AI readings per masked example agreed on at least six connected words in **0 of 28** selected extractions, **1 of 28** reordered controls and **20 of 28** intact excerpts. An additional search for a single exceptional passage covered all 516 complete paths. None of the 11 full readings chosen for closer inspection held together across the middle by the agreed criterion. The readers did recognize 8 of 11 intact examples.

One short Arabic fragment makes the difficulty concrete. The two first readers accepted مالك القدم الاعظم نطق من. Given the remaining words, both fresh readers extended it to العشي, roughly “the Most Great Sovereign of eternity spoke from the evening.” Both stopped there. [The original, BH03342 ¶5](https://portlandiator.github.io/PI_browser/?id=BH03342&paragraph=5&lang=original) supplies a natural origin for those pieces. In the original the word for evening belongs to a different expression about remembrance in the evening and morning. [The exact positions, other fragments and controls](traverse-evidence.md#what-the-readers-heard)

**The next useful check** would be an independent edition or diplomatic transcription of the entire stretch between the title and the destination word, with word divisions recorded before counting. The scans support the wording at the landmarks. The exact distance remains a result in one digital text. A prospective test would need another eligible source and destination before this could support a general reading method.
