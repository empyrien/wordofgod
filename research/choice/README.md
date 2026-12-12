# Can letter values help put two words back?

We hid one word in each of two passages from the same work and offered both missing words. The words had the same length and final letter. A model using local language and spelling patterns assigned the two words correctly **90.479%** of the time. Adding Eastern abjad raised that to **90.500%**, a net gain of three correct assignments in 14,226 trials, allowing half credit for ties.

The more sensitive question was how much probability the model gave the right assignment. Adding abjad reduced average log loss from 0.312308 to 0.310379 bits per pair. A 50–50 guess costs one bit. The saving of **0.001930 bits** had a 95% interval of **0.000913 to 0.003037** when resampling entire evaluation records. Only two of 199 randomly reassigned alphabets improved the model as much. Eastern abjad ranked third of 200, meeting the [advance rule](protocol.md). The gain is small and does not establish that the authors chose words to satisfy numerical constraints.

## How the comparison works

We used [pinned PI Browser originals](../partial-inventory/README.md) catalogued as Arabic or Persian for the Báb and Bahá’u’lláh. The [sampler](sample.py) assigns whole normalized works to separate groups. It used 4,702 records to count word combinations, 1,552 for fitting and 1,543 for testing. Of 19,035 proposed test pairs, 14,226 from 1,192 records survived. We rejected a pair if **either** arrangement completed a five-word window found in either earlier group. Shared shorter phrases, related versions and authorship or language ambiguities can remain.

Each blank has two visible words on each side. Switching the answers preserves their combined frequency and length. The [model](study.py) compares the assignments using counts of neighboring words, including words two places apart, the immediate three-word phrase, shared letters and matching two-letter beginnings and endings. The additional features measure how close the two word values are on a log scale, equality, matching remainders modulo 9 and 19, and sums divisible by 19. Each mapping gets its own fit. Of 199 shuffled mappings, 150 improved the baseline, with a median saving across all 199 of 0.000292 bits. The rank describes these particular encodings. Natural languages give letters different functions and frequencies, so it is not a probability of authorial intent.

| Evaluation subset | Records | Pairs | Baseline accuracy | With abjad | Bits saved per pair |
| --- | ---: | ---: | ---: | ---: | ---: |
| Arabic | 1,049 | 12,639 | 90.545% | 90.573% | 0.001937 |
| Persian | 143 | 1,587 | 89.950% | 89.918% | 0.001871 |
| Báb | 110 | 5,046 | 86.405% | 86.494% | 0.001951 |
| Bahá’u’lláh | 1,082 | 9,180 | 92.718% | 92.702% | 0.001918 |

These are two views of the same pooled test. Each pair carries equal weight, so long works contribute more. The interval conditions on a fixed fitted model and split. [Full measurements and shuffled scores](results.json)

## Checks chosen after seeing the result

- **Keep letter values in their original range.** Shuffling separately within units, tens and hundreds and fixing 1,000 put Eastern abjad eighth of 200. The median shuffled gain rose to 0.000794 bits. [Code](sensitivity.py) · [Results](sensitivity.json)
- **Separate magnitude from arithmetic.** Log-distance alone saved 0.001049 bits (95% interval 0.000379 to 0.001642). Equality and modular features alone saved 0.000848 (−0.000052 to 0.001800). The latter interval includes zero.
- **Strengthen the spelling controls.** We added initial-letter and definite-article comparisons, distinct-letter counts, and interactions between candidate spelling and short neighbors, including و and تو. Adding abjad still saved 0.001459 bits (0.000416 to 0.002583), while accuracy fell from 90.672% to 90.654%. [Code](diagnose.py) · [Results](diagnose.json)
- **Change authors.** Applying the fitted models unchanged to 6,707 pairs from 1,106 ‘Abdu’l-Bahá records in the same test bucket saved 0.000678 bits (−0.001730 to 0.003012). This comparison cannot settle whether the effect transfers. No answer was shorter than three letters. Requiring all visible words to be at least three letters left just 883 original test pairs, with a saving of −0.001854 bits (−0.007461 to 0.004121). [Code](transfer.py) · [Results](transfer.json)

The experiment measures preference between two supplied assignments. The alternatives need not be synonyms or equally grammatical. A stronger language model could absorb more of the observed gain. No hidden text, prescribed arithmetic rule or independent replication follows from these results.

## Reproduce

From the repository root, use the [pinned collection](../partial-inventory/snapshot.json). The archived run used Python 3.9.6, NumPy 1.26.4 and SciPy 1.13.1. The protocol was frozen locally before scoring, SHA-256 `e38ce8e0e214d0f93a859db3ff0f816e2bae4cefd34caaca25a5af6cf18e8a96`.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
collection=../PI_browser/data/collection
out=$(mktemp -d)
python3 -B research/choice/check.py
python3 -B research/choice/study.py "$collection" "$out/results.json"
python3 -B research/choice/sensitivity.py "$collection" "$out/sensitivity.json"
python3 -B research/choice/diagnose.py "$collection" "$out/diagnose.json"
python3 -B research/choice/transfer.py "$collection" "$out/transfer.json"
```
