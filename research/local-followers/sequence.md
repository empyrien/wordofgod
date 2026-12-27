# Do three-word expressions help?

[Claude Code’s new program](claude_sequence.py) found a different top choice, with the value **71** in the *Súriy-i-Qáhir*. The published Arabic confirms every selection. Both sets of readers rejected the result. A wider recovery trial showed that **the answer depends on the language and on the comparison**. We have no support for replacing the first reader across the board.

[Plan](sequence-plan.md) · [Thirty masked passages](data/sequence/cards.csv) · [Opening votes](data/sequence/votes-16.csv) · [Full votes](data/sequence/votes-24.csv) · [All selected locations](data/sequence/selected.csv)

## The five highest-scoring works

There are 3,014 candidate openings in the [original study](README.md). Each has 16 selected words and a continuation of eight. We re-examined exactly those candidates, with fresh readers, an additional model, and comparison sets that use every previous assignment of values. The new model estimates how often a word triple occurs relative to what its two pairs would suggest. It gives limited credit to an isolated lucky pair, counts endings and beginnings of words, and penalizes repeated sequences. It uses no specific intended wording. The new test was chosen after seeing the original result.

| Work | Value | First marker | Both readers at 16 words | Both at 24 |
|---|---:|---:|---|---|
| [BH00127](https://portlandiator.github.io/PI_browser/?id=BH00127&paragraph=19&lang=original) | 71 | 1,511 | No | No |
| BH00006 | 211 | 13,074 | No | No |
| BH00010 | 142 | 3,774 | No | No |
| BH00012 | 86 | 1,362 | No | No |
| BH00137 | 46 | 191 | No | No |

Of 2,000 assignments including the traditional one, [1,520 in the word comparison and 1,564 in the letter comparison](data/sequence/test.csv) did at least as well. The traditional assignment needed to be in the first 20 in each. Each reader group accepted all five intact passages in each round. One reader was uncertain about a word-control opening. All 25 non-intact passages were rejected by both groups after the continuations were shown. Each round used six Claude Code sessions of five items, and three Codex readers of two packets each. The openings were [frozen before release of the endings](https://github.com/empyrien/wordofgod/commit/0284e084eccc621905df75ef0883c19bf0611f6d). Only one card out of 30 repeated exactly from the earlier experiment at each length, the same alternative-letter control in BH00014. A different value and location in BH00006 made the first five in both studies.

## A source check on 71

This is an example of the **selection**, not a quotation. In the [opening of this run](https://www.bahai.org/r/212078596), the first marker is ملأ, counted as ملا (40 + 30 + 1). Its next word is الاعلی. The second marker is كان (20 + 1 + 50), followed by في. Later, إنّك qualifies too (1 + 50 + 20). Each is just an ordinary word in the source.

| First six positions | 1,511 | 1,542 | 1,573 | 1,627 | 1,711 | 1,928 |
|---|---|---|---|---|---|---|
| Marker | ملا | كان | ملا | انك | كان | ملا |
| Next | الاعلي | في | البقاء | لو | في | الغافلين |

In the result the word لو, “if”, leads into a string that never supplies a clear conditional construction. The ending repeats انت انت from two occurrences of انك. The [Arabic original](https://www.bahai.org/r/663346011) and the [pinned inventory](https://portlandiator.github.io/PI_browser/?id=BH00127&lang=original) give the same 61 marker–follower pairs in the same order. Occurrences 33 through 56 make this run. None falls across a paragraph. [All 61 positions](data/sequence/qahir.csv) include the publication’s paragraph links by number. The agreement rules out a difference between these two digital versions at those sites. They may share a source.

A [spelling check](data/sequence/spelling.csv) that removes the value of high hamza leaves all 24 positions unchanged for four of the top five. In BH00006 it changes the sixteenth and later selections. The first 15 already fail to cohere. The original comparison keeps that occurrence of hamza. A failure to read one run says little about a different procedure on the same work.

## Would we have detected something real?

At the [simple forced choices](data/sequence/calibration.csv), the true language model chose intact Arabic over a stride-two sample in 995/1,000 and over shuffling in 987/1,000. For Persian it was 999 and 998. Even taking the higher score of the two models on each sample, the worst score was 984/1,000. The much harder test places one true passage against thousands of candidates and requires a win at the same threshold we would have demanded for an unfamiliar reading.

Under the original 100 draws, changing from pairs to triples took Arabic recovery from 39 to 37 in one comparison, 39 to 35 in the other. In Persian the changes were 59 to 58 and 68 to 73. Then we ran **400 further trials per column**, at the predeclared assignment indices 101–500, the same sites and texts for all models. No score was tuned on them.

| Real passage recovered out of 400 | Arabic · words | Arabic · letters | Persian · words | Persian · letters |
|---|---:|---:|---:|---:|
| First reader, Claude Code | 183 | 165 | 249 | 224 |
| Separate pair comparison | 105 | 82 | 145 | 125 |
| New reader, Claude Code | 139 | 147 | 249 | 254 |
| New wins over first | 14 | 32 | 33 | 54 |
| New losses against first | 58 | 50 | 33 | 24 |

Even an identical total can conceal a difference of 66 individual judgments. One of the 400 Persian stride-two trials passed with the new reader under word reassignment. All other new negative controls failed. None of the twelve real-prose cells reached 320. A stronger search should change how much language the selection tests or ask a more specific documentary question. Keeping the most flattering score from three analyses would overstate the evidence.

[All counts](data/sequence/recovery.csv) · [18,000 scored samples and their fingerprints](data/sequence/supplied.csv.gz) · [4,000 maxima](data/sequence/maxima.csv)

## Repeat

With Python 3.12 and NumPy, the first command checks the stored results, including the original two sets of maxima. For the full replay provide the [prepared files](README.md#reproducing-the-study) and a new directory path that does not yet exist. Use the [published XHTML](../order-clues/official.md#reproduce) whose hash begins 238d6921. No model-service call is needed for the numerical checks. The readings are observations.

```sh
python3 -B sequence_audit.py
python3 -B claude_sequence.py
python3 -B replay.py "$RAW" "$NEW" "$BRL"
```

The [reader](claude_sequence.py) was supplied by Claude Code with the [disclosed change](sequence-plan.md). The [driver](sequence.py) checks that a missing join cannot earn a trigram and that a repeated pair across a gap is not penalized. The [recovery script](sequence_recovery.py) requires the previous 2,400 supplied comparisons to match exactly before accepting new results. The CSV inside the gzip file is the uncompressed `sequence/supplied.csv` generated above.
