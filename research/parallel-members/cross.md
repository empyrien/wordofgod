# Would two lists form a sentence if we read across them?

A useful check is to separate phrases that are already meaningful. For example, put four verbs on one line, with the four objects they took on the next. Can we put them back together? In the Bahá’u’lláh collection the rule did that quite well. When the two lists were **actually written apart**, there was little to distinguish their correspondence from the same test using a list from a different work.

Claude Code proposed the rule, wrote the [program](crosswise.py) and supplied its checks before I ran it on the corpus. [Decision rules](cross-plan.md) · [Exact results](data/cross.json) · [Locations, including exclusions by split](data/cross.csv).

| Collection | Rejoined controls, families | Won strictly | Real lists, families | Real lists, pairs of series | Won strictly | Rotation p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Báb | 243 | 64.5% | 38 | 73 | 35.5% | .1065 |
| Bahá’u’lláh | 1,377 | 73.2% | 139 | 156 | 29.7% | .1425 |
| ‘Abdu’l-Bahá | 1,626 | 54.0% | 165 | 178 | 30.8% | .0525 |

A win means the ordinary correspondence beat **every cyclic shift of the second list** using word associations from other families. Percentages weight each family equally. A win is for a list, without counting individual pairs as independent trials. The p column tests the mean advantage over all shifts by family, a different statistic. The Báb’s 38 families fell below the 40 needed to proceed. Include their scores for auditing only.

In Bahá’u’lláh the mean advantage in log association was **0.0194**, against **0.0161** for pairs from unrelated families. The difference of 0.0033 fell well short of a quarter of the 0.8669 advantage on the rejoined controls. In ‘Abdu’l-Bahá the comparison was 0.0262 against 0.0249. None qualified for reading. I kept the continuations closed. We can set aside the claim that this procedure commonly reconstructs a connected reading. It could miss a single example of a deliberate rhetorical pairing, particularly one with a new use of two words.

Run `python3 -B crosswise.py` and then `python3 -B match_lists.py "$RAW" data` from this directory with NumPy installed. The comparison uses 8,260,110 word positions and 168,603 normalized forms. Positions a and b start at one in the numbered paragraph and point to the first retained word of each series.
