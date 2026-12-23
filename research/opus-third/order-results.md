# A broken order is easier to detect than a misplaced ending

**All five proposals and the deliberately false join read well in their supplied order.** Two readers agreed that even the false join had connected sense in that order, and rejected both of its rearrangements. This is evidence that the reading task can detect disruption. It also demonstrates how a fabricated continuation can pass that task.

## Keep the question fixed

After the [original census](plan.md) the coordinator used the same 14 cases for two additional panels. The words are unchanged in all three versions of each case. The **exchange** switches the last three units on one side of the boundary with the first three on the other. The **blocks** retain the outside blocks but move the inner five-unit blocks, favoring comparatively familiar adjacencies among 999 attempts. The boundary in continuous prose is ten units from the end. [Complete construction](order-check-plan.md) · [Original order, alternatives and positions](trial/order1/orders.json)

For each question six new, separate Opus 5.6 sessions gave two answers per sequence. One version per case per session. Each fraction counts the cases with two positive answers. These are paired judgments of 14 cases, not 84 independent observations. The second question followed a failure of the first on the very same cases. The changes and their timing are part of the result.

| Question | Cases | Supplied | Exchange | Blocks |
|---|---|---:|---:|---:|
| Does it appear to come from one place? | Ordinary | 8/8 | 8/8 | 8/8 |
| | Proposed joins | 2/5 | 3/5 | 1/5 |
| | Constructed negative | 1/1 | 1/1 | 1/1 |
| Is the sequence intelligible as written? | Ordinary | 8/8 | 1/8 | 0/8 |
| | Proposed joins | 5/5 | 1/5 | 0/5 |
| | Constructed negative | 1/1 | 0/1 | 0/1 |

The first question failed the minimum contrast of four ordinary passages. One reader even described a passage as scrambled while reporting one place. [Panel 4, R010](trial/readings/panel-4.csv) · [All decisions, including the stricter count](trial/order1/results.json). Requiring no unattached words gives 8/8, 4/8 and 5/8 on the ordinary prose, still below the required gap against blocks. No answers were changed.

The [second question](read-in-order-plan.md) requires grammatical and semantic sense without repair. It passed the sensitivity check, with an advantage of seven cases over small exchanges and eight over blocks. The first reading pair had agreed on the sense of Q005 and Q009. Q005 remained intelligible with a small exchange too. **Only Q009** met the full additional filter. Both in-order readers recognized it. The join falls within [Qur’án 59:21](https://quran.com/59/21), and [setting aside the repeated portion of one transcript](tail.md) removes it. Recognition was also reported on Q005 and Q013. No example received the main test of a further ten words. See [why](passages.md). The constructed negative Q001 stays a false positive for the sense check even with recognition set aside. [Cards](trial/readorder/) · [Results](trial/sequence.json) · [Readers' own accounts](trial/readings/)

For comparison the [fixed frequency model](sequence_cost.py) took adjacent pairs and triples in 5,824,552 training words from 12,261 records, excluding 20 families. It put all five proposals and Q001 first. For Q001 it had seen 27 of 30 triples elsewhere. Of the ordinary examples, the supplied version was sole best in five, tied for best in one, and was beaten by an exchange and a block rearrangement once each. [Full scores](trial/cost1.json). Neither words that sound fluent nor word groups widely attested in their local order guarantee the two ends once belonged together. No significance test was planned on this selected diagnostic.

## Force the evidence to extend across the whole middle

Take two real sentences with the same middle M. Compare the actual pair of passages with their exchanged endings.

```
       A M X      B M Y          A M Y      B M X
```

When M has seven words, a group no longer than eight cannot reach both sides. The two arrangements contain the very same shorter sequences counted with repetitions, even at the external edges. This eliminates the advantage available to a score made by simply summing over local runs. [Plan](both-sides-plan.md) · [Selection counts](trial/both1/summary.json) · [Source words](trial/both1/calibration.json) · [Audit](check_sides.py)

From 12,240 records, 830 Báb and 14,844 Bahá’u’lláh pairs passed the local criteria. A deterministic sample of eight for each author was shown to two separate readers. The task permits equal or undecidable. The comparison needed both readers right in at least **12 of 16**. They got **11 of 16** together, four of eight for the Báb and seven of eight for Bahá’u’lláh. Individually they got 12 and 11. Both reported the wrong pairing on one. Recognition affected two pairs. Nine were jointly correct without recognition. A separate weighting by rare words ranked ten originals higher, one switch higher and five tied. No choice received extra credit for matching the other procedure.

### A wrong answer worth keeping

Both readers thought an accusation of deception should continue with a statement of disavowal. Both attributed the other opening about the perfection of light to the plural address. Their choices would give the wrong completions after the same list of witnesses.

| Word or words after فاشهد الله و ملائكته و انبيآئه و | What the copy shows |
|---|---|
| عباده المؤمنين | [BB00031 ¶27](https://portlandiator.github.io/PI_browser/?id=BB00031&paragraph=27&lang=original), [Princeton 2, 170v, lines 8–10](https://iiif-cloud.princeton.edu/iiif/2/20%2Fb1%2F3f%2F20b13f7525a247688d43a942db134de2%2Fintermediate_file/full/full/0/default.jpg). |
| رسله | [BB00337 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00337&paragraph=5&lang=original), [Princeton 3, 58r, line 4](https://iiif-cloud.princeton.edu/iiif/2/de%2Fe9%2Fde%2Fdee9def390da4c35bc0e14f148143605%2Fintermediate_file/full/full/0/default.jpg). |

Separate readings of the images support both endings. One archive reference may represent the same underlying witness as the transcription. The important constraint here is the observed order. [Protocol](ink-plan.md) · [First reader](trial/readings/bind-1.csv) and [second reader](trial/readings/bind-2.csv).

Six of the earlier cases also permitted this exercise. Both recovered the recorded pairing in the two negatives, one attested case and one of the three proposed joins. On one proposed join they both abstained. On **Q007** both chose the artificial cross. An affirmative and negative about bāʾ make an especially appealing contrast, but they come from distinct runs. [Explanation and Arabic](passages.md) · [All six including exclusions](trial/both1/early.json) · [All 22 paired decisions](trial/pair-results.json).

The [longer-context test](more-context.md) consequently asks how much is gained by seeing more of the words on either side. The [isolated test](read-alone.md) asks how many switches still read fluently if the competing choice is hidden.
