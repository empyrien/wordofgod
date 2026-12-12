# Which answer about assistance was copied?

There is a useful warning inside Bahá’u’lláh’s [Tablet to the Shah](https://www.bahai.org/r/702595068). After His arrival in Edirne, people asked what was meant by assisting the Cause. He says He sent **several answers**. He introduces one of them and marks its end. Another [answer quoted in the Tablet to Sarráj](https://www.bahai.org/r/549517797) promises to give the copy verbatim. The forms of the answer are close enough to align over many sentences, yet one contains an extended passage absent at the corresponding place in the other.

A [short text catalogued as BH01931](https://portlandiator.github.io/PI_browser/?id=BH01931&lang=original) opens with its own invocation and the same question. Which of the two long texts supplies its words? This was the one additional candidate returned by the [search of thirteen royal addresses](controls.md). The question here is about **recovering wording between known anchors**. The search had already used the lengths of the gaps and the pattern of matches. It could select passages with a common source. It could not serve as an independent test of hidden language.

## Before reading the interval

Eighteen matches began in the same places in the Shah tablet in both comparisons. The [plan](persian-plan.md) used the first 24 letters of each as boundaries. I saved [hashes of both forecasts](sealed.json) for all seventeen intervals before scoring the words in BH01931. The largest contrast in length was already known. Between anchors 13 and 14 the Shah has 89 letters, Sarráj 262 and BH01931 261. The prediction was the entire Sarráj wording. A second prediction used only the longest uninterrupted insertion relative to the Shah.

| Source of forecast | Whole intervals correct | Letters aligned within the 1,091 target letters | Long interval alone | Longest exact piece there |
|---|---:|---:|---:|---:|
| Shah ¶¶26–30 | 0 of 17 | 691 | 74 of 261 | 19 |
| Sarráj ¶¶190–196 | 10 of 17 | 1,086 | 260 of 261 | 133 |

Both exact tests of the long passage **failed**. In ¶5 the target reads بوده where Sarráj has بود and بکلمه where Sarráj has بکلمه‌ئی. The net difference of one letter concealed three character edits. The 74-letter prediction also crosses those edits. The [alignment scores](checked.json) exclude the 18 anchors and use Python’s greedy matching blocks. They are descriptive counts, with no independent probability attached.

## What the longer passage says

At [§214 of the Shah tablet](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/summons-lord-hosts/8) the contrast is direct. The friends have no eye to the earth and its passing wealth. God has always looked to the hearts of His servants. In the longer answer, the corresponding passage describes how a single word would have sufficed to take possession of the world. Sovereignty is granted to kings, wisdom to those with discernment and knowledge to those who know. Love of the servants’ hearts is reserved for God. The phrase **سلطنت بسلاطین عنایت فرموده** and the following pairing each occur in only Sarráj and BH01931 under the [continuous-letter comparison](clauses.json).

These three records are not interchangeable. The shorter standalone record begins with “all the Tablets” in ¶2 where Sarráj has “the exalted Tablets.” Near the end, the compact royal answer and the longer Sarráj answer both say that God has no need of anyone. One copy of BH01931 omits even that shared thought.

## What the copies preserve

Consult the [image index](witnesses.csv) for direct sources. Image numbers count from one, separately from the written pagination.

| Source | Where to look | Reading |
|---|---|---|
| [INBA 15](https://afnanlibrary.org/d/inba_v015/?page=100) | 100 left to 101 right, pp. 197–198 | Own invocation. Longer passage, including بوده and بکلمه. Closes on p. 198. |
| [INBA 26](https://afnanlibrary.org/d/inba_v026/?page=98) | 98 left to 99 left, pp. 197–199 | Same extended passage and variants. The end falls on p. 199. The shared pagination makes independence doubtful. |
| [INBA 38](https://afnanlibrary.org/d/inba_v038/?page=102) | 102 bottom to 104, pp. 100–102 | Invocation begins within the column. Longer passage, with بود and بکلمه. A shorter ending follows. |
| [Sarráj in INBA 35](https://afnanlibrary.org/d/inba_v035/?page=127) | 127, pp. 247–248, then 128 right | A copy is introduced toward the foot of p. 247. The passage about sovereignty and the sentence on divine independence are both visible on p. 248. Some letters at the left edge are faint. |
| [Shah in INBA 34](https://afnanlibrary.org/d/inba_v034/?page=29) | Images 29–30, pp. 53–55 | Introduction and short transition, followed by the sentence on divine independence. |
| [Shah in Princeton 11](https://catalog.princeton.edu/catalog/99131595488606421) | 9 left to 11 right | The question begins on 9 left. Read across the turn from 10 left to 11 right for the short transition. |
| [Earlier recension of the Shah tablet](https://bahai-library.com/bahailib/565.pdf#page=74) | 1996 reprint, p. 69, lower half | The same short transition, as [predicted](edition-plan.md). |

The clearest difference is on [INBA 38, p. 102](https://afnanlibrary.org/d/inba_v038/?page=104). From وارد گردند and والّا the copy proceeds directly to کل از امکنه ترابیه. The corresponding text in 15 and 26 continues with the clause about the Ancient Sovereign being self-sufficient, then explains that neither love nor injury affects Him before returning to those earthly places. An independent reader also identified the jump in 38 without a proposed transcription. There is no clear sign here explaining the omission. A shortened copy, accidental loss and differing exemplars all remain possible.

The forecast of a boundary near the end of the parallel succeeded. The forecast of an **explicit reference to Sarráj or extraction** in at least one of 15, 26 and 38 failed. Even an unusually close prediction leaves the direction open. A copy of a separate answer could have supplied both texts. The multiple answers mentioned in the Shah tablet make it especially unsafe to turn any one of the forms into a unique original.

The inventory already identifies printed appearances and translations of excerpts, including [Star of the West, volume 2, issue 5](https://bahai.works/Star_of_the_West/Volume_2/Issue_5). Searches for the two addresses, assistance and the sovereignty phrase lead to the Persian witnesses and their reproductions. No priority claim is warranted. To resolve the relationship, seek an independently dated answer with its recipient, or a covering letter identifying precisely which answer accompanied it.
