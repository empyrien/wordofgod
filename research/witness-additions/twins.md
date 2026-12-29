# Two addresses on facing pages

A reader working from the inventory alone would miss a paragraph in one of two related texts. The manuscript catalogue already cites both. **Both the short and the long readings are visible on the same opening.**

[Open INBA 23, image 46 of the PDF](https://www.datocms-assets.com/74307/1659043060-inba_v023.pdf#page=46) · [Afnan Library volume](https://afnanlibrary.org/d/inba_v023/)

## Where to look

Read the right page, 54, before the left page, 55. The round marks help separate the texts. The two headings differ. One is brief. The other adds a description of the addressee. Two related addresses need not have been intended as interchangeable copies of one document.

| Passage | Arabic instruction at the end of the shared part | Next | Closing blessing |
|---|---|---|---|
| Middle of 54 | Rejoice, then give thanks to thy generous Lord | The blessing follows at once | Present |
| Foot of 54, continued at the top of 55 | Same instruction | **Three further lines or parts of lines**, beginning in Persian | Present |
| Electronic BH07906, paragraphs 4–5 | Same instruction | The blessing follows at once | Present |

Look on the left page. The instruction ends on the fourth line. The fifth line begins as follows, with spacing normalized from the typed companion.

> اوست مقتدری که بیگانه را طراز اسنی عطا فرماید و بعید را کوثر قرب و لقا بخشد

A provisional sense in English is “He is the Mighty One who bestows a most splendid adornment upon the stranger and grants the distant one the Kawthar of nearness and reunion.” This is a working gloss for finding the passage. The reading of the hand, including the word after طراز, deserves a Persian specialist’s check. The paragraph goes on to pray that all may share in the bounty of these days. The words of the blessing return on the seventh line.

## What the comparison establishes

* The Partial Inventory lists both 054a and 054b under **BH07906**. Its prepared text is 396 normalized letters. The first typed body is 397, three edits away. The second is 571. Between the same two phrases it has 49 additional whitespace tokens, or 171 letters under the project's folding rules. Taking those out leaves 400 letters, twelve edits from the inventory. Short differences elsewhere remain.
* The [initial screen](audit/sites.csv) detected this at V23-02. Checking only a page label would have been misleading. The companion repeats the page number 54 where the second piece carries over onto 55. Checking the photographed page also guards against blaming the abbreviated inventory text for an omission. The first address on the page already has the short reading.
* The [follow-up](twins.py) looks across 23,211 prepared records, 24 new or changed records in a later revision, and 53 typed volumes. Allow a contiguous substring with at most 12% substitutions, insertions or deletions after normalization. The 171 letters and the opening 59 letters have hits in the 23 companion only. The 37-letter short join occurs in the same companion and the inventory. The table gives the minimum cost in each qualifying source and the count of exact occurrences. Shorter phrases have other parallels.
* For the bounded search split a query with tolerance *k* into *k* + 1 nonempty pieces. Every accepted substring contains at least one piece unedited. Search all possible windows around such hits with room at both ends for the permitted inserts and deletions. A small random fixture compares the result with a direct distance calculation.

This is a longer reading of an already catalogued text. It has a place on the physical page and needs no rearrangement. A catalogue entry is a pointer to witnesses. It cannot stand in for a collation of all of them. The search cannot establish that the words are unknown elsewhere, that the longer address came first, or that either should replace the other.

[Counts](twins/comparison.json) · [Locations](twins/locations.csv) · [How to reproduce](README.md#replay)
