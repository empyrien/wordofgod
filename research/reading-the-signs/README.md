# Reading the seven signs

A Tayyibi Ismāʿīlī treatise explicitly reads the signs of the Greatest Name as **الله لا إله إلا هو**, “God, there is no deity but He.” It then compares the signs with the four-word testimony of divine unity, **لا إله إلا الله**, “There is no deity but God.” Earlier Ismāʿīlī sources explain how that testimony divides into seven written pieces. The search found no instruction in the surveyed writings of the Báb or Bahá’u’lláh that reads the figure as the five-word phrase. [Study plan](plan.md) · [Treatise, pp. 184–185](https://ablibrary.net/book_content/b/9158/184?lang=en) · [Corpus counts](counts.md)

## Seven pieces in four words

Follow the Arabic in reading order and split at each space or where the letters stop joining. Alif can receive a join from the previous letter and leaves a break before the next one. In the sequence below, the two written lām-alif ligatures each join lām to alif. Counting the underlying letters individually gives twelve letters, made from five alifs, five lāms and two hās. [Orthographic counts](orthography.csv)

| Word | Written pieces in reading order | Base letters |
| --- | --- | ---: |
| لا | **لا** | 2 |
| إله | **ا** then **له** | 3 |
| إلا | **ا** then **لا** | 3 |
| الله | **ا** then **لله** | 4 |

The negation occupies the first two words and three pieces. The affirmation occupies the last two words and four pieces. Nāṣir Khusraw names all seven pieces in *Wajh-i Dīn*, discourse 11. He groups them by size as three single alifs, the three pairs **لا، له، لا**, and **لله**. He also gives the three-plus-four division between negation and affirmation. Al-Muʾayyad al-Shīrāzī gives the count by word as one, two, two, and two. These sources support the division independently of the drawing. [Nāṣir Khusraw, discourse 11](https://ganjoor.net/naserkhosro/vajh-e-din/sh11) · [Al-Muʾayyad, *al-Majālis al-muʾayyadiyya*, vol. 5](https://usul.ai/sq/t/majalis-5) · [Arabic dissertation citing al-Muʾayyad, PDF pp. 142–143](https://bibliography.mk.iq/files/bbef253331f38bf3.pdf#page=142)

The five-word phrase uses the same joining rule and has eight pieces and fourteen base letters. Since each expression has two lām-alifs, counting each ligature as a single unit instead gives ten and twelve units, respectively. Three distinct base letters, four words, seven written pieces, and twelve base letters can all describe the four-word testimony at the same time. Even keeping the base letters, word lengths, and positions of the joining breaks leaves 126 arrangements for the four-word text and 3,360 for the five-word text, including nonwords. Recovering the words requires more information than the totals supply. [Orthographic counts](orthography.csv) · [Word permutations](word-orders.csv)

## How the treatise reads the figure

The *Risālat al-ism al-aʿẓam* introduces the figure through a poem. It groups the signs into the following five words. The first group shows why a stroke-by-stroke reading would fail. The opening seal stands for hā, the final letter of **الله**, while the three uprights supply the alif and two lāms. The text gives the result of the grouping and leaves some assignments within the groups implicit. [Poem, p. 183](https://ablibrary.net/book_content/b/9158/183?lang=en) · [Reading in words, p. 184](https://ablibrary.net/book_content/b/9158/184?lang=en)

| Signs in the treatise | Word |
| --- | --- |
| Opening seal and three uprights | الله |
| Blind mīm | لا |
| Ladder and two of the four finger-like strokes | إله |
| The other two strokes, assigned to alif and to a joined lām-alif | إلا |
| Hā and inverted wāw | هو |

Reversing the groups would start with **هو**. Reversing the letters of that last word gives **وه**. The five-word reading explains neither an additional terminal seal nor a mechanically reversed drawing. Some copies of the Báb’s figure do show a seal at both ends, and Siyyid Káẓim explains a returning seal in his own reading. The horizontal stroke over the three uprights has a separate meaning in the Tayyibi treatise and is excluded from its twelve-sign count. [Four copies and Siyyid Káẓim’s reading](../seven-signs/README.md) · [Treatise, pp. 185–186](https://ablibrary.net/book_content/b/9158/185?lang=en)

Page 185 compares the figure’s three actual letter shapes, four kinds of drawn form, seven groups, and twelve counted marks with the corresponding counts of the four-word testimony. It lists the seven groups of signs and gives the count of seven for the testimony. Nāṣir Khusraw and al-Muʾayyad supply the details of that written division. The treatise begins by invoking al-Ṭayyib as the Imam of its time. Its interpretation is evidence of an earlier way of reading the signs. The resemblance alone leaves the source of later readings open. [Treatise, pp. 183–185](https://ablibrary.net/book_content/b/9158/183?lang=en)

## What the later corpus shows

The screen first looked for graphics vocabulary such as a blind mīm, ladder, grouped uprights, split hā, or inverted wāw, then checked the two phrases nearby. All eight pairs of distinct cues occur in the known poem in Siyyid Káẓim’s SK062. Neither phrase comes within 300 tokens of such a pair. In the representative Báb and Bahá’u’lláh panels the four-word phrase appears 422 and 22 times, and the five-word phrase appears 259 and 128 times. The 278 additional records add eight four-word and four five-word occurrences, with no screened graphic cue within 300 tokens of any of them. [Survey totals](survey.csv) · [SK062](https://oceanoflights.org/sayyid-kazim-rashti-062-ar/) · [Additional-record method](../all-records/plan.md)

The sole 100-token proximity links a quotation from Qur’án 2:255 in BB00032 with instructions to draw the form of the Greatest Name. The verse and the figure go in different circles in that design. In the four copies of BB00105 ¶13, the figure survives even though the digital transcription drops it. The prose identifies the drawn hā with the Greatest Name and speaks of three scriptures without assigning the five words. The Báb explicitly gives twelve letters and three roots elsewhere. That verifies one count, while the typography and keywords can recover only the graphic language that survives in a searchable form. [BB00032 ¶¶66–68](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=66&lang=original) · [BB00105 manuscript comparison](../seven-signs/README.md) · [BB00344 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00344&paragraph=3&lang=original) · [Diagnostics and other controls](counts.md#what-the-controls-say)

## Reproduce the tables

The survey uses the [pinned Partial Inventory](../partial-inventory/snapshot.json) and [299 earlier DOCX editions](../points-and-direction/school-sources.json). See the [methods and table descriptions](counts.md#reproduction) for token limits, normalization, and coverage. Running the verifier regenerated and matched all six tables byte for byte.

```sh
python3 -B verify.py /path/to/PI_browser/data/collection /path/to/school/docx
```
