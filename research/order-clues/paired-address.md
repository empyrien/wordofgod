# A near match that depends on where the record ends

[Question fixed before collation](paired-address-plan.md) · [Catalogue](https://bahai-library.com/inventory/BB00011/) · [Princeton MS 3](https://catalog.princeton.edu/catalog/99131595489406421) · [Inventory text](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=236&lang=original) · [All windows](paired-address.json)

We checked the most promising one-event shortfall to the [Temple pattern](temple.md). The hypothesis was precise. A second plain address in the middle would turn a series of eleven into the twelve forms of that pattern. **I found no evidence of the additional address.** The appearance of symmetry in the eleven depends on including an excerpt across a break in the text.

| What is counted | Beginning | Middle | End | Symmetric? |
|---|---|---|---|---|
| Súriy-i-Haykal, the shape being sought | AA BBB | AA | BBB AA | Yes |
| BB00011 in the full inventory record | AA BBB | A | BBB AA | Yes |
| BB00011 through ¶329 | AA BBB | A | BBB A | No |
| Full record with the maximum gap raised by one | AA BBB**B** | A | BBB AA | No |

For the Báb, A denotes يا الهي في كل. For B insert one through six words before في. The inventory has **no single-word examples** of B here, unlike the six nouns in the Temple. The phrase does not have the same grammatical function or referent. The comparison is strictly of order and shape.

### Check each position

The column headings p and w denote the paragraph and first joined word within that paragraph in the inventory. Line references count from the top of the manuscript text. The [source list](temple-sources.json) links to full images, numbered by their folios. Arabic examples are normalized.

| p | w | Form or intervening words | Princeton MS 3 |
|---:|---:|---|---|
| 40 | 38 | A | 7v, line 8 |
| 77 | 98 | A | 12r, line 1 |
| 159 | 3 | لك الخلق والامر | 17v, line 12 |
| 170 | 70 | لم تزل ولا تزال كنت محمودا | 18v, last line to 19r, line 1 |
| 170 | 125 | لم تزل ولا تزال كنت عزيزا | 19r, line 4 |
| 236 | 3 | A | 27v, lines 26–27 |
| 245 | 33 | علي وحدانيتك حق شهادتك ولاشكرنك | 28v, lines 23–24 |
| 285 | 3 | انك انت | 32v, penultimate line |
| 286 | 3 | ان تقدر لي | 33r, about 30% down the image |
| 299 | 10 | A | 34v, final two lines |
| 332 | 3 | A | After a break in the inventory. See [published excerpt](https://www.bahai.org/r/264433291) |

The manuscript repeats the first few words of 19r at the foot of 18v as a catchword. Count that crossing once. The copy concludes on [38v](https://iiif-cloud.princeton.edu/iiif/2/20%2F16%2Fe1%2F2016e1378c2a4f9ab616376919726a50%2Fintermediate_file/full/full/0/default.jpg) with the doxology of ¶329. The facing page is blank. This does not establish the closing words of every manuscript or the completeness of the book.

The [inventory edition](https://bahai-library.com/pdf/p/phelps_inventory_vol_23_The-Bab-Prayers-%281848-1850%29.pdf) prints an ellipsis at ¶330. Paragraphs [331](https://www.bahai.org/r/307348187) and [332](https://www.bahai.org/r/264433291) match two successive paragraphs of the Reference Library selection in all 184 and 57 normalized words respectively. The agreement verifies their text. It does not establish continuity with ¶329. Counting straight through the paragraph break between 331 and 332 even introduces a further B that overlaps the last A. The ten-form result is a count in the matching part of the transcription, with the ten positions individually located. It is not a new transcription of the complete manuscript.

### Could a spelling have hidden it?

The central interval from ¶170 w135 to ¶245 w32 covers 7,990 words. It has **one** literal match, in ¶236. A visual screen of the corresponding 20 manuscript pages, 19r–28v, likewise found just that match. The search included the paragraph boundaries. No additional nonoverlapping hit arose from peeling off و or ف on يا, joining one adjacent word pair, or allowing one character insertion, deletion or substitution, with or without spaces.

One **whole word** of freedom gives 72 windows in the record. Twenty overlap existing events. Of the other 52 windows, 25 precede the interval, 11 fall inside and 16 follow. The middle eleven come from just **seven** sites. An example is counting both a three-word prefix and that same prefix followed by a different fourth word. A scan of all 21,613 intervals of equal length found 6–23 such windows each. These intervals overlap heavily. Seven different positions are available to anyone willing to choose a repair in this one gap.

| Inventory location | Local evidence | Folio |
|---|---|---|
| 170 w164 | يا الهي كل معبود | 19r |
| 176 w4 | يا الهي في حين الذي | 19v, penultimate line |
| 178 w90 | عن كل, with nearby بذلك and يا الهي. The order of those words may differ here. | 20v |
| 195 w4 | يا الهي في قبضتك | 22r, across two lines |
| 201 w3 | يا الهي في حين الذي | 23r, line 2 |
| 225 w3 | يا الهي في علو العلو | 26r, across two lines |
| 233 w138 | يا الهي اذ كل امر | 27v |

In particular, the two references to a time in the Báb’s life both read “at the time when” in context. Inserting “every” would change the sense. Applying the same word tolerance to every site adds seven As in the middle and 36 in the record under disjoint earliest-ending selection. Accepting seven, eight or nine intervening words instead adds a B at ¶195, with seven words through تخلق. At nineteen, counting only the nearest end in each paragraph gives 17 events. With no maximum it gives 51. [The data](paired-address.json) preserve the versions counting all alternatives through nineteen, crossing paragraphs, nearest ends alone, the positions of overlapping windows, and the order produced by substituting each near reading individually.

### What do the additions say?

The first is an assertion about creation and command. The next two are parallel praises ending in محمودا and عزيزا. The fourth includes a promise to give thanks, the fifth a pronoun construction and the last a request. Each borrows material from the surrounding prayer. For example, the assertion at ¶285 needs its continuation to express what is attributed to God. The six run to 3, 6, 6 and 5, 2, 3 words, or 13, 21, 20 and 27, 6, 8 letters. Neither group has the proposed shape. Across all 720 orders, **none** can make the two triples have identical length profiles. This is a limitation of the material for that particular comparison. Their concatenation furnishes no clear continuous new statement.

[Analysis code](paired_address.py) · [Reproduction](intact-reproduce.md)
