# What the checks establish

[Original plan](plan.md) · [Pre-run decisions](review-plan.md) · [Independent checks fixed in advance](verification-plan.md) · [Reading procedure](readings/protocol.md) · [Secondary sample](followup.md)

## Which material entered the test?

The discovery portion has 8,213 Báb and Bahá’u’lláh catalogue records in 8,041 families of related texts. [Checking the archive offsets](review/alignment.json) gave 4,200,625 normalized tokens before filtering and 3,794,081 for the analysis, including 18,837 with a joined و separated. There were no position or underlying-word mismatches. Family exclusion leaves related material out of word and transition counts within a test. Other decisions, including the control maps, use the full discovery panel. A continuation has not determined the selection of its own earlier crossing, but it is from this same panel.

The [comparison](review/comparison.json) clarifies why the earlier [tally](../orders-of-being/counts.md) differs. Of 10,908 available records attributed to ‘Abdu’l-Bahá, six gave no normalized Arabic or Persian letters. Of the 2,104,844 words including numbers, 711 are number tokens. We kept 1,845,076 of the 2,104,133 remaining tokens after filtering. This is insufficient for the planned comparison of maxima with equal numbers of opportunities. None of these records established the vocabulary used to judge them. A difference in genre, date, subject or vocabulary could distinguish these panels.

## What changes the apparent excess?

**Three invented alphabets contributed 344 of 483 control passages.** These three yielded 139, 105 and 100. None of the other 96 yielded more than nine. The arithmetic mean under 99 groupings, about 4.88, hides this variation. The 75 real crossings are fourth in a ranking that includes the real pairing. The diagnostic rank is .04 before and .16 after adjustment. These are comparisons with designed alternative groupings. There was no random draw of the real alphabet, and we learned the threshold from the same alternatives.

**The passages cluster.** The Báb contributed 66 crossings in 27 records and 21 families. Bahá’u’lláh contributed nine in nine records and nine families. BB00003 alone contributed 37, and other records in that family four more. Removing the three largest families left 27. The Báb contributed 42 of the 43 instances where the score rose over the next eight positions. The Bahá’u’lláh portion had the required next words in just two of nine cases, and only one of the two scores rose. Only 50 of the 75 gave a continuation at all. The procedure optimizes the eight words jointly, so an increase alone does not show that anyone could read them.

**Another interpretation of the four-word condition loses the highest result.** Steps 5 and 6 of the plan admit different readings. The [pre-run program](study.py) required four different lexical replacements before a path could win. If a paragraph is instead dropped when its unconstrained best run uses too few different replacements, 12 real crossings remain. The main maximum is then in a discarded paragraph. This issue is distinct from removing grammatical replacements.

**The real groupings enjoy a specific grammatical advantage.** Changing an initial ي, ت or ن can change the person of a verb. The invented maps were explicitly forbidden to group these three letters. The plan matched lexical opportunities, leaving this grammatical option unbalanced.

| First crossings only | Real groupings | All 99 invented groupings combined |
|---|---:|---:|
| Words left alone | 1,044 | 12,489 |
| Substitutions classified as lexical | 317 | 4,449 |
| Substitutions classified as grammatical | 465 | 1,927 |
| Grammatical share of substitutions | 59.5% | 30.2% |

The [independent recount](review/paths.json) also includes 20,765 scored joins from the full set of proposals, exclusions, maxima and continuations. The [prespecified restriction](review/lexical.json) removed grammatical substitutions on both sides, kept the original threshold, and recomputed the optimum. The real count fell to **one**, and 61 of the 99 invented groupings equalled or exceeded it. The remaining reading comes from an already represented paragraph, with a different sequence. The highest score fell from 107.605552 to 57.155416, which 17 of 99 controls equalled or beat. The restriction also removes possible routes through real words. It shows dependence on the option but does not identify a unique cause. The affix rule is a mechanical approximation to grammar.

## Do similar shapes occur close together?

The [second calculation](neighbors.py) reconstructed the distances without using the search's pair counting. It agreed on every participating family under all 100 groupings. The [coordinates](review/pair-positions.csv) give an example for each family, word pair and distance class.

| Definition | Near | Far | Controls with a ratio at least this high |
|---|---:|---:|---:|
| Planned count by family | 870 | 4,433 | 75 / 99 |
| Each word pair once in the corpus per distance class | 237 | 645 | 33 / 99 |
| Only differences inside words of five or more letters, preserving two letters at each edge | 237 | 355 | 7 / 99 |

The last two are [sensitivity checks](review/proximity.json). They give no additional opportunities for a statistical pass. The last one could be affected by the middle letters of ordinary related roots.

## What reproduced?

The two runs agreed byte for byte on 745 files through the four numerical tests and six more files in the unopened packet. The five files from the alignment, word-join, proximity and restricted-search checks also agreed. File comparisons exclude timestamps. The programs in [verify.py](verify.py) and [neighbors.py](neighbors.py) implement separate calculations. Rerunning the original code tests reproducibility, while comparing a different implementation tests more of the arithmetic.

The first attempt at computing alternatives for a long invented passage exceeded an execution limit. The retry finished and matched the faster replay exactly. The separate [two-path implementation](two_paths.py) prunes prefixes only within a common state at one fixed position. Two higher-ranked prefixes already meeting the distinct-word requirement can use any continuation of a third one. They retain their advantage after adding the same suffix, even under the tie rules. The same argument applies to a prefix with the same set of lexical changes. Pruning affects only the comparison with an alternative reading of an interval already selected. The implementation gave the same two paths as the initial calculation on 3,000 synthetic cases. [A second implementation](rivals.py) asks independently for the best path that differs from the chosen one anywhere. All three agreed with [exhaustive enumeration](check_alternatives.py) on a further 1,200 artificial examples, including ties and intervals admitting fewer than two solutions.

The [parallel-text check](printed.py) searches normalized discovery paragraphs. It reconstructs the 44,877 shape matches of length four or more. The added check compares whole readings and their sources to other places, allowing one substitution, insertion or deletion of a token, including in related families. It excludes overlapping pieces of the original occurrence. The first or second half must be untouched by any single edit, so the program checks every start up to one place from the four-word anchors in both halves. This is a check on typed parallels. A phrase can recur independently and a different printing need not be a separate manuscript.

## What if every control can make the same grammatical changes?

We gave all 99 invented alphabets exactly the grammatical choices available to the true shapes. Each kept its own lexical choices. This [diagnostic](shared-grammar-plan.md) followed the main results. A mixture of two lists of changes need not form an alphabet, so we compare the number of paragraphs reaching the threshold **before** removing set phrases and duplicates. That is 143 real paragraphs, of which 75 survived the later filters. Each cell below shows the number of real cases and how many of the 99 controls reached that count.

| Eligible changes | All paragraphs | All families | Paragraphs by the Báb | Paragraphs by Bahá’u’lláh |
|---|---|---|---|---|
| Each alphabet's own grammar | 143 · 0/99 | 39 · 3/99 | 134 · 0/99 | 9 · 3/99 |
| No grammatical changes | 1 · 61/99 | 1 · 61/99 | 1 · 61/99 | 0 · 99/99 |
| Same grammar for every alphabet | 143 · 22/99 | 39 · 3/99 | 134 · 23/99 | 9 · 5/99 |

The real paragraph count lost its exceptional standing when the grammatical options were equalized. The difference is particularly clear for the Báb. The real result still spans more families than most controls. Its breadth is a reason to check genre and related formulae. It is not an independent confirmation. Almost every real paragraph relied on grammatical changes under the original conditions, and the controls were chosen to resemble the real lexical opportunities alone.

The [ranks](shared-grammar/rank.csv), [individual counts](shared-grammar/counts.csv) and [8,954 sets of positions](shared-grammar/positions.csv) come from the recomputation. The real alphabet is map 0. The programs check that all original real crossings agree, that removing the grammatical options can never add a paragraph, and that the recomputed paths meet the lexical, endpoint, position and score rules. For each crossing they also check the first possible end without relying on the search bound. The complete paths and the shorter tables reproduced byte for byte under Python 3.9 and 3.12. The [digest](shared-grammar/paths.sha256) covers the complete table including the words.

## Why three controls behaved so differently

Claude’s [follow-up experiment](mechanics.md) removed the link between final ك and ه in three invented maps. Those maps supplied 344 of the original 483 control passages. Four remained after the intervention. The comparison with many more possible root-letter changes added few passages, while replacing the link with one involving ي gave a partial recovery. This points to the importance of particular endings. The intervention distinguishes letter choices. A morphological analysis would still be needed to call each change a pronoun. The [numerical report](mechanics/summary.json) retains the six predictions including the undecided one.

The [independent program](suffix_review.py) reconstructs all 99 maps and traces the changes in those 344 passages. The code finds 340 that use at least one direct swap of the final two letters with everything else in the word unchanged. The count of passages involving a lexical change of that kind is 337. The [tables](endings.json) include both directions of the change.

| Map | All substitutions | Direct final swap | Of these, classified lexical | Of these lexical swaps, three-letter words |
|---|---:|---:|---:|---:|
| 11 | 1,545 | 1,052 | 381 | 98 |
| 16 | 1,053 | 768 | 313 | 82 |
| 28 | 1,151 | 818 | 324 | 89 |
| All | 3,749 | 2,638 | 1,018 | 269 |

The mechanical affix test cannot strip an ending if that would leave fewer than three letters. In particular these 269 short cases are all treated as lexical changes. Among *all* changes of any kind in the three maps, 2,638/3,749 are the direct final swap. Among changes classed as lexical, 1,018/1,840 are. These counts weight passages rather than unique phrases or words.

The version allowing just this one link searches only the 60 paragraphs in the intersection of the three raw crossing lists. As a check, a separate implementation considered every paragraph from the beginning, rebuilt the allowed alternative words and searched without the original bound. It confirmed that the 17 raw crossings occur in the intersection and that all 17 survive the filters. The six maps that join these letters only inside a word never exceed four passages each. The independent greedy phrase check agrees on every step. Nine phrases per map cover 38, 33 and 35 passages respectively. Even that coverage leaves many passages, though it says little about a longer list of individually less common formulae.

The comparison was prompted by the three largest results. The numerical differences refer to their behavior here. They do not measure the probability that the original alphabet would arise by chance.
