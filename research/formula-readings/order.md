# Can we recognize the right order if all the words are present?

**On fresh prose, the answer was usually yes. On red fragments from a manuscript, the test was less reliable.** This is a test of the instrument we use to look for readings. It did not extract a new passage.

The [first program](breaks.md) recognized all 80 genuine passages but accepted all 80 word jumbles against a weak control. Claude Code wrote [a second program](ordered_words.py). It estimates how much more likely the neighbouring words are together than apart, averaging over possible word breaks. Common words keep their own identities. For rare words, prefixes and endings supply clues. We stripped the spaces before every test. For training, both programs saw spaced paragraphs of ‘Abdu’l-Bahá, with shared families excluded. They never received the test labels.

## Two ways to ask the question

The program could be better than one particularly bad rearrangement yet unable to pick the real text out of a crowd. We asked both questions.

| Fresh passages | Arabic-labelled works | Persian-labelled works |
|---|---:|---:|
| Original scores higher than a single whole-word jumble | 40/40 | 40/40 |
| Original scores higher than exchanging neighbours in pairs | 40/40 | 40/40 |
| Original scores higher than shuffling intact fragments | 39/40 | 40/40 |
| Original reaches the top 2.5% against **199 whole-word jumbles** | **38/40** | **40/40** |
| A separately scrambled version also reaches that threshold | 1/40 | 1/40 |

The first 80 passages, used during development, also won 80 of 80 comparisons against one whole-word jumble. The fresh 80 came next in the previously specified order, one per family. The excerpts are 103 or 105 normalized letters long. Within each half, all complete words were exchanged without altering the words themselves. The unfinished fragments at either end of a half stayed put. These are relatively severe disruptions. The study does not ask whether one misplaced word could be detected.

The results use the language of the inventory record throughout. Some passages change languages within one work. Of the two misses in the Arabic-labelled group, [BH00288 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00288&paragraph=3&lang=original) is Persian (p = .125). [BH04080 ¶1](https://portlandiator.github.io/PI_browser/?id=BH04080&paragraph=1&lang=original) is Arabic (.075). In the other direction [BH01912 ¶5](https://portlandiator.github.io/PI_browser/?id=BH01912&paragraph=5&lang=original) is Arabic in a Persian-labelled book. We did not reassign any of these after scoring. The two shuffled controls above threshold were [BH00922 ¶1](https://portlandiator.github.io/PI_browser/?id=BH00922&paragraph=1&lang=original) and [BH00245 ¶27](https://portlandiator.github.io/PI_browser/?id=BH00245&paragraph=27&lang=original).

The earlier program cleared the **same whole-word comparison** for only 2 of the 80 new genuine passages. The difference is in sensitivity to word order. The older comparison that accepted nearly everything broke the words themselves in its reference shuffles. We retain it in the record because it shows why the control matters.

## Can the scorer read another leaf?

In [a historical Arabic book](vertical.md) successive lines each supply a small red piece of another work. Spelling is variable and the end of one piece may be the middle of a word. For this test four new single-page Claude sessions transcribed the coloured pieces. The [initial readings](data/order-letters.csv) were kept unchanged, including doubtful letters. Each of the four interior columns gives a genuine candidate, its reversal, adjacent pairs exchanged and a shuffle within each side. We used the actual page order as the intended answer, without assuming the transcription was flawless.

[Princeton, Garrett 366Y](https://catalog.princeton.edu/catalog/9949412153506421) · [21a](https://iiif-cloud.princeton.edu/iiif/2/3e%2Fbb%2F46%2F3ebb467c52e34e33a8624fc23a3198b5%2Fintermediate_file/full/1780,/0/default.jpg) · [21b](https://iiif-cloud.princeton.edu/iiif/2/fa%2Ff6%2F69%2Ffaf669ccb2bb4e84b95d69d5b918a28a%2Fintermediate_file/full/1780,/0/default.jpg) · [47a](https://iiif-cloud.princeton.edu/iiif/2/9f%2Fd9%2F02%2F9fd902ec6472462f865e8d2540dd85bc%2Fintermediate_file/full/1780,/0/default.jpg) · [47b](https://iiif-cloud.princeton.edu/iiif/2/76%2Fbf%2F37%2F76bf379702f543b69817cc47c5221abb%2Fintermediate_file/full/1780,/0/default.jpg)

| Column | Letters | Intended order ranked first? | Against 199 piece shuffles |
|---|---:|:---:|---:|
| 21 · history | 95 | No | .485 |
| 21 · grammar | 70 | Yes | .030 |
| 47 · history | 116 | Yes | .020 |
| 47 · grammar | 96 | Yes | .015 |

Three first places met one part of the [plan](order-plan.md), but only two genuine orders reached .025. **The manuscript test failed its combined requirement.** Reversing the pieces of 47's grammar column also reached .025. The wrong order can pass. These ranks have steps of .005. A difference of one draw can change a borderline decision.

In the known leaf 15, the first transcription identified both intended orders, with .010 for the account of the pilgrim and .020 for the grammar lesson. The second transcription gave .015 and .025. In that second account of the pilgrimage the reversed pieces actually outranked the correct order on the raw score. Changing a few letters can change the decision.

## What it can do

Use this score to compare proposed sequences of **unfamiliar whole words** against the same words shuffled. Preserve repeated phrases as blocks when they came from the same source. Confirm anything promising with independent readers and with a continuation chosen by the rule. A pattern that the machine recognizes may still be a list, a familiar quotation, or an effect of ordinary grammar at the source. Do not use the score alone to dismiss a difficult manuscript or to assign a meaning.

## Reproduction

[Plan](order-plan.md) · [Program by Claude Code](ordered_words.py) · [Experiment](order_check.py) · [Independent replay](order_audit.py) · [All 560 control scores](data/order-controls.csv) · [Summary](data/order-summary.csv) · [All 32 historical readings](data/order-history.csv)

The [second implementation](order_audit.py) reproduced all scores, strict wins and permutation counts using the fixed scoring functions and reconstructed input sequences. It did not call the experiment driver. No test passage shared a 32-letter run with the reference or any of the other 159. Shorter overlaps occur. Repetition of related prose and possible prior knowledge in the readers are separate issues. The p columns use upper-tail counts including ties with one added to numerator and denominator. The historical tests, unlike the prose tests, preserve the fragments because we have no secure word boundaries. A column represents a sample, not 199 independent observations.

```sh
python3 -B order_check.py "$RAW" data "$OUT"
python3 -B order_audit.py "$RAW" data
```

The run also writes a progress copy of the summary. The diagram, if opened from the earlier report, illustrates the first leaf only.
