# Other sources for the numbers

The [earlier search](provenance-plan.md) saved the locations and the next six values of each match. It did not read out all the different continuations. Here is how the follow-up finds them. The selected wording was already known.

## What qualifies as a match?

Count the six cumulative word positions from the beginning of the Moses paragraph in Bahá’u’lláh’s [Súriy-i-Nuṣḥ](https://www.bahai.org/r/765819249). Subtract successive positions, beginning from zero.

| Word to keep | 30 | 60 | 65 | 66 | 96 | 97 |
|---|---:|---:|---:|---:|---:|---:|
| Distance from previous position | 30 | 30 | 5 | 1 | 30 | 1 |
| One way to spell the distances | ل | ل | ه | ا | ل | ا |

A jump of one means the very next word. A jump of 30 means passing over 29. Save the words in order and keep adding **the same source’s** next values. The English sense has no part in the choice of positions.

We used [the pinned inventory](prepared.json), including parallel versions. There are 12,311 other BB and BH records, 12,309 with paragraph rows, 6,148,723 word tokens and 23,155,748 normalized letters. A record boundary is final. A paragraph boundary inside the supplying text is allowed in the main run and checked separately. We count the source once per occurrence for the inventory and once per distinct series of jumps for the reading test. The Báb and Bahá’u’lláh can supply the same sequence. The published text and the inventory give two ways to check the destination.

### If a whole word supplies each number

| Convention | 30 | 30 30 | 30 30 5 | 30 30 5 1 | 30 30 5 1 30 | All six |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary full values | 7,029 | 24 | 1 | 1 | 1 | 1 |
| Full, requiring multiple letters in every word | 6,980 | 23 | 0 | 0 | 0 | 0 |
| Sum of the reduced letter values | 27,073 | 135 | 1 | 0 | 0 | 0 |
| Reduce the entire word to 1–9 | 0 | 0 | 0 | 0 | 0 | 0 |

The single match is the inscription in [BB00381 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00381&paragraph=8&lang=original) written one letter at a time. It supplied the original observation. A whole-word value of one already forces a single letter under the first two conventions, since all known letter values are positive. The two occurrences of one limit what is possible even in a larger archive.

The second count gets as far as الصعود بالوصول الى in [BB00403 ¶6](https://portlandiator.github.io/PI_browser/?id=BB00403&paragraph=6&lang=original), words 18–20. The next word الارض gives **15**. We did not discard its first digit or alter the count. [All thresholds](after/words.csv) · [Three conventions](after_words.py) · [Earlier use of shorter counts](wide.md)

### If a single written letter supplies each number

The usual spelling after normalization is للهالا, seen **3,568** times. Three more use ة in the place worth five. Of the 3,571 starts, 3,205 occur at the first lām of the standalone word الله. Omitting spaces allows the match to run on into the next word. For example, the text can begin بسم الله الاقدس or بسم الله الامنع. The six values agree even though the following letters differ.

| Source | Matches | Records | Text families | Starts inside the standalone word Allāh |
|---|---:|---:|---:|---:|
| Báb | 1,656 | 298 | 287 | 1,335 |
| Bahá’u’lláh, other records | 1,915 | 1,446 | 1,426 | 1,870 |
| Both together | 3,571 | 1,744 | 1,712 | 3,205 |

One family has records in both groups. All 28 ordinary letter values occur as the **very next** instruction in the Báb alone. That one instruction leaves every letter value available. Only 248 different two-step continuations occur in the combined material. The next letters narrow the reading rapidly. [Counts at each length](after-forms/prefixes.csv) · [First step](after-forms/first.csv)

### How far does the same source go?

| Target limit | Occurrences giving six further steps | Distinct next six | Occurrences giving twelve further steps | Distinct next twelve |
|---|---:|---:|---:|---:|
| Inventory ¶16, 318 words | 1,614 | 482 | 238 | 198 |
| Published paragraph, 802 words | 2,953 | 978 | 2,006 | 1,260 |
| Published Tablet from there, 5,779 words | 3,570 | 1,285 | 3,563 | 2,420 |

The rows are cumulative. The columns for distinct paths can increase because several sources agree for six more steps and then diverge. At the published paragraph boundary, 72 distinct longer paths share the continuation already examined in [the first study](moses.md). Of the 1,285 six-step paths, 698 have a BB source and 627 have a BH source. Forty occur in both. The 301 occurrences of the familiar next six yield a single set of positions. **1,284 other complete continuations** remain. Only the last three letters نور are available in [BH11555 ¶1](https://portlandiator.github.io/PI_browser/?id=BH11555&paragraph=1&lang=original).

Requiring the whole supplying sequence within one source paragraph leaves 467 distinct six-step continuations that fit the short target and 943 that fit the published paragraph. Requiring the same of all eighteen instructions leaves 98 and 792 respectively. The complete Tablet has 1,237 and 1,664. [All boundaries](after-forms/boundaries.csv) · [Counts by author](after/counts.csv) · [All source coordinates](after/sites.csv.gz)

The two matches inside the target itself, BH00031 ¶40 word 123 and ¶51 word 82, are separate checks. The first also occurs elsewhere through twelve more jumps. The second adds a route the other works do not supply. See [their exact values](after-forms/special.csv).

## Let the source supply a stopping place

The [original inscription](../alignments/circles.md) has nineteen letters in the first band. Beginning at letter five leaves fifteen available. The first six end at letter ten. That suggests checking **all nine remaining letters**, without looking to the destination for a good place to stop.

We required four words beginning بسم الله with both following words starting in ال, together exactly nineteen normalized letters, and the six exact values in places five through ten. A separate rendering of the inscription in one-letter units is a reference. In 1,204 normal four-word occurrences, 1,167 begin their paragraph. There are 233 different formulas and 233 different sets of nine steps after the first six. The Báb supplies 190 and Bahá’u’lláh supplies 55, with twelve common to both. Only one of the 233 never occurs at the beginning of a paragraph.

In 1,203 of these occurrences the word lengths are 3, 4, 6 and 6. The exception is [BB00443 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00443&paragraph=3&lang=original), with 3, 4, 5 and 7. There are 180 different formulas with the same final word twice. The Báb's *Book of Names* supplies 157 of these. An occurrence count can be dominated by the formulas of one work.

For example, the 225 occurrences of بسم الله الامنع الاقدس supply one path. The extra nine steps are 40 50 70 1 30 1 100 4 60, yielding 137 187 257 258 288 289 389 393 453. Each of the first six fits even the short paragraph. The last three require the longer division. The wording in the nineteen-letter line stops naturally at this point. There is no identified instruction in that line directing us to take the steps in another work.

[All 1,204 sites](after-forms/formulas.csv) · [The 233 paths](after-forms/paths.csv) · [Independent raw count](after/archived.json) · [Inspection commands](after-reproduce.md)
