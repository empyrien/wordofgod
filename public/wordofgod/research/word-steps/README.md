# Can a word’s abjad value point to the next word?

**Using the last digit of each word’s value produced a statistically significant result twice. The same advantage survived destroying the word order.** The comparison rewarded a feature of the scoring procedure. We have no reliable evidence from these tests that the extracted words carry a second text.

[The Báb’s instructions and a worked example](sources.md) · [All paths, CSV](paths.csv) · [First protocol](protocol.md) · [Follow-up](replication.md) · [Reproduction](reproduce.md)

## Follow five steps in the Kitáb-i-Aqdas

Begin with the first word in the [inventory transcription of the Kitáb-i-Aqdas](https://portlandiator.github.io/PI_browser/?id=BH00001&paragraph=1&lang=original), including its invocation. Add the written letter values. For this illustration keep the last decimal digit, counting zero as ten. Move forward that many word positions and repeat. Each choice depends on the word just reached. The program cannot look ahead, insert words or rearrange them. The [Bahá’í Reference Library](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/6) also gives this opening.

| Word number | Normalized word | Abjad | Advance | Next word number |
| ---: | --- | ---: | ---: | ---: |
| 1 | بسمه | 107 | 7 | 8 |
| 8 | يكون | 86 | 6 | 14 |
| 14 | علي | 110 | 10 | 24 |
| 24 | مقام | 181 | 1 | 25 |
| 25 | نفسه | 195 | 5 | 30 |

The first value comes from 2 + 60 + 40 + 5. With the **full value** the first jump would land at word 108. That was a separate test. This example follows the first eligible inventory identifier in the [registered selection](https://github.com/empyrien/wordofgod/commit/823bacdd5f31a00c740e91276e618a1fd552081f). The table shows how we selected words. It offers no proposed translation of the result.

## Why the apparent success disappeared

For each reading, we compared its word pairs with those obtained by shuffling its jumps. The comparison preserves the first and last word, every jump length and the order of the underlying text. We left out immediate neighbors because their language was already visible in the original.

The problem is **which words we left out**. For example, هو and يا each have value 11. Under the decimal rule they always point to the very next word. We therefore never score a pair starting with either of those words on a genuine path. A shuffled path can land on either word and make a longer jump from it. The language model puts a particularly large penalty on unfamiliar pairings after common words. Those penalties fall unevenly on the two sides.

| Bahá’u’lláh sample | Scored readings | Original comparison | Stricter comparison | Trials with an advantage after scrambling the text |
| --- | ---: | ---: | ---: | ---: |
| Longer works | 693 | p = .0001 | p = .827 | 99 of 99 |
| Shorter works | 838 | p = .0001 | p = .305 | 99 of 99 |

The first result survived correction for 28 comparisons. We [registered the shorter sample and a revised comparison](https://github.com/empyrien/wordofgod/commit/5fa275db734e1f6ac0120d755e640c6d013bdd78) before calculating the second set of outcomes. The revised test keeps every one-step assignment fixed and tries 999 alternative ways of assigning the remaining distances. Each alternative must recalculate its next position from the word it actually reaches. This requires all possible words to have values, leaving 512 longer and 715 shorter records.

In the longer group, the average advantage of **0.0967** score units breaks down into **+0.1122** from the model’s treatment of word frequencies and **−0.0155** from the extra score for word pairs actually seen together. In the shorter group, the corresponding figures are **+0.1439**, **+0.1519** and **−0.0081**. The Persian subset had a positive contribution from previously seen pairs. It also failed to favor the proposed rule when we tried the stricter control separately by language. [Numerical breakdown](follow-up.json) · [Language and spelling checks](detail.json)

The final column asks what happens after independently scrambling the first 241 words of every fully valued text. We recomputed both the path and the comparison. The mean advantage was still +0.1197 in the longer sample and +0.1254 in the shorter. These are repeated runs on the same records. The advantage can arise in the absence of any coherent source order.

## All the original tests

We tried six fixed rules on 700 records attributed to Bahá’u’lláh and 205 attributed to the Báb. The languages were estimated from the openings. At least five selections were required for scoring and we stopped at 25. The columns give one-sided reference fractions for the mean score and for the single strongest reading among the works searched.

| Rule | Bahá’u’lláh scored | Mean p | Best p | Báb scored | Mean p | Best p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full numerical value | 412 | .4914 | .0686 | 133 | .8929 | .6751 |
| Remainder by 4 | 688 | .9996 | .8955 | 205 | .8031 | .6212 |
| Remainder by 7 | 693 | .0099 | .8453 | 205 | .3342 | .4723 |
| Remainder by 10 | 693 | .0001 | .8903 | 205 | .0249 | .0272 |
| Remainder by 19 | 689 | .9011 | .1054 | 205 | .9797 | .0516 |
| Remainder by 106 | 695 | .9378 | .2141 | 205 | .6374 | .0395 |
| Choose a rule and start, then continue farther in | 80 | .0118 | .7912 | 68 | .2240 | .2535 |

The threshold was .05 divided by 28, about .00179. The initial comparison is sensitive to word frequencies, so these values have limited interpretive weight. In particular, the full-value reading often ran out of text. Only **17 of 700** Bahá’u’lláh records and **16 of 205** Báb records permitted all 25 selections. The absence of a positive result leaves considerable uncertainty about this literal rule on long works.

For the last row we allowed a different rule and starting point in each work. The program ranked 76 choices on twelve words, then followed its choice beyond the farthest point any candidate could have used for selection. Only the following 13 selections were scored. This check also produced no reliable advantage. [All statistics](results.json)

## Could the program recover a real concealed passage?

A separate agent inserted a continuous 25-word fragment from another work into each of 148 copies. It secretly chose the starting word and one of four rules for every copy. We recorded our guesses before seeing the keys. The program was told the permitted family. It received no candidate sentences.

| What had to be recovered | Exact matches |
| --- | ---: |
| Divisor | 145 of 148 |
| Divisor and starting position | 65 of 148 |
| Entire 25-word sequence | 65 of 148 |
| Final 13 words at their correct positions | 68 of 148 |

Different paths can converge on the same word and then stay together. The strongest practical limitation was recovering where the fragment began. These are deliberately altered copies. Only nine were Persian-classified, and just one of those nine yielded the entire fragment. [Frozen choices](choices.json) · [How the controls were made](generator.py)

## What would change the conclusion?

An instruction fixing a starting word and a direction of counting would narrow the search considerably. The clearest [examples from the Báb](sources.md) instead give specific sets of letters to count and sometimes an expected name or a meaningful phrase. A test based on such an example should predict **which letters or words are permitted** as well as their total. The present experiment found no procedure that produces additional guidance.

[Earlier reading-order test](../fragments/README.md) · [Method register](../methods.md)
