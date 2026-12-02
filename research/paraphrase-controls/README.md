# How much does the chapter order contribute?

The six-chapter path through the Báb’s commentary could look unusual in a shuffle that places very different parts of the work next to one another. Related source passages may be clustered simply because neighboring chapters discuss related subjects. Before generating these follow-up scores, we fixed two smaller neighborhoods. We reuse the original four-word matching rule, maximum step of sixty Qur’án verses, three search ranges, and longest-path statistic over all eligible chapter starts. Within each search range, shuffle chapters only within consecutive groups of three, then repeat using groups of five. Start each group at the beginning of its search range and keep the last, possibly shorter group. Each test uses 9,999 shuffles and counts ties. These are sensitivity checks proposed after the six-chapter path had been seen. [Discovery protocol](../bab-sequences/protocol.md)

| Which chapters can trade places? | Shuffles yielding six or more | One-sided p |
| --- | ---: | ---: |
| Whole discovery ranges, original comparison | 111 of 9,999 | .0112 |
| Groups of five neighbors | 151 of 9,999 | .0152 |
| Groups of three neighbors | 743 of 9,999 | .0744 |

The most local comparison exceeds the .05 threshold. Allowing only three neighbors to trade places leaves many more rearrangements with a progression at least six chapters long. The Arabic phrases and their order can be verified directly in the two witnesses. The probabilities concern chapter order under the specified comparisons. [Six source passages in both copies](../bab-sequences/README.md) · [Distributions for both local comparisons](results.json)

Use the two input editions specified in the discovery report. From the repository root, run the following command.

```sh
python3 research/paraphrase-controls/local.py inba003.txt quran.json neighborhood-results.json
```
