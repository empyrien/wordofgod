# Three overlapping words can still send us to the wrong person

Claude Code proposed and wrote a [four-word reconstruction rule](four_bridge.py). We froze its [criteria](bridge-plan.md) before the run. Two other passages have to meet **inside** the gap. Every answer must be absent as an intact four-word sequence from the rest of the target work. We can check any proposed wording directly because the experiment covered up words on purpose.

## An instructive miss

Read [Bahá’u’lláh, BH00150 ¶11](https://portlandiator.github.io/PI_browser/?id=BH00150&paragraph=11&lang=original) with words 6–9 covered up. The immediate left is **نذکر فيهذا** and the immediate right is **ليفرح و**. The following is a comparison of fragments. The second row mentions Ismá‘íl farther on. The third supplies a different name, Mahdí.

| Passage | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| [¶30, from the left context](https://portlandiator.github.io/PI_browser/?id=BH00150&paragraph=30&lang=original) | الحین | من | سمّى |  |
| [¶36, from the right context](https://portlandiator.github.io/PI_browser/?id=BH00150&paragraph=36&lang=original) | | من | سمّى | بمهدى |
| Words under the cover in ¶11 | الحين | من | سمّى | **بقاسم** |

The first three words worked. A fluent, contextually plausible continuation would have identified the wrong person. The underlying text names **Qásim**. This example was selected after scoring. It illustrates the danger of treating readability alone as evidence for a particular reading. No completed synthetic sentence is attributed to the author.

## How often did it work?

| 400 test works | Eligible four-word positions | At least one proposal before additional context | Decided | Exact | In another family too, among exact |
|---|---:|---:|---:|---:|---:|
| Bahá’u’lláh, 300 | 1,201,129 | 1,205 | 17 | 4 | 4 |
| The Báb, 72 | 1,023,587 | 20,635 | 485 | 68 | 21 |
| ‘Abdu’l-Bahá, 28 | 173,327 | 289 | 5 | 0 | 0 |
| Combined | 2,398,043 | 22,129 | 507 | 72 | 25 |

**The test failed two of four criteria.** Answers came from 40 works. Only 14.2% were right, below the 50% minimum. In 190 cases with several initial readings, agreement farther from the gap got 15 right, compared with 14 for the more frequent pairing. The estimated difference is 0.53 percentage points, with a 95% interval from −9.09 to +6.25 using 20,000 whole-work resamples. There is no convincing gain in choosing between alternatives.

Where there was **only one** initial reading, the additional matching condition was useful. Of 317 that passed, 57 were correct (18.0%). Of 12,029 rejected, 281 were correct (2.3%). The difference was 15.6 percentage points, interval 12.5 to 23.5. This distinguishes easier from harder locations. Those two sets have different contexts and may differ in how formulaic the original language is. It does not show an ability to produce sustained independent prose.

## Which exact answers are reusable language?

The four successes for Bahá’u’lláh occur in [BH02753 ¶108](https://portlandiator.github.io/PI_browser/?id=BH02753&paragraph=108&lang=original), [BH00241 ¶23](https://portlandiator.github.io/PI_browser/?id=BH00241&paragraph=23&lang=original), [BH00055 ¶33](https://portlandiator.github.io/PI_browser/?id=BH00055&paragraph=33&lang=original) and [BH00093 ¶40](https://portlandiator.github.io/PI_browser/?id=BH00093&paragraph=40&lang=original). The first two restore exactly the same four words, **اعلی عرض شد هذا**. The third restores **زمام من في السموات**. The fourth contains part of the same presentation formula as the first two. These are only **three distinct** strings. They occur in 27, 128 and 14 other inventory families, respectively. Every correct answer was a true reading. The rule recovered no new passage.

An exploratory split across all three authors gives 25 right of 56 readings found in at least one other family and 47 of 451 otherwise. A separate test would be needed before using presence elsewhere as a selection rule. BB00003 alone supplied 304 of the 507 answers. The 49 development works are separate, including 19 right of 56 attempts in the 309 units of the Book of the Spirit. No parameters changed after seeing these results.

[Counts](data/bridge-summary.csv) · [Each work](data/bridge-work.csv) · [Every nonempty proposal set](data/bridge-options.csv) · [Intervals](data/bridge-interval.csv) · [Runner](test_bridge.py)

The runner prunes only impossible joins. In the 400 test works it checked the unpruned reference on 3,892 skipped positions and all 548,748 remaining positions. The first two words of either flank may abut the paragraph boundary. All reported positions are one-based within prepared paragraphs, or within the whole unit under the opening formula's coordinate for BB00009. Text comparison uses the same normalization as the one-word test. The 507 decisions include all wrong and partially right answers. Coordinates suffice to regenerate them.
