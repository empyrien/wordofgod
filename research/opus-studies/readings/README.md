# Why the one preferred reading stopped

Two masked AI readers each rated 48 excerpts in different random orders. Both preferred the page order to both alternatives in **one of twelve sets**. The next two readers disagreed about the order when given identical, complete pieces. Neither chose the actual next piece. The apparent success in [BH01789](https://portlandiator.github.io/PI_browser/?id=BH01789&paragraph=4&lang=original) is useful because we can locate which grammatical link survived the language change and which crucial word the detector threw away.

[Initial protocol](protocol.md) · [Reader one](one.tsv) · [Reader two](two.tsv) · [Scores](scores.csv) · [Follow-up plan](followup-plan.md) · [Independent numerical check](../supervision.md)

## How often was a selection convincing?

| Judged to express a connected thought, 3 or 4 out of 4 | First reader | Second reader |
|---|---:|---:|
| Recovered page order | 5/12 | 4/12 |
| Higher scoring alternative order | 4/12 | 5/12 |
| Second alternative order | 5/12 | 5/12 |
| Ordinary continuous Arabic | 11/12 | 11/12 |

The readers independently preferred the page order outright in three and one sets respectively. They agreed on set I only. Both rated continuous prose highly in 11 sets. The exercise uses selected material and two instances of the same model family. It does not provide independent human judgments or a second test of statistical significance.

In set I the first reader gave the page order 4 and its alternatives 2 and 2. The second gave it 3, 2 and 2. Both saw two people introduced, the use of the dual to greet them and then a third person, accounting for the change to a plural. The second was uncertain how the first guest related to the pair. The three versions in the first packet used different visible edges, since the code trimmed the outside pieces. For example the beginning of a clause that was awkward in a rearrangement was absent from the preferred excerpt.

## Compare the same words in every order

The [second plan](followup-plan.md) fixed this check before the new readers received the complete pieces. Each saw different letters for the same three pieces. These are the original positions in the pinned transcription, counted before dropping separate conjunctions.

| Piece | Positions | North | South |
|---|---|---|---|
| 2 | ¶2 words 62–89 | A | A |
| 3 | ¶4 words 3–11 | C | B |
| 4 | ¶4 word 52 to ¶5 word 2 | B | C |

- **North** ranked ACB > ABC > CBA > BCA > BAC ≈ CAB. This reader preferred the page order. A sentence break at الحین / الّذی made the switch of topic possible. The dual علیهما picked up both people.
- **South** ranked BCA > ABC > ACB > BAC > CBA = CAB. This reader tentatively preferred 3 → 4 → 2 and found no order clearly coherent throughout. The transition into piece 2 lacked a governing verb. The page order ranked second.

Both favored **3 → 4** as a local connection. In [paragraph 4](https://portlandiator.github.io/PI_browser/?id=BH01789&paragraph=4&lang=original) the visible Persian between the two Arabic spans also refers to these people. It even contains the expression ذکر ایشان, a mention of them. The dual reference remains intelligible after that discussion is removed. Ordinary continuity of subject accounts for the apparent link.

## Does the next passage continue it?

We supplied the page order after both rankings were fixed. Each reader saw the same three possible following pieces, rearranged. Both considered pieces 6 and 7 grammatically possible after یا علی, “O ʿAlī.” The singular commands to listen or be patient fit. Neither continued the specific thought about the three people. Both rejected the actual next piece, number 5. It begins with الله ان یؤیّدهم, which needs a governing verb in this context.

[Paragraph 5](https://portlandiator.github.io/PI_browser/?id=BH01789&paragraph=5&lang=original) explains why. The detector ended one piece after یا علی, splitting the address **یا علی حیدر**. After the Persian it began the next piece one word late. The adjacent original words are **نسأل الله ان یؤیّدهم**, roughly “We ask God to assist them.” It dropped **نسأل**, “we ask.” It made the same cut before الله تعالی in [paragraph 2](https://portlandiator.github.io/PI_browser/?id=BH01789&paragraph=2&lang=original). The needed word is already visible in the source. Supplying it after the test would change the reading rule.

The next piece was masked from the readers. Its first word had already contributed to the score that stopped this run, 0.2788 against the cutoff of 2. That makes this a diagnostic follow-up. The catalogue gives **BLIB_Or15690.280** and **BLIB_Or15699.136**. No manuscript image was verified in this comparison. The words and coordinates above describe the digital record.

## Reproduce the checks

Run from the repository root with the [pinned Partial Inventory](../../partial-inventory/snapshot.json) in `$PI`. Within each score column the order is real, first alternative, second alternative, continuous passage. The two sets of IDs refer to [one.tsv](one.tsv) and [two.tsv](two.tsv), respectively.

```sh
python3 -B research/opus-studies/readings/score.py
python3 -B research/opus-studies/readings/followup.py "$PI" /tmp/bh01789-packets
```

The second command writes the four reader packets and their label key. The source words can be regenerated. The recorded AI judgments reflect one reading each. A future check should set language boundaries independently of the scored word pairs and hold out the continuation before scoring it.
