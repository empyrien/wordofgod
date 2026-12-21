# Counts of written terms

The [plan](plan.md) fixes three vocabularies and the comparisons. Here a *cover* means that the written forms are present inside the stated window. An explicit historical enumeration requires the syntax and sense of those words in their source. All counts on this page are lexical, including the pair-order control.

## Corpus and spelling

[being_inventory.py](being_inventory.py) uses the same shared reader as [the earlier study](../seven-paradises/writing.py). It searches 23,241 records with 12,376,663 normalized words. The five panels are AB (‘Abdu’l-Bahá), BB (the Báb), BH (Bahá’u’lláh), SA (Shaykh Aḥmad), and SK (Siyyid Káẓim). The shared reader uses original-language Partial Inventory records and the local school DOCX collection, validating the latter against the existing school manifest. One-based coordinates have the form `paragraph.word`. Runs may cross paragraph boundaries within a record. A record can contain more than one work or copy. Its file boundary supplies a unit of counting, and printed or catalogue subdivisions require inspection for claims about distinct works.

| Panel | Records | Normalized words |
|---|---:|---:|
| AB | 10,908 | 2,104,844 |
| BB | 617 | 1,611,548 |
| BH | 11,417 | 4,275,829 |
| SA | 150 | 1,953,272 |
| SK | 149 | 2,431,170 |

The literal normalized headword ledgers are `STANDARD` and `EXPAND` in the script. Standard uses the Arabic list forms plus documentary bare-alif spellings, including قضا and نقبا. Expanded adds the listed Persian spelling and number forms, selected derived nouns for imamate and human beings, and alternate written plurals and class names. Expanded includes standard forms. Each accepts the same shared clitics. Attached و or ف can precede bare or article-bearing forms and optional ب, ل, or ك. The article after ل contracts to لل. Split clitics are independent words and the following headword can still match. There is no stemming, free suffix matching or phrase synonym matching. The first term in the separate `recognition_bayan` search must match بيان. The other six labels use the same rules as recognition.

Label digits 1–7 follow the plan's order. For existence they stand for prophets, humans, jinn, angels, animals, plants, and inanimate things. The separate existence pair field shows the relative positions of labels 3 and 4 in **every** full cover regardless of the other labels. The `pattern` field for existence reserves `jinn_first` and `angels_first` for the two specified full sequences, 1234567 and 1243567. The comparable action keys are 1234567, 7654321, 1243567, 1234576, and 1243576. Recognition forward is 1234567 in each search, with label 1 taking the appropriate headword.

Case and other vocalization can affect how a written token should be read. In particular, unvocalized ألجن / الجن can be read differently according to context, and الملك / ملك can represent angels, dominion, a king, or ownership. The latter is retained because it is the graph in the anchor. The expression عالم is excluded because it can mean a world or a scholar and supplies no class by itself. In the reading tables, `ambiguous` reports the locations and spellings of context-sensitive matched labels, including ordinary potential meanings of action terms such as book, permission, determination, and appointed term. The flags request reading and carry no claim about a token's actual meaning. A normalized excerpt can erase contrasts present in the written source. The coordinates let readers return to the original.

## Counting and output

- A cover is inclusion-minimal. Trimming either endpoint loses a label needed for qualification. Count both endpoints. Each label’s first hit assigns its position in the order. For example, hits `A B A C` give the minimal three-label cover `B A C`. All intervals are retained in [full.csv](full.csv).
- The main limit is 128 normalized words and the descriptive sensitivity limit is 512. Each limit gets its own clusters. Overlaps are transitive, and shared endpoint positions count as overlap. The representative is the shortest range, with earliest start breaking ties. A representative carries the order of its own interval. [records.csv](records.csv) gives positive interval and cluster counts per record and rule. An absent row has zero full covers.
- [partial.csv](partial.csv) gives the greatest distinct-label count reachable in 128 words for every record and spelling rule, including 0 and 7. It uses the shortest interval and then the earliest start at that maximum. The positions and order allow reconstruction against the reader.
- [jinn-angel.csv](jinn-angel.csv) retains the shortest 128-word range per record and spelling rule with both middle labels and at least two other different labels. Earliest start breaks ties. Pair order and text are included for every qualifying record.
- [overlaps.csv](overlaps.csv) pairs full intervals from different vocabularies within one record. Recognition and its بيان variant are alternative versions of the same vocabulary. The `limit` column is the cap on each individual interval. The union is capped at 512 words for both individual caps and includes both intervals in full. All qualifying pairs are included. Different intervals and spelling rules can expose the same passage more than once.
- [anchors.csv](anchors.csv) validates the three BB00021 paragraph examples independent of nearby prose. Standard spellings recover 1234567 in ¶71 at 71.43–71.67, ¶73 at 73.25–73.37, and ¶84 at 84.5–84.76. These cover 25, 13, and 72 words respectively.

## Full covers within 128 words

Cells report intervals / clusters / records. Each row uses one rule throughout.

| Panel | Spelling | Action | Recognition | Recognition with بيان | Existence |
|---|---|---:|---:|---:|---:|
| AB | Standard | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| AB | Expanded | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| BB | Standard | 74/33/23 | 12/6/6 | 3/1/1 | 2/2/2 |
| BB | Expanded | 89/39/29 | 13/7/7 | 10/6/6 | 4/4/4 |
| BH | Standard | 1/1/1 | 0/0/0 | 0/0/0 | 0/0/0 |
| BH | Expanded | 7/2/1 | 0/0/0 | 0/0/0 | 0/0/0 |
| SA | Standard | 31/16/13 | 7/3/3 | 1/1/1 | 0/0/0 |
| SA | Expanded | 32/17/14 | 7/3/3 | 1/1/1 | 5/4/3 |
| SK | Standard | 64/29/21 | 19/10/7 | 4/4/3 | 2/1/1 |
| SK | Expanded | 69/30/21 | 20/11/8 | 4/4/3 | 19/15/12 |

BH00634 supplies the action covers in both modes. In the 128-word run, the standard rule yields one forward interval and the expanded rule yields three forward intervals, two of which are cluster representatives. There are zero reverse intervals under either rule. At 512 words the standard action total is 2/1/1 and the expanded total is 10/2/1, with the same forward and zero reverse counts. All three other BH searches still have zero complete covers at 512. The four-label existence control has zero BH records in either mode. [counts.json](counts.json) gives the exact panel totals for both limits and all patterns, the maximum-size distributions, pair control, and joint windows. Missing count keys denote zeros.

Under the main per-list cap, BB00021 and BB00037 have action and recognition covers in a 512-word union, and BB00008 has action and existence covers. Expanded SK125 also has action and existence covers. In BB00021 the union of the two forward action and recognition intervals spans 219 words. The two shorter lexical pairings begin midway through the recognition sequence. The lexical pairings are leads for assessing explicit links and also require reading for quotations, reprints, and multiple works.

## Reproduction

Use the specified original-language collection and school DOCX directory.

```sh
python3 -B verify.py /path/to/PI_browser/data/collection /path/to/school/docx
```

The verifier recomputes the seven generated data files in a temporary directory and compares them byte for byte. The scanner also agreed with direct enumeration in 12,000 synthetic cases with varying gaps, thresholds, and required labels.
