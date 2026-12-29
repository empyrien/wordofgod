# Protocol: the Báb’s changed words in looser Qur’ánic paraphrase

Written on 15 December 2026, after tuning the aligner on the development chapters (odd-numbered chapters and chapter 14) and before any held-out chapter (the other even-numbered chapters) was aligned with it. [`frozen.sha256`](frozen.sha256) holds the hashes of `loose.py` and `score.py` as they stood when this protocol was written.

## Question

The [changed-word reading](../changed-word-reading/README.md) kept only Qur’ánic runs with exactly one substituted word and no gap. Its replacement words did not form a sentence. It named “looser paraphrase that an alignment of exact runs cannot see” as still open, with the reworking of Qur’án 17:42 in chapter 27 as the example. This study asks the same question of the looser paraphrase: read in manuscript order, do the words that the Báb puts into a Qur’ánic sentence when he changes two or more of its words form connected Arabic?

## Text

INBA 3 as typed, corrected at the twelve places that the photographs showed the typist had restored (the corrections of [`rerun.py`](../disputed-runs/rerun.py)), as the [disputed-runs study](../disputed-runs/README.md) asks of any rule that counts added or dropped words. The Qur’án file and the spelling rules are those of the changed-word reading.

## Alignment (frozen in `loose.py`)

- Seeds as in the earlier study: three equal words in a row, or four equal words round one free position.
- From each seed, gapped extension in both directions within three diagonals: +1 for an equal word, −1 for a different word, −1.5 for a word on one side only. A direction stops when a whole row falls more than 4 below its best; ties go to the longer path if it ends on an equal word.
- A segment is kept when it has at least six equal words holding at least sixteen letters, at least two differences (substituted, inserted or dropped words), and equal words make up at least 60% of its commentary words. Best score first; no commentary word in two segments.
- **Changed words** are the substituted and inserted commentary words of a kept segment. One is set aside when it differs from its Qur’ánic word only by spelling (the earlier rule, or equal once a leading conjunction, *lām* or article and the long vowels are removed), when it is one Qur’ánic word that the Qur’án file splits in two, or when the five commentary words centred on it stand three or more times in the commentary.

Development check: the rule finds 17:42 in chapter 27 («باباً … لابتغيتم») and 60 segments in the 57 development chapters, with 111 changed words kept.

## Sequences and scores (frozen in `score.py`)

- **Primary:** the kept changed words of the held-out chapters, substituted and inserted, in manuscript order.
- **Secondary:** the substituted words only.
- **Comparison:** the Qur’ánic words that the substituted words replace, in the same order.
- **Join score.** Each segment gives a block of one or more changed words in their own order. Neighbouring words inside a block are the Báb’s own inserted phrase and stand in the commentary by construction, so only the joins between places count: the last word of one block and the first of the next, scored as attested when the pair stands side by side anywhere in the Qur’án or the commentary (the reference pairs of the earlier study). The null shuffles whole blocks 9,999 times (seed 4662). One-sided p. Two sequences are tested (primary, secondary), so the threshold is .025 each (Bonferroni).
- **Power.** The same score on contiguous runs of the Arabic *Kitáb-i-Aqdas*, which is outside the reference pairs, cut into blocks of the observed sizes, at 200 random starting points (seed 4662, 999 shuffles each). A second check puts a 16-word run of the *Aqdas*, one word per place, at a random point in the primary blocks.

**Changed on the development data before freezing.** A first draft scored every neighbouring pair, as the earlier study did with one word per place. On the development chapters it gave p = .0001 for the primary sequence and for the comparison list too, because words inside one paraphrase are adjacent in the commentary or the Qur’án. That draft was replaced by the join score above, which gives p = .57 on the development chapters. Power there: .82 for a whole sequence of Arabic prose, .06 for a planted 16-place run.

## Readers

Two Claude Opus 5.5 subagents with no tools, no access to this repository and no labels each get five unlabelled lists in a random order fixed by `score.py`: the primary sequence, three shuffles of it (whole places shuffled, so an inserted phrase stays together) and the comparison list. Each rates each list 0–3 for connectedness, names the most connected, translates the one it names and says whether any list states an action and its object.

## What counts

- **For a hidden sentence:** the primary or secondary join score passes .025, **and** both readers name the primary list as the most connected. Either one alone is reported as a lead, not a result.
- **Against:** neither score passes and neither reader names the primary list. This is reported with the power figure, which says how large a sentence the test could have missed.
- Anything noticed in the words after the scores are run is labelled as noticed afterwards.

## Not part of this test

A search of Bahá’u’lláh’s writings for the changed phrases, and readers who are people. The development chapters’ words were seen while tuning and are not scored.
