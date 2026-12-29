# Reading actual directions on the page

The [second search](page.md) looks for the act of writing near a word for physical layout. The first [material study](findings.md) is separate. Among 831 candidates across three authors, 379 were shortlisted from the Báb and Bahá’u’lláh. Most false leads are ordinary language about what is written, who is present or what a shape signifies.

Two AI readers worked separately with numbered excerpts, without the identifiers or a list of desired findings. The sample comprised all 83 grade 3 and 17 grade 2 candidates, plus 12 lower-ranked candidates about a margin, an interlinear space or a figure's centre. Shuffle the 379 [shortlisted rows](evidence/shortlist.tsv) using Python `random.Random('ink25').shuffle(rows)`, number from one, then select the grades and types. Each reader classified literal writing directions and separately indicated a sequence of actions. This was a targeted review. It does not estimate prevalence or replace a scholarly reading of the page.

**They agreed on 15 literal, 89 other and three possible cases.** Five classifications differed. Both saw a sequence in five windows. Two of those describe the same order of actions on green silk. A third concerns questions and answers. Two point to the already attested circular arrangements.

| Location | What the readers saw | Limit |
|---|---|---|
| [BH11677 ¶6](https://portlandiator.github.io/PI_browser/?id=BH11677&paragraph=6&lang=original) | Read the circle and then the prayer inside its central figure. | A recitation order with a named object. |
| [BB00001 ¶1098](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1098&lang=original) | Engrave the Throne Verse first and names second on round agate. | A placement order. See the [previous comparison with published commentary](../index-table/circle.md). |
| [BB00032 ¶66](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=66&lang=original) | Write nineteen words in the first surrounding circle. | Both saw a literal instruction. Only one classified this as an order of actions. |

None of these observations supplies a general way to select the next word of unrelated prose. A useful direct check would require a specific object, its inscription and an instruction referring to that very object.

[Paired judgments](evidence/reader-pairs.csv) · [Rates](evidence/base_rates.tsv) · [13 artificial checks](evidence/controls.tsv) · [All totals](evidence/results.json). Run `python3 -B page.py RAW OUT` on the prepared files. Reader judgments are archived observations.
