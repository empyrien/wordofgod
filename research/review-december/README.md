# What to use from pull requests 5 through 10

**A new result from the manuscript questions.** In the [Commentary on “All Food”](../reading-checks/README.md), the order of the faculties reverses while the devotions stay in sequence. Compare the [Persian gap](../reading-checks/order.md), the [two Arabic passages by Bahá’u’lláh](../reading-checks/parallel.md) and the [exact two-column search](../reading-checks/paired.md). The combined register holds 825 earlier rows, 227 submissions and 53 follow-up checks.

**Best next reading.** Start with [a possible solution for Áminah](../aminah/README.md), [how much of a gate can be restored](../voice-order/README.md), and [the difference between arithmetic and readable words](../four-amounts/README.md). These follow up questions in the submitted studies. The results concern the original Arabic and Persian. No additional connected guidance has been demonstrated.

The six submitted heads are in the history of this research branch. The [cumulative submitted tree](https://github.com/empyrien/wordofgod/tree/1bad006e697cffd7b3c22550dea96a5582e57e5e) already includes 8 and 9. We integrated that chain once, plus the three drafts. We kept the earlier 825 register entries and added the 227 submitted entries in 47 series without recounting the shared ancestor. Those include negative results and stopped attempts. The integration retains the existing public homepage. Inclusion in the research record does not endorse every interpretation or publish the work to the main site.

| Pull request | What we retained | What the numbers support |
|---|---|---|
| [5](https://github.com/empyrien/wordofgod/pull/5) · draft | [Synthetic root benchmark](../standing-orders/reproductions/word-bank-root-recurrence-benchmark.md) | Exact expected output reproduced. In the planted gapped example 6/7 forward steps are adjacent, versus at most 3/7 in 128 shuffles. Coverage alone can be explained by queue capacities. |
| [6](https://github.com/empyrien/wordofgod/pull/6) · draft | [Correction to the word-bag controls](../word-bags/protocol.md) and [check](../word-bags/check_decoy_ranks.py) | Sorting reordered 12 of 19 decoys. All four rank distributions changed even though the pooled values agree. The mean spread rose from 627.63 to 693.42. Keep the historical score with this limitation. |
| [7](https://github.com/empyrien/wordofgod/pull/7) · draft | [Book of Talismans source note](../book-of-talismans.md) | The 14 distinct Qur’ánic initials total 693, the eleven given names 662. The article accounts for 31. The separate difference 2052 − 2041 is 11. These are reproducible calculations, overlapping earlier [work on stated operations](../letter-instructions/README.md). No second sentence follows from them. |
| [8](https://github.com/empyrien/wordofgod/pull/8) | [Changed words](../changed-word-reading/README.md) and [forty-two verses](../forty-two-verses/README.md) | The 28 changes in the reserved chapters yield 3 attested joins of 27, against 4.00 expected. Only 26 of 111 typed chapters have exactly 42 marked units. Counts depend on which marks one treats as boundaries. |
| [9](https://github.com/empyrien/wordofgod/pull/9) | 43 studies including [modes](../names-modes-rhyme/README.md), [instructions](../letter-instructions/README.md), [riddles](../number-riddles/README.md) and [shadda](../doubled-letters/README.md) | The repeated endings transfer across books. Many numbers have explicit objects. The live “previously seen” screen in the shadda study changes its own sample. Use the [repaired replay](../doubled-letters/replay.md). |
| [10](https://github.com/empyrien/wordofgod/pull/10) | [Recipient clues](../recipient-clues/README.md) | 671 exact on **847 predictions**, among **3,336** held-out Tablets. 806 share at least a name. In 2,539 works without a catalogue recipient there were only 127 calls. Of 22 checked copies just three headings named someone, with one exact agreement. Do not assign identities to the other Tablets on this evidence. |

## What was actually rerun

On a separate checkout of the submitted head, 56 entry-point invocations completed. [Replay script](replay.py) repeats the selection in a temporary directory from the same Git revision. [Results](results.json) record the invocation list and every changed file with SHA-256 before and after. The second run matched the first run on all eight differences. These are selected computational checks. They do not constitute a review of every study, a new blind reading of the manuscripts, or an independent repetition of the human or model judgments.

* Fourteen commands for PR 8 include the alignments, held-out test, transfer, quotation comparisons, manuscript scoring on the stored readings and chapter census. No tracked output changed.
* The other 42 invocations cover the recipient study and selected studies of names, arithmetic, letters, modes and photographs. Three files have small numerical discrepancies. In five-modes-rhyme the prayer mean R2 moves from 0.0731 to 0.0732. In name-code the expected counts 3.66, 21.47 and 1.93 move to 3.67, 21.46 and 1.94 respectively, with additional floating-point differences in the tails. These do not change the decisions. The original results are preserved.
* Five files change in doubled-letters because the search treats links in newly written evidence as prior knowledge. The main first-stage count falls from five to one and the item numbers change. The final scoring code can still reproduce its totals using the recorded judgments. That is why checking only the final result would be unsafe. The [fixed index](../doubled-letters/prior.json) reproduces eleven files byte for byte. It was reconstructed after the discrepancy appeared. It cannot establish precisely which evidence the original readers had seen.

## Reproducing the review

Use a full Git checkout containing 1bad006e697cffd7b3c22550dea96a5582e57e5e. We used CPython 3.12.14. The [PI collection](../partial-inventory/README.md) is pinned to c6ce6b98de1e26023a5470980303ed132289d5c9. Set COLLECTION to its data/collection directory. Also supply the Afnan Library's typed [INBA 3](https://www.datocms-assets.com/74307/1662988390-inba-typed-bwc-003.doc) and [INBA 29](https://www.datocms-assets.com/74307/1662988693-inba_typed-bwc-029.doc) exported by macOS textutil, and [quran-json 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json). The script checks all three file hashes. The two source studies specify the editions. No third-party volumes are redistributed.

From the repository root, with the inputs outside the tracked tree, run the following.

```sh
textutil -convert txt -stdout "$DOC3" > "$WORK/inba3.txt"
textutil -convert txt -stdout "$DOC29" > "$WORK/inba29.txt"
python3 research/review-december/replay.py "$COLLECTION" "$WORK/inba3.txt" "$WORK/inba29.txt" "$QURAN" > "$WORK/review.json"
diff -u research/review-december/results.json "$WORK/review.json"
python3 -B research/doubled-letters/replay.py "$COLLECTION"
python3 research/standing-orders/reproductions/word_bank_root_recurrence_benchmark.py > "$WORK/root.txt"
diff -u research/standing-orders/reproductions/word_bank_root_recurrence_benchmark.expected.txt "$WORK/root.txt"
python3 research/word-bags/check_decoy_ranks.py
```

The [source note](../book-of-talismans.md) contains its own arithmetic assertions. For the current research handoff use the [ranked findings](../landscape/README.md), [one-line map](../landscape/map.md) and [methods ledger](../methods.md). In particular, preserve evidence about ordinary grammatical structure when evaluating candidate hidden language.
