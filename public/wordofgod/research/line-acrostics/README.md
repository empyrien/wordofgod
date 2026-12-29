# Do the edges of the written page spell anything?

The [acrostic study](../acrostics/README.md) read the first and last letters of words and paragraphs, and the [verse study](../verse-acrostics/README.md) those of the verses of one book. Both left out the lines of a manuscript page, because the typed texts of the collection do not mark them. But the Afnan Library’s typed transcriptions of whole manuscript volumes do: they start a new line where the scribe does. This study reads the letters at the right and left edge of the page downward in eleven volumes, 61,087 lines on 3,379 pages. Ten volumes have texts of the Báb and one, INBA 49, texts of Bahá’u’lláh.

**Result: no hidden text was found in the line or page edges of these eleven volumes.**

- **Lines and pages.** None of the 44 streams passes. The lowest p is .007, adjusted .31. Four of the 44 have p ≤ .05, where chance gives about two, and two of the 44 control streams do.
- **Reach.** If the typed letters were all right, a phrase of 25 letters down the edge of the lines would be found 88 times in 100. With one letter in twenty wrong it is 65 in 100. A phrase of 12 letters would usually be missed.
- **The typed lines are good enough to use.** Two blind readers confirm 93% of the edge letters on eight pages of INBA 3 and 29. This makes the typed volumes usable for other questions about the layout of the page.

## Why lines are a weak place to hide a text

A scribe breaks a line where the page ends, so every copy has other lines. A text in the line edges could survive only if each later scribe kept the lines of the original. None of these eleven copies is claimed here to be in an author’s hand. The typed file of INBA 91 says that it is in the hand of Mullá Ḥusayn, which was not checked. The result is about these copies, and an author’s own sheet could still be tested in the same way.

## What was fixed in advance

The [protocol](protocol.md) and the [script](run.py) were written and their hashes [recorded](frozen.sha256) before any edge letter was scored. I had seen the line counts, the opening of each file, and the edges of three pages.

- **Four families.** LF and LL, the first and last letter of each line. PF and PL, the first and last letter of each page. The controls are the letters next to them. Each stream is read forward and backward, plain and under the acrostic study’s two keys, the abjad reversed and the Báb’s word قيوم.
- **The score.** The acrostic study’s best stretch. Its background model is made from the same volume with its lines broken at other places.
- **Two comparisons.** In the first the words keep their order and the lines are *broken elsewhere*. This keeps every repeated formula and asks only whether the scribe’s own breaks matter. In the second the same edge letters stand in *another order*, within each page for lines and within the volume for pages. The larger p counts, and Holm’s correction runs over all 44 streams.

## Do the typed lines follow the manuscript?

**Photographs at hand.** Four pages each of INBA 3 and INBA 29 were drawn at random. Two model readers wrote down the first and last word of each written line. They were not shown the typed text or told the purpose ([instructions](reader-instructions.md), [reader 1](reader-1.csv), [reader 2](reader-2.csv)).

| Volume | Typed lines | Written lines | First letter confirmed by both | Last letter confirmed by both |
| --- | ---: | ---: | ---: | ---: |
| INBA 3, pp. 67, 175, 186, 215 | 104 | 100 | 95 | 93 |
| INBA 29, pp. 99, 103, 388, 596 | 76 | 76 | 70 | 76 |

In INBA 3 most misses stand at the chapter headings. The scribe writes heading and invocation on one line, often with the end of the last verse squeezed in, and the typist gives them lines of their own ([`line-check.json`](line-check.json)).

**One page each in the library’s viewer.** For seven other volumes I compared one page with the photograph, knowing the typed text and not blind. This was added after the scoring.

| Page | Written lines | Typed line begins with the same word | Ends with the same word |
| --- | ---: | ---: | ---: |
| [INBA 49, p. 98](https://afnanlibrary.org/d/inba_v049/?page=100) | 14 | 14 | 13 |
| [INBA 53, p. 98](https://afnanlibrary.org/d/inba_v053/?page=100) | 22 | 21 | 22 |
| [INBA 67, p. 97](https://afnanlibrary.org/d/inba_v067/?page=100) | 16 | 15 | 15 |
| [INBA 69, p. 98](https://afnanlibrary.org/d/inba_v069/?page=100) | 16 | 15 | 15 |
| [INBA 82, p. 99](https://afnanlibrary.org/d/inba_v082/?page=100) | 13 | 12 | 13 |
| [INBA 86, p. 97](https://afnanlibrary.org/d/inba_v086/?page=100) | 14 | 14 | 13 |
| [INBA 91, p. 58](https://afnanlibrary.org/d/inba_v091/?page=60) | 12 | 11 | 11 |

INBA 1 and INBA 62 were not compared. INBA 62 has the least regular typed pages of all, so its lines are the least certain.

## How long a hidden phrase would have to be

Before the real streams were scored, pieces of running text were planted in streams from lines broken elsewhere, 400 times for each length ([`power.json`](power.json)). The middle row for each family was added afterwards ([`after.json`](after.json)), because the checks above suggest that about one edge letter in fifteen to twenty is wrong.

| Planted letters | 12 | 16 | 20 | 25 | 30 | 40 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First letters of lines | 14% | 44% | 74% | 88% | 95% | 98% |
| with one letter in twenty wrong | 10% | 22% | 47% | 65% | 77% | 88% |
| with one letter in ten wrong | 5% | 19% | 31% | 41% | 55% | 67% |
| First letters of pages | 38% | 73% | 90% | 95% | 99% | 99% |
| with one letter in twenty wrong | 28% | 55% | 71% | 84% | 92% | 95% |
| with one letter in ten wrong | 19% | 37% | 55% | 70% | 77% | 86% |

A page has 12 to 26 lines. So a message that fills one page of INBA 91 or 82 could be missed, and one that runs over two pages would probably be found.

## The streams

[`streams.csv`](streams.csv) has all 88 streams, real and control. These are the lowest of the real ones.

| Volume | Family | p, broken elsewhere | p, other order | Adjusted p | Best stretch |
| --- | --- | ---: | ---: | ---: | --- |
| INBA 69 | PF | .007 | .007 | .31 | «وعلممنيظ», pages 389 back to 382, abjad reversed |
| INBA 67 | LL | .006 | .025 | 1 | «زبكوم», five letters, قيوم key |
| INBA 82 | LF | .018 | .028 | 1 | «سايرون», six letters, قيوم key |
| INBA 82 | LL | .025 | .036 | 1 | «هنمن», four letters, قيوم key |

The stretches are four to eight letters long. «سايرون» is a word, and «وعلم من» can be read in the first one. Such bits are what a search through twelve readings of tens of thousands of letters turns up by chance, and the controls have them too, as «مناهلا» and «الهوا». By the protocol none was sent to blind readers.

## Limits

- **Eleven copies, two keys.** Other volumes, other copies and other keys were not tried.
- **Typed lines.** Where the typist joined or split lines, the stream has an extra or a missing letter there. Seven volumes rest on one page each, and two on the regular line counts only.
- **Short phrases.** A name or a single word down the edge of one page would not be seen.
- **Model readers.** The two readers and the investigator are the same model, Claude Opus 5.5. No person has checked the readings.

## What to check next

1. A sheet in an author’s own hand, with its lines read from the photograph. There the line break is the author’s, and even one page is worth reading.
2. The couplets of poems that are typed as one paragraph. This is the last unit named by the acrostic study that has not been read.

## Reproduce

Python 3.9 or later, no packages. `SOURCES` is a folder with the plain-text exports of the Afnan Library’s typed volumes, named as at the top of [`run.py`](run.py), with their SHA-256 in [`power.json`](power.json). `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 run.py SOURCES COLLECTION --power
python3 run.py SOURCES COLLECTION --score
python3 check_lines.py SOURCES
python3 after.py SOURCES COLLECTION
```

Random choices are seeded, so a run gives the same numbers.
