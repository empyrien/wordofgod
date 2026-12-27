# Three page turns in a Tablet of Bahá’u’lláh

**The words at the edges and the sense of the sentences point to the same reading order even when the repeated words are hidden from the readers.** In the first Tablet of [Iranian National Bahá’í Archives volume 77](https://afnanlibrary.org/d/inba_v077/?page=8), read pages **14–15 immediately after 9**. Two other copies give the sequence this restores. The research recovered the order of existing prose. It did not recover another message.

| Order | Start | Next | Then | End |
|---|---|---|---|---|
| Numbered pages | 9 | 10 · 11 · 12 · 13 | 14 · 15 | 16 |
| Reconstructed reading | 9 | **14 · 15** | 10 · 11 · 12 · 13 | 16 |

The [library description](https://afnanlibrary.org/inba-volume-77/) identifies the first Tablet as addressed to Mullá ‘Alí Akbar Sháhmírzádí. The library distinguishes two hands and two page sequences. Use the **first** series of handwritten numbers. The PDF positions are [8](https://www.datocms-assets.com/74307/1659041363-inba_v077.pdf#page=8), [9](https://www.datocms-assets.com/74307/1659041363-inba_v077.pdf#page=9), [10](https://www.datocms-assets.com/74307/1659041363-inba_v077.pdf#page=10) and [11](https://www.datocms-assets.com/74307/1659041363-inba_v077.pdf#page=11). Each shows the odd page on the right. Numbering and physical binding history are different questions.

## Hide the repeated words

Take just the last 18 words **before** the overlapping expression and the first 18 words of each possible continuation. Shuffle the labels. Can a reader reconstruct all three joins from the language? One Claude Code session and one Codex reader did, without seeing the manuscript, the labels of the pages or a proposed answer. Here are the shortest useful excerpts in simplified spelling. The joins are indicated by the space between columns. English descriptions are working glosses.

| Page | Before the repetition | Beginning of the next passage | Page | What carries across |
|---:|---:|---:|---:|---|
| 9 | انشاء الله باید | **بکمال** روح و ریحان بتبلیغ امر الله مشغول شوند | 14 | Persian *bāyad*, “should,” leads to the action of devoting themselves to teaching, with joy. |
| 15 | و از اعمال | **لا يسمنه** لا يغنيه مقدس و منزه شده | 10 | *Az aʿmāl*, “from deeds,” belongs to the Persian expression about being purified. An Arabic qualification intervenes. |
| 13 | ربّه الغفور | **الكريم** يا محمد | 16 | The second epithet, “the Generous,” follows “the Forgiving.” Then a new address begins. |

Both [readers](data/page-readings.csv) gave A2, B3, C1 on the [same masked task](page_order.py). Both named the exchange of A and B as the closest alternative. That leaves “from deeds” without an easy grammatical connection. A random bijection gets all three right one time in six. Model agreement on one task cannot be treated as two independent significance tests. The author of the [plan](page-order-plan.md) knew the answer. The judges did not.

Now look at the ink. **Each bold expression is also present at the end of the page on the left of the table.** In each case it leads to just one of the eleven even-page openings, and not to the facing page. The repeated text sits in the last line. It serves the purpose of a catchword, a reminder of how to continue. We do not infer the precise copying practice or where the order changed.

Seven more odd-page endings go directly to the next numbered page. At 11–12 the spelling and spacing of *gumgashtih rā* differ, so that pair earns no exact hit. Applying the [fixed local search](data/page-pilot.csv) back to these pages produces only the proposed three changes. These are the pages that inspired the search.

## Check the full 885-word stretch

The changed interval aligns with [BH00166 ¶16 word 146 through ¶25 word 176](https://portlandiator.github.io/PI_browser/?id=BH00166&paragraph=16&lang=original). In the **same 3,313 letters** of the inventory, count how many single-letter insertions, deletions or substitutions are needed to match the other text, with no charge for spaces. No letters are amended in the test.

| Source order | Edits | Agreement measured as 1 − edits / 3,313 |
|---|---:|---:|
| Volume 77, pp. 10–15 as numbered | 2,336 | 29.49% |
| Same text with 14–15 moved ahead of 10–13 | 47 | 98.58% |
| Volume 7, pp. 36–41 | 87 | 97.37% |
| Volume 28, pp. 155–159 | 23 | 99.31% |

See the [comparison in volume 28, pp. 155–156](https://www.datocms-assets.com/74307/1659043758-inba_v028.pdf#page=89) and [p. 159](https://www.datocms-assets.com/74307/1659043758-inba_v028.pdf#page=91), and [volume 7](https://afnanlibrary.org/d/inba_v007/?page=20). The comparison copies may be related. We have no basis for claiming that no one has read the passage in this order before. The searchable inventory already does.

The moved part alone corresponds to **308 words** between ¶16 word 146 and ¶21 word 50. The algorithm initially detected **280 words** in 54 exact groups within it. The remaining words include spelling and segmentation differences and material that could not be placed uniquely. The full preliminary alignment ran 231 letters into the next work, whose numbering starts over. That explains the misleading page range 1–1 in [row 905](data/heading-check.csv). The table here uses the same **inner** endpoints for all four comparisons. The [complete figures](data/moved-pages.csv) retain the original full interval and a separate clipped check.

## How widely does this clue work?

We compared the page ending with ten possible beginnings from the same volume, all from the same side of a spread. A correct match has to include at least four letters in whole words, be unique, and beat the nine other choices. Every volume's first 22 pages were left out. The typed texts vary in what they preserve.

| End of page | Correct unique matches | Tested |
|---|---:|---:|
| Odd | 1,083 | 6,190 |
| Even | 254 | 6,150 |
| Total | **1,337** | **12,340** |

The mean after 9,999 blockwise shuffles was 140.69. None equalled the observed count (Monte Carlo p = .0001 with add-one correction). This tests dependence between edge texts. It **does not** test for hidden prose. The planned transfer criterion was five other books, each with at least 30 comparisons and at least half recovered on one side. Eight passed, all on odd pages. They were [volumes 7, 8, 22, 31, 35, 41, 42 and 71](data/page-order.csv). The later pages of 77 gave zero of 80. It is a mistake to assume the practice continues in every hand.

Among those eight volumes no unique different opening with five or more letters within the fixed six-page range qualified when the ordinary opening scored below four. There was no second proposed rearrangement under that rule. These observations concern numbered pages within books. We found no justification here for rearranging whole Tablets.

[The other three movements](moved-other.md) include a marginal passage, a recurring formula and a reference to a pool. They required three different explanations. A [comparison of two texts of the commentary on Joseph](moved-joseph.md) also found intact passages changing position without producing a sequence of new joins.

## Why we were looking for displaced words

In two copies of the Báb's [commentary on Joseph](gates.md) one question changes position. Claude Code proposed [a way to isolate the moving text](moved.py). Locate the longest shared sequence by word count. Keep every tie. A passage counts as displaced only when every best alignment leaves it out. Read those passages in each copy's order, stopping at uncertain or missing text. Require **six units and five consecutive new joins** for a candidate reading. Two phrases already together in either copy earn no credit. An artificial displacement with six units passed, and a missing unit interrupted it.

Of 429 previously located pairs in 36 of 53 volumes, 412 met the earlier 80% agreement rule. We kept all 429, representing 326 inventory families. The striking example above is among those that would have been lost with a strict filter. The higher threshold can hide precisely the changes we want to study.

| Unit | Exact, unique units retained for comparison | Pairs offering at least six units | Displaced units | Longest sequence of new joins |
|---|---:|---:|---:|---:|
| Whole paragraph | 1,108 | 56 | 0 | 0 |
| Five words, with a short remainder attached | 56,300 | 420 | 75 | 0 |

Only five pairs showed a displacement under the second definition. Even the longest run of 26 units kept the original local order. **No candidate qualified.** Whole paragraphs were particularly vulnerable to ordinary differences in spelling. They covered just 138,369 of 1,426,557 inventory letters in these comparisons. Smaller groups covered 1,087,204. The location step favours copies that already agree in order.

## A different kind of movement

In [BH00163 ¶30](https://portlandiator.github.io/PI_browser/?id=BH00163&paragraph=30&lang=original) the middle of a paragraph addressed to or concerning a particular person comes in a different place. The table labels the **inventory's** words. Their counterparts in the manuscript vary.

| Where to look in volume 41 | Order in the manuscript |
|---|---|
| [p. 250 line 10 through p. 251 line 5](https://www.datocms-assets.com/74307/1659043431-inba_v041.pdf#page=252) | ¶30 words 1–72 |
| [p. 251 lines 5–8](https://www.datocms-assets.com/74307/1659043431-inba_v041.pdf#page=253) | ¶30 words 101–135 |
| p. 251 through [p. 253](https://www.datocms-assets.com/74307/1659043431-inba_v041.pdf#page=255) | ¶¶28–29 |
| p. 253 lines 5–7 | ¶30 words 73–100, naming Mashhadí ‘Alí explicitly |
| p. 253 line 8 | ¶31 begins |

At the detached part the manuscript has **مخصوص جناب مشهدی علی** where the inventory has **مخصوص ایشان**, “especially for him.” Changing the order to that of the inventory lowers the local distance from 846 to 112. This is evidence of two textual arrangements. The boundaries fall within lines, so simply exchanging pages cannot explain it. We cannot tell which arrangement came first or who made the change.

## Reproduce

[Displacement plan](moved-plan.md) · [All 858 comparisons](data/moved-check.csv) · [All displaced groups](data/moved-shifts.csv) · [Page study plan](page-order-plan.md) · [Every page turn](data/page-turns.csv) · [Combined test](data/page-pooled.csv) · [Reader key](data/page-key.csv)

Use Python 3.12 with NumPy, the [prepared files](README.md), the companion files listed in the manifest and fresh empty output and private directories. The long extracts for the reading task stay local. The page programs follow the normalization in [the initial alignment](heading_check.py).

```sh
python3 -B moved.py
python3 -B moved_check.py "$RAW" "$PREP" data "$OUT"
python3 -B moved_pages.py "$RAW" "$PREP" data "$OUT"
python3 -B page_order.py "$PREP" "$OUT" "$PRIVATE" deck
python3 -B page_order.py "$PREP" "$OUT" "$PRIVATE" run
```
