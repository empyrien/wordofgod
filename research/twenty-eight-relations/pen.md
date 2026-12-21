# The difference between determining a letter and choosing a name

There is a long worked example of the process in ‘Abdu’l-Bahá’s commentary on [the opening of the Sura of the Pen](https://quran.com/68/1). It gives a way to check both the operation and our ability to detect it. **Vahid Rafati already explains the calculations** in [بدایع معانی و تفسیر, pp. 121–127](https://bahai-library.com/bahailib/258.pdf#page=124), published in 2012. The Arabic commentary follows in the same volume. This is a later commentary, not a proposed earlier source for the Writings of the Báb or Bahá’u’lláh.

[Initial prediction](pen-plan.md) · [Full calculations](pen-operations.csv) · [Letter families](pen.json) · [The names in order](pen-names.csv) · [Next-name test](pen-test.md) · [Earlier catalogues](catalogue.md)

## An inverse written out

Take ن from the beginning of the sūrah. At the end of [p. 142](https://bahai-library.com/bahailib/258.pdf#page=145) ‘Abdu’l-Bahá explains its inward reference to ه, the second letter of the Greatest Name. At the top of [p. 143](https://bahai-library.com/bahailib/258.pdf#page=146) He gives ن the value **50**, then brings it down to the units, obtaining ه. Compare the last two lines of [INBA 56, written p. 38](https://www.datocms-assets.com/74307/1659042375-inba_v056.pdf#page=41) and [the next page](https://www.datocms-assets.com/74307/1659042375-inba_v056.pdf#page=42). Next He considers the curved form of nūn around the point at its center. This explains an instance of **50 → 5**. Descent in [Siyyid Kāẓim’s example](second-rank.md) gives **5 → 50**. There is no contradiction when the destinations differ.

Our first search failed this positive control. Removing numerals turned the reference to hāʾ **before** the calculation into a false input, and counted this as ه → ه. [Restoring the figures](pen-figures.csv) finds **8** printed inputs before the 15 detected ranks, just above the [forecast threshold](pen-plan.md) of half. All eight produce the subsequent letter at the named destination. Seven inputs are single digits, and 50 is the eighth. First digit, summing the digits and repeated reduction therefore tie. Retaining the number unchanged or using the last digit fails at 50. This narrow test could not distinguish the rules for another input, say 14.

## How to get three initials out of six

The topic before nūn is the initial ب of the basmala. Observe the **kind of count**. In [Rafati’s explanation](https://bahai-library.com/bahailib/258.pdf#page=125), ب has the usual number 2, its visible sign counts as 1, and a count of 2 is also assigned to its *bayyina* (written ب and ا in this account). Alif has the value 1, with 3 in the count of ا ل ف. The hamza can be counted separately as 1. Apply the value called for in the formula. Do not add 30 and 80 for the lām and fāʾ in that last spelling.

| Same calculation | Place | Value | Initial | First name given |
|---|---|---:|---|---|
| 2 + 1 + 3 | Units | 6 | و | [الواحد, the One](https://bahai-library.com/bahailib/258.pdf#page=137) |
| 2 + 1 + 3 | Tens | 60 | س | [السميع, the All-Hearing](https://bahai-library.com/bahailib/258.pdf#page=138) |
| 2 + 1 + 3 in Rafati's commentary | Hundreds | 600 | خ | [الخالق, the Creator](https://bahai-library.com/bahailib/258.pdf#page=144) |

So a **six** can be a wāw, sīn or khāʾ. Even when a destination uniquely determines sīn, [four names](pen-names.csv) are then given with that initial. Across the whole example two groups have nine. A correct initial is a different achievement from recovering a word.

| First ingredient sum | Units | Tens | Hundreds | Thousands |
|---:|:---:|:---:|:---:|:---:|
| 1 | ا | — | ق | غ |
| 2 | ب | ك | ر | |
| 3 | ج | ل | ش | |
| 4 | د | م | — | |
| 5 | ه | — | — | |
| 6 | و | س | خ | |
| 7 | — | ع | ذ | |
| 8 | ح | ف | — | |
| 9 | ط | ص | ظ | |

Each filled cell is one distinct head letter in the numerical section. Blank cells are outside the normal set of 28 and dashes are possible letters absent as group heads. Alif in the name Allāh is also discussed separately before the numerical operations. We expected a set of 24 other letters derived from the four in بهاء. The **22** starts are instead derived in a discussion centered on ب and its spelling, including ب itself. Their order begins ر و ا ص س ب. Ordinary abjad, modern alphabetical order and first occurrence in Sura 68, with or without the basmala, all fail at the first place even after restricting to the 22 letters. The source does not display our table or give an instruction to traverse it.

## How strong is 22 out of 22?

It is a reconstruction of a **published reading**. The arithmetic in [pen.py](pen.py) is transcribed from an explanation with the answers known. All 22 yield the corresponding first letter. The inputs are recoverable from different levels of evidence.

* Thirteen groups have a written intermediate digit in the inventory, and all 13 agree with the reading. Seven of the 14 operations specifying a non-unit place have a digit. The other eight groups use units without an explicit move.
* At [¶53](https://bahai-library.com/bahailib/258.pdf#page=140) and [¶70](https://bahai-library.com/bahailib/258.pdf#page=142) the printed text puts **عدد ظاهر** in brackets. Without that qualification a default 2 for bāʾ instead of its outward 1 gives 8 instead of 7 in both. That predicts ف and ض, missing ع and ذ. In the first case 7 is also printed. Compare [INBA 56 p. 32, third line](https://www.datocms-assets.com/74307/1659042375-inba_v056.pdf#page=35) and [p. 34](https://www.datocms-assets.com/74307/1659042375-inba_v056.pdf#page=37). Those two words are not evident in those positions. Thus 20/22 is a sensitivity check on this **one** choice.
* For the third six in the example above, [¶95 of the inventory](https://portlandiator.github.io/PI_browser/?id=AB00015&paragraph=95&lang=original) includes وبيّنتها. The [printed Arabic on p. 141](https://bahai-library.com/bahailib/258.pdf#page=144) goes from bāʾ and alif to the digit 6 without that phrase. [Rafati’s own explanation on p. 127](https://bahai-library.com/bahailib/258.pdf#page=130) includes the extra three. The [handwritten wording on p. 36](https://www.datocms-assets.com/74307/1659042375-inba_v056.pdf#page=39) appears to include ظاهر and additional words after alif. The small numeral above the line is unclear. I would not use that page to prove a uniform equation across copies.
* Rafati totals 85 names and attributes. We count **86 distinct headwords** in ¶¶14–97 when الأول and الآخر count as two under one clause in ¶29, and الحبيب and الحق as two in ¶66. The latter pair are both visible on [p. 138](https://bahai-library.com/bahailib/258.pdf#page=141) and [INBA 56 p. 33](https://www.datocms-assets.com/74307/1659042375-inba_v056.pdf#page=36). In ¶83 the operative name is اللطيف. Combining First and Last as one entry gives 85. No claim as to which convention explains the editor’s count.

## How far this carries

We repeated the [locator with numerals](figures.py) on **all 28,096 PI paragraphs in BB and 78,884 in BH**, as well as this one work by ‘Abdu’l-Bahá. It requires a recognizable *place*, a number within 40 positions before it, and a named letter within 40 after it, all in one paragraph. Here every written number sequence counts as a token. The only BB figures candidate, BB00075 ¶13, has 5 long before a reference to an alif. There is none in BH. Of 24 BB and two BH number-word candidates the sole apparent success, [BB00175 ¶15](https://portlandiator.github.io/PI_browser/?id=BB00175&paragraph=15&lang=original), instructs the reader to leave the tens. The subsequent عين is an eye in an expression about what no eye sees. The hāʾ/nūn pair search found **no neighboring place marker** within 12 of the span of an alternating 5/50 pair in either author. A lone hāʾ or a case of an alif being reiterated does not give the inverse. The [separate letter-to-number case in Bahá’u’lláh](second-rank.md) remains valid. The search for a preceding numeral and following letter does not capture it.

[All attempts](figures-at-place.csv) · [5/50](figures-pairs.csv.gz) · [Wider paragraphs](figures-sections.csv) · [Counting vocabulary](figures-units.csv.gz) · [Totals](figures.json). These lexical screens do not settle every use of *bayyina*, which can also mean proof. No rule was found for adding a qualification where none is specified.
