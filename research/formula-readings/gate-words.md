# Can a gate number recover a word?

**Two words out of 133 in a second book, both in the same unit.** These are بعث, resurrection, at II.11 and ميزان, balance, at II.13. They are central topics of those chapters. They do not form a continuous reading.

| Source of the choice | Exact matches with Persian exposition | Mean after shifting | Exact upper tail | Largest upper tail on dropping a unit |
|---|---:|---:|---:|---:|
| The same book’s Arabic rubric, the control | 5 / 133 | 0.263 | .00000767 | .000146 |
| The Arabic Bayān | 2 / 133 | 0.158 | .05263 | 1 |

Both results were unchanged after masking shared three-word runs. In the ten further positions of the unfinished Persian ninth unit there were no matches with either source at **any** offset. Check [the forecasts](data/gate-forecasts.csv), [the choices on both sides](data/gate-pairings.csv), [every offset](data/gate-rotations.csv) and [each omission](data/gate-evaluation.csv).

### What was predicted

Claude Code proposed keeping one word per numbered chapter of the Báb’s two Bayāns. The [plan](gate-word-plan.md) fixes the three text panels, the rule for selecting a word and the threshold .001. We used the [143 separately identifiable positions](gates-map.md) and [saved the predictions](https://github.com/empyrien/wordofgod/commit/341c5055712ce929f0fed739d34d0239a07239b5) before scoring. This separates the program steps. The books themselves have been studied before.

Take the most frequent eligible word in a chapter after excluding words occurring in more than five different chapters and removing labels and numbers. When several words have the highest count, keep the first, never the one that would make a better sentence. Each side makes its own choice. Compare the same letter sequence after limited spelling normalization. Keep the Arabic rubric within the Persian work out of the Persian explanation. A blank cannot match another blank.

* At [Arabic II.11](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=28&lang=original) and [II.13](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=30&lang=original), each selected form occurs just once. The choice was from 12 and 8 equally frequent forms. In the corresponding [Persian explanation of resurrection](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=277&lang=original) and [of the balance](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=297&lang=original) the winners occur 12 and 17 times.
* In **100 of 133** Arabic gates, and **58** Persian explanations, a tie put the decision in the hands of the earliest word. The short Arabic directions and the long Persian explanations offer different opportunities for repetition.
* Using the Persian work’s **own** headings gave the matches بعث (II.11), ساعت (II.18), مساجد (V.2), ضرب (VI.11), چاپ (VIII.7). A rare word in a heading can anticipate what the exposition repeatedly discusses. This is a useful positive control and a poor way to choose every word in a sentence.

Under independent circular shifts within the seven complete units, there are 19⁷ = 893,871,739 combinations. In the Arabic comparison only unit II contributed matches at any rotation. At offset zero it gave two, at offset seven one and elsewhere none. The entire upper tail is therefore **one chance in nineteen**. The result cannot be replicated by leaving out that unit. The very low probability in the first row of the table measures alignment of headings with their own text.

### A reason to question the addresses

The result for چاپ, printing, drew attention to a difference of order. The Persian text’s seventh heading in VIII discusses printing, while the Arabic seventh is about prayer and dress. At the [doubled tenth](gates-map.md) in Arabic IX the first part mentions print and the second mentions purification. The [program’s two picks](data/gate-tenth.csv), استطعتم and شاء, neither recover the Persian طاهر. The [follow-up](gate-shift.md) tests whether this mismatch predicts a longer displacement. The earlier [retrieval study](../bayan-gate-retrieval/README.md) confirms that a matching number need not introduce the same subject.

### Replay

Use the [prepared inputs](README.md#replay) and an empty output directory. [Scorer](gate_words.py). The frequency filter uses II–VIII alone. For IX the triple mask compares within IX. A phase-specific mask is computed from all contiguous triples before applying any word exclusions. It sees the shared vocabulary without the alignments. The ordinary forecast uses only the predictor’s words.

```sh
python3 -B gate_words.py RAW OUT predict
python3 -B gate_words.py RAW OUT score
```
