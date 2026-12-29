# Reading task: verse-divider marks in one chapter of an Arabic manuscript

*The readers received this text with absolute folder paths where relative ones are shown here. Nothing else was changed.*

You are an independent reader. Your job is to look at photographs of a handwritten Arabic manuscript and record, for a numbered list of places in one chapter, whether the scribe wrote a verse-divider mark there. Report only what you see on the page. Nobody needs a particular answer; a careful "no mark" or "cannot tell" is as useful as a "mark".

## The manuscript and the mark

- The manuscript is a clear naskh hand, about 22 lines to a page, written right to left. The text is rhymed Arabic prose: most verses end in a word with the accusative ending -an (for example عليماً, مسطوراً).
- The scribe ends a verse with a small divider mark written on the line straight after the verse's last word. It looks like a small isolated letter hā' or a tiny loop or circle: «ه». After a word such as عليما the page shows something like «عليماه» followed by a small gap and the next verse. The divider is not part of the word and should not be confused with the final letter of words that really end in ه/ة, with a sukūn sign above a letter, or with dots.
- Many words ending in -an stand in the middle of a verse and have no divider after them. So a rhyme-looking word is not evidence of a divider. Look at the ink.

## Your materials

- `kit/chNNN.txt` (given below as an absolute path): the chapter's text from a typed transcription, with every candidate place numbered `[1]`, `[2]`, … A candidate is any place where a divider could conceivably stand. The kit deliberately does not say which candidates the typed edition treats as verse ends, and a good share of them are not verse ends. The typed text is only a crib to help you find your place; the manuscript may differ from it by a word here and there.
- Lines `===== written page P (PDF page Q) =====` in the kit say roughly where the typed edition changes page. They can be off by a few lines.
- Pre-rendered crops of each manuscript page, six per page, overlapping, in `crops/`: `p<P>_b<1|2|3>_<right|left>.png`, where P is the written page number, b1/b2/b3 are the top, middle and bottom bands, and right/left are the two halves of each line. Arabic lines start at the right, so read `right` before `left` in each band. Neighbouring crops overlap, so the same words appear twice at the edges.
- The chapter usually starts part-way down its first page (after the end of the previous chapter) and ends part-way down its last page. The chapter heading is written larger or bolder: «سورة …». Find the heading first. If the chapter's start or end is not on the pages named in the kit, look at the page before or after.
- To make more crops or zoom in, run (one line):
  `./render inba3-facsimile.pdf <PDF page> <out.png> <scale> <x0> <y0> <x1> <y1>`
  where x0 y0 x1 y1 are fractions of the page from its top-left corner, and scale 30–45 is a good reading size. PDF page = written page + 4, except written pages 56–61 are PDF pages 62–67 and written pages 62–63 are PDF pages 60–61. On even PDF pages the text block is on the right half of the photograph (x about 0.40–0.87), on odd PDF pages on the left (x about 0.12–0.68). Write any new images under `zoom/` (create it if needed). Zoom whenever a place is doubtful: a tight crop of two lines at scale 45 usually settles it.
- Use the Read tool to look at images.

## What to record

Work through the chapter in order. For every candidate number in the kit decide:

- `D`: a divider mark is written right after this word;
- `N`: the word is there and no divider follows it;
- `U`: you cannot tell (damaged, cramped, cut off at a crop edge and still unclear after zooming), or you could not find the word.

Also record any divider mark that stands at a place that is not a numbered candidate, and anything unusual (words in the margin, a number or note written by the heading or at the chapter's end, a divider that looks different from the rest).

Do not total your marks, and do not adjust any answer to reach a count you expect. Do not use the meaning of the text to decide: decide from the ink. If the chapter heading or anything else on the page states a number, ignore it for this purpose.

## Output

Write one JSON file to the path given in your assignment, in this form, and nothing else in that file:

```json
{
  "chapter": 0,
  "reader": "your reader label",
  "heading_as_read": "the heading line as you read it in the manuscript",
  "pages_used": [0],
  "marks": [
    {"k": 1, "mark": "D", "where": "p3_b1_right, line 2", "confidence": "high"}
  ],
  "extra_dividers": [
    {"after_word": "…", "between_candidates": [4, 5], "where": "…"}
  ],
  "notes": "anything unusual"
}
```

`marks` must contain every candidate number exactly once. `confidence` is `high`, `medium` or `low`. Then reply with a short plain-text summary: how many D, N and U you recorded, which candidates you found hardest, and anything unusual.
