# Would we recognize an unfamiliar sentence?

[Passages and routes](https://github.com/empyrien/wordofgod/blob/cb73f21/research/twenty-eight-relations/line-reading-plan.md) · [Language test](https://github.com/empyrien/wordofgod/blob/23581f2/research/twenty-eight-relations/language-plan.md) · [Blocks](intact-plan.md) · [Whole words](word-control-plan.md) · [Same-author controls](https://github.com/empyrien/wordofgod/blob/610eb72/research/twenty-eight-relations/reference-plan.md)

**A string need not be a known quotation to qualify.** The most impressive score against mixed letters came from reading an entire Arabic line backwards. We can get the same effect from ordinary prose. No proposed reading produced a defensible new continuous Arabic or Persian passage here.

## A check with an answer we know

Take an ordinary passage of the same length. Reverse every letter, remove the spaces, and try the same family of positional readings on this deliberately altered passage. Which reading gets the highest score? Repeat with different works, excluding the actual source families. In a separate check reverse the order of the words while keeping each word intact. Ask whether the original scores higher.

| Source length | Comparison paragraphs | Planted reversal recovered as unique best | Original beats reversed **word** order | Actual line at least as good as how many normal passages? | Best changed version |
|---|---:|---:|---:|---:|---:|
| 356 · Arabic prayer | 213 | 213 | 203 | 208 | 0 |
| 151 · Arabic names | 250 | 250 | 227 | 242 | 1 |
| 112 · Persian | 250 | 250 | 243 | 22 | 0 |
| 113 · Persian parallel | 250 | 250 | 246 | 30 | 0 |
| Total control trials | **963** | **963** | **919** | | |

These are 963 comparisons from 832 inventory groups. A group can reappear at another length. Selection used author prefixes and a short vocabulary filter for the **paragraph**. That only approximates language, especially for multilingual texts. One substring per eligible group per length, sampled at character positions, up to 250. These are tests of a particularly simple alteration with its inverse among the options. **They do not measure the chance of detecting unknown kinds of writing.** Even on the easier two-choice word test the visible text failed to beat the reversed words 44 times. A language score needs editorial judgment.

The two Persian records transmit **one line**. Both originally scored below the lower tenth of the mixed comparison texts. That is why we checked them separately. Both are far above their best altered versions even with the more appropriate controls. Only one of 40 changed outputs has even a single whole-line control at or below its *best 48-character stretch* when compared to the controls’ own best stretches. No change beats its own line in both halves and overall. See [every measurement](reference-lines.csv), [every control location](reference-control.csv), [totals](reference.json) and [sampler](reference.py).

## What underwent the test?

* The [Arabic material indexed as BB00381](https://portlandiator.github.io/PI_browser/?id=BB00381&paragraph=5&lang=original) includes two long lines and three spelled rows of 19. We retain only one copy of each row, as the transcription repeats the letters as words. For questions about date and attribution see the [earlier study of the designs](../alignments/circles.md). BB designates the **inventory series**.
* In the [Persian Hidden Words, PI ¶¶39–40](https://portlandiator.github.io/PI_browser/?id=BH00113&paragraph=40&lang=original) the text actually refers to a first line. Compare [BH00426 ¶¶14–15](https://portlandiator.github.io/PI_browser/?id=BH00426&paragraph=15&lang=original). The spellings differ by a character under this normalization. The two forms were always excluded from one another’s comparison groups.
* Other units include a known question in BB00506 ¶11, the [two lines and two secrets](lines.md), and alphabet strings in BB00005 ¶1426 and BB00677 ¶¶20 and 27. No text was supplied for an unnamed line. The work on the [tables](rectangle.md) suggested fixed positional operations. No search over arbitrary word permutations was allowed.

There are **327** distinct outputs within the 27 source variants. Sixteen variants are at least twelve characters long. They yield 16 originals and **183** changes. Scores for shorter examples are descriptive. We tested full reversal, taking the ends alternately from either end, blocks of two from the ends, four equal parts where possible, odd and even places and interleaving. When the letters belong to the 28-letter inventory we also used the specified standard counterparts as written and with alternating ends. Alternative verbal descriptions yielding the same output count just once per input.

## Why four small probabilities did not settle it

A character model learns from contiguous text in a separate AB sample. It looks back at most three letters with five lower-order pseudo-counts. Every tenth record in sorted order is reserved. Training used 1,899,462 word tokens and 75,511 types. The score is average log conditional probability per letter, with larger values closer to familiar sequences. Over 11 lengths all 1,100 reserved passages beat one shuffle of their own letters. Genuine spellings, unusual vocabulary, repetition and genre still affect this score.

For every proposed reading we applied the operation to 999 permutations of its own source. We shared permutations within a source and compared the observed standardized result to the largest score in each trial over all changed readings. Below are those four which reached .05 under that comparison. Each also had unadjusted p = .001, the finest resolution here. No reading passes a Bonferroni correction over the 183. A hypothetical conversion of .001 to zero would be erroneous.

| Line | Operation | Letter control, maximum | Two-letter blocks | Four-letter blocks | Whole words |
|---|---|---:|---:|---:|---:|
| 356 | Reverse every letter | .001 | .002 | .001 | .320 |
| 356 | End pairs, one reflected | .002 | .866 | .849 | .320 |
| 356 | End pairs | .003 | 1 | 1 | 1 |
| 151 | End pairs | .048 | 1 | 1 | 1 |

The block controls preserve internal letters before applying the test. The final column compares 76 eligible changes of seven word-divisible sources. These later checks were designed after the first result. Each column has its own comparison group.

The 356-letter reverse retains **all 355 neighbouring pairs** in backwards order. In 100 ordinary passages of length 356, **94** reversals reached an unadjusted .05 against 99 independent full letter shuffles. All 100 fell below the ordinary language threshold. Our strongest reversal also had 32 of 213 other same-author reversed passages score at least as highly. A backwards passage can contain more familiar fragments than random letters without being a second text.

* Another 19-letter candidate cleared both block controls (.046 and .036) but failed against letters (.072) and words (.192). The whole-word test selected a *different* operation, odd then even positions at length 151 (.030). That one has .994 against letters and 1 against both block controls. It has no confirmatory standing.
* Only one changed reading reached the lower tenth of the original mixed reference distribution, the 15-letter **تيومتقسميكنوااي**. Its family comparison was .957. No continuous reading or continuation emerged. Suggested word breaks with no unknown characters were possible for 87 of 183 changes. This is a strong warning against counting short dictionary words as syntax.
* The later Persian record’s end-pair result has a nominal .046 and adjusted .998. Its fuller comparison above is poor as well. The language check asks for natural transitions independently of whether a string is attested.

[All changed strings and possible spaces](language.csv) · [Calibration](validation.csv) · [Maxima](maxima.csv) · [Counts](language.json) · [Preserved joins](intact.csv) · [Block results](intact-tests.csv) · [Word results](word-control.csv) · [Ordinary reversed passages](reverse-controls.csv) · [Original score code](language.py).

## A different test with a supplied answer

The [Báb’s question and answer](../order/anagram.md) are an actual rearrangement of fifteen letters. The stated answer was already known. None of 99 distinct trials gives it. Repeated alternating ends in either direction give 19 states across the two cycles, missing by at least 11 positions. There is a mathematical obstruction for one class of proposals. The eight complete [letter pairings](counterparts.csv) each interchange disjoint pairs with no fixed letter. For *any* subsequent rearrangement to restore the starting multiplicities, both letters of every pair would need equal counts. Their combined length would then be even. This rules out one such full substitution on this odd-length anagram without requiring any search.

Across 123 source–target comparisons no full partner substitution plus a tested route gave the target. Plain letter retention accounts for 74 of the 79 [repeated lists](word-lists.csv). Reversing whole words accounts for the two three-word reversals without changing their spelling. Four of five changes can be described using one of several simple word orders **after** seeing them. That is not a forecast. Of the 15 long outputs having a twelve-character match outside the source group, twelve were unchanged and the other three were versions of the same alphabet case. No new line resulted.

[Reference pairs](pair-tests.csv) · [Question](question.csv) · [Repeated ends](alternating.csv) · [Position arrays and outputs](readings.csv) · [All twelve-letter echoes](letter-echos.csv.gz) · [Search code](read.py) · [What counts as a reading](../../READING.md).
