# Four numbers and four competing words

**No reliable numerical choice.** Starting with 9,783 positions that had at least two plausible completions under [Claude’s overlapping-fragment rule](bridge.md), we tested whether the abjad values of four consecutive words in another author's works could identify the right reading. The [protocol](four-values-plan.md) fixed the direction, scoring and controls before this comparison. "Plausible" means that both fragments met the mechanical requirements, not that a reader found the result grammatical.

The first obstacle was severe. For Bahá’u’lláh the original four-word reading appeared among the candidates at **4 of 214** positions. Even a perfect selector would lose 210. For the Báb it was 225 of 9,503. The two constraints were excluding most good answers before any numbers were consulted.

## How apparent support disappears

There were 49,746 proposals, or 46,333 distinct four-word strings. We compared them with the 1,355,652 four-word stretches within the prepared long works of Bahá’u’lláh and 1,221,294 of the Báb, always using the other author. For the ‘Abdu’l-Bahá control we used both. Count the pair of donor position and proposed string only once within each outside bank, even if proposed for several locations.

| Same words in the same positions | 4 | 3 | 2 | 1 | 0 |
|---|---:|---:|---:|---:|---:|
| Matches using Bahá’u’lláh as source | 371 | 1,270 | 215 | 30 | 0 |
| Matches using the Báb as source | 27 | 8 | 0 | 0 | 0 |

Every one of **1,921** exact sequence matches reused a word in its own position. No proposed reading got the required purely numerical support. This compares normalized spellings. It imposes a demanding condition and is silent on a convention that reuses one or more words directly.

## What happens if the numbers are allowed to repeat every 19?

| Test group | Frequency | Remainders | Reverse | Length | Newly correct | Previously correct, now lost | Adjusted p |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bahá’u’lláh | 2 | 1 | 1 | 2 | 1 | 2 | 1 |
| The Báb | 137 | 74 | 70 | 76 | 16 | 79 | 1 |
| ‘Abdu’l-Bahá | 2 | 2 | 2 | 2 | 1 | 1 | 1 |

The residual method identified a single leader in 8,354 cases in the Báb's works. It **lost 63 correct answers** compared with the ordinary frequency rule. The 999 alternative letter tables lost 53.3 on average. A plentiful supply of numerical matches gave very little reason to trust a particular reading.

The exact rule fell back to frequency in every case. An independent Python recount agreed with the compiled comparison on the zero-support result. The calculations also compare every draw on which a change in accuracy is possible, without wasting time picking a wrong answer among all-wrong options. The original count and all descriptive controls still include these positions.

[All choices](data/bridge-votes.csv) · [Summary](data/bridge-numbers.csv) · [Recount](data/bridge-audit.csv) · [All alternative tables](data/bridge-random.csv) · [Reader](four_values.py) · [Counting routine](four_counts.cpp) · [Next question](wide-plan.md)
