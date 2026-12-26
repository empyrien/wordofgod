# A page for every candidate

**104 places, 27 volumes.** The [ledger](pages.csv) gives a direct image link, a location on that image, the result of reading it and the file's SHA-256. It follows the [initial text review](review.csv) in exactly the same order. The category is the most helpful way of describing that alert. A physical page may contain both commentary and a longer reading.

One reader reviewed the flagged locations with knowledge of the texts. **103 comparisons have a finding in their own reproduction**, including cases where the proposed extra words are absent. One gap in the accessible images remains. In a few cases the relevant words are clear but the surrounding marks, individual letters or the exact extent of the difference need further work. These totals count decisions on alerts, not discoveries or independent documents.

| Category | Places | What the category means |
|---|---:|---|
| reading | 57 | Wording visible in the body, sometimes as part of a known variant, list, quotation or different construction. This includes the single control outside the two authors. |
| interlinear | 10 | Wording below or above the line, including Persian glosses. |
| sequence | 10 | The comparison spans more than one unit, or the two arrangements put different neighbors together. |
| digital | 10 | Repetition, running commentary or displaced material in typed 36. The image does not show the proposed block at the claimed place. |
| margin | 4 | Wording at the side or foot of the page. Its insertion point is a separate question. |
| typed-repeat | 4 | The companion repeats language missing as a second copy from the main body here. |
| letter | 4 | Correspondence or framing material. Identify the speaker before attribution. |
| cue | 2 | A reference to other material, such as an instruction to read to the end. |
| repeat | 1 | Repetition confirmed on the page. |
| annotation | 1 | A gloss between verses of an ode. |
| scan-gap | 1 | Typed 14 has the words, another hand supports them, and the relevant page in the 14 scan is unlocated. |

[Image plan](review-plan.md) · [A catchword nine frames away](turns.md) · [Two misplaced notes](margin.md) · [A classification with three of four groups](lists.md) · [Water, milk and a change of meaning](rivers.md)

## How to check a call

1. Match the site code in [the interval table](audit/sites.csv), [paragraph coordinates](audit/contexts.csv), [initial screen](review.csv) and [image ledger](pages.csv). Where there are overlapping proposals the main identifier is representative.
2. Use the ledger URL and **frame**, counted from 1. The writing on the page can differ from both the frame and the companion's page label. For a longer span use the pages named in the location and report columns. Some image sequences go backwards and some page numbers occur twice in one file.
3. Look at the line before the phrase and the next line. Look for a smaller hand, a catchword, a mark of insertion or a switch from quotation to commentary. Check the next opening if needed. Do not expand a correction into an additional sentence without checking other copies.
4. Record a changed reading as a new assessment with its own evidence. Keep the initial electronic proposal available. Where the disagreement affects the meaning, obtain a specialist review and determine how the sources are related before making a textual claim.

`python3 -B research/witness-additions/pages_check.py` checks the identifiers and internal references offline. With the optional first argument, a directory of PDFs named `inba14.pdf` etc., it also verifies the 27 source hashes and frame ranges using pypdf. Supply a second directory for the remaining files named in [list-sources.csv](list-sources.csv) and [margin-sources.csv](margin-sources.csv) to check 37 source files in all. The checks verify the files, not their interpretation. Avoid committing the images or extended transcriptions.
