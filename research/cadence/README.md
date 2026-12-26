# The last word of each paragraph

**No candidate reading here. The test also missed too much real prose.** Starting at paragraph one of each text, take each paragraph's final written word. Can readers follow six successive endings as one thought, then follow the next six? This uses the published paragraph breaks. They need not be original divisions of the work.

The [two Tablets](../one-volume/inspection.md) have 58 and 91 paragraphs. These yield 9 and 15 complete groups. The same rule made 121 more groups from 40 other records among the 60 matched by the generator. Each group went to two AI readers. Two other sessions saw the same words in a fixed scrambled order. Twelve ordinary passages with their own permutations tested the readers. None of the 157 comparisons was an identical permutation.

| Six written words | Readings | Either reader found a clause | Both did | Same two roles | Same thought too |
|---|---:|---:|---:|---:|---:|
| Ordinary passage | 12 | 11 | 10 | 8 | 7 |
| Same words shuffled | 12 | 2 | 1 | 0 | 0 |
| Endings of the two Tablets | 24 | 0 | 0 | 0 | 0 |
| Same words shuffled | 24 | 0 | 0 | 0 | 0 |
| Other endings | 121 | 0 | 0 | 0 | 0 |
| Same words shuffled | 121 | 0 | 0 | 0 | 0 |

An initial reading counted partial clauses. To pass, the readers also had to identify the same relation in the same positions. Two more assessments of their glosses then had to agree about meaning. Both the role and the meaning requirements cost us genuine passages. Even removing both **would leave all 145 proposed readings without a single yes**. No successive pair qualified. The 7 of 12 benchmark falls below [the fixed 9 of 12 gate](ballots.md). There is no significance test here. Disagreement about the grammar of an incomplete phrase can be quite reasonable.

## Reproduce

Use the [record files](../../READING.md) and Python 3.9 or newer. All temporary paths below must be new. From the repository root run

```sh
cd research/cadence
python3 -B proof.py ../../.work/raw /tmp/cadence-trial
python3 -B decks.py /tmp/cadence-trial /tmp/cadence-split
cmp /tmp/cadence-split/manifest.csv evidence/manifest.csv
python3 -B judge.py /tmp/cadence-glosses
python3 -B judge.py | cmp - evidence/verdict.json
```

[Generator](proof.py) and [method](method.md) by Claude Code. I prepared the panels and score. Sessions x and y used GPT-6.2 Sol and GPT-6.1 Sol respectively in opposite orders, one batch per session. Gloss raters 0 and 1 used fresh sessions of the same two models. [Raw ratings](evidence) contain invented or fragmentary glosses for all cards, including scrambled negatives. They must not be quoted as translations. Recognition was reported on two ordinary cards. AI judgments share training and the 24 focal tiles share just two sources. The power exercise describes hypothetical independent cases. Neither its idealization nor a larger number of cards can replace independent validation.
