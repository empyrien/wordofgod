# Protocol: do the first or last letters of manuscript lines spell anything?

Written on 14 December 2026, before any stream of line or page letters was taken out or scored. Seen beforehand: the [acrostic study](../acrostics/README.md) and the [verse study](../verse-acrostics/README.md) with their code; the number of typed lines on each page of twelve typed volumes; the opening lines of each file; and, to see whether typed lines follow the manuscript, the first two and last two words of each line on INBA 3 p. 100 and INBA 29 pp. 206–207, with photographs of INBA 3 p. 100 and INBA 29 p. 206.

## Question

The acrostic study named the lines of a manuscript page as a unit it could not see, because the typed texts of the collection do not mark them. The Afnan Library's typed transcriptions of whole manuscript volumes do: they give the page number and break the line where the scribe does. So the letters at the right and left edge of the written page can be read downward. This study asks whether they spell anything, in each of these volumes. A null result is expected, and is useful only with a measured power.

A scribe's lines differ from copy to copy. A message in them could come only from an author's own layout kept by later scribes, or from a scribe. The test is therefore about these volumes and not about the works as such.

## Material

The typed files of INBA 1 (the Persian part of the Book of Five Modes), 3, 29, 49, 53, 62, 67, 69, 82, 86 and 91. INBA 49 has texts of Bahá'u'lláh, the others of the Báb. INBA 36 and 37 are left out, since their typed files do not keep lines. A volume was admitted if at least 60% of its typed pages have the commonest number of lines, or one more or less.

Everything before the mark of the first numbered page is left out, as are page marks, empty lines and lines without an Arabic letter. Letters are reduced to the 28 of the abjad by the acrostic study's rule ([`streams.py`](../acrostics/streams.py)).

**Do typed lines follow the manuscript?** Photographs of INBA 3 and 29 are at hand. Four pages of each are drawn at random (seed `lines`). Two model readers, who are not shown the typed text or told the purpose, write down the first and the last word of every written line. The share of typed lines whose first (last) letter both readers confirm is reported. For the other volumes only the regular number of lines speaks for the typing.

## Streams

| Family | Letter |
| --- | --- |
| LF | First letter of each line, whatever the word |
| LL | Last letter of each line |
| PF | First letter of each page |
| PL | Last letter of each page |

**Controls:** the second letter, and the last letter but one, of the same lines and pages. Each stream is read through the whole volume, forward and backward, plain and under the two keys of the acrostic study (abjad order reversed; the Báb's word قيوم as a repeating key in four starting places): twelve readings.

## Score and the two comparisons

The score is the acrostic study's best stretch: the sum of log(text model / background model), starting again when it falls to zero. The text model is made from the running text of the odd-numbered half of the collection.

The background model (two letters of context) is made for each volume and family from the volume itself: its words in their order, broken into lines at other places, 20 times.

- **Broken elsewhere.** The words of the volume keep their order, and the lengths of its lines, counted in words, are dealt out in random order. This keeps every repeated formula and asks whether the real line breaks matter. For pages, the numbers of words on a page are dealt out.
- **Other order.** The real letters of the stream in random order within each page (for lines) or within the volume (for pages). This keeps a scribe's habits, such as not ending a line with و.

1,999 random versions of each. The p-value of a stream is the **larger** of the two. A stream at p ≤ .005 is run again with 19,999.

**Hit:** p below .05 after Holm's correction over all 44 streams (11 volumes, four families), while the matching control is not below .05 uncorrected. The controls are scored in the same way and reported.

**Reading.** A stretch that passes is printed in full with its pages. One that repeats with a period of eight letters or less, runs along the alphabet or follows a visible layout (a litany whose lines begin alike) is a known kind and not a message. Anything else goes to two blind readers with control stretches, and counts as language only if both read the same three words in a row. Such a stretch would then be checked in the photographs.

## Power

Before the real streams are scored, a phrase of 12, 16, 20, 25, 30 or 40 letters, from the running text of the *even* half of the collection (which the text model has not seen), is put in place of as many consecutive letters of an LF stream made by breaking a random volume elsewhere, 400 times for each length, plain and with one letter in ten replaced at random. It is found if the best stretch overlaps it and reaches the 1 − .05/44 quantile of that volume's “broken elsewhere” scores. The same is done for PF.

## What will not be concluded

A null result does not exclude a shorter phrase, other keys, other units, or other copies. The lines of a copy say nothing about the lines of the original.
