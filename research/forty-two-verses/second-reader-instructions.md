# Second reading: named places in one chapter of an Arabic manuscript

*The readers received this text with absolute folder paths where relative ones are shown here. Nothing else was changed.*

You are an independent second reader. Another reader has already gone through this chapter. You are given a short list of numbered places in it and asked to look at each one closely, on your own tight crops of the manuscript photographs, and to record whether the scribe wrote a verse-divider mark there. You are not told what the first reader or any printed edition has at these places, and the list mixes places of different kinds on purpose. Report only what you see on the page. A careful "no mark" or "cannot tell" is as useful as a "mark".

## The manuscript and the mark

- The manuscript is a clear naskh hand, about 22 lines to a page, written right to left. The text is rhymed Arabic prose: most verses end in a word with the accusative ending -an (for example عليماً, مسطوراً).
- The scribe ends a verse with a small divider mark written straight after the verse's last word. It usually looks like a small isolated letter hā' or a tiny ring: «ه». On some pages it is a small bold hook or blob instead. When a verse ends at the left end of a line and there is no room, the mark is written above the last word. The divider is not part of the word and should not be confused with the final letter of words that really end in ه/ة, with a sukūn sign above a letter, with the two strokes of a tanwīn, or with dots.
- Many words ending in -an stand in the middle of a verse and have no divider after them. So a rhyme-looking word is not evidence of a divider. Look at the ink.

## Your materials

- The kit (absolute path in your assignment): the chapter's text from a typed transcription with every candidate place numbered `[1]`, `[2]`, … The typed text is only a crib to help you find your place; the manuscript may differ from it by a word here and there. The kit does not say where the typed edition puts verse ends.
- Lines `===== written page P (PDF page Q) =====` in the kit say roughly where the typed edition changes page. They can be off by a few lines.
- Pre-rendered overview crops of each manuscript page, six per page, in `crops/`: `p<P>_b<1|2|3>_<right|left>.png` (P = written page number; b1/b2/b3 = top, middle, bottom band; Arabic lines start at the right, so read `right` before `left`). Use them to find each place.
- For every place on your list make your own tight crop (two or three lines high, at scale 45–60) and decide from that. The command, on one line:
  `./render inba3-facsimile.pdf <PDF page> <out.png> <scale> <x0> <y0> <x1> <y1>`
  where x0 y0 x1 y1 are fractions of the page from its top-left corner. PDF page = written page + 4, except written pages 56–61 are PDF pages 62–67 and written pages 62–63 are PDF pages 60–61. On even PDF pages the text block is on the right half of the photograph (x about 0.40–0.87), on odd PDF pages on the left (x about 0.12–0.68). Write your crops under the zoom folder named in your assignment (create it if needed).
- Use the Read tool to look at images.

## What to record

For every place number on your list decide:

- `D`: a divider mark is written right after this word (or above it at a line end);
- `N`: the word is there and no divider follows it;
- `U`: you cannot tell even on a tight crop, or you could not find the word.

Decide from the ink, not from the meaning of the text or from what number of verses anyone might expect. If the chapter heading states a number, ignore it. Do not look at any file other than these instructions, your kit and manuscript images: other files in that work folder hold other readers' answers, and looking at them would spoil the study.

## Output

Write one JSON file to the path given in your assignment, in this form, and nothing else in that file:

```json
{
  "chapter": 0,
  "reader": "your reader label",
  "marks": [
    {"k": 3, "mark": "D", "where": "written page 20, line 4, left end", "what_i_see": "a small ring after the word, then a gap", "confidence": "high"}
  ],
  "notes": "anything unusual"
}
```

`marks` must contain every place number on your list exactly once. `confidence` is `high`, `medium` or `low`. Then reply with a short plain-text summary: your mark for each place and which ones were hardest.
