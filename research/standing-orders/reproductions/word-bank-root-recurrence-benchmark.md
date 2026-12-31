# Synthetic root-recurrence benchmark

The benchmark generates annotated root sequences in memory. Its reference is the root-recurrence section of *Reproduction of the Arabic word-bank and root-recurrence pilots* (2026-12-09). It uses generated tokens, root labels, target queues, and scoring examples. The prayer comparison below draws on the report’s aggregate results.

## Run the benchmark

From the repository root, use Python 3.9 or later.

```sh
python3 research/standing-orders/reproductions/word_bank_root_recurrence_benchmark.py
```

Compare stdout with [the expected output](word_bank_root_recurrence_benchmark.expected.txt).

## What the controls measure

- The length sweep holds vocabulary and uniform root proportions fixed. The vocabulary sweep holds source length fixed, gives each realized root an equal count, and uses the same target queue capacity for every root. The refrain sweep inserts additional copies of a four-root sequence by replacing equal-length filler, holding source length and realized vocabulary fixed. These replacements change how strongly the refrain roots dominate the text.
- The shuffle varies the order of assigned source roots while holding each root’s count, the source surfaces, and the target fixed. For a root with source count `s` and target count `t`, those counts fix its `max(s - 1, 0)` recurrences and `min(max(s - 1, 0), t)` emissions. Coverage and the set of emitted target positions are therefore invariant. Continuity can change when the emitted positions arrive in a different order. So can the eligible eight-token windows and their scores.
- The benchmark implements the reported cursor, coverage, continuity, and copy exclusion rules. For the synthetic coherence proxy, each eligible eight-emission window scores the share of its seven adjacent word pairs that occur as neighbors in the constructed reference sequence. The script averages those shares. Reproducing archived millibit scores would require the frozen word-bank scoring implementation. The shuffle checks measure sensitivity to source order and use a different randomization from the report’s stratified root relabeling.

## Synthetic results

Doubling the 96-token baseline to 192 tokens dropped coverage from 72/72 to 72/168 as the target queues ran out. At 96 tokens, reducing the vocabulary from 24 roots to 12 dropped coverage to 36/84. A 96-root vocabulary produced zero recurrences. Inserting nine refrain copies at the 96-token, 24-root baseline kept the denominator at 72 and reduced emissions from 72 to 43.

Continuity detected source-root order in synthetic data. In the gapped-target control, ordered input emitted six forward-adjacent steps out of seven. Across 128 shuffles, the maximum was three out of seven, with exactly the same emitted positions. With a contiguous target, the eight-emission window matched a target copy and was excluded. Shuffling the source roots made that window eligible in all 128 draws.

## Prayer 35 and Prayer 28

Both prayers were scored over 144 normalized tokens, so total input length cannot explain their coherence difference. Prayer 35 had 53 assigned-root recurrences versus 51 for Prayer 28, yet it emitted fewer tokens against both targets (9 versus 10 for Tablet 8 and 11 versus 14 for Tablet 5). Recurrence totals alone leave both the number of assigned tokens and the realized root vocabulary undetermined. Root frequencies, repeated refrains, and the capacity of the matching target queues could affect which words the scorer saw. Root order could affect how those words were arranged.

All four paths had zero forward-adjacent steps. Prayer 35’s higher coherence came from two and four eligible windows, compared with three and seven for Prayer 28. Those windows can overlap, and every Holm-adjusted p-value was 1.000. The published coherence gap between Prayer 35 and Prayer 28 remains unexplained.
