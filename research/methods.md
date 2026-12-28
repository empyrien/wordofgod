# Which methods have been tested?

The register covers 1920 distinct questions or screening decisions in 14 method families. Each row below counts one entry once, by its main method. Read the cited experiment for its witness, prediction and controls. A missed prediction applies only to the specified rule and inputs. An unlisted method is unassessed here.

| Method | Exact prediction missed | No reliable support | Inconclusive | Could not test | Reported only | Observed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Numerical word positions and shared openings | 5 | 94 | 18 | 11 | 0 | 27 |
| Recovering words and word order from abjad values | 17 | 91 | 26 | 3 | 0 | 47 |
| Letter skips, paragraph endings and repeating keys | 15 | 71 | 3 | 4 | 0 | 40 |
| Square grids imposed on prose | 1 | 13 | 0 | 0 | 0 | 1 |
| Manuscript diagrams, marks and spacing | 32 | 10 | 45 | 14 | 0 | 122 |
| Abjad totals, divisibility and periodicity | 20 | 54 | 25 | 6 | 0 | 68 |
| Name forms, letter changes and order | 25 | 50 | 35 | 18 | 0 | 67 |
| Calendar order and groups of nineteen | 2 | 5 | 3 | 0 | 0 | 3 |
| Quotation, vocabulary and passage retrieval | 75 | 175 | 63 | 31 | 0 | 244 |
| Initials and personal identifications | 2 | 3 | 7 | 2 | 0 | 19 |
| Author-stated numbers, names and units | 22 | 25 | 36 | 16 | 0 | 81 |
| Abjad tables as model weights | 1 | 2 | 0 | 0 | 0 | 3 |
| Transfer of original features into English | 1 | 3 | 0 | 0 | 1 | 1 |
| Dots, roots, doubled letters and changes of alphabet | 0 | 5 | 5 | 0 | 4 | 2 |

## How to read a result

- **Exact prediction missed.** The rule specified an exact text, position or reading. The cited evidence contradicts that prediction on the stated inputs.
- **No reliable support.** The tested rule gained no reliable support in its stated comparison. The score and controls determine the reach of that result.
- **Inconclusive.** Some evidence is available, but ambiguity, sensitivity or limited coverage leaves the proposed inference unresolved.
- **Could not test.** A required input, eligible comparison or legible witness was missing. The proposed test supplied no verdict.
- **Reported only.** The result comes from a handoff whose underlying run is unavailable for independent checking.
- **Observed.** The cited evidence supports the stated observation or benchmark within its reported scope. The evidence for additional plaintext must be assessed separately.

The [experiment data](https://github.com/empyrien/wordofgod/blob/research/order-clues/public/wordofgod/test-register.json) give each test’s method, assessment, statistic and prior attribution. The [classification key](method-families.json) gives the status definitions and conditions for a fresh test. The [earlier handoff](handoff-review.md) keeps the original campaign identifiers and distinguishes saved notebook outputs from reported runs.

## Numerical word positions and shared openings

**When to revisit.** Specify an independently justified source for the addresses, an edition, a starting word and a target. Collate word boundaries against a second witness before looking up the positions.

- **Exact prediction missed.** [Do the four words of the Báb’s invocation point to the linked verse in Bahá’u’lláh’s commentary on letters?](book-pointers/README.md) Zero of four positional predictions. Counting from الحمد in the printed commentary, addresses 102, 66, 192 and 196 recovered none of the four predicted words. The checked INBA 36 readings also missed.

- **Exact prediction missed.** [Does the missing interval in the first rank have four words?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/four-ranks.md) The observed interval is fifteen. Chapter X.9, first-rank succession, three manuscript readings and the joined word count.

- **Exact prediction missed.** [Do the predicted words continue at their frozen offsets?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/nine-subtotals/fixed_offset.csv) Only two new spellings land at the specified offsets. The complete new spelling and value sequences predicted at fixed token offsets from باسط وازع in BB00108 ¶3 did not occur.

- **Exact prediction missed.** [Do the next words present Book and retrace stages seven, six and five?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-paradises/tests.md) Book comes later and the expected order fails. BB00007 lacks Book at the specified reflection boundary and the following 256-token window lacks the prescribed first-occurrence order 7, 6, 5.

- **Exact prediction missed.** [Can any of fifty Arabic edits of Aqdas §3 come from consecutive whole-word values?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/literal.md) No complete match in either set. No source in this snapshot supplies the full ordered distances of any of the fifty edits of the 52-word paragraph with unreduced whole-word abjad.

- **No reliable support.** [Can Arabic forms of address select a Persian instruction?](bilingual/README.md) 25 words, no connected instruction. “Son of spirit” and “son of man” occur in both parts. Using the Arabic passage numbers as Persian word positions succeeded for 25 of 40 pointers. No. Word order scored below the mean shuffle, p = .8415. The score detected the order in 16 of 20 held-out Persian prose samples.

- **No reliable support.** [Do the fourteen stages work as seven pairs of word addresses?](fourteen/transfer.md) No verified reading across 721 eligible BH records. Only the six joins between the pairs were scored. In no extraction were all six joins attested, compared with 267 intact prose controls. Overall unadjusted tail .0317, all Holm-adjusted values 1. 160 of 5,040 joint orders scored at least as high. One overall comparison and 721 individual comparisons were specified.

- **No reliable support.** [Are the exact fourteen addresses better than nearby positions?](fourteen/transfer.md) Nearby positions often scored as well. An offset of one word beat the original even when all distances were preserved. Exploratory position comparison. 2,400 of 6,561 configurations equaled or exceeded the original on 719 eligible records.

- **No reliable support.** [Does a shared pattern in five blocks of 19 retrieve fragments in other works?](fragments/README.md) Neither shared pattern beat shifted starts reliably. Five ordered words per 95, with gaps of at least ten positions. The two planted keys recovered 1,750 control fragments. 9,999 independent sets of shifts at record level. Arabic p = .5649 across 258 records. Persian p = .4686 across 92.

- **No reliable support.** [Can positions learned in one opening predict the next 25 words farther into the same work?](fragments/README.md) No reliable advantage on 115 unaltered continuations. Each work had its own rule fixed on words 1 through 475. Validation began at word 571. 9,999 independent sets of shifts at record level. Arabic p = .2006 across 91 works. Persian p = .9453 across 24.

- **No reliable support.** [Does the full abjad value supply the next distance?](word-steps/README.md) 17 of 700 BH and 16 of 205 BB openings reached 25 words. 412 BH and 133 BB paths yielded at least five words. Each step remained within the same record. Mean nonadjacent pair score against shuffled gaps. BH p = .4914 and BB p = .8929. Limited coverage for long readings.

- **No reliable support.** [Do positive remainders by 4, 7, 19 or 106 retrieve connected language?](word-steps/README.md) No comparison passed the family threshold. The first word supplies the first distance. Zero means the full divisor. 28 comparisons including the other initial rules and strongest individual works. The smallest p among these four rules was .0099 against a threshold of .00179. Gap shuffling has a known bias.

- **No reliable support.** [Does using the last digit of the current word identify the next one?](word-steps/README.md) Both apparent gains occurred even in text with scrambled word order. The rule beat shuffled gaps twice, but it did not beat alternatives that preserve one-word steps. Stricter remapping, 999 alternatives. BH shorter p = .305 and longer p = .827. Positive differences in 99 of 99 scrambled runs per sample.

- **No reliable support.** [Does selecting the start and divisor predict a later stretch of the same work?](word-steps/README.md) No corrected advantage in 80 BH and 68 BB interiors. After choosing among 76 paths the program advanced beyond every candidate prefix before scoring the next 13 selections. Gap reshuffling with family correction. BH p = .0118 and BB p = .2240 with threshold .00179.

- **No reliable support.** [Do more references give exact instructions to look up a word relative to a Qurʾānic phrase?](index-table/results.md) No new exact instruction in the narrow screen. A marker and a nearby book name occur with temporal expressions and common formulas. Descriptive search across 12,312 documents. None of eight strict cases in uncorrected text. The damaged control returns only after restoration.

- **No reliable support.** [Do the joint words convey a thought across the immediate next paragraph?](https://github.com/empyrien/wordofgod/blob/5ac20c1548fe29a888205ddca56b1f2f401d835e/research/order-clues/crossing.md) Zero of seven ranked and zero of 45 remaining readings cleared the common-span check. Read the last four joint positions followed by the next four. Five of seven and ten of twelve genuine openings passed the length check. One of 52 scrambled items passed. Masked comparison. Two AI readings per item had to share six consecutive connected words with at least three from each side. Seven alternative-key leaders also failed.

- **No reliable support.** [Can recurring phrases and a two-sided sum modulo 19 independently locate the same words?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) Neither half of the Bahá’u’lláh sample showed excess agreement. The two halves gave 2,359 and 2,185 joint marks in 5,197 and 4,720 intervals across 1,205 works. Upper tails .358 and .796. 999 shuffled letter keys per half. Both needed .05. The target word never contributes to its own sum.

- **No reliable support.** [Does the new position rule recover the peacock passage without paragraph numbers?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) No joint marks in 25 intervals. BH00181 contains 23 regular four-word bodies and two longer ones between occurrences of الا ان. Exploratory comparison. 33 structural marks, 18 numerical marks and zero overlaps, p = .832.

- **No reliable support.** [Is there stronger two-sided agreement for the Báb or ‘Abdu’l-Bahá?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) Neither comparator showed an excess. The Báb had 16,222 overlaps across 396 works. ‘Abdu’l-Bahá had 895 across 447. Upper tails .742 and .642. The same test and the same 999 letter assignments were used for each comparison.

- **No reliable support.** [Do cross-Tablet jumps using the residue after cancelling common letter values recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) 102 eight-word attempts, 13 distinct paths. Of 250 original addresses, 97 reached sixteen words. Against another title value there were 8 wins and 5 losses, one-sided tail 0.2905. No planned comparison reached .05/29. Shift tails for total and peak were 0.338 and 0.3096 across 11 records.

- **No reliable support.** [Do cross-Tablet jumps using the last digit of successive source word values, with ten for zero recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) 188 eight-word attempts, 187 distinct paths. Of 250 original addresses, 166 reached sixteen words. Against another title value there were 20 wins and 28 losses, one-sided tail 0.9033. No planned comparison reached .05/29. Shift tails for total and peak were 0.7058 and 0.7986 across 50 records. Instruction order tails were 0.687 and 0.874.

- **No reliable support.** [Do cross-Tablet jumps using positive remainders from 1 to 19 of successive source values recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) 171 eight-word attempts, 171 distinct paths. Of 250 original addresses, 156 reached sixteen words. Against another title value there were 19 wins and 24 losses, one-sided tail 0.8198. No planned comparison reached .05/29. Shift tails for total and peak were 0.39 and 0.5339 across 46 records. Instruction order tails were 0.158 and 0.38.

- **No reliable support.** [Do cross-Tablet jumps using the written lengths of successive source words recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) 198 eight-word attempts, 198 distinct paths. Of 250 original addresses, 168 reached sixteen words. Against another title value there were 18 wins and 31 losses, one-sided tail 0.9778. No planned comparison reached .05/29. Shift tails for total and peak were 0.9105 and 0.7339 across 50 records. Instruction order tails were 0.907 and 0.605.

- **No reliable support.** [Do cross-Tablet jumps using the full values of successive source words recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) 26 eight-word attempts, 26 distinct paths. Of 250 original addresses, 0 reached sixteen words. Against another title value there were 5 wins and 6 losses, one-sided tail 0.7256. No planned comparison reached .05/29. Shift tails for total and peak were 0.7602 and 0.5142 across 11 records. Instruction order tails were 0.772 and 0.285.

- **No reliable support.** [Do cross-Tablet jumps using the full shared title value repeated recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) 67 eight-word attempts, 8 distinct paths. Of 250 original addresses, 5 reached sixteen words. Against another title value there were 2 wins and 6 losses, one-sided tail 0.9648. No planned comparison reached .05/29. Shift tails for total and peak were 0.452 and 0.7549 across 8 records.

- **No reliable support.** [Do cross-Tablet jumps using the difference of 20 from the two doubled forms at 172 recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) 83 eight-word attempts, 16 distinct paths. Of 250 original addresses, 78 reached sixteen words. Against another title value there were 8 wins and 6 losses, one-sided tail 0.3953. No planned comparison reached .05/29. Shift tails for total and peak were 0.71 and 0.8726 across 14 records.

- **No reliable support.** [Do masked readers agree on connected six-word spans across seven distance rules?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) 0 of 28 selected extractions. Spans reached six for 1 reordered case, 0 other-title controls and 20 intact excerpts. Descriptive, half selected for score. Two readings per masked item, 112 items. Both five-word linked overlaps came from hash selection.

- **No reliable support.** [Can even one sustained 16-word path beat an equally wide search?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) 516 distinct complete paths in 48 records. 504 had room for 19 more positions. Compare the best minimum score across three overlapping windows. Exploratory upper tail .5796. 5,795 of 9,999 searches matched or beat the maximum, sharing shifts within each destination.

- **No reliable support.** [Do the new readings continue across words 5 to 12?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) 0 of 11 full readings, 8 of 11 intact controls. No reordered control passed. Two abbreviated five-word leads also stopped short, and both abbreviated intact controls passed. Descriptive masked follow-up. One Arabic span extended through word 9. A Persian span reaching 9 inherited five consecutive words.

- **No reliable support.** [Did a continuous reading survive the nine-stage restart?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md) One initial agreement and no continuation. Two masked model readings shared at least six words in one of twelve outputs, zero for each alternative and eleven intact controls. Four of the eight words in the Persian fragment were consecutive at source. Exploratory, no significance claim. The separate bridge readings marked positions 1 to 3 and 6 to 9, with no overlap. Five additional cases masked the one eligible continuation.

- **No reliable support.** [Do the seven original inheritance amounts give readable jump distances?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md) Neither starting sequence nor the two further cycles passed. Counting from the final letter name, all six initial order or phase comparisons gave adjusted fractions of 1. The later cycles also missed. diagnostic or descriptive unless specified in the reported comparisons. First jump order ranks including ties 4,064/5,040 in BB00020 and 1,019/5,040 in BH00001. All 60 phases and all same-word orders checked.

- **No reliable support.** [Can masked readers distinguish connected language in the seven-word extractions?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md) Neither reader accepted any of the four actual samples. All four intact controls had a possible connected reading from both, with caveats in two. One shifted control received a marginal reading from one reader. diagnostic or descriptive unless specified in the reported comparisons. Six-word rule. Zero of four real extractions, zero of four reordered and zero of four shifted controls passed jointly.

- **No reliable support.** [Do ranked six-word fragments continue without rearrangement?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md) The four-word near miss stops. يعطي من تمسك ويعرض leaves two words unresolved. The source of the last verb continues with a greeting. Local comparisons only. See the report for the test family, selection and controls.. 0 of 13 ordered readings accepted in full by both, 8 of 13 intact. No agreed continuation in five longer cases.

- **No reliable support.** [Can the forced prayer joins or the next length group supply readable language?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md) No reliable continuation. Zero of 21 selected joins supported an agreed reading across both sides. Ordering by increasing length also showed no numerical gain. Local comparisons only. See the report for the test family, selection and controls.. 18 of 21 intact passages read across both sides. One of eight ascending readings complete.

- **No reliable support.** [Does the reverse join worth 176 create a distinctive grammatical clause?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/readings.md) Many alternative openings fit. The two masked pairs could read the eight joined words from BH05847 and BH04044. All four replacement openings fit and the next join failed. Local comparisons only. See the report for the test family, selection and controls.. Four of four alternative openings, three of four alternative endings fit. No agreed 16-word continuation.

- **No reliable support.** [Do title links within Arabic paragraphs supply new readable sentences?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/readings.md) No sustained Arabic reading. Exclude ten words at each end. Numerical changes supplied no reliable improvement on either side of the title. Local comparisons only. See the report for the test family, selection and controls.. 6,984 eligible works, no agreed full reading in 14 selected cases.

- **No reliable support.** [Do Persian titles reveal a continuous order?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/readings.md) No sustained Persian reading. The original 1,422-work Persian panel reached five at most. Adding 27 Persian forms produced overlapping longer routes dependent on 458. Local comparisons only. See the report for the test family, selection and controls.. 0 of 17 ordered readings versus 8 of 17 intact.

- **No reliable support.** [Does the joint distance and spelling choice recur outside the four manuscript sets?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/witnesses.md) No correct joint choice. Remove identifiable overlap before testing the exact word rule. The two selectors agree eleven times, nine with a known target. None is correct. Local comparisons only. See the report for the test family, selection and controls.. 2,838 adjacencies. Only 0.17 correct joint choices expected. Distance alone four vs 5.08.

- **No reliable support.** [Do two different names voting by abjad distance yield unusually long paths?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/paths.md) Six works are common under comparison keys. The joined-word search produced 2,784 double matches. Nine have three names. The letter version reaches only three works. Local comparisons only. See the report for the test family, selection and controls.. 733 of 999 alternate keys reach six works or more by words. Double-match count adjusted p .600.

- **No reliable support.** [Do preserved runs yield connected language at the nearest shared title?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md) No sustained clause. Three runs supplied six attempts. Five stopped early. The one full six was a sequence of epithets and other words. Local comparisons only. See the report for the test family, selection and controls.. Zero full agreements on one complete row. No second full six.

- **No reliable support.** [Do selected words carry language across the two joins in the listed order?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md) No accepted whole crossing. Three selected rows and three adjacent previous rows gave no full agreement. The triple about dawn is entirely within one work. Local comparisons only. See the report for the test family, selection and controls.. Best crossing search p .3383, or .6197 with longer endings. Four orders tied for highest.

- **No reliable support.** [Do first, middle or last words of sentences in value order continue as language?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) No winner exceeded the matched comparisons. Take one fixed slot in either direction. Score both six-word halves, including the join, among within-work and cross-work candidates. No replicated effect after Holm correction across six tests per panel. 3,662 and 6,772 windows in A, 2,384 and 2,976 in B. Best-window ranks .2551 and .2727 in A, .3310 and .3236 in B.

- **No reliable support.** [Do masked readers agree on sense-bearing spans from the sentence sort?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) Longest shared span was three words. Two AI readers of the same family marked overlapping spans in جان بسيار يافت. No six-word overlap from the proposed order, reversal, length order or shuffle. Descriptive agreement in 72 masked items. Meaning requires an additional judgment. At six words, 0 of 12 proposed, 1 of 12 matched alphabet and 12 of 12 intact, ten distinct intact passages. Nine complete intact strings accepted by both.

- **No reliable support.** [Does reading the next word in the two languages yield a continuation?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/witr.md) Both resume local syntax. انكنت and بوده belong to their own clauses. No next-word instruction links them. Does not test any other offset. Two words, one after each expression.

- **No reliable support.** [Do the Báb’s single changed words, read in manuscript order, form a statement in 54 unread chapters?](changed-word-reading/README.md) 28 words, no more connected than shuffles. Three of 27 neighbouring pairs stand side by side somewhere in the Qur’án or the commentary. Shuffled orders average 4.0. Three model readers did not pick the true order from five unlabelled lists. p = .86 against a threshold of .01 fixed in advance. 9,999 shuffles. All 99 one-word changes gave 29 of 98 pairs against a mean of 30.2, p = .71.

- **No reliable support.** [Do the words the Báb puts into Qur’ánic sentences when he changes two or more words, read in manuscript order, join into Arabic across places?](loose-paraphrase/README.md) No: 13 of 47 joins attested against 13.8 for shuffled places (p = .73); substituted words alone 3 of 35 against 5.5 (p = .97). 54 held-out chapters of the commentary on Joseph; 62 gapped Qur’ánic paraphrases with two or more changed, added or dropped words; 97 changed words at 48 places after spelling, split-word and stock-phrase exclusions Two pre-registered sequences at .025 each (Bonferroni). One-sided permutation test, 9,999 shuffles of whole places, seed 4662

- **No reliable support.** [Do blind readers find the true order of the looser changed words more connected than shuffles of the same places?](loose-paraphrase/README.md) No: one reader found no list more connected, the other narrowly preferred a shuffle; the one command both found, «فأتوا بشهدآئكم», is a single place rewording Qur’án 2:23. Five unlabelled lists: the 97 changed words in manuscript order, three shuffles of whole places, and the 50 Qur’ánic words replaced Pre-registered: a hit needed both readers to name the true order. Forced choice among five lists, two readers

- **No reliable support.** [Do the four letters of a gate name locate a readable sequence in its four modes?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/four-amounts/README.md) The planned two comparisons fail. Keep each selected word, in order. The number of attested adjacent pairs in BH Arabic is close to the shuffle expectation. 19,999 draws, one-sided p = .5903 and .80795. 37 eligible gates. 35/111 attested vs 35.27 shuffled and 39.46 for nearby positions.

- **No reliable support.** [Does a masked reading recognize connected language across two consecutive selections?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/four-amounts/README.md) No extraction judged connected. One masked AI reader identified two intact prose controls. No selected eight-word row was judged connected. Descriptive comparison. Three panels. 0/3 selected readings and 2/3 intact passages.

- **No reliable support.** [Do the last two words before a refrain form a thought across four intervals?](https://github.com/empyrien/wordofgod/blob/ccb5a37e59f2e1a4a4b1fa4b8590962575f86d31/research/refrain-endings/README.md) Two plausible openings, three one word earlier. Both readings were compatible on two target openings, three earlier selections and no shuffled openings. Both earlier and later families gave one target opening. Short-fragment sensitivity was poor. Neither comparison passed. 32 families and 224 votes including controls. Paired one-sided p = .8125 against the earlier position and .25 against reordered pairs.

- **No reliable support.** [Will the next four returns continue the proposed thought in order?](https://github.com/empyrien/wordofgod/blob/ccb5a37e59f2e1a4a4b1fa4b8590962575f86d31/research/refrain-endings/README.md) Neither opening continued. Two new readers rejected all three extended targets, including both compatible openings. The same readers accepted all sixteen continuous passages. One earlier selection drew different interpretations. Exploratory comparison. 0/3 targets and 16/16 controls accepted by both. A second assessment found 13 compatible controls. Selected follow-up.

- **No reliable support.** [Can the first two nouns alone supply the step for a new sequence in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/10caf9b48c95d56fd5f79bb89c8662249bf6d2e8/research/four-realms/README.md) No new family completed the list. The four Bahá’u’lláh successes already had lists. Two encounters in the Reference Library overlap the earlier corpus. Reading the next named words without a step captured every exact success. No transfer beyond known lists. Outside earlier families 0/395 M J and 0/23 L J. In all first starts 0/401 and 4/30, versus 0/401 and 5/30 by scanning.

- **No reliable support.** [What happens when the last two words before a match are read in earlier Arabic volumes?](https://github.com/empyrien/wordofgod/blob/e3399d982c9e68d6d0d71cc4aaf724bd17aa77a6/research/paired-tens/README.md) The prescribed order yielded no jointly connected opening. Both readers gave a reordered biographical fragment a possible reading across sixteen tokens. A word interpreted as a name actually describes prose in the source. An apparent continuation in a control. Some genuine passages were missed. In twelve volumes two readers accepted 0 prescribed, 2 shifted, 2 reordered and 8 continuous openings before comparing meanings. In the three long volumes the corresponding counts are 0, 0, 1 and 1.

- **No reliable support.** [Do the petition words independently locate their prayers?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/petition-words/internal.json) Three expected placements after leaving out ruby. The comparison holds the initials fixed and separates the motivating ruby example. No remaining attribute occurred exclusively in its expected prayer. Comparisons account for shared initials and group assignment. 3 of 18. There were 48 tied and 48 better swaps. 602 of 720 group orders do at least as well. The alternative عقل reduces the hits to two.

- **No reliable support.** [Would a single counting or transcription error explain the missing steps?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/literal.md) No edit is close by this measure. Checked substitutions, insertions, deletions and available textual variants separately. Word-length near matches belong to a different test. Exact numerical distance. Minimum five changes in a source list, median eleven. Two controls reach five. The four source variant checks recover no complete edit.

- **No reliable support.** [Do other short descriptions recover more edits than controls?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/comparisons.md) An interval rule recovers six edits and seven controls. Nine alternatives cover lengths, letters, reduced steps, absolute addresses, runs, parity and endpoints. Only intervals reproduce an edit. Alternating runs from reduced values recover two controls. Matched comparison across nine variants. Eight interval starts reproduce six edits and 57 reproduce seven controls. In the 16 exercise extensions ten copy a continuous stretch and six give no words.

- **No reliable support.** [Does walking by the target words’ own abjad costs recover a whole exercise?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/comparisons.md) Only a control ended as required. We tried hitting word ends, landing inside a word and restarting the count after a landing. Each was tested under two spellings. Best of six compared with 199 reorderings. Eight natural matches for B01c end at the source limit. No complete exercise. Overall rank 200 of 200.

- **No reliable support.** [When the selected edit is only the beginning, do the next nineteen words carry meaning?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/comparisons.md) The controls do at least as well. Fifteen sites reproduce four exercises as prefixes. The only fully accepted exercise panel relies on a cut that removes the preceding possessive construction. Two sets of 4,095 comparisons with a 0.05/15 criterion. Best worse-case rank 139/4,096. Paired readers accepted 1/14 whole exercise panels, 3/15 controls and 2/14 moved-block alternatives. Two of 120 replies were missing.

- **No reliable support.** [Do eight numerical procedures from the Báb’s main records or 361 names supply new coherent language?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/wide.md) The best opening mostly repeats the source invocation. Eleven of twelve normalized words match. The exception exchanges حول and الأحد, both 44. Two readers agreed on a span of seven words there. 199 full opening comparisons and up to 4,095 of each continuation type, cutoff 0.05/32. 56,445,648 attempts yielded 10,232,621 eligible paths. None of 28 fully comparable slots passed. Best worse-case rank 59/4,096. Only 211/248 reading assignments returned.

- **No reliable support.** [Can any 38 consecutive values select a sustained reading across the numbered Aqdas?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/wide.md) The full sequence failed to distinguish itself. Keep the first destination word fixed and allow any other instruction start that fits the 10,307 words. 199 whole-search comparisons per ordering method. 2,990,560 eligible starts. Best ranked 192 and 193 of 200. Of 2,160 held-out passages, 2,110 scored higher. Only 40 of 64 language responses returned.

- **No reliable support.** [Does the same 38-word procedure work in other main BH texts?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/wide.md) No advantage over the competing orders. 416 of 11,416 works have room. No reader pair agreed beyond six consecutive words in the direct cases. 199 whole-search comparisons per method. 62,677,502 eligible routes. Ranks 80 and 86 of 200. 48 of 64 judgments returned.

- **No reliable support.** [Do two shorter abjad conventions improve 38-word selections?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/wide.md) Neither passed the competing orders. These variants apply a sum of reduced letters or the digital root of the whole word. Only two direct language responses returned. Individual, paired and unit-preserving comparisons over all starts. 5,691,651 starts per count. Middle ranks 173, 178 and 177 of 200. Small ranks 30, 38 and 21. Insertions recovered 18 and 17 of 20.

- **No reliable support.** [Could each of the nineteen printed expressions ending in all things give one instruction?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/wide.md) No preferred sequence under six counts. Include or leave out the constant words, using three numerical scales. The leading result is BH07324 and only five more words fit. Winner across all six counts in 999 trials per comparison. 24,643 complete applications. Ranks 195, 229 and 204 of 1,000. All six methods recovered 13 of the same 20 inserted examples.

- **No reliable support.** [Do the alphabet and named letters keep the §14 and §173 readings stable?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/fragments.md) Word divisions and hamzas matter. In §14 joining two words changes the last two selections. For §173 omitting final hamzas changes seven cumulative positions. Neither reading continues clearly across the boundary. Masked comparison after the first screen. §14 goes from 3/3 approvals to 0/3. §173 goes from 2/3 to 0/3. The sites were selected before comparing editions.

- **No reliable support.** [Do additional doubtful readings in §§40, 129 and 148 survive?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/fragments.md) No defensible continuation. In §40 joining a conjunction affects seven choices. §129 is sensitive to the same letter names as §173. In §148 two favorable readers also accepted the shuffle. Individual spelling and control checks. The §148 case places two words in the next section. Its last three selections depend on the division of nineteen.

- **No reliable support.** [Does the Reference Library edition of all 190 sections add clear readings?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/fragments.md) The additional selections do no better than their shuffles. Twenty section lengths change despite both editions having 10,307 words. A further split variant is recorded separately. Second screen masked to origin. 708 eligible starts, 706 distinct outputs. No clear cases among 200 edition-specific readings or 200 shuffles. 31 of 32 uninterrupted examples passed.

- **No reliable support.** [Can twelve successive instructions lead to coherent text in other inventory paragraphs?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/twelve.md) The strongest scores do not stand out. Searched 75,541 paragraphs excluding the Aqdas family and each destination family. The longest shared interpretation of an original reached seven words. A shuffle reached eight. 999 full competitions per control, threshold rank 10/1,000. 14,723 eligible starts in 6,780 paragraphs. Ranks 838, 812, 751. Restricted alphabet 34, 39, 29. Named letters 808, 791, 768. Fourteen of twenty insertions won.

- **No reliable support.** [Do any of the 485 results of fourteen to sixteen words carry a thought?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/twelve.md) None gave a clear eight-word unit to the masked screen. One doubtful Persian case in BH00746 changes with an attested dāl and a different paragraph division. Complete screen for the specified lengths. Zero of 485 direct and 485 shuffled cases, versus 123 of 126 intact passages. The Library division ends at 234 and cannot supply word 257.

- **No reliable support.** [Does a word-transition score prefer the observed order?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/moses.md) Other orders do at least as well. Tested steps, words, positions of unit steps and movement of four original groups. The denominator includes the observed order. Descriptive ranks after selecting the shorter case. 7/60 step orders, 215/720 word orders, 2/3 restricted step orders and 18/24 group orders tie or exceed its score.

- **No reliable support.** [Does the inscription beat other forward jump orders preserving the four adjacent pairs?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/library.md) The advantage vanishes with matched alternatives. Three new sessions read all 616 again. Only two of the first thirteen were marked clear again. The same two cases broke at eighteen. Fresh matched comparison conditioned on the earlier screen. 12/616 original versus 12 and 17 of 616 for the two orders. Paired sign references 1 and 0.458. Of 120 intact examples, 116 passed.

- **No reliable support.** [Can the same rule continue in every published paragraph long enough for eighteen words?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/library.md) No clear sustained reading. 246 paragraphs allowed six further jumps. The only doubtful reading, AT052 ¶6, drops a negation immediately before accepts. The words after the question remain unresolved. Full coverage of the eligible paragraphs with two matched alternatives. Zero clear in all three sets of 246. One uncertain on the original. 118 of 120 uninterrupted passages and none of 120 shuffles passed.

- **No reliable support.** [Do the next six values after 30 30 5 1 30 1 give a connected twelve-word reading more often than matched orders?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/after.md) The early lead weakened under a stricter comparison. The 3,571 letter sites outside the destination family yield 1,285 different six-step continuations inside the Tablet. The same selected words recur across many trials. Descriptive paired judgments without an independent-trial probability. At twelve words 187 both clear in source order, 140 in reordered steps, 145 in mixed words. The next comparison fixes three of the additions.

- **No reliable support.** [Holding the first nine words fixed, do the next three values favor the original source?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/after.md) More comparisons favored the alternative. The tighter comparison holds the opening and the first three added words fixed. It was designed after inspecting the earlier results. Paired comparison among differing orders. Of 1,022 pairs, 34 favored the original only, 64 the alternative only, nine both and 915 neither.

- **No reliable support.** [Does the end of a nineteen-letter invocation supply the stopping point?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/after.md) No clear fifteen-word result. After the initial four letters and the six used for the opening, the nine remaining letters fix a possible ending. Complete qualifying formulas under the stated spelling. 1,204 qualifying invocations gave 233 distinct readings. The first reader judged four uncertain and none clear.

- **No reliable support.** [Can another inscription or formula take the Moses selection to eighteen and then 24 words?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/after.md) No sustained reading. The first pass found a possible long reading at only a handful of sites. The cases surviving that screen had no jointly clear extension. Screen with fresh review of the possible readings. At eighteen, one clear and eight uncertain among 2,420 supplied paths on the first pass. No clear agreement in the recheck. The unresolved readings failed at 24.

- **No reliable support.** [Can the six later jumps connected with musk carry the same reading from either zero or 415?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/after-musk.md) Neither start sustained the reading. Holding the later numbers while changing the start is a diagnostic. No source justifies assigning 415 independently. All distinct longer continuations from two offsets. 155 occurrences in 55 works. Two of nine shorter readings clear at either start. None of the 23 longer paths clear at eighteen from either start.

- **No reliable support.** [Do the exact matches keep producing words that fit the chosen opening?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/first.md) A small early difference did not persist. Every pair was screened. A second assessment followed if either order was possible. Two openings accounted for 32 of the 43 short positives. Matched steps with shared passages, descriptive only. 2,526 actual sites. At six more words 43 of 1,639 jointly clear against 36 reordered. At twelve more, zero of 2,118 against one.

- **No reliable support.** [Do new openings composed by Claude before lookup yield a sustained selection?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/opus.md) Six matched and none continued clearly. The 24 proposed openings were composed without access to supplying sequences. Independent readers judged all 44 and 49 continuations at the two lengths. Second editor and new passages with reordered comparisons. 18 openings clear twice. Six matched letters against two rearrangements. None of 44 and none of 49 full readings clear twice in either order.

- **No reliable support.** [Do common whole-word values help when larger gaps are permitted?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/whole-words.md) Exact matches occur mostly in short formulas. The editors worked with twelve allowed steps. Two recurring expressions gave 1,317 of the 1,416 matching locations. No six-word proposal matched. Complete paired review of the distinct continuations. 20 of 60 openings matched. Zero of 645 with six further words and zero of 1,103 with twelve cleared both readers in any order.

- **No reliable support.** [Do readable endings continue after a broken beginning is set aside?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/tails.md) Plausible fragments did not continue. The same ending drew different responses after different openings. Reviewers and contexts both varied. Claude judged the endings separately. Selected on at least one plausible earlier context, with new controls. 12 of 17 isolated endings clear to Claude. None of 19 source sites sustained six more steps, or of 18 eligible sites at twelve or eighteen more.

- **No reliable support.** [Do letter addresses sustain an opening when a whole-word count fails?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/land.md) Two initial readings survived twelve steps, one in the comparison. At each addressed letter take the enclosing word and stop when a word repeats. Across the four selected passages the normalized word divisions agree between editions. All distinct twelve-step continuations, matched block permutations and mixed controls. 48 proposals. Letter counting gave 1,966 sites and 2 of 158 clear against one reordered. Word counting gave 435 sites and 0 of 193 in both orders. Zero mixed in both.

- **No reliable support.** [Does reading a multiply marked word once improve continuation?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/land.md) The sampled new readings did not pass. Permitting further marks within the same word kept 1,966 starts. This creates many more possible readings. Most have not been judged. Fixed sample at four destinations and longer versions of earlier candidates. 1,809 paths, 1,651 new. None of 96 sampled new paths or seven further lengths was clear twice in any order. 17 of 18 ordinary excerpts passed.

- **No reliable support.** [Can the same seventeen values give an exact return to فاعلم in another work?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/return.md) No outside return at the same step. All main BH paragraph openings with this word were eligible. The two within-book cases meeting the distance rule were checked separately. Complete outside transfer at the specified starts. Among 69 starts outside the book, 31 repeated a word, 30 overran the text, eight reached seventeen steps. None of the eight reached the first return as required.

- **No reliable support.** [Can different sources supply a connected passage between two occurrences of فاعلم?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/return.md) No clear supplied example in the assessed comparisons. Claude supplied 54 openings at the nine eligible boundaries. Six distinct readings reached the second occurrence at step seventeen. An attractive comparison omits a material verb. All primary readings, plus samples from other lengths and cases without chosen openings. 38,451 combinations, eight primary hits giving six distinct readings, zero clear. The samples of 38 other lengths and 82 unrestricted paths gave zero actual and one reordered reading.

- **No reliable support.** [Do complete coordinated lists select better language than their reversals?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/lists.md) One supplied and two reversed readings initially clear. Two separate rules counted from an earlier invocation or the first term. Reversing the main terms kept every separating step of six and the endpoint. All complete distinct comparisons outside the example and destination families. 370 book and method combinations, 358 eligible occurrences, 344 distinct comparisons. One original clear twice against two reversals and zero mixed. No accepted continuation.

- **No reliable support.** [Are the last seven or all nine words clearer than shuffles ending in the same word?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/orders.md) No advantage in the observed judgments. A separate group judged each length. Every accepted seven-word order shared its final five positions. Two pairs passed on both sides, one only in order, two only mixed. Descriptive comparison of dependent strings, with ten masked AI readers. Seven words, three of 60 clear in order and four mixed. Nine words, zero in both groups of 120. Ordinary seven and nine word excerpts gave 10 and 11 of 12.

- **No reliable support.** [Does a different source supply the same Persian words and a new continuation?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/restart.md) The four searches return to one location. The search allows every occurrence of each normalized word in the Íqán. A second program checked the original archives. All matches recover the same preceding start at BH10307 paragraph 2 word 2. Exhaustive lookup of internal distances for four previously observed strings. 12,311 BB and BH records outside the destination family, 6,120,224 words. One whole-word match for each of five, six, seven and nine words. No individual-letter match and no new continuation.

- **No reliable support.** [Can both grammatical joins be defended independently?](https://github.com/empyrien/wordofgod/blob/4269dd396c6d2b21d7da101ed401fffd10ad520c/research/inserted-words/README.md) Two originals and two reversals passed both cuts. The answer could take the verb for rising, but neither fresh reader endorsed the next transition clearly. Follow-up after knowing the first votes. All 21 BH cases assessed in three conditions. Of the two originals with four favorable judgments, the readers attached one adjunct differently. Twenty intact controls passed.

- **No reliable support.** [Do unranked cumulative word values produce readable endings more often than matched alternatives?](https://github.com/empyrien/wordofgod/blob/f8bb35e8d3d2405565012268337c7d1bb8b79151/research/unbroken-steps/README.md) 29 possible originals and 38 alternatives. A blinded screen examined all 9,257 pairs of twelve words. Only 161 different sequences of steps supplied them. No advantage for the original order. 27 original only, 36 rival only and two both. Two-sided sign flip probabilities .314 by site and .50 by supplying family, conditional on exchangeability.

- **No reliable support.** [Do readers agree on the same thought in the last eight words?](https://github.com/empyrien/wordofgod/blob/f8bb35e8d3d2405565012268337c7d1bb8b79151/research/unbroken-steps/README.md) No original received two clear readings. Two further readings of all 65 flagged pairs and extra checks allowed a fragment and required a shared construction across two gaps. Selected follow-up. Four rearrangements received two clear marks. At most two had matching glosses on review. Ordinary prose got two clear votes in 28 of 32 cases.

- **No reliable support.** [Does the rule carry a fragment across six further steps?](https://github.com/empyrien/wordofgod/blob/f8bb35e8d3d2405565012268337c7d1bb8b79151/research/unbroken-steps/README.md) Neither order worked on any of 22 pairs. A permissive threshold kept near misses in the comparison. No original or matched rearrangement convinced either reader. Selected continuation check. Both readers rejected all 44. Both accepted 16 of 22 new ordinary excerpts. Unknown language can be harder to recognize.

- **No reliable support.** [Does 30, 30, 5, 1, 30, 1 begin a coherent reading?](https://github.com/empyrien/wordofgod/blob/f8bb35e8d3d2405565012268337c7d1bb8b79151/research/unbroken-steps/README.md) All 19 exact starts missed. BB00381 supplied all 81 occurrences within these openings. The near miss at BH00002 ¶29 starts one letter earlier. Its first substantial break precedes the catalogue expansion. Descriptive overlap with earlier searches. Two AI readers disagreed on the grammatical subject. All 35,753 Íqán token forms agreed between PI and the pinned Reference Library edition.

- **No reliable support.** [Can the proposed two works yield an additional sentence?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/two-epistles/findings.md) Rejected. Two masked readers both rejected the focus passage. The primary sensitivity test also failed. Exploratory audit. 57 of 161 matched pairs ranked at least as high.

- **No reliable support.** [Can the competing arrangements yield a sustained reading in order?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/words-in-order.md) No qualifying continuation. Repeat selection of the best twelve on the same words shuffled. The best window in INBA 36 does not continue clearly. A separate exact trigram measure misses most genuine Arabic.. 20 assessable streams. Best window p = .01355 before adjustment. Adjusted p = .542 for 40 opportunities.

- **No reliable support.** [Can four jumps between repeated words carry a thought at distance nineteen?](https://github.com/empyrien/wordofgod/blob/3028f13acf32f8de263195ae6c7bf358677ca7cf/research/open-passages/README.md#four-jumps) The clearest opening loses the people it refers to. BH02252 skips Muḥammad, his family and companions. All four jumps use the conjunction meaning and, a frequent result at all three spacings. No advantage established. The starts overlap and the samples are small.. Both readers accepted 0, 1 and 2 of six openings at 18, 19 and 20. Zero of the 18 full extractions passed. Five of six continuous passages passed.

- **No reliable support.** [Do five words out of every nineteen yield sustained language?](https://github.com/empyrien/wordofgod/blob/3028f13acf32f8de263195ae6c7bf358677ca7cf/research/open-passages/README.md#five-words-in-nineteen) Familiar Arabic praise breaks at the next selection. The strongest opening in the Book of Names restarts a relative clause. Three copies share all 62 underlying words. Selection for familiar word combinations favors familiar expressions.. 34,111 blocks at each offset. One of eight main openings and zero of eight continuations passed. Starting seven words later gave zero and zero.

- **No reliable support.** [Can a single word restore the people dropped by the four BH02252 jumps?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/witnesses.md#could-a-single-word-have-gone-missing) No such correction in the tested window. The named letters spell Muḥammad. Three jumps discard essential parts of the reference. Other works preserve the salutation. Bounded edit test. The two listed manuscript copies were unavailable.. 20,271 trials in the first 116 words. 9,750 preserved the opening. None recovered the name and the people.

- **No reliable support.** [Do the words after 5, 9, 19, 95, 361 or one of three written signs yield a readable passage?](https://github.com/empyrien/wordofgod/blob/917a77ea97d7eae36e9d1ca3710a1adf15f0e698/research/short-readings/README.md#moving-the-pieces) The best raw score came from repeating the same three words. Compare the joins of the first eight pieces with pairs and triples in a separate index. Only the last four pieces were reserved. All 999 permutations of the whole search matched or beat the maximum. 2,660 groups in 591 records. Maximum 14/21. Zero of fourteen selected main readings against thirteen continuous comparisons at both lengths.

- **No reliable support.** [Does the source order of the eight pieces help after allowing for familiar words?](https://github.com/empyrien/wordofgod/blob/917a77ea97d7eae36e9d1ca3710a1adf15f0e698/research/short-readings/README.md#moving-the-pieces) Two openings tied and the wider search explained the size of the advantage. The strongest Arabic set followed alternating letters. The strongest Persian set began one word later after 9. Exploratory follow-up after seeing repetition. Combined plus-one estimate 0.339. Both scored 5.25 above their mean over all 40,320 orders. Of 999 whole searches, 256 surpassed and 82 tied. Zero of eight main readings passed.

- **Inconclusive.** [Does a shared opening address predict the first word that follows?](opening-pointers/README.md) One of five predicted words matched. The Báb’s most frequent next words supplied predictions for two addresses in Bahá’u’lláh’s Additional Tablets. The only match was a common particle.

- **Inconclusive.** [Does the number eleven address a particular gate of the Book of Names?](one-and-he/stages.md) Ten available eleventh headings. The instruction about the prayer comes under IX.19. The parallel promise comes under III.11. XV.11 is absent from the available headings.

- **Inconclusive.** [Does a direction in the Báb’s index give a name by the next Qurʾānic word?](index-table/README.md) A real direction with a disputed answer. Princeton and Berlin support “after” and Naṣr. The prediction Fatḥ fits part of one genealogy. Published sources disagree about the person.

- **Inconclusive.** [Are the steps of five at the start of BH01037 exceptional?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md) One instance and comparable alternative programs. Positions 15, 20, 25 and 30 form an initial progression. Splitting the printed Persian prefix changes the last two indices by one without changing the selected words.

- **Inconclusive.** [Can the nearest aligned names supply an interleaved clause?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md) Strained reading with doubled adjectives. One compact comparison reached seven of eight words in one direction. Taking words outside complete runs gave insufficient length.

- **Inconclusive.** [Does the official eight-work sequence selected through 187 sustain a reading?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/readings.md) Six readable words with a fragile link. القيوم matches العفو at 187. The latter is a noun in its passage. Removing that one use ends the route after two works.

- **Inconclusive.** [Can a name value give a distance and agree with the spelling choice?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/witnesses.md) الامر at 272 selects one correct successor. The inventory gives 199 plus 73 for BH00777 → BH04548. A consistent split gives 274. Two separate masked AI counts gave 273 with uncertainties.

- **Inconclusive.** [Does the Pen fragment from four Tablets extend across the two outside words?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/paths.md) Two readers parsed the four middle words. القلم المهيمن هو الامر under the split of الذينهم left both outer words unresolved. A fresh pair disagreed on the central reading.

- **Inconclusive.** [Are the selected last and first words across neighboring gates unusually often attested together?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/four-amounts/README.md) A possible lead only. This comparison was isolated after examining the failed primary result. Gates are shared.

- **Inconclusive.** [Do masked readers agree on the meaning of genuine eight-word fragments?](https://github.com/empyrien/wordofgod/blob/ccb5a37e59f2e1a4a4b1fa4b8590962575f86d31/research/refrain-endings/README.md) Below the calibration requirement. Two panels of three judged the whole mixed set. A separate assessment compared their readings on joint positives. Catalogue language can differ from the language in an excerpt.

- **Inconclusive.** [Can the two words just before each second endpoint supply a connected reading and a continuation?](https://github.com/empyrien/wordofgod/blob/448d885259c81afbb22ca621a8f214353bb54524/research/explanations/fragment.md) One opening, two equally plausible alternatives, no continuation. Only BH00286 yielded four intervals. The same endpoint pair produced all four. On the spelling replay both readers allowed a fragment under each of the selected, shifted and reordered arrangements.

- **Inconclusive.** [Do any of the 710 distinct eight-word or longer readings in the Aqdas make sense?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/fragments.md) Two cleared the initial masked screen. The screen accepted two selections, no word shuffles and 94 of 96 genuine excerpts. A single screen can miss unfamiliar language.

- **Inconclusive.** [Does the thought cross the inventory paragraph boundary?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/twelve.md) No shared reading bridges the join. All twelve eligible cases went to review. Only six reader pairs returned for the direct results. One shared five-word fragment begins after the break.

- **Inconclusive.** [Could the initial screen have missed a longer connected passage?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/joins.md) A Persian recheck passed at one length only. A new pair reviewed every comparison with a clear shorter predecessor on either side. Wording, attribution and later changes in word division limit the result.

- **Inconclusive.** [Do the two initially readable letter selections continue as Arabic or Persian?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/land-reading.md) Both have a contested join. The Arabic changes subject and uses a noun from a later paragraph. The Persian retains an uncertain auxiliary. The sole net advantage is the Persian example.

- **Inconclusive.** [Is the repeated خود required for the Arabic reading secure in the Persian source?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/land-reading.md) The repeated word is unresolved. A separate Persian reader singled out this use among five. The available INBA scan passes over the relevant pages. The original text was kept.

- **Inconclusive.** [Do successive paragraph endings give a connected thought?](https://github.com/empyrien/wordofgod/blob/2bb30936eb1948ca8a4efc39b0551d5157a56be1/research/cadence/README.md) No accepted candidate and weak sensitivity. No reader marked any of 24 focal or 121 other groups connected. None of the same-word permutations passed either.

- **Inconclusive.** [Do litany columns generate a connected sequence?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/litany-columns/findings.md) Reader control failed. Too many foreign continuations passed. The column results were left ungraded.

- **Could not test.** [Does a letter stand for the position of a different letter inside a named word?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md) No second strict opportunity after BB00204. Only removing the article makes ج as 3 select ر in ثمر. In eleven broader cases six were out of range, three unscored and two misses.

- **Could not test.** [Can the next title run sustain a walk across eight different destinations?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) All 225 starts stopped after one word. The next run was unavailable in 83 cases. The remaining 142 had no unique outgoing step.

- **Could not test.** [Does skipping to the next usable title run support a longer walk?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) One two-word walk and 224 single words. BH04327 to BH00130 to BH00125 gave من ان.

- **Could not test.** [Can the 1,216 headings order body words by distinct values?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/arithmetic.md) Too few unique positions. Among fifteen matching works only two supplied unique eligible positions. A separate wider search gave a six-word row with no agreed complete reading.

- **Could not test.** [Can a shared name span its own numerical value in words and select a direction on these links?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md) Only one informative decision. The only decision was wrong. 132 pairs tied. In the larger single-book transfer set 61 right opposed 64 wrong.

- **Could not test.** [Can the shorter index supply missing endpoints for a replication?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/four-amounts/README.md) Calibration failed. The check outside the known displacement fell short of 80 percent. No new words were selected.

- **Could not test.** [Do four disjoint pairs worth 110 per work provide an eight-word opening?](https://github.com/empyrien/wordofgod/blob/e3399d982c9e68d6d0d71cc4aaf724bd17aa77a6/research/paired-tens/README.md) At most two intervals per work. Two programs obtained identical eligible sites and positions. Joining different Tablets would change the method.

- **Could not test.** [Can every proposed short reading be evaluated as an eight-word passage in §3?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/literal.md) Only one instruction start fits eight. There are 58 starts giving five or more words, yielding 54 strings. The apparent five-word choice from BH00027 loses coherence when extended.

- **Could not test.** [Could all 32 opening slots be compared on their continuation?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/wide.md) Four lack an opening or enough eligible comparison sequences. The exact procedure on 361 names never reached 24. Three further continuations lacked the 999 eligible reordered instructions required.

- **Could not test.** [Can a selection in a numbered section continue for six words after a reset?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/fragments.md) No eligible continuation reaches six. The next section has at most five under the rule that consumes an overshoot. No single section fits fourteen steps either.

- **Could not test.** [Are there enough repeat-recitation commands for the proposed comparison?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/recitation-review/findings.md) No. No clear instances qualified in the development material.

- **Observed.** [Can the procedure recover concealed continuations without matching known sentences?](fragments/README.md) 94 of 115 planted 25-word continuations recovered exactly. Among 30 controls without any five-word overlap in the training paragraphs, 20 were recovered exactly.

- **Observed.** [Can we recover a secret starting position and abjad rule in altered copies?](word-steps/README.md) 65 of 148 entire planted fragments and 145 of 148 divisors recovered. The final 13 positions matched in 68 copies. Paths can converge after a different start.

- **Observed.** [Can a local repair wrongly delete a word when two pieces merely traded places?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/whole-order.md) 146 needless deletions in 1,200 neighbor-exchange trials. 138 removed one of the exchanged pieces. Letting a swap compete reduced needless deletions to 90.

- **Observed.** [Does correcting the typed text of INBA 3 at the six newly read places change the spans that the frozen changed-word rule accepts?](disputed-runs/README.md) No: 56 qualifying spans with or without the six new corrections; none added or lost, so the held-out sequence and its score are unchanged. The frozen alignment and extraction of the changed-word reading on all 111 chapters of INBA 3, typed text corrected at 12 places read in the photographs

- **Observed.** [Does the synthetic word-root benchmark reproduce its planted result?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/review-december/README.md) Yes, on the planted text. A gapped example retains more forward adjacency than any shuffled target. Queue coverage is not evidence of a message.

- **Observed.** [Can the distance between four covered realm names locate ruby in the gap?](https://github.com/empyrien/wordofgod/blob/10caf9b48c95d56fd5f79bb89c8662249bf6d2e8/research/four-realms/README.md) Every first doubled gap locates the word. In the Báb's lists the first two intervals give a step. When the last interval is double, the missing step yields ruby. The ordering cue ties a simpler reading based on the word itself.

- **Observed.** [Can we fix fifty intelligible edits before consulting numbers?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/aqdas-readings.md) The selection was possible. Three masked AI assessments per item accepted all 64 proposed shortenings. Eight of 64 matched controls also passed unanimously.

- **Observed.** [How far does the illustrative sequence 5, 6, 4, 10 get?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/literal.md) The full count stops after two values. These advances specify words 5, 11, 15 and 25. The demonstration supplies no candidate sentence.

- **Observed.** [Can the Báb’s shorter counts give the four illustrative steps?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/comparisons.md) Twenty starts give them on the middle count. One example begins قم و قل الهی and continues to words 35 and 40. The smallest count cannot represent 10.

- **Observed.** [Could a 38-word insertion win against the rest of the search?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/wide.md) Usually, at the specified locations. Each of 416 long targets received a separate insertion in a temporary copy and faced the same competition.

- **Observed.** [Can unchanged counts and short joins conceal a change of sense?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/rehearsal.md) Moving blocks changed how both examples read. The same sixteen positions and the same words gave different judgments with four blocks moved. A plausible shorter interpretation can still be misleading.

- **Observed.** [Do actual placements always win under the opening procedures?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/wide.md) Many genuine placements lose. Recompeted after inserting held-out excerpts at fixed addresses, with the entire continuation checked.

- **Observed.** [Would a printed final hamza leave the leading directions intact?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/wide.md) Most of the addresses move. Three leading paths overlap in BB00005 ¶1024. Attaching the final hamzas removes all their unit steps. A separate systematic variant joins 1,215 cases in 26 records.

- **Observed.** [Why do all twelve successful length checks draw on just two sources?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/twelve.md) Few other starts have room. Eight draw on BB00381, four on BH00132. With both target sizes allowed to vary up to 436 only 43 starts from 16 records remain possible.

- **Observed.** [Does representing each circular band once change the eligible readings?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/twelve.md) The separated form opens up 89 continuations. Joined words alone give zero. Masked reading of the new selections found two doubtful cases beginning at the same lām. The additional sixteen alphabet cases gave none.

- **Observed.** [Can six steps from the first lām produce an intelligible sentence about Moses?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/moses.md) An isolated reading is plausible. Starting at the fifth separated letter in BB00381 ¶8 gives BH00031 ¶16 words 30, 60, 65, 66, 96 and 97. The middle object in the original points to My Beauty. The cut was chosen afterward.

- **Observed.** [Are the six jumps or selected words unique in the inventory?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/moses.md) The match depends on the unit of counting. The one token match comes from individually written letters. Ordinary letter streams contain the sequence frequently. The three new joins are absent from the normalized BB and BH texts.

- **Observed.** [How often do the six landings produce three words ending in ناه?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/moses.md) Only the Moses paragraph from the beginning under the fixed steps. One other inventory paragraph BH02222 needs a free offset of 14. Its Library division requires 41. It has no clear continuation.

- **Observed.** [Do readers without the English recover the isolated grammar?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/readers.md) Three of three accepted the sentence while retaining pronoun ambiguity. The three readings also judged sixteen other jump orders complete unanimously. The sample favors connected clauses, including under alternatives.

- **Observed.** [Does the unchanged selection beat a random order of its own twelve words?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/library.md) More readings were judged clear than after shuffling. From 630 eligible paragraphs exclude twelve from known sections and two prior outputs. Four adjacent pairs give the original an advantage in this comparison.

- **Observed.** [Does the specific triple ending recur in the published collection?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/library.md) Only the original paragraph produces it. Six orders hit the same verbs. The feature was defined after the original observation, so its rarity is descriptive.

- **Observed.** [How specific is the four-word clause about water and clothing?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/after-water.md) The narrow spelling pattern reuses the same four positions. Six orders gave the same rare four-word shape. The following words did not sustain the clause. The pattern was chosen after inspection.

- **Observed.** [Can preselected Arabic and Persian fragments be supplied by numerical distances in other texts?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/first.md) Some have exact matches among consecutive letters. An editor chose 36 openings in each language. Two masked judgments accepted 70 of 72 selected openings and 29 rearrangements. Common short distances produced many overlapping matches.

- **Observed.** [Does a letter named by the Báb supply a full six-word proposal?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/first-letter.md) One heading gives an exact opening. The name of bāʾ and beginning of the next word explain four values. Two manuscript witnesses support the wording. No instruction connects it with the target and the continuation breaks.

- **Observed.** [Can the seven missing Arabic words at the same positions be explained by one change of spacing?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/lists.md) Yes, the count changes at word 95. The other edition joins بنور and اللّه. Separating the two in a comparison copy restored the entire normalized sequence. Neither spelling was declared authoritative.

- **Observed.** [Which part of the appealing Persian reading is fixed by the order of the list?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/orders.md) The last word is fixed by the sum. Interchanging the first two terms exchanges their contributions before the third address. The last seven words do not change. All continuations beyond the full list coincide.

- **Observed.** [Is the knowledge reading of علم کتاب attested in the other passages?](https://github.com/empyrien/wordofgod/blob/81f09e5a64ea2d2e895ac53d67bb4a9e1df3ee8f/research/number-readings/orders.md) Two related uses support this sense. A printed commentary and a manuscript witness both have the expression in a phrase about a single letter of the knowledge of the Book. At the selected place in the Íqán, علم means a banner.

## Recovering words and word order from abjad values

**When to revisit.** Supply an independently specified search window, ordering rule or first-word constraint. Test whether it picks one reading from the complete set of alternatives.

- **Exact prediction missed.** [Do the Báb’s five attributes supply five numerical word pointers?](attribute-pointers/README.md) Zero matching five-word windows. Across INBA 61, INBA 49 and the Additional Tablets, no five consecutive words within the tested boundaries had the five prescribed values in any order. The separate order test in INBA 61 had no eligible cases.

- **Exact prediction missed.** [Do the first three column initials and the final name value fit the linked tablet?](three-sources/README.md) No selection met both requirements for 2,041 or 2,052. BH00018 ¶88 with initials ح ط ش, 8–12 distinct letters and three separated words. Neighboring ¶¶86–87 also missed.

- **Exact prediction missed.** [Does the commentary contain four separated words forming the fourteen letters worth 693?](three-sources/README.md) None of the 8,535 selections of fourteen distinct standard letters gave the sum. BH00020 in successive blocks of 95 words including the final short block. Require four nonadjacent words in order.

- **Exact prediction missed.** [Do unique repairs in the inconsistent cells match the other transcription?](letter-points/README.md) Neither of two proposals agrees. 44 discrepancies in the eleven-column table, with proposals at 3.2 and 15.8 scored against BB00005.

- **Exact prediction missed.** [Can 49 equal-valued noun pairs from the 361 rows supply a second word?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/evidence.md) Zero of 418 BB and zero of 568 BH reserve continuations. Earlier to later noun in BB00016 with the same article status after a possible joining wāw, on the fixed catalogue reserve.

- **Exact prediction missed.** [Do the other five-column pairs in the 361 names predict the exact missing word?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/alternatives.md) Zero of 60 against 35 for the training mode. The 84 new directed replacements, two words on each side, 8/9 BH records. All 60 exact calls failed.

- **Exact prediction missed.** [Does the next distinct invocation with those boundaries also average to its penultimate word?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) The sole fresh invocation fails the rule. The complete six words following بسم in BH01036 paragraph 1, ending العلي الأعلى, full written-letter values.

- **Exact prediction missed.** [Do the names in the Báb’s explicit comparison occur near مكر in BH?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md) Neither order appears nearby. BH normalized ملك and قدوس together near the specified anchor

- **Exact prediction missed.** [Do the neighboring two-word positions continue with another 260?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md) Neither matches. BH04748 ¶3 at tokens 56–57 and 68–69

- **Exact prediction missed.** [Does the direction of address supply a new word four hundred away?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/nouns.md) No qualifying change. Original changes of address and the specified position only.

- **Exact prediction missed.** [Does the normalized sequence علي محمد recover the preceding 1,001?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/thousand.md) No additional matching word or price. One word immediately before these two written forms.

- **Exact prediction missed.** [Does just the starting difference supply both new totals?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/corners.md) No simultaneous success. Initial difference plus or minus 381 or 419 and the two fixed endpoints.

- **Exact prediction missed.** [Do two matching totals recur at those distances?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/mirror.md) No pair. Both priced words at the specified distances, with the original paragraph boundaries.

- **Exact prediction missed.** [Does the alif rule restore the next word in the narrow parallel clauses?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/reckon.md) No spelling correct despite fourteen correct differences. Direct four-letter alif starts with the specified short middle words.

- **Exact prediction missed.** [Does a single following word make an exact gain or loss possible on unmarked BH locations?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/README.md) No exact answer. BH source, one following word, specified frames and bases.

- **Exact prediction missed.** [Does the pronoun trigger work after قد with previously studied BH donors?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/paired.md) The actor can stay the same. Just the short and long forms after the specified particle.

- **Exact prediction missed.** [Does 238 select the word after ربك عبده?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/maryam/next-word.md) None of the continuations has the predicted value. The immediate next word at all 13 Bahá’u’lláh instances of ربك عبده misses 238 under the recorded convention.

- **No reliable support.** [Do equal abjad values restore those same local positions?](hidden-words-order/README.md) 8 wins, 8 losses and 21 ties. The rule linked different words only when they had equal abjad sums and equal lengths, excluding rearrangements of the same letters. Exact one-sided p = .598. The rule selected an order for 16 of 37 quartets and picked the printed order in 8 of them.

- **No reliable support.** [Equal abjad sums for distinct words in the Book of Names](audit/audit.md) Small exploratory excess. 2.4% above shuffled words. Anagram pairs were 1.660 times expected and other pairs were 0.987 times expected. Only at the 10% screen. Raw p = .0099. Adjusted q = .0594, above .05. Anagrams share a sum by construction.

- **No reliable support.** [Do the seven source values replace the missing number in the prayer and other texts?](fourteen/transfer.md) Only the motivating example was uniquely correct. In 37 prayer lines there were four wrong unique answers. The other 14 distinct triples yielded no correct candidate under the seven-value rule. Exploratory followed by a separate sample. Only one of the 14 other triples had a shared ending. Adjacent pair checks in either direction also failed there.

- **No reliable support.** [Can the first name’s initial predict the middle value when coupled with a shared ending?](fourteen/transfer.md) One retrospective recovery and no further matches. Qāf and the ending of Qayyúm and ʿAllúm identify Daymúm in the BB vocabulary. The Báb explicitly connects Daymúm with qāf. Exploratory after both samples were seen. Only the discovery line has the numerical equality among 37 prayer lines and 14 other triples. The inputs are overlapping and selected.

- **No reliable support.** [Does allowing the sum of two words improve the total number of recoveries?](constraints/README.md) Two new matches for 333 were offset by two lost matches. The number of agreements stayed at 1,064. Disagreements rose from six to eight. Choosing the most frequent editorial answer gave 1,107 agreements and 294 disagreements. Exploratory sensitivity comparison. A two-word sum added one distinct successfully recovered code and reading pair. Neighbors alone gave 138 unique agreements and 44 disagreements.

- **No reliable support.** [Can the full set of constraints propose a name for an unexpanded number?](constraints/README.md) No proposals passed the full rule in 1,909 locations. The BH records had 73 unique local fits and BB had eight. Only twelve locations had an address marker. Eligibility and candidate counts. The test required a single stable spelling, a title and supporting use in a separate record. Numerals include dates and annotations.

- **No reliable support.** [Do the sampled names predict the sum of a nonadjacent fragment with no repeated letters?](name-fragments/README.md) No four-word matches and 25 three-word matches in 7,549 windows. For each eligible name, select words in order with gaps from the next 19 in the same paragraph. 9,999 alternative assignments, equal weight by name. Four words p = 1 and three words p = .782. The four-word alternatives also yielded no hits.

- **No reliable support.** [Do the Báb’s candidate letter sets identify a new group of words following a name?](name-fragments/README.md) Seven matches to a set and none passing both the novelty and pair checks. Three reused or reordered the original group. The other four lacked two positive pair scores. 9,999 alternative assignments. Matching set p = .2576. The final screen was empty on both sides.

- **No reliable support.** [Do a name value and three initials from another text identify nearby words?](three-sources/README.md) 29 of 3,222 near windows and 34 comparison windows matched. Only one near and one far window also passed both word-pair checks. No ordered initials matched the strict numerical rules. One-sided sign tests by inventory number, threshold .0125. Letters p = .7844 and both pairs p = .75.

- **No reliable support.** [Does the same method work at later mentions outside the first search windows?](three-sources/README.md) 26 near and 19 far matches in 1,180 later pairs. The previously selected Arabic fragment did not recur in nine later pairs for its name. One-sided sign tests by inventory number, threshold .025. Letters p = .1943 and both pairs p = 1, with zero near and two far windows passing the latter.

- **No reliable support.** [Does the apparent remainder signal identify the order of another collection?](nineteen/other.md) Neither prescribed invocation transferred to nineteen epistles. The exploratory component in the first work gave p = .00312. Sixteen of eighteen matched pairs shared alif or lám. Threshold .025 on each comparison. Local p = .46184 and .24408. Alphabet p = .4349 and .1312.

- **No reliable support.** [Do identical words or equal remainders recur more often at distance 19?](nineteen/other.md) The pooled results gave no consistent advantage. BB00116 had a large local peak in repeated words. Descriptive comparison with 18 and 20. For unequal words, 206 Bahá’u’lláh records had positive differences and 205 negative.

- **No reliable support.** [Does Bahá’u’lláh explicitly link the two epithets by the same operation?](shadow-words/README.md) One nearby pair, no transformation. BH03895 closes a warning with divine epithets. All 12,312 records searched. Same paragraph within forty words under selected prefixes.

- **No reliable support.** [Does a numerical gap between preceding names select the next two words in Bahá’u’lláh’s Writings?](two-names/README.md) Zero exact pairs in 473 windows with cues. Unmarked windows scored zero of 2,418 and a separate sequence continuation scored zero of 299. Fixed transfer test. Even widening the gap search to the next 35 words gave no exact pair.

- **No reliable support.** [Can table order recover two words from their unordered abjad values?](two-names/README.md) 331 of 1,300 when values differed and none of six equal pairs. A frequency rule scored 336 in the unequal group. The numbers came from the hidden words. No demonstrated advantage. Three recurring expressions accounted for 271 matches.

- **No reliable support.** [Does ordering a familiar noun pair by the Báb’s list predict the exact continuation on a separate reserve?](two-names/README.md) Two of 178 exact, two reversed. The ordinary continuation baseline matched 16. The automatic rule missed all five of its overlapping cases. Descriptive comparison. The two successful phrases already occur in training texts.

- **No reliable support.** [Do newly encountered joined words share values more often under historical abjad?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/evidence.md) Neither inventory met the two-reserve criterion. Unordered pairs were counted once, excluding automatic equalities. Both reserves had to reach .005. BH 28 of 15,876, p = .0752. BB 13 of 8,604, p = .4448. Each used 9,999 shuffled alphabets.

- **No reliable support.** [Do the two successive rises of fourteen in BB00090 continue or transfer?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/evidence.md) The fourth word gives 154 against 184 predicted. No unbroken BH article triple among 14,192 has the two rises. BH11278 requires skipping two names. Exploratory check. The extra match in BB00040 is in the eighth testimony. Removing that record and the initial example leaves zero of 8,515 BB triples.

- **No reliable support.** [Do three consecutive calls have two increments of fourteen or two of zero?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/evidence.md) Neither rule matched. There were 261 distinct BB triples and ten BH triples of the form يا X يا Y يا Z. Exploratory check. The shuffled medians were also zero. The BH sample is small.

- **No reliable support.** [Can a four-token context choose Muḥammad or Nabíl in the same testimony?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/alternatives.md) 5/11 for right words, right values or left words. The training majority gave 4 and the best fixed test answer 7. Neither of the projected three-letter cues covered a position. Holm-adjusted upper tails 1. Each had 210 of 330 assignments at least as good. Eleven record-level calls were saved before scoring.

- **No reliable support.** [Does the equal-value link recover the next visible word better than ordinary alternatives?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) 10 of 221, against 16 and 23. The comparators used preceding context with a different value and the modal continuation with a different title. First calls per work scored 8, 14 and 21 of 205. Paired upper tails .962 and .999 on first calls. The known-pair exclusion gave 4, 9 and 16 of 120. The 225 calls reused 60 destinations.

- **No reliable support.** [Can alternating offsets after the two title strings give an intelligible fragment?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge.md) One span of seven words with uncertain meaning, tied in length by a scrambled control. The common span screen gave 1 of 24 linked, 1 of 24 reordered, 0 of 24 different-value and 22 of 24 ordinary. Paired span tails .75 and .50. Eight masked AI sessions. The two readings of linked item 20 differed over what was asserted.

- **No reliable support.** [Does the ambiguous Persian reading continue through the next eight positions?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) Only positions 8 and 9 were shared at the break. The fragment from BH03219 and BH00042 reduced to وكل مقصود. The first readers had differed on the initial seven words. Follow-up after inspection. Zero of six in each extracted group covered 5–12. Six of six intact controls passed. Two fresh masked AI sessions.

- **No reliable support.** [Can four successive digits-table entries occur as four adjacent word values?](https://github.com/empyrien/wordofgod/blob/1b62012b787cfffe26ab7d8d4d9e5e970f2a05c2/research/fourteen/cube.md) No match in 5,679,204 four-word windows. Two BB triples and three BH triples. No fourth consecutive term with the displayed order or any of the 23 other axis orders. Exploratory, no significance claim. 642 BB and 11,657 BH records after the family exclusions. Positive synthetic tests recovered all imposed sequences.

- **No reliable support.** [Does the first name for an amount supply the names in later figures?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md) 26 of 59 exact in the complete transcription. The dictionary trained on figures 1–10 gave five exact spellings in fifteen later attempts. Amounts can have several spellings. diagnostic or descriptive unless specified in the reported comparisons. 18 of 42 repeated values kept one spelling throughout. Removing exposed classes gave 21 exact repeats in 48.

- **No reliable support.** [Can the flank votes choose when both words really occur between those neighbors?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) Near chance under equal weighting. In 68 frames attesting both words, 305 of 430 raw choices agree. Giving each frame and actual center equal weight removes this apparent advantage. diagnostic or descriptive unless specified in the reported comparisons. 25.45 correct in 51.45 attempted units, 49.5 percent. Majority 25.00.

- **No reliable support.** [Do title totals order shared-name series into language?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md) Exploratory score did not transfer. The average adjacency score improved in exploration. The reserve and best six-word tests did not confirm it. Local comparisons only. See the report for the test family, selection and controls.. 111 and 119 series, exploratory adjusted p .0472. Reserve raw p .7823.

- **No reliable support.** [Does matching end titles to beginnings order prayer groups of comparable length?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md) Minimal gain beyond spelling. Optimizing within 31 groups gave scores 146 and 144. Retaining the internal dependence of single-run prayers explained a seeming deficit. Local comparisons only. See the report for the test family, selection and controls.. 73 forced joins. Only two gained a match through differing spellings. Alternate alphabet p .6728 and .3261.

- **No reliable support.** [Can two simultaneous numerical replacements and a common name align different texts?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md) Reused works and ambiguous matches. Six of eight broad four-name alignments use BH00186. The five-name example spans different addressees. Local comparisons only. See the report for the test family, selection and controls.. Adjusted p .9296 for the broad four and .1648 for the narrower five.

- **No reliable support.** [Do equal numbers improve the similarity of actual book neighbors?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md) No reliable extra similarity. Credit each different spelling at equal value once beyond exact agreement. Local comparisons only. See the report for the test family, selection and controls.. Four raw p values .7283, .9122, .3264 and .4407.

- **No reliable support.** [Can different opening words preserve the numerical sequence across consecutive works?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md) One pair, no chain. الأبهى and الحي give 49 in a salutation and a separate invocation. No six-work sequence qualified. Local comparisons only. See the report for the test family, selection and controls.. One changed match across four panels, official comparison p .0705.

- **No reliable support.** [Can numerical similarity identify the immediate neighbor in its book?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md) Fewer correct choices after adding numerical matches. Across 3,329 adjacencies, 39 forward choices fell to 36. Allowing both directions gained five and lost eight. Local comparisons only. See the report for the test family, selection and controls.. 72 became 69 in either direction. Local p .132 for numerical forward recovery.

- **No reliable support.** [Do name sets recover the successor agreed by two manuscript copies?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/witnesses.md) Three successes with numbers, two with spellings. The first two reference sets supplied 299 eligible transitions. Other vocabulary recovered six. No two successive numerical successes. Local comparisons only. See the report for the test family, selection and controls.. Numerical gain p .7389, Holm 1. End pairs alone 1 of 278 either way.

- **No reliable support.** [Can the scores order the twelve prayers preserved in two volumes?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/witnesses.md) All orders tie on distance. No permutation has any exact repeated-name distance. The actual order has a shared spelling score of 14 against 15 expected. Local comparisons only. See the report for the test family, selection and controls.. 479,001,600 orders by exact subset recurrence. Spelling p .704.

- **No reliable support.** [Does the apparent gain travel to work families excluded from the original comparison?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md) Little evidence of directional gain. No changed decision in 26 repeated links. In 8,805 single-book pairs 129 changed and the correct-minus-wrong gain was ten. Local comparisons only. See the report for the test family, selection and controls.. Adjusted p .8274 against alphabets and .5646 against reference reversals in the larger set.

- **No reliable support.** [Do the two forms worth 176 disproportionately help determine direction in the transfer sample?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md) Removing 176 improved the score by four. On 84 single-book links with a contribution, 24 decisions changed. Five wrong-to-right and nine right-to-wrong flips occurred alongside smaller changes. Local comparisons only. See the report for the test family, selection and controls.. Adjusted p .8274 for improvement. Sparse changes.

- **No reliable support.** [Are those three positions privileged in the smaller circle list?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) All 969 triples work with sums. Only two of 23 alternatives have the same sum, 836. Their letters differ at all 19 places. A single arbitrary position breaks the tie. No discriminating power among slot choices. The nominated slots without the sums distinguish 19 of 23. Only 14 exact spellings occur in the full bank.

- **No reliable support.** [Can the nominated slots identify nineteen-letter matches in other works better than arbitrary triples?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) Most triples performed at least as well. Remove extensions into a verse. In BH the number alone identifies two of 92 distinct matches. Adding the slots identifies 89. Comparison with all triples. 965 of 969 triples did as well in BH, 772 in BB and 968 in AB. There were 202, 92 and 76 distinct matches respectively in BB, BH and AB.

- **No reliable support.** [Does the 93-point difference continue beyond the two invocations?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md) No sustained sequence in either edition. Compare every pairing of the five and two works through two blocks of nineteen words. Check overlapping Library volumes separately. The ten pairings reuse the same works. Placement of the couplet differs across editions. Two isolated hits in 380 comparisons, neither repeated at the next position. Zero of 228 in the Library.

- **No reliable support.** [Do the last two names and the total identify the other four in the index?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Over a thousand different groups work. Preserve the measured lengths and leading alif. Arithmetic gives no order among the four. Descriptive comparisons conditional on known titles and access to the answer. 1,089 of 1,246,140 combinations in the summary. With one fixed word 68,846 of 143,721,480.

- **No reliable support.** [Can a narrower or wider vocabulary give unique numerical recovery of the four?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) The small list excludes two actual words and the other inventories have many hits. Repeat on the 191 earlier titles and on inventory words with and without the article-run requirement. Descriptive comparisons conditional on known titles and access to the answer. Two wrong sets on the short list. Restricting to runs still gives 12,974 sets in BB and 513 in BH.

- **No reliable support.** [Where the shorter form is unambiguous, does the mean choose the missing word?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Only one selection and it missed. Use both directions within and between BB and BH and permit all lengths four through nineteen. Select only a unique position. The upper tail for two hits with fixed 111 is .5. 2,357 comparisons, 1,225 unambiguous longer lists. Penultimate 0/1, fixed 111 gives 2/3, any retained value 0/3. The other inventories give 420 unambiguous cases with no calls.

- **No reliable support.** [Does separating الله from epithets restore the predictive average?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) One right and one wrong, both settled by position alone. BH03453 gives الملك العزيز المحمود with totals 121, 125, 129. BH00402 calls for the wrong omission. These are spelling comparisons among conventional formulas. Direction of composition and genealogy are unknown. 1,017 cases, two calls. Always dropping the second word gets both and 678 overall. The earlier vocabulary and initial و controls give the same two calls.

- **No reliable support.** [Can an ordinary path across the six give the order?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/gate-month.md) The directed walk keeps only the two ends. A circular sweep of the top row also misses. Retrospective enumeration. No chance or independent transfer claim. 2 complete paths, 0 match

- **No reliable support.** [Do the proposed seven positions reproduce a second order?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) Both lists disagree with all winning orders. Neither list has the seven consecutively. The two first-occurrence orders differ. Exploratory comparisons on overlapping lists in related material. 2 solutions from one end and 1 from the other, 0 matches

- **No reliable support.** [Does the greatest value usually come first and the least last?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) The tendency reverses after excluding the seven. The six and seven keep their extremes under spelling changes. No internal descending order fits. Descriptive. Matched words and positions in a list are dependent. 43 to 19 in the 213 lists, 2 to 7 in the 32 clean lists

- **No reliable support.** [Does a word in Bahá’u’lláh’s opening have the same number value as the recipient’s name?](recipient-names/README.md) 41 texts, fewer than by chance. Score 162.5 against 177.9 by chance, in 5,763 texts with a short opening. No, p = .71, adjusted 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.

- **No reliable support.** [Does a word in the Báb’s opening have the same number value as the recipient’s name?](recipient-names/README.md) Three texts, all of them play on the recipient’s root. Score 24.4 against 11.8 by chance. «الأجود» to Javád twice and «أدين» to Dayyán. No, p = .07, adjusted .55. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.

- **No reliable support.** [Does the divine name of a day have the same number value as its recipient’s name?](day-register/README.md) None of nine days. Each day’s name was compared with and without the article and in its simple form. No. Descriptive count of nine days. Looked up after the tests.

- **No reliable support.** [Do four key words in the Báb’s passage on gold pick out substances that blind readers propose?](number-riddles/README.md) One of four has a match. Copper, مس, is 100 like مليك and second in both lists. The keys for the other three fit no name in either list. No, p = .11 for all four together. Copper alone p = .054, adjusted .22. The keys were compared with 332 other words that follow “the name” in the Báb’s texts. Score is 1 divided by the rank of the first match.

- **No reliable support.** [Does the same test succeed when the faulty typed passage is corrected from the photograph?](number-riddles/README.md) Copper is first in both lists. The other three again fit nothing. The corrected text says that the second unnamed thing is an oil. No by the rule fixed in advance. Copper p = .027, adjusted .11, doubled for the second look .22. All four together p = .031, uncorrected for the second look. Two new readers, same keys, score and comparison.

- **No reliable support.** [Is the oil whose name equals الكشيف the oil of wax, شمع?](number-riddles/README.md) Neither of two new readers named wax. شمع and كشيف are both 410. This was noticed after the first round and the correction of the text. No support beyond the equal number. The second round was the test of this reading.

- **No reliable support.** [Does the key term of his answer equal a word or a run of words in the sentence by abjad value?](asked-sentences/README.md) None of 39 fits, 0.5 expected. A reading planted in a tenth of the sentences is found 97 times in 100, and 79 with the second reader’s copies. One planted in a twentieth is not found. No, p = 1 for both readers. Key terms dealt out again 9,999 times among 39 sentences, one-sided, with Holm correction over three tests.

- **No reliable support.** [Does the key term of the Báb’s answer equal a word or a run of words in the sentence by abjad value?](bab-answers/README.md) One of 26 fits, 0.9 expected. A reading planted in a tenth of the sentences is found 76 times in 100, and 40 with the second reader’s copies. No, p = .63, adjusted 1. Second reader p = .71. Key terms dealt out again 9,999 times, one-sided, with Holm correction over four tests.

- **No reliable support.** [Do other repeated openers give comparable lists with both equations?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md) No independent comparable list. Seven hits use the familiar nouns, two overlap a three-river context, and the remaining Persian example joins separate phrases. Descriptive comparison. 10 hits with full spelling and counted hamza.

- **No reliable support.** [Do the words for return supply the decimal reflection?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/saying.md) No specified product. The values depend on which forms and doublings are counted. The longer mirrored family has no independent second instance. Descriptive comparison. رجوع = 279 and عود = 80. 1/239 BH and 0/89 BB loose cues lead to the quartet.

- **No reliable support.** [Is a center worth 900 unusual with the outer letters held fixed?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/nine.md) Many remappings supply one. Keeping the letters of Bahá and malik fixed leaves many opportunities inside the frames. Descriptive comparison. 2,199/10,000 banded trials with exact outer words, 4,584/10,000 with the selected outer values.

- **No reliable support.** [Do repeated numerical returns exceed comparison alphabets?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/life.md) The repeat count is ordinary under this control. Every integer multiplier from two to nineteen was tested. Identical words had to recur on return. Descriptive comparison. 4,651,001 candidate pairs. 175 hits, 118 distinct triples. 632/999 draws matched or exceeded 17 repeated triples.

- **No reliable support.** [Do opposing directions in two works isolate the same numerical return?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/life.md) No compelling excess. No triple has ascent then descent in two records. A single one has mutually opposite windows in two records. Descriptive comparison. 133/999 first-choice and 192/999 wider draws reach this count.

- **No reliable support.** [Does a nearby staff and Quddús in BH carry the proposed arithmetic?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/staff.md) The words have other referents. A staff appears in a saying and Quddús is an assumed name. No explicit numerical comparison joins them. Descriptive comparison. One pair 42 positions apart. عصا = 161, عصي = 170.

- **No reliable support.** [Do two nearby words recur in opposite order around a second 260 anchor?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md) The one repeating pair keeps its order. Four nearby comparison totals yield more adjacent pairs. The selected arithmetic alone does not predict a direction. Descriptive comparison. 6 pairs. Only one repeated wording.

- **No reliable support.** [Does the full pattern of reordered letters and two inner sums repeat?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md) No second BH work passes. Other three-letter starting words and values were allowed. The prayer supplied the endpoint rule and interval. Descriptive comparison. 1 observed work including the starting example. 0 further.

- **No reliable support.** [Does a broader parallel clause comparison isolate the selected 260?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md) An equality often appears in reshuffled data. Permuting complete second phrases often yields at least one match. Adding a final yāʾ requirement is a narrower question. Descriptive comparison. 1/1,574 observed. At least one in 7,325/9,999 whole-phrase shuffles.

- **No reliable support.** [Do the mirrored expressions worth 222 recur in order between consecutive endpoints?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/palindromes.md) No new case without skipping an endpoint. At 250 a further work appears with two overlapping starts. The selectable span of 222 changes to 228 at the alternative start. Descriptive comparison. 873 endpoint combinations at 100. 1,485 at 250. No new consecutive case.

- **No reliable support.** [Do the three spellings of hear form a predictable succession?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/address.md) The ordinary comparator leads. 171 and 570 are multiples of nineteen but their difference follows from replacing alif with tāʾ. Descriptive comparison. 3/118 against 34.

- **No reliable support.** [Does the fourth later word in prose follow the dāl row?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/rain.md) One first success, weaker than controls. No seven-word window gave two correct columns in place. Descriptive comparison. 1/3,683 first versus 26 copies and 159 ordinary guesses. All 2/6,593.

- **No reliable support.** [Can a nearby sun choose the correct hundreds digit at that distance?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/rain.md) The extended rule trailed both controls. The sun itself supplies a value of 400 but does not select the target. Descriptive comparison. 1/629 against 20 and 40. Across changing tens and units 8/5,913.

- **No reliable support.** [Is the rain pairing surprising after holding the right nouns fixed?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/rain.md) A matched shuffle often does this well. The exact comparison allows words to move only within their noun positions. No excess in the matched comparison. 722/3,195, about .226.

- **No reliable support.** [Can three local differences of sixty predict the second formula?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/witness.md) Only the first formula recurs in the wider inventory. Moon to sun, was to said and will be to says each gain sixty. Descriptive comparison. 206 of the first and zero of the second among 228. Without the preposition 845 and zero among 1,114.

- **No reliable support.** [Does a subject literally worth four hundred account for the ending?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/face.md) Literal value loses to language. A visible sun, regardless of its prefix or article, predicts all sixteen of its verbs. Descriptive comparison. 24/41 for literal value. 33/41 for the broader rule and 33/41 for sun alone.

- **No reliable support.** [Does the nineteenth word after a bare sun begin a new series of such sums?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/sunset.md) One total with a different word. BH00146 has بآياتك worth 434 where توجهك was expected. Two other sums missed by one. Descriptive comparison. 1/2,140 for the sum, 0/2,140 for the spelling. No spelling worked among 1,798 without an earlier target flag.

- **No reliable support.** [Is nineteen preferable to nearby lengths for adding the first two words?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/sunset.md) The neighboring lengths perform similarly. The apparent result also depends on the division of conjunctions. Descriptive comparison. One at 18, one at 19, zero at 20 and four at 39. At 19 with conjunctions attached 0/1,797.

- **No reliable support.** [Does transfer from a bare verb to a request or back give the missing word across the two authors?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/README.md) One exact loss. The one reading was سمع after الذي where the Báb supplied تسمع. Every target had already been tested in a different proposal. Descriptive comparison. 0/56 additions and 1/22 subtractions. First 1/77 versus 45/77 ordinary.

- **No reliable support.** [Can the later pronoun give the missing word if the preceding word is ignored?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/paired.md) Two gains and two losses with poor overall recovery. The four correct words are two forms each repeated twice. The two gains share a donor. Conditioning on the correct base would leave only the four hits. Descriptive comparison. 4/101 strict versus 41/101 ordinary. Against the unrestricted opposite context 4 gains and 2 losses, paired tail .344.

- **No reliable support.** [Does an independent recount favor adding or removing final tāʾ?](https://github.com/empyrien/wordofgod/blob/980058bb1ef8a0bdbc920f171dc09396109f3912/research/when-four-hundred/requests/replication/README.md) The earlier shortfall reproduces. The Báb’s examples gave zero correct words after قد in fourteen previously targeted positions. The ordinary comparison gave three. The broader excerpt-screened group gave three successes from at most two recurring source-and-phrase combinations. No demonstrated advantage. 49,029 proposals at 24,577 positions. After the excerpt screen 3/90 against 32/90 ordinary. Against the closer opposite-context comparison there were three wins and two losses, nominal one-sided paired p = 0.50. Dependent, exploratory rows.

- **No reliable support.** [Does using one yāʾ in four source words repair a missed prediction?](https://github.com/empyrien/wordofgod/blob/980058bb1ef8a0bdbc920f171dc09396109f3912/research/when-four-hundred/requests/replication/README.md) The same prediction still misses at all five verbs. Five passages can now draw on another source for خلقت. The variant فخلق removes its support. Five adjacent gaps conceal كل and receive no automatic proposal. The ordinary control already supplies كل there. Descriptive sensitivity check. Ten windows in five passages. No added, lost or changed automatic word predictions under the spelling change and all fifteen additional combinations.

- **No reliable support.** [Can a later possessive and the inferred object role select final tāʾ with value 400?](https://github.com/empyrien/wordofgod/blob/2464b70509c38355704018b26cc208c48be69ee8/research/parallel-clause/README.md) No reader rule recovered the one positive site. The actual ending occurs in احصيت. Even with the agreed role supplied, the rule also predicts final ت for تشهد and يشهدوا. Rare positive and two false calls. One true final ت in 18 agreed sites. The rule using the reference role gives 16/18 versus 17/18 never calling ت and 8/18 using the suffix alone.

- **No reliable support.** [Does the first ruby point forward to the other 548 term in additional works?](https://github.com/empyrien/wordofgod/blob/10caf9b48c95d56fd5f79bb89c8662249bf6d2e8/research/four-realms/numbers.md) No further Bahá’u’lláh match. Use the next different term of the prescribed shape within nineteen words of the same paragraph. The six extra Báb hits belong to familiar or shortened forms of the prayer. No new passage. Outside prior families 6/35 for the Báb and 0/31 for Bahá’u’lláh. The reverse search gives 6/17 and 0/20.

- **No reliable support.** [Do the adjacent values 55 and 66 identify the intended words?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/answerer/numbers.md) Hundreds of positions yield other words. The commonest Bahá’u’lláh pair at 55 then 66 is love of God. The comparison enumerates all ten ordered positive splits of eleven. Descriptive comparison of positions and written alternatives. 40 forward and 17 reverse in 1,582,516 BB positions. 292 forward and 29 reverse in 4,158,753 BH positions. The BH forward pair has six different spellings.

- **No reliable support.** [Do words right after a written value of 19 read better in source order?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/after-nineteen/README.md) No reliable gain against either control. There were 4,514 successors in BH and 2,788 in BB from 6,155,977 original-language tokens. No planned sign test passed .005/6. Wins against mean shuffles were 33/83 and 24/57 family representatives. Against another number they were 37/83 and 26/57.

- **No reliable support.** [If all six-word permutations are tried, does nineteen yield a passage that keeps going?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/after-nineteen/README.md) No agreed continuation for the 51 rearranged pairs. Best of 720 beats equivalent search under another number in 48/83 BH and 29/57 BB families. No support for rearranging those groups. Two masked readings also yielded 0/16 in top source-order openings through six more outputs, 8/8 intact and 0/8 scrambled controls.

- **No reliable support.** [Does a sweep through the complete eligible streams uncover connected language that scoring missed?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/after-nineteen/README.md) Three overlapping six-word judgments among 187 blocks, none at twelve. Readers could select their own span. One eight-word agreement in the Báb’s Commentary on the Cow breaks off and depends on the electronic reading. Too few discordant families for the planned p-value. Six-word agreements were 3/187 also for the other number and 5/187 for shuffled successors. Intact 15/16, scrambled 2/16, planted 7/8.

- **No reliable support.** [Can a pair of values choose nouns and verbs better than comparable markers?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/roles-and-values/README.md) 245 for nouns and 306 for verbs failed to transfer. The advantage of 14.82 percentage points in development dropped to 0.56 points on evaluation and 0.17 in BB. Both exceed .01 and the effect misses five points. Repeating the full selection 1,999 times under each control gave p = .4155 and .3915.

- **No reliable support.** [Does a different estimate of grammatical role rescue the relationship?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/roles-and-values/README.md) The original pair scores −0.79 points. With separate context estimates a new best pair of 68 and 502 scored +4.68 points in evaluation and −0.12 in BB. No reliable gain. Control probabilities .195 and .1625.

- **No reliable support.** [Can grammatical demand plus marker values generate a passage that continues?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/roles-and-values/README.md) No jointly accepted direct or flexible continuation. The four direct rules include both orders of 9 and 19. The flexible rule considers nineteen eligible future positions. All eight planned score comparisons had one-sided p above .59. 33,912 paths. Agreed continuation 0/23 direct and 0/16 flexible. Both agreed on 8/8 intact and 0/8 scrambled.

- **No reliable support.** [Do distinct words of equal length and value show the same advantage?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/words-in-order.md) No reliable gain. Use a separate score for distinct words and repeat the direct comparisons. No superiority established for the numerical score.. Both adjusted p-values exceed .25.

- **No reliable support.** [Do successive phrases with totals divisible by nineteen make sense together?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/README.md#three-other-ways-of-choosing-phrases) No sustained reading. Select whole spans between detached conjunctions. The one-higher condition also failed. Small feasibility screen.. Zero of six main openings and zero of six extended passages earned two clear readings.

- **No reliable support.** [Can common running abjad totals in paired works select a passage?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/README.md#two-other-ways-of-choosing-words) No reading across two halves. Read Bahá’u’lláh at a shared word endpoint, restarting for corresponding paragraphs. First blocks chosen before scores. All five source controls for both studies passed.. 603 Arabic pairs and 58 Persian. Zero of two first blocks passed.

- **No reliable support.** [Does the word with equal value on both sides lead to connected text?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/README.md#two-other-ways-of-choosing-words) No reading across two halves. Compare exact balance with a left sum one larger inside conjunctions. First blocks chosen before scores. All five source controls for both studies passed.. Zero of three first blocks passed. The fourth stream was too short.

- **No reliable support.** [Are any of the later numerical blocks more connected than shuffled words?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/README.md#two-other-ways-of-choosing-words) Search-wide maxima were ordinary. The screen uses adjacent pairs in a separate corpus, with the search repeated on each shuffle. Plus-one estimates with ties, 0.511 exact and 0.516 shifted. The statistic is only a screen.. 105 exact and 78 shifted blocks, 999 shuffles. None of seven new winners received two top scores.

- **No reliable support.** [Does an apparent advantage after 361 carry into the final four pieces?](https://github.com/empyrien/wordofgod/blob/917a77ea97d7eae36e9d1ca3710a1adf15f0e698/research/short-readings/README.md#what-the-numbers-selected) Little advantage over other orders of the same words. The immediate cuts often beat a one-word shift. Much of that difference was present regardless of order. All groups came from Arabic texts of the Báb. Exploratory comparison of eight records. Twelve of sixteen opening groups beat the shift. In the extension only three records surpassed the immediate pieces’ own mean over 24 orders. Three tied and two fell below.

- **Inconclusive.** [If words can be drawn from anywhere in the text, how much does knowing the first one help?](word-bags/README.md) Thousands of possible sequences remain. Across 19 four-value bags, the median count in INBA 49 fell from 200,640 ordered sequences to 4,704 with the correct first word.

- **Inconclusive.** [Do six names totaling 800 and the initials of the circle predict words after the opening formula?](three-sources/README.md) Zero near and one far window matched in only six pairs. The formula itself was excluded. The additional pair check yielded no matches.

- **Inconclusive.** [Does the paired word result isolate modular arithmetic?](choice/README.md) The interval for equality and remainder features alone includes zero. With richer spelling controls the probability gain remained but the gain in accuracy disappeared.

- **Inconclusive.** [Can two numerical addresses be matched to a known pair of people?](copy-orders/travellers.md) A shared journey gives a possible pair. Muḥammad-Taqí Bídábádí and Muḥammad-‘Alí Nahrí travelled in the same party. The second name reverses the first prediction.

- **Inconclusive.** [Will the selected original words carry a thought across the midpoint of a work?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) No common six-word continuation in 24 sampled sequences. Two masked AI readings per sequence. The two extraction controls also scored zero. The longest agreed joint fragment occupied the final four words.

- **Inconclusive.** [Does the exact 361 return specify order or survive word division?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) Endpoint survives splitting the expression. Single jump and ordering do not.. Leaving standalone waw separate lands 119 words early. Splitting كل شيء into 50 and 311 still reaches the first part after both steps.

- **Inconclusive.** [Does فاذكر regularly join a word to the same spelling with final yāʾ?](https://github.com/empyrien/wordofgod/blob/1b62012b787cfffe26ab7d8d4d9e5e970f2a05c2/research/fourteen/cube.md) One case among 56 eligible imperatives. BH02691 ¶6 gives 1000, 1001 and 1010. The added yāʾ contributes ten directly.

- **Inconclusive.** [Does allowing the fourth term later in the paragraph extend a triple?](https://github.com/empyrien/wordofgod/blob/1b62012b787cfffe26ab7d8d4d9e5e970f2a05c2/research/fourteen/cube.md) Two later completions in five cases. BB00166 reaches 110 at word 55. BH02691 reaches 1,011 at word 19, with 11 intervening words.

- **Inconclusive.** [Can the nine interior numerals of figure 5 select nineteen entries across the whole table?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md) Nineteen occurrences of thirteen names in eight figures. The same lookup on figure 9 also gives 19. Only 17 entries agree with the selected numbers by letter sum. Matching the nine spellings directly gives 14 occurrences.

- **Inconclusive.** [Can two repeated titles impose consistent ratios between works?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md) A six-work tree lacks an independent loop. One reserve group has scales 10, 12, 15, 24, 30, 60. Four links depend on the same numerical equality at 172.

- **Inconclusive.** [Do different spellings worth the same number resolve direction after exact matches?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md) Three ties resolved correctly. Combined decisions still gave 44 right against 52 wrong. Two gains use 176 and one uses 49. Only one case has a name near both edges.

- **Inconclusive.** [Can the total retrieve a different occurrence outside the work family?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) A single repeated formula dominates. BH had 623 correct unique returns in 684 phrase-family cases, 424 from the same formula. BB had 536 in 710.

- **Inconclusive.** [Which spellings preserve the numerical average?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Changing the two final readings or counting the doubled consonants breaks exact equality. Keep the written and article conventions separate. Recompute after omitting every title under all 32 variants.

- **Inconclusive.** [How many connected sets could be selected by the total alone?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) The total admits alternatives. Consider all uniquely addressed cells before matching spelling lengths.

- **Inconclusive.** [How many groups satisfy both criteria with the same row and length counts?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) The same six pass in every successful extension. Fix length within row and presence of initial alif. Compare retaining the last pair and starting with seven then omitting one.

- **Inconclusive.** [Can we restore a single covered title after holding the other five fixed?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) The index leaves a tie at two places before adding adjacency. The first name could also be أعرف. Requiring connected positions as well restores each covered word in this example.

- **Inconclusive.** [Do four six-word mean matches amount to four distinct examples?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Three are permutations of the same invocation. Count distinct sets paired with their penultimate word, retaining one vote per combination.

- **Inconclusive.** [How often do connected sets of three through seven have this property?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) All seventeen qualifying groups occur in one long visitation. Only the six and the overlapping seven also occur elsewhere. The large component was capped at size seven.

- **Inconclusive.** [Can the number alone identify the person in the Báb’s riddles with no known answer?](number-riddles/README.md) No. Most keys fit between 30 and 116 ordered pairs of common names. For القيوم the only single name is Yúsuf, and the Persian Bayán itself gives that equality. The bearer is still a guess.

- **Inconclusive.** [Can a product of letter values predict the two distances?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md) Only the starting example fits. The value 50 was inferred. The text neither gives a second distance of 50 nor states that the first is an exact thousand.

- **Inconclusive.** [Can the quotient 50 itself occur alongside the river values?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md) An exact equality with a location in the first slot. One forward example includes both 20 and 50. The word worth 50 describes the surroundings.

- **Inconclusive.** [How often does the anchor land near two distinct pairs by placement alone?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md) Proximity is plausible in this control. The word count in each record and the existing sums are fixed while moving the anchor labels.

- **Inconclusive.** [How sensitive is the anagram and sum test to including short words?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md) The rate rises sharply. The same global alphabets preserve the letters of the bare equation. Changing the minimum length alone alters the opportunities.

- **Inconclusive.** [Does keeping the Báb’s comparison intact affect the simulation?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md) It raises the comparison rate. Moving values within bands and leaving all letters of the bare equation fixed retains more chances than changing the full alphabet.

- **Inconclusive.** [Is the grammatical reading at BB00008 hits 25–32 exceptional given its middle four?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/after-nineteen/README.md) Readable on one analysis, weakly discriminating. Four middle outputs follow the same marker within 54 positions. A related dual construction is already present. The hand differs.

- **Inconclusive.** [Do abjad remainders connect three sections of a prayer?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/README.md#a-prayer-in-three-parts) Fluent readings survive removal of the numerical rule. Among 115 possible BH closings 114 have the same first word after the marker. The 19 exact paths used six distinct normalized closing texts.

- **Could not test.** [Can another equal-value partner learned from the Báb beat the most frequent eligible word?](https://github.com/empyrien/wordofgod/blob/10caf9b48c95d56fd5f79bb89c8662249bf6d2e8/research/four-realms/numbers.md) No eligible second term. Withhold ruby and the human realm. Three reciprocal pairs have unique partners. No qualifying continuation follows a test start. There is no informative contest between the two choices.

- **Could not test.** [Can the seventh-column forecasts for figures 7, 13 and 15 be scored?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/nine-subtotals/headings.md) Those cells have no written values to compare. Only one name survives in each of figures 5–19 in the located transcript.

- **Could not test.** [Are both numerical alternatives and an unfiltered comparison possible from the same Arabic start?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/README.md#a-fair-comparison) The paired design had no eligible starts. In the BH petition pool every closing enters at remainder 14.

- **Observed.** [Can four unknown words and their order be recovered from scrambled abjad values?](word-bags/README.md) 15 of 19 passages recovered blind from the complete volume. With the source pages withheld the decoder recovered two. An independently scored scenario supplied the true first word and resolved all 19 in the complete volume.

- **Observed.** [Can a supplied numerical value and a common ending identify a missing name in the Long Healing Prayer?](fourteen/transfer.md) Seven correct unique names and one spelling mismatch in 37 lines. With either constraint alone no unique correct answer was recovered. The two constraints together left 25 ambiguities and four empty sets.

- **Observed.** [Can the numerical blocks of 669 and 152 be resolved by neighboring words?](constraints/README.md) 61 of 79 agreements for 669, five of 274 for 152. Removing editorial explanations changed the available neighbors. The BH reference recovered the established phrase for 669 in 38 of 53 distinct contexts.

- **Observed.** [Do the digits and the neighboring words together predict bracketed readings?](constraints/README.md) 1,064 agreements, six disagreements and 331 abstentions. Of the agreements, 1,049 give one of three common forms. Eight of 36 distinct numeral and reading pairs were recovered at least once.

- **Observed.** [What can the answer’s count tell us about its first word?](order/anagram.md) Two BB candidates and one BH candidate after all clues. Using the available letters, length four, value 456 and initial yāʾ leaves يموت and يومت in other BB records and only يموت in BH.

- **Observed.** [Can the Temple title sort four words or recover them from numbers?](order/README.md) One order for four supplied words, 1,083 candidates from their values with exact letter positions. With 79,698 BB spellings the four unordered totals alone permit 873,610,272 ordered tuples. Requiring each title letter somewhere leaves 2,716,777.

- **Observed.** [How much does a three-letter clue improve recovery of a fragment in a wider passage?](name-fragments/README.md) 55 of 120 planted triples recovered by sum and 106 with distinctness and three correct letters. Requiring no repeats alone recovered 94. Three correct letters left 16 background matches, the full set two.

- **Observed.** [Do source initials help recover planted fragments when both clues are correct?](three-sources/README.md) 33 of 37 planted triples recovered with the letters and 28 without them. The method chose all 37 altered copies with the letters, recovered exact positions in nine and allowed matches in six clean copies.

- **Observed.** [What if the inserted words were chosen for the name value without requiring the source letters?](three-sources/README.md) Six of 120 older triples recovered under the fixed source clues. Of 83 cases with a sourced clue, seven targets contained the required letters.

- **Observed.** [Does abjad improve assignment of two words to two blanks?](choice/README.md) A small gain in probability estimates met the advance criterion. The net gain in accuracy was three pairs in 14,226, with half credit for ties.

- **Observed.** [Can the difference of five identify the unnamed shadow of the Merciful?](shadow-words/README.md) الرجيم was predicted and is already explained in print. One of the two single substitutions is attested in the comparison vocabulary.

- **Observed.** [Can a known sum restore the points of an intact name?](letter-points/README.md) 132 of 162 ambiguous shapes had a unique reading. The agreeing names contain the right solution by selection. Three more names needed no choice.

- **Observed.** [Do the two highest names described in the Book of Five Modes lead the corresponding series in BB00016?](two-names/README.md) The first closing epithets in rows 279 and 140 rank first and second. Their difference of ten matches the two nouns in rows 51 and 163 under one spelling convention. A zero-valued hamza adds row 338.

- **Observed.** [Can identical length, totals and all thirteen surrounding words leave an ambiguity?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/alternatives.md) Two attested names fit a 41-letter span of value 3962. BH00029 takes محمد. BH04148 and BH03456 take نبيل. The two latter letters share 101 initial tokens after removing paragraph breaks.

- **Observed.** [Can preceding structure resolve ties among equal-value title locations?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) 103 additional unique destinations after using the preceding words. With a word available on both sides, 122 of 522 source slots initially had one destination. Longest matching context raised this to 225.

- **Observed.** [Can a full-value source jump land on its own word?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse.md) The eighth jump lands on كلشيء after 361 words. BH00130 ¶38 supplies a cumulative 1,326 after BH00125 ¶17, landing in ¶33. Both contexts share four words.

- **Observed.** [Do unused line 2 names identify its scale?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) Only 58 receives exact spelling support. At scale four, 29 divides every ordinary product in the second line and none elsewhere. The changes permit one overlap at 464 with differing labels.

- **Observed.** [Can the opening name resolve the tie between 1 and 13?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) One complete order with the external clue. Only one unlinked strip begins with وحيد. BB00005 paragraph 1417 identifies the corresponding first-line value.

- **Observed.** [Which order of the same three letters appears in the repeated prayer?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) Both INBA slots appear to read علمك. Using the repetition instruction and later occurrence, predict علمك انفذه in the first slot. Two readings support that form on manuscript pages 90 and 91. The first medial letter group is less distinct.

- **Observed.** [Do immediate neighbors distinguish abjad-equivalent spellings in BH?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) Useful on common formulas with highly uneven coverage. After filtering extended phrase overlap, 42 adjacent-swap pairs remain from 520. BB family votes yield 16,906 correct versus 16,012 by majority.

- **Observed.** [Do different Persian epithets keep a whole invocation at 64 times nineteen?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/arithmetic.md) Two headings agree at 1,216. توانا and بیهمتا each give 458. Removing the common letters leaves 57 for each. With به نام the whole total changes.

- **Observed.** [Are two epistles of the Báb equal in value with a different name in the same place?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/arithmetic.md) Two openings total 469. Epistles 5 and 16 exchange الاقدم and المهيمن, both 176, within the same formula.

- **Observed.** [Does 1,073 with the first, tenth and last letters identify the known verse?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) Two candidates remain. Q 1.6 and words 14–17 of Q 49.13 share their total and precisely these three letters. Requiring three words separates them but assumes a further boundary.

- **Observed.** [How much information do the total and three letters usually provide?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) 12,080 of 12,154 candidates are unique. 37 pairs remain. Requiring the number of words leaves 20 ambiguous candidates. With double consonants counted twice there are 83 ambiguous candidates in 11,808.

- **Observed.** [Can the same calculation select a word across the collections?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/remainder.md) Many spellings share the value and ending. Even the five letters of فاطمه rearranged to فطامه occur in Bahá’u’lláh. The latter refers to weaning.

- **Observed.** [Does a number computed from those six identify a name already singled out in the longer list?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-titles.md) The average equals the repeated name. Count written letters once with the final yāʾ form valued at ten. Adding the article to every word preserves equality automatically.

- **Observed.** [Can the average select the same omitted name without requiring contact?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-titles.md) The arithmetic makes the same single selection. Try every removal and allow any retained word to be at the mean.

- **Observed.** [Can the earlier mean rule select the group in the Kāf prayer?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) The first twenty pairs pick out the same six. No size or value was required. No solution at 19, the same at 23, and two in the whole paragraph.

- **Observed.** [Do the opening invocations in BB00071 permit the group?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) The first fifteen also isolate the six. The first nineteen and twenty admit a second solution. The scan supports all seven headings with a small difference between headings.

- **Observed.** [Does the same stepped outline admit a second adjacent solution?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) One shifted pair works when the mean can be anywhere. In the second shape the mean lies at the tip. Neither equality survives counting final ى as one or doubling marked consonants.

- **Observed.** [Do the scrambled word sets preserve their sorted ranks?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/review-december/README.md) The pooled values agree but the rank distributions change. The original comparison cannot isolate everything except order. Keep the earlier finding with this limitation.

- **Observed.** [Do addition and division of the endpoints fix all four values?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md) Only three values enter the equations. Water at 42 yields the quotient 20. Without hamza it is 41. One cannot use both counts at once.

- **Observed.** [Which articles make the explicit comparison with al-makr work?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ladder.md) One article on each side. Removing both leaves the same equality. Putting an article on both names alone breaks it. Addition cannot settle order.

- **Observed.** [Does a tenfold rise give two identical words on the way back?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/nine.md) One five-place BH match. Bahá and al-mulk enclose a word for those who discern. The two occurrences of al-mulk have different uses.

- **Observed.** [Do the five normalized words including حيوتك occur in the same order a second time?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/life.md) The same ordered selection in two works. They refer to different subjects. The nearby movement words change order.

- **Observed.** [Can the totals 90 and 170 uniquely select two words?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/staff.md) Several adjacent pairs are possible. No general instruction was found to select the particular two names solely by the common sum.

- **Observed.** [Do adjacent pairs worth 260 occur near مكر?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md) Two in a single appeal within prayer 257. Four different words form the objects of seeing and hearing. Both sums use the written words with their final yāʾ.

- **Observed.** [Can four terms in one paragraph be arranged with two equal diagonals?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/corners.md) The arithmetic works. إن, كن, أنت and كنت give a square with side differences of 19 and 400.

- **Observed.** [Are there three expressions worth 494 in BH00421?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/mirror.md) The values are stable, equal spacing is conditional. فديت, شمس البيان and التبيان give 494. Spelling and spacing are separate questions.

- **Observed.** [Given 888 after written ان or قد, is the spelling recoverable?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/bounty.md) Seventy exact spellings with the price supplied. All 54 after ان start with the extra tāʾ and all 16 after قد end with it. None passes the strictest exposure check.

- **Observed.** [Does a total of 888 specify the verb for opening?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/specificity/README.md) Sixteen spellings. Two opening forms share a total with the ornaments of sovereignty. Even the preceding particle can agree.

- **Observed.** [Is the perfect conditional result unique among the bases?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/specificity/README.md) A second perfect total. With 1,388 the particle distinguishes تحفظ and حفظت exactly. Another sum can correspond to several different bases.

- **Observed.** [Can the four local manuscript variants change an automatic word choice under the inventory spelling?](https://github.com/empyrien/wordofgod/blob/980058bb1ef8a0bdbc920f171dc09396109f3912/research/when-four-hundred/requests/replication/README.md) None reached an eligible target. Changing the ending, the word after وأمسكت, the negative and the opening particle singly and together altered thirteen source contexts. No corresponding target window occurred.

- **Observed.** [Which equalities occur when both words of that shape are actually present?](https://github.com/empyrien/wordofgod/blob/10caf9b48c95d56fd5f79bb89c8662249bf6d2e8/research/four-realms/numbers.md) Every equality repeats the same pair. Look for local pairs with two changing letters and fixed ending, then examine the sums. The repeated Báb occurrences span 56 representatives and often share wording.

- **Observed.** [How often does the full role test recognize planted effects?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/roles-and-values/sensitivity.md) Detects broad, strong effects in the simulation. It recovered the pair and passed every gate in 100/100 at 20% replacement across eligible types.

- **Observed.** [How often can four works give identical replies to two similarly ending conditions?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/arabic.md#how-much-depends-on-modern-order) The catalogue yields one echo. Only two tuples are possible in any order. The same answer supplies the same numerical difference twice. A manuscript supplies the disputed verb.

- **Observed.** [How often do 9 and 361 mark a single familiar expression?](https://github.com/empyrien/wordofgod/blob/917a77ea97d7eae36e9d1ca3710a1adf15f0e698/research/short-readings/README.md#what-the-numbers-selected) Single spellings dominate the eligible sites. The 9 sites often captured the first part of a name. The 361 sites almost always marked a joined spelling of all things.

## Letter skips, paragraph endings and repeating keys

**When to revisit.** Fix the key, alphabet, direction, offsets and target text before opening a fresh sample. Include all tried keys and compare the entire output with ordinary Arabic or Persian.

- **Exact prediction missed.** [Does the word for sickness formed by the fourth invocation recur in the closing petitions?](constraints/letters.md) No occurrence of سقم in the specified close. In the normalized PI text of BH00870 paragraphs 46 and 47 the contiguous string سقم occurred zero times, even inside longer words. The test did not accept synonyms.

- **Exact prediction missed.** [Do the Báb’s compatible maps reproduce any Aqdas answer opening?](order/anagram.md) None of the 96 maps matched in 81 eligible pairs. In the first 15 normalized letters of each of 81 sufficiently long original Questions and Answers pairs, no compatible positional map reproduces the full answer opening.

- **Exact prediction missed.** [Can the opening formula locate the sequence in Yellow and White?](nineteen/lights.md) Both opening predictions missed. Neither BB00212 nor BB00254 begins the sequence with the specified three tokens in the pinned text.

- **Exact prediction missed.** [Do 38 written verbs yield two complete alternating readings?](letter-streams/six.md) One complete reading and one missing ʿayn. Princeton canvas 202, third prayer from بفردانيتك to the second بسبوحيتك

- **Exact prediction missed.** [Does the same procedure provide the entire nineteen-letter opening?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md) It stops short. BB00041 ¶¶54–60 using consecutive conjunctions and the recorded first-noun convention.

- **Exact prediction missed.** [Can we fill the subsequent words for hearing a call?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/address.md) The specified continuations did not appear. Fixed address and call frames with the original spelling and distances.

- **Exact prediction missed.** [Does a following letter name tell us what to remove in another passage?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/named.md) No exact recovery. Specified conjunction frame and named removal.

- **Exact prediction missed.** [Do the other placements and signs of a named letter work?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/named.md) No correct addition or reverse-side removal. The named-letter tests at the two fixed neighboring positions.

- **Exact prediction missed.** [Do the points and value predict the new seventh position?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/dots.md) No exact transfer. Complementary points with the specified final position and letter change.

- **Exact prediction missed.** [Do the two known corners tell us the two missing words across fourteen places?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/corners.md) No complete square. Fixed gaps, four orientations, both words required.

- **Exact prediction missed.** [Does moving one space and dropping alif predict the next two-word expression six places later?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/corners.md) No exact return. Six positions between the starts of the two prescribed phrases.

- **Exact prediction missed.** [Can the same arithmetic recover the particular spelling from the other end?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/sunset.md) The exact word failed. Sun and following word at the end of the nineteen-word span.

- **Exact prediction missed.** [Do the least exposed request and speaker cases support the proposed continuations?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/reckon.md) No strict exact answers. Only the strict set at the specified words, connectors and distances.

- **Exact prediction missed.** [Can the Báb’s base with one following word recover the four stricter signed changes?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/specificity/README.md) No exact word. Only these four locations and their fixed spelling rules.

- **Exact prediction missed.** [After the same قد does the later pronoun recover a whole word from the Báb?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/paired.md) No direct transfer. Standalone قد, two or three following words, a three-letter base and exactly one changed final pronoun.

- **No reliable support.** [Does the Báb’s Qayyúm key unlock the Arabic Hidden Words?](plaintext/README.md) No sentence recovered. We decoded all 71 final letters using the Báb’s four-letter title word as a repeating key. The result scored below all 39 ordinary Arabic prose samples. No after three tests. Raw p = .0436 for the keyed reading. Holm-adjusted p = .1308.

- **No reliable support.** [Does the same key work in the Súriy-i-Haykal?](plaintext/haykal-result.md) Both predictions failed. The fixed Qayyúm key scored below the comparison key Yúsuf and below all 39 readable Arabic reference passages. No. Raw p = .9825 against shuffled endings and .8919 for the advantage over Yúsuf. Both adjusted p-values were 1.000.

- **No reliable support.** [Five names at equal letter skips](audit/audit.md) No excess detected. Three corpora, both directions and steps of 2–100, compared with shuffled whole words. No. Smallest adjusted p = .960.

- **No reliable support.** [Does the first of each ten favor readable letter sequences or the four traditional elemental classes?](groups-of-ten/README.md) Neither prediction passed in any of the three openings. This comparison covers the first 1,600 normalized PI letters in BH00020, BH00386 and BH00113, counting across paragraphs and keeping the introductions. Different editions or units are outside its scope. Six prespecified one-sided comparisons. Smallest unadjusted reference tail .2172. All six Holm-adjusted tails were 1.000.

- **No reliable support.** [Does the same ten-letter rule work at the four-elements paragraph in the commentary?](groups-of-ten/README.md) The interior passage also gave an ordinary result. BH00020 ¶73 gives a start anchored by subject matter. A total of 42 out of 160 positions matched the proposed classes. Two descriptive follow-up comparisons. Reference tails .2066 for language and .4361 for elements.

- **No reliable support.** [Do unexplained digits touching a word complete that word?](constraints/letters.md) The only unique candidate depended on a footnote number. Of 95 cases, 91 had no match and three had several. The Reference Library edition identifies 45 in BH00115 as a note marker. Source check after a fixed completion search. No additional completion verified in 94 BH locations and one BB location.

- **No reliable support.** [Do initials of consecutive invocations spell an object named nearby?](constraints/letters.md) No match in 79 eligible sequences. The Báb associates letters of stone and pen with divine names. Reversing the operation gave no local referent in 33 BB and 46 BH sequences. Exploratory test on familiar material. The rule compared each maximal run with up to ten words on either side. The motivating examples have different syntax.

- **No reliable support.** [Are there disjoint local anagrams like the Báb’s example in the BH originals?](order/anagram.md) All 397 changed-order matches shared a complete word. There were no strict candidates among 17,632,841 spans. A planted control recovered all 96 maps. Exploratory census. The spans contain 15 to 30 letters in at least three whole words and lie at most 20 intervening words apart within one paragraph.

- **No reliable support.** [Do the same day or letter markers give an opening formula in Bahá’u’lláh’s records?](order/README.md) Four records had at least three cues and none had the opening. The longest sequence contained only four letters. Neither long pattern matched even its first two letters. Marker coverage in 11,659 nonempty records. 141 records contained at least one marker. The test took the first match per paragraph.

- **No reliable support.** [Does a word before a common marker reproduce the abjad alphabet elsewhere?](nineteen/lights.md) No external record reached 26 letters under the rule. The four development prayers supplied 109 of 112. The best outside result was BB00681 at 23. Fixed score threshold. The two nineteen-letter formulas also fell short. No Bahá’u’lláh record gave enough merged endings.

- **No reliable support.** [Do affirmation titles imply forward order and negation titles reverse order?](nineteen/lights.md) None of fourteen met the specified order and threshold. One negation prayer gives all 28 letters in forward abjad order. At least 26 letters required. Missing markers can shift later entries. BB00127 uses a different alphabet order.

- **No reliable support.** [Can a marker in one passage spell dispersed words elsewhere in the same work beyond the example used to design the search?](letter-streams/README.md) No additional record matched. All 19 overlapping hits belong to BB00038. Of 11,661 BH records, 6,112 had a usable stream and none matched. Exhaustive within the stated conditions. At least three complete words, fourteen letters and seven distinct characters. Contributing word positions had to be disjoint.

- **No reliable support.** [Do stable markers yield long readings attested as consecutive words in a reference text?](letter-streams/README.md) No match in 3,504 reserved BH records. The development search found alphabets, invocations and familiar phrases. The sole development BH record with hits was BH01570. Overlapping starts in three searches. The reserve had 1,404,600 direct starts and 1,044,149 starts under each run rule. Unattested sentences are outside this search.

- **No reliable support.** [Do ordered pairs cycle systematically through all combinations?](reordered-sets/README.md) One complete circuit after ثم بما. Twelve edges in BB00003 connect four initials. 1.666 circuits expected in discovery under within-stream shuffles. 49,362,824 starts. The reserve had no eligible starts for this marker.

- **No reliable support.** [Does choosing the alphabet for each prayer restore the entire missing attribute?](second-alphabet/README.md) 2 of 8 confirmed, tied by a single alphabet. Seven readings support the initial and one is disputed. Neither predicate matched. Six and a lead over all controls required. Immediate neighbors gave one and abjad alone gave zero.

- **No reliable support.** [Does waiting for every letter in a digit group before emitting a word improve the resulting language?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md) No advantage meeting the fixed threshold in either split. Out of 11,414 records, 6,649 finished a cycle and 3,130 finished two. On 1,455 paired works the first-cycle totals ranked 103 and 123 out of 200 against alternative partitions. Exploratory, no significance claim. Two sets of 199 alternative programs each. First-cycle totals ranked 38 and 76 against orders. No sum or peak reached the required top five. Memory beat the any-letter rule in 635 works.

- **No reliable support.** [Are consecutive triples of section endings easier to read than the same words rearranged?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md) Seven of thirty in each condition. The words about dawn also allowed a shuffled clause with another subject. Five of ten intact controls had full agreement. Local comparisons only. See the report for the test family, selection and controls.. Three pairs favored actual order only, three shuffled only. Overlapping windows.

- **No reliable support.** [Does the longer four-word reading select its own order or extend through the neighboring numbered sections?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md) Six orders worked with the salutation. All orders keeping the verb first worked at the longer endpoint. No complete order worked with the main ending. Both boundary choices failed to continue. Local comparisons only. See the report for the test family, selection and controls.. Six of 24 long, zero of 24 short, zero of six full continuations. Three of ten intact controls.

- **No reliable support.** [Do boundary letters in the long poem give a three-word self-reference?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md) No specified self-reference. Read initial and final letters by ten rules. The criteria require fourteen letters and three words. Only one BH record repeats both stipulated responses. Descriptive checks on specified words and copies. 0 of 10. This comparison would miss a new phrase outside the list.

- **No reliable support.** [Does a sign transfer the same letter to the other design?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) Every place in the six-name line changes. Both have فرد, beginning at 1 and 8 respectively. Matching names do not keep a fixed position. Selected diagrams and related witnesses. Independence unestablished. 0 of 19 equal letters in the name row. No rotation or reflection exceeds six agreements. The invocations share 11 of 19.

- **No reliable support.** [Can fixed markers in other texts reconstruct the new six names?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) No independent sequence within two changes. The rule recovered the older six in the Báb’s prayers. Looking only for و missed the initial case in ¶73. The second ring’s initials and finals failed too. Tests of specified sequences. Three BB records give the older names explicitly. Eight BH records contain the first three new names as words, none all six.

- **No reliable support.** [Can a circular alphabetic sort reproduce the fifteen-letter answer?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/question.md) At most five letters agree. Every allowed start and both directions were tried under both orders of letters. No match survives Holm correction across thirteen optimizations on 9,999 shuffled arrangements. 4/15 in abjad order and 5/15 in decimal groups.

- **No reliable support.** [Do any of the 96 orders reproduce a different whole-word example of fifteen letters?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md) No second exact example passed. Require at least three words per side, different works, a changed letter order and no shared word. All possible locations within paragraphs were eligible. A null result is very likely under relabeling and has little power against rare alternatives. 0 of 13,992 directions across 6,996 pairs. Expected total under relabeling 0.000274.

- **No reliable support.** [Would replacing just one letter rescue a fifteen-letter transfer?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md) No one-letter case survived verification. Two disjoint sets of exact letter groups screen for a single substitution, including pairs with differing inventories. A sparse screen in a finite transcription. Different lengths, insertions and losses are outside this test. 77,125 and 1,245 preliminary comparisons with possible overlap. Zero at distance one.

- **No reliable support.** [After a cross-author anagram do the next fifteen or nineteen letters still match as a collection?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md) Neither length gave another match. Both continuations must end at a word boundary and contain three whole words. The test allows every rearrangement. 203 and 198 distinct starting pairs respectively. Repeated sites are dependent. 2,794 initial types give 7,039 occurrence combinations. Zero of 327 eligible continuations at 15, zero of 318 at 19.

- **No reliable support.** [Can any single permutation move two different pairs of fifteen-letter extracts at once?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md) All possible shared orders required some word reuse. Compare columns of two letters at a time. Keep distinct works, changed sides, disjoint words and at least seven distinct letters in each example. Exact compatibility check with many shared inputs. 85 of 3,901,821 before restrictions. Zero of 2,097,800 strictly eligible comparisons. The planted case passed.

- **No reliable support.** [Does the strongest individual rearrangement of a Persian question beat reoptimized alternatives?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md) Neither scorer found a clear advantage. Read consecutive blocks of fifteen from the first letter. The weaker block determines the 30-letter score. No expected answer or topic enters. 999 shuffles repeated the search over questions and orders. Holm correction over four tests. 6,624 candidates from 69 questions and 96 orders. Raw p = .666 and .823. Both adjusted p = 1.

- **No reliable support.** [Is one order consistently more readable across the Persian questions?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md) The lower raw tail did not survive adjustment. Use one map for both halves and all questions. The strongest orders keep two three-letter runs intact. 999 shuffles repeated the search over questions and orders. Holm correction over four tests. Raw p = .049 and .176. Adjusted p = .196 and .528.

- **No reliable support.** [Can two masked readers agree on four connected words across the midpoint of the rearranged questions?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md) None of the proposed passages passed. Both readers had to identify the same consecutive words and a syntactic connection. The source words, spelling and topic were hidden. Fragments were allowed. Two fresh contexts of the same model. Six intact samples give a limited check on reading ability. 0 of 4 proposed openings, 0 of 2 continuations, 0 of 12 distinct alternatives, 5 of 6 intact controls.

- **No reliable support.** [Do the winning orders still stand out in the Hidden Words against equally intact fragments?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md) Matching the preserved pieces removes the apparent advantage. Keep letter six and the two runs of three. Compare both languages, offsets 1 and 31 and two scorers. At the two starts there were 71 and 42 eligible Arabic bodies, 82 and 79 Persian. The matched comparison controls preservation of letter sequences. The original questions were used to choose the orders. 7 of 8 raw p below .05 against 9,999 unrestricted shuffles. Zero against 11,974 matched orders, p from .4224 to .8304, all Holm values 1.

- **No reliable support.** [Is the recipient’s name spelled by the first letters of successive paragraphs?](recipient-names/README.md) No text. In 6,869 texts. Chance gives a score of 1.1. Planted names are detected in as few as two texts. No, p = 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.

- **No reliable support.** [Is the recipient’s name spelled by the last letters of successive paragraphs?](recipient-names/README.md) Two texts. In 6,869 texts. Score 15.6 against 5.4 by chance. No, p = .13, adjusted .89. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.

- **No reliable support.** [Is the recipient’s name spelled by the first letters of successive words?](recipient-names/README.md) 54 texts, no more than by chance. In 6,869 texts. Score 222.8 against 218.6 by chance. Fourteen planted texts would have been enough. No, p = .43, adjusted 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.

- **No reliable support.** [Is the recipient’s name spelled by the last letters of successive words?](recipient-names/README.md) 83 texts, no reliable excess. In 6,869 texts. Score 294.6 against 268.3 by chance. Fourteen planted texts would have been enough. No, p = .18, adjusted 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.

- **No reliable support.** [Is the recipient’s name spelled by the word initials that start at the first word of the text or of its second paragraph?](recipient-names/README.md) No text. In 6,869 texts. Chance gives a score of 0.4. No, p = 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.

- **No reliable support.** [Do two of the recipient’s names stand together, six letters or more, in any of four letter streams?](recipient-names/README.md) No text. None in the first or last letters of words or paragraphs of 6,869 texts. No, p = 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.

- **No reliable support.** [Is the recipient’s name spelled by letters written apart or named?](recipient-names/README.md) Two texts with the corrected detector, one before. This was planned as a control and failed. Only 477 of 6,869 texts have three or more such letters. The known case BH03402 has no catalogued recipient. No, p = .12, and p = .61 before the correction. 9,999 deals of recipients. The detector was corrected once, on the known case.

- **No reliable support.** [Do first letters of words spell the day’s figure or recipient in that day’s text?](day-register/README.md) None in its own group. Planted names, one for each day, were found in 100 of 100 trials. No, p = 1. One of five tests with Holm correction. 99,999 deals of the predictions among the twelve groups.

- **No reliable support.** [Do last letters of words spell the day’s figure or recipient in that day’s text?](day-register/README.md) None in its own group. Planted names, one for each day, were found in 100 of 100 trials. No, p = 1. One of five tests with Holm correction. 99,999 deals of the predictions among the twelve groups.

- **No reliable support.** [When Bahá’u’lláh explains a sentence, is the key term of his answer in the first or last letters of its words?](asked-sentences/README.md) Two of 39 fit, 0.7 expected. Both are three-letter words in the long paragraph around the sentence. None is in a sentence itself. The test finds a reading planted in a tenth of the sentences 95 times in 100, and 64 with the second reader’s copies. No, p = .16, adjusted .31. Second reader p = .52. Key terms dealt out again 9,999 times among 39 sentences, one-sided, with Holm correction over three tests.

- **No reliable support.** [Is the key term of the Báb’s answer in the first or last letters of the sentence’s words?](bab-answers/README.md) None of 26 fits, 0.4 expected. The test is weak. A reading planted in a tenth of the sentences is found 29 times in 100, and 45 with the second reader’s copies. No, p = 1. Second reader p = .50. Key terms dealt out again 9,999 times, one-sided, with Holm correction over four tests.

- **No reliable support.** [If a final ه that points to God is read as the letter Há’, as the Báb does, does it fit Bahá’u’lláh’s own explanations?](bab-answers/README.md) None of 21 sentences with such an ending or with هو. None of his answers takes up the letter. The words were listed by machine, and not all of them point to God. Exploratory. Not scored. Count over the 39 sentences with known answers.

- **No reliable support.** [Where a text says that it holds something hidden, do the first letters of the words around the statement form readable language?](hidden-claims/README.md) Mean rank .44 among comparison passages, where .50 is chance. Thirteen texts. The test is weak. A phrase of 12 letters planted in 7 of them would be found 49 times in 100. No, p = .76. Best run of 12 letters under a letter-triple model, forward and backward, against 40 passages of equal length by the same author, with Holm correction over three tests.

- **No reliable support.** [Where a text says that it holds something hidden, do the last letters of the words around the statement form readable language?](hidden-claims/README.md) Mean rank .59 among comparison passages, where .50 is chance. Thirteen texts. The power was measured for first letters only, where it is low. No, p = .14, adjusted .29. Best run of 12 letters under a letter-triple model, forward and backward, against 40 passages of equal length by the same author, with Holm correction over three tests.

- **No reliable support.** [Could letters or number values of the Báb’s parable of the two men give the terms of Bahá’u’lláh’s answer?](two-men/README.md) One of four terms fits, and 707 of 1,096 other passages do as well or better. The terms were بهاء, واو, ستة and الف. Only الف fits, in the first letters read backwards. No, p = .65, adjusted .65. First and last letters in both directions and the number of each word, against passages of 94 words in the same book. Holm’s correction over two tests. The start of the passage was corrected by one word after the first run, which gave p = .66.

- **No reliable support.** [Do the first or last letters of words, read in order, spell a hidden text anywhere in the texts of the Báb or Bahá’u’lláh?](acrostics/README.md) No. What passes is formulas repeated many times. First and last letters of words in the typed texts, 28-letter spelling, words of one letter left out No message. Many stretches pass the bound, and so do control letters, because the bound fails in repeated formulas. Those that beat the best control are formulas or alphabets. 12,309 texts, both directions, as they stand and under two keys. Text model against stream model, best stretch with a bound of N·e^−t, 14 groups. Controls: second and last but one letters.

- **No reliable support.** [Do the first or last letters of paragraphs or couplets, read in order, spell a hidden text?](acrostics/README.md) No. One Persian-looking string in a poem, BH01380, is what chance gives among 3,720 streams. Paragraphs of the typed files. Lines of manuscripts and rhymed clauses are not marked No. For BH01380, p = .0002 against shuffles of its own couplets after the fact, but 4 streams of 3,720 reach p = .001 where chance gives 3.7, adjusted p = 1. Best stretch with a bound and controls, then 1,999 random orders of each text of 10 to 400 paragraphs. A phrase of 16 letters is found 94 times in 100.

- **No reliable support.** [Does the Báb’s “first of each ten letters”, or the first of each nineteen, give a readable stretch in any text?](acrostics/README.md) No. The only pass repeats a formula, «ماللهاعلم…» in BB00266. A planted phrase of 30 letters is found 83 times in 100, of 20 letters 40 times. No message. Counted through the whole text and again from each paragraph, both directions, plain and under two keys. Controls: the sixth of each ten and the tenth of each nineteen.

- **No reliable support.** [Do the first letters of the words before or after a recurring word spell a hidden text?](acrostics/README.md) No. What passes is the Báb’s alphabets after words such as «ذات» and «ينسب», and repeated formulas. The alphabets were found without being looked for. They score below the best control in these groups. No message. Every word that occurs at least 12 times in a text is a marker once. 3.1 million starting places in each direction group.

- **No reliable support.** [Do short acrostics in the first or last letters of paragraphs occur in many texts, so that the order of paragraphs fits language better than random orders?](acrostics/README.md) No. The real order fits worse than random orders in all eight tests. Neighbouring paragraphs often begin with the same word. Control letters behave alike. Planted words in 5% of Bahá’u’lláh’s texts were found 10 times in 10, in 2% never. For the Báb it was 6 in 10 at 10%. No, p = 1 in all eight, Holm’s correction. 546 texts of the Báb and 5,454 of Bahá’u’lláh with at least five paragraphs, paragraph 1 left out. Sum of mean log probability per letter, against 1,999 orders of paragraphs within texts.

- **No reliable support.** [Do the first letters of the rhymed verses of the commentary on Joseph, read through the whole book, spell a hidden text?](verse-acrostics/README.md) No. The order of verses fits Arabic no better than random orders within each chapter. Typed verse marks of INBA 3, which agree with the photographs at 339 of 352 places; invocation, Joseph verse and detached letters left out No. p = .10, adjusted .31 over three families; with a leading و or ف taken off, p = .59. 4,269 verses by the typed asterisks. Best stretch over both directions and three readings (plain, reversed abjad, قيوم key), against 999 random orders of verses within chapters. Controls: second letters.

- **No reliable support.** [Does any single chapter of the commentary on Joseph have a readable stretch in the first letters of its verses?](verse-acrostics/README.md) No. One chapter of 111 at p ≤ .01, where chance gives 1.1. Same as the whole-book test No message. Each chapter against 999 random orders of its own verses, count of chapters at p ≤ .01 against the binomial, Holm over 333 chapter tests

- **No reliable support.** [Do the first or last letters of manuscript lines, read down the page, spell a hidden text in eleven volumes?](line-acrostics/README.md) No. None of 22 streams of 61,087 lines passes. INBA 1 (Persian part of the Book of Five Modes), 3, 29, 49, 53, 62, 67, 69, 82, 86 and 91, with the typed line breaks. Two blind readers confirm 334 of 360 edge letters on eight pages of INBA 3 and 29; INBA 1 and 62 were not compared with photographs No. Lowest p = .025, adjusted 1 over 44 streams. Best stretch over two directions and three readings (plain, reversed abjad, قيوم key). The larger of two p-values: against the same words with lines broken elsewhere, and against other orders of the same letters. 1,999 random versions each, 19,999 for p ≤ .005, Holm over 44 streams. Controls: the neighbouring letters

- **No reliable support.** [Do the first or last letters of manuscript pages spell a hidden text in the same eleven volumes?](line-acrostics/README.md) No. None of 22 streams of 3,379 pages passes. INBA 1 (Persian part of the Book of Five Modes), 3, 29, 49, 53, 62, 67, 69, 82, 86 and 91, with the typed line breaks. Two blind readers confirm 334 of 360 edge letters on eight pages of INBA 3 and 29; INBA 1 and 62 were not compared with photographs No. Lowest p = .007, adjusted .31 over 44 streams. Best stretch over two directions and three readings (plain, reversed abjad, قيوم key). The larger of two p-values: against the same words with lines broken elsewhere, and against other orders of the same letters. 1,999 random versions each, 19,999 for p ≤ .005, Holm over 44 streams. Controls: the neighbouring letters

- **No reliable support.** [Do the first letters of the lines or half-lines of poems and other texts in short lines spell a name?](name-acrostics/README.md) No. One name in 73 texts and three in 21 half-line streams, all of four letters. 73 texts in short lines, some of them rhymed prose; downward and upward, any place. Poems typed in fewer than four paragraphs are missing No. p = .36 for lines and .10 for half-lines, adjusted .90 and .39. Sum of −ln of the exact chance of each hit, against 9,999 random orders of each text’s own units, Holm over five tests. Controls: the same names with their letters scrambled

- **No reliable support.** [Do the first or last letters of paragraphs spell any of 281 names at the beginning or end of a text?](name-acrostics/README.md) No. 19 and 36 hits, as many as in random orders of the same paragraphs. All texts of both authors with at least four paragraphs, 7,546; a fixed list of 281 names of four letters or more; typed order of lines and paragraphs, no manuscript consulted No. p = .30 and .49, adjusted .90 each. Sum of −ln of the exact chance of each hit, against 9,999 random orders of each text’s own units, Holm over five tests. Controls: the same names with their letters scrambled

- **No reliable support.** [Does the recipient’s own name stand in the first or last letters of paragraphs at the beginning or end of a text, downward or upward?](name-acrostics/README.md) No. Two texts, with امين and علي. 4,330 texts with a named recipient and at least four paragraphs No. p = .023, adjusted .11 over five tests. Sum of −ln of the exact chance of each hit, against 9,999 deals of the recipients among texts of the same author, language, length group and sex

- **No reliable support.** [Can the paragraph model reliably distinguish the shorter last pairs?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md) Little separation. Nineteen complete orders are correct but the two final sections are hard to distinguish by paragraph endings alone. One-sided grouped p = .339. 30/56 last pairs vs 27.5 expected.

- **No reliable support.** [Can the same evidence locate an exact 3 to 4 boundary in continuous text?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md) Zero exact cuts. The median error is worse than guessing halfway. The earlier 1 to 2 cut fares better but a simple opening cue does better still. Descriptive comparison. 3 to 4 median error 99 words vs 37.5. Exact cuts at the first two transitions 72/112 and 9/112.

- **No reliable support.** [Does the matched prayer comparison also hold in mixed-language Tablets?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md) No support. The mixed group gives no evidence for the predicted increase. It is not a Persian-only test. Holm p = .93424. 166 works. Mean 0.456 vs 0.491.

- **No reliable support.** [Do the unbroken conjunction and letter-name streams recover another complete invocation?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md) No second case. With no choice of nouns the shortened form identified only the source. The full eight-letter continuation did not occur. Descriptive comparison. 6,155,977 tokens. The shortened string spans 288 words and passes over two other ثم expressions.

- **No reliable support.** [Does the Báb give the same five positions explicitly?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/nine.md) The letter sequence turns earlier. The Báb links Bahá and nine and al-mulk and ninety. There is a descent to nine before the mention of the letter worth 900. Descriptive comparison. ظ = 900, ظاء = 902, تفريس = 750.

- **No reliable support.** [Do comparable end exchanges at 170 recur nearby in BH?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/staff.md) No local example. Only one of the eligible 170 forms has a partner anywhere. Other totals allow many more. Descriptive comparison. 0/17 at 170 within 40. 7/2,822 all values within 40.

- **No reliable support.** [Do the four decimal anchors select a unique reading through the other letters?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/rectangle.md) Three routes fit each orientation. The second letter can be bāʾ, ḥāʾ or hāʾ if the four anchors are fixed. The corpus search gives no independent choice in BH. Descriptive comparison. 96 rectangular choices, 18 distinct orders, 3 fixing all four and 3 reversing them.

- **No reliable support.** [Does a strong advantage over mixed letters yield new continuous language?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/language.md) No defensible new passage. Even an entirely reversed line can score well against individual letter shuffles. Preserving blocks and words challenges that result. Descriptive comparison. 183 changed strings from sixteen variants at least twelve characters long.

- **No reliable support.** [Does the paired-letter route reproduce a known second passage?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/language.md) No complete target via the full substitution. Most repeated sequences retain their letters. Two three-word reversals preserve whole words. Descriptive comparison. 123 comparisons. Plain retention in 74/79 repeated lists.

- **No reliable support.** [Does an independent word pair require the same interval and route?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/command.md) No confirming extension. A second passage supports twenty as kāf but supplies no independent pair for the full procedure. Descriptive comparison. Zero established new pairs.

- **No reliable support.** [Do three occurrences in each Light prayer recover more abjad initials than the last word alone?](https://github.com/empyrien/wordofgod/blob/8b57691a60ba1b95778d1e38ce27ac309f321825/research/paired-petitions/README.md) 107 correct against 109. The middle word helps when a prefix is missing. In the Red prayer the majority gives ذ where the expected initial is ز. Repetitions are mostly copies. No advantage over the earlier reading. 112 positions in four related prayers. The specified vote gave one wrong letter and four blanks. Shifting the middle reduced the total to 70 correct at every nonzero offset.

- **No reliable support.** [Can each letter select a word in the same sector of the Báb’s outer prayer?](https://github.com/empyrien/wordofgod/blob/41d4c0a2bc238c4572bc1c23acf0d35187bf0fa3/research/sector-initials/README.md) Two consecutive matches at most. BB00381 ¶¶8–10 matched 7, 4 and 3 of 19 positions. The longest runs were 2, 1 and 2. Eight were required to start reading. Exploratory rotation ranks. 8, 7 and 18 of 19 orientations were at least as full as recorded. 286/361 joint turns equalled or beat the last two bands.

- **No reliable support.** [Would a small shift of the prayer’s divisions rescue a run?](https://github.com/empyrien/wordofgod/blob/41d4c0a2bc238c4572bc1c23acf0d35187bf0fa3/research/sector-initials/README.md) No run longer than three. Allowing every internal cut to shift by two joined words left maxima of 2, 1 and 2. Giving doubtful letters the most favorable reading yielded 3, 3 and 2. Exact conditional limits. The first ring requires a shift of at least 31 units at some boundary to reach eight, or 17 with doubtful letters free.

- **No reliable support.** [Do the three words immediately after each of eight written marks carry a new thought?](https://github.com/empyrien/wordofgod/blob/917a77ea97d7eae36e9d1ca3710a1adf15f0e698/research/short-readings/sources.md#written-marks) No complete readings. We tried opposite kinds of words, alternating letter types and reversible words. Neither reading before the mark nor starting a word later helped. Descriptive masked comparisons. Zero of twelve main readings. Nine of twelve continuous controls passed at both lengths.

- **Inconclusive.** [Do the same three positions in the two seven-letter names give absence and Ḥín?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md) Only 1, 7, 4 gives both outputs among the 210 ordered choices. Either target alone has two orders. Three seven-letter name pairs yield حين, and deleting س from حسين does too.

- **Inconclusive.** [Do the four named positions determine how to reflect all abjad letters?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md) Two incompatible models agree at all four. Reflecting within a decimal family or across the full alphabet gives different answers for every remaining letter.

- **Inconclusive.** [Does the form before the word for land predict the presence of both closings?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/return-of-titles/asr.md) Not established. The Michigan reading is compatible. The second reproduction is unclear.

- **Could not test.** [Does a general rule that the authors state for taking letters out of a text recover Bahá’u’lláh’s known answers?](letter-instructions/README.md) No rule qualified, so the trial on 39 sentences was not run. Both readers found one general rule for a text, BB00003 ¶1733. It tells the reader to see the First Unity mirrored in all letters and numbers of the Bayán, and has no step that yields words. BB00175 ¶15 and BB00421 ¶1 do not say how numbers become words.

- **Could not test.** [Do the last letters of the verses of the commentary on Joseph spell a hidden text?](verse-acrostics/README.md) Not testable. 4,254 of 4,269 verses end in alif, the rhyme. Same as the whole-book test

- **Could not test.** [Can a named person at one of eight disputed positions settle which opening formula to use?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md) No secure assignment. The formulas share eleven of nineteen positions. A final mīm can identify an invocation without identifying a person at a gate.

- **Could not test.** [Can the grammar of repeated petitions carry an unknown reading across nineteen pairs?](https://github.com/empyrien/wordofgod/blob/8b57691a60ba1b95778d1e38ce27ac309f321825/research/paired-petitions/README.md) No qualifying sequence in Bahá’u’lláh. A matched run must have nineteen adjacent first and totality petitions. The two isolated hits reflect the same Dawn Prayer formula. No record offered even two candidate final attributes.

- **Observed.** [Final alif in the commentary on Joseph](bab/README.md) Frequent ending. 112 of 117 selected Arabic paragraphs end in alif. The mean paragraph rate among all words was 18.1%.

- **Observed.** [Does the Báb give instructions involving the first letter of a group of ten?](partial-inventory/README.md) The inventory and manuscript identify an instruction in BB00421. The normalized phrase راس كل عشرة occurs in BB00421 ¶1. The scan places part of the associated list in the margin. The intended input for a cross-author application remains unspecified.

- **Observed.** [Does the Báb give an answer composed of the letters of its question?](order/anagram.md) All fifteen letters agree exactly in multiplicity. BB00506 ¶11 reproduces the same written letters in a different order. Berlin folio 137v preserves the example.

- **Observed.** [Can explicitly marked letters in the Báb’s prayers reconstruct an ordered phrase?](order/README.md) Nineteen named letters recover the opening of the Persian Bayán. The first letter named after a day or letter marker in BB00070 ¶¶2–38 gives بسم الله الامنع الاقدس in physical order.

- **Observed.** [Do the four other letter addresses identify a person commemorated by Bahá’u’lláh?](order/README.md) They spell Mírzá Mihdí’s name in order. The only other eligible quartet in the search is in BH03402. Its four letters occur at positions 1, 1, 3 and 4. The repeated address and the name prediction held. The complete written name and the additional initials prediction missed.

- **Observed.** [Can the Red prayer’s two letter positions detect another ordered sequence?](nineteen/lights.md) The primary rule located the Green prayer. Each position supplies 27 correct initials in each prayer. The mismatches differ.

- **Observed.** [Can the five departures in BB00681 predict the later named letters?](nineteen/lights.md) All five named letters matched the recorded predictions. The explicit series gives all 28 letters in Eastern abjad order.

- **Observed.** [Does the attribute before a relative pronoun predict the letter after dhát?](nineteen/friday.md) 55 correct predictions and 39 abstentions in six further Báb records. All attempts came from two related day texts. One Bahá’u’lláh paragraph qualified but gave no prediction.

- **Observed.** [Do letter and attribute exchange places in the companion Friday prayer?](nineteen/friday.md) 26 of 28 initials agreed after reversing the positions. The named alphabet proceeds forward in both prayers. The overlapping excerpt gave nine of nine.

- **Observed.** [Do the third prayer’s petitions reproduce all six headings in BB00038?](letter-streams/six.md) Nineteen paired initials spell the six names in order. A second reading of Princeton 194v–195r agreed on all 38 initials. The six headings provide the word breaks.

- **Observed.** [Can alphabetic rhymes distinguish the visitations without a repeated greeting?](letter-streams/visits.md) Three known records pass and no fourth reaches the cutoff. BB00166, BB00185 and BH01570 score 12 or 13 of the first 13 positions tested, then 12 of 12. The next highest early score is seven.

- **Observed.** [Do five or more separate letters expand exactly into adjacent words elsewhere?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) One other complete expansion. AB03527 ¶9 writes the name before its nine letters. No one-letter near misses under the stated rule.

- **Observed.** [Can every expanded position be checked two ways in the commentary?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/names.md) All nineteen positions agree. The named letters and initials of the attached terms after article removal each recover the six names in order.

- **Observed.** [How much of the Tehran inscription would identify the phrase in the bank?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/an-am.md) A fifth letter resolves the initial ambiguity. The first four alone give 43:18 and 6:122. Adding the last instead of the fifth also selects 6:122.

- **Observed.** [Would the next phrase name hāʾ when the remainder was hidden?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/remainder.md) The next words are إلّا الهاء. A selected passage on هو gave a correct letter. Six was a conjecture about one dot in the preceding text.

- **Observed.** [Does the repeated-letter group method give the same decision as enumerating the orders?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md) The checks agree. The supplied example, planted examples and artificial replacements exercise positive and negative cases.

- **Observed.** [Can the two scorers find a planted order when the input is especially readable?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md) Both retrieved their own intact text. Invert the first map on each scorer’s strongest original question and rank the 96 outputs.

- **Observed.** [Can paragraph endings learned in the Five Modes restore four sections of a Book of Names gate?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md) Yes in the longer group. All 24 arrangements compete. Related gates are relabeled together in ten groups. Integer arithmetic reproduces the model decisions.

- **Observed.** [Can all word endings place supplied sections after removing paragraph breaks?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md) 96/112 full orders. The correct last pair wins 56/56 longer and 53/56 shorter gates. The simpler fraction of words ending in kāf alone also scores 109/112 with different errors.

- **Observed.** [Do known prayer openings in Arabic rank higher by endings within a Tablet?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md) Yes in the Arabic group. Rank around the opening exceeds matched positions in the same work. Removing kāf weakens the result.

- **Observed.** [Does a shift in word endings hold in other Arabic writings of Bahá’u’lláh away from the opening words?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md) Both comparisons pass. Compare 60 words on each side after skipping the nearest 15. Ordinarily changing the addressee can create this signal.

- **Observed.** [In the Persian Bayán does mīm turn to sīn in the broken line?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md) The predicted sīn is legible. Sīn turns to bāʾ and mīm to sīn. The passage goes on letter by letter in a discussion of repentance.

- **Observed.** [Do the opening initials in the Niʿma prayer continue past the first six?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md) The seventh fits and the eighth breaks. Seven parallel expressions spell بسم الله. The next standalone conjunction introduces a word starting with shīn.

- **Observed.** [Is a partner giving product one thousand defined for every letter?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md) Only ten letters have a partner. For kāf three models give nūn, ṣād or kāf. Two familiar products cannot choose the model.

- **Observed.** [Which operation takes the first word to the later generosity word?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md) Moving only the first letter gives the bare form. The full later word includes the article. Whole reversal gives ركم. All arrangements of the bare letters share the sum.

- **Observed.** [How often do short word spans form literal palindromes?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/palindromes.md) The pattern occurs in both authors. These are spelling matches over whole words. A known Qur’ānic device and a grammatical boundary can each produce one.

- **Observed.** [Which four positions keep their indices when the table is transposed?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/rectangle.md) The four decimal initials stay in place. Equating the row and column indices gives a column twice the row, numbering from zero.

- **Observed.** [Do the three predicted continuations occur in the earlier tables?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/rectangle.md) A complete historical comparison. SK070 continues all three orders as expected. SA064 differs in three places of one order.

- **Observed.** [Can a historical instruction with both a starting end and a pairing rule recover its title?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/title.md) The 22 letters resolve exactly. Taking last, first and inward after the prescribed substitutions gives the title of ‘Alí. The starting end is specified.

- **Observed.** [Can the score find the original after a deliberate reversal?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/language.md) The positive control succeeds. The test includes Arabic and Persian controls chosen at four lengths. Some inventory groups appear more than once.

- **Observed.** [Does naming alif first always place it first in the written name?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/upright.md) Mention and position can differ. Two examples give alif, hāʾ, bāʾ. Another names the alif first and expressly places it after the other two letters.

- **Observed.** [What does the Báb do with the last letter of Masʿúd?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dal.md) He singles out dāl. The earlier exposition follows all five letters in order. The passage distinguishes taking the last letter first from reading every sign backwards.

- **Observed.** [What connects the first of كن to the last of ملك?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/command.md) The words share kāf. The four consecutive abjad signs kāf, lām, mīm, nūn yield the ends of one word and the reversed opening three of the other.

- **Observed.** [Does asking Thee or asking God predict the first letter after the particle?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/README.md) The distinction helps. The expected initials agree with the learned ordinary BH model at every position.

- **Observed.** [Does skipping exactly one written negation explain the initial errors?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/README.md) Most in BH, fewer in the Báb. All 24 remaining BB examples with that negation introduce the declaration of divine unity. This was noticed after scoring.

- **Observed.** [How much did excluding إذ before كل cost the three-position vote?](https://github.com/empyrien/wordofgod/blob/8b57691a60ba1b95778d1e38ce27ac309f321825/research/paired-petitions/sensitivity.json) Three positions recovered after inspection. Recognizing this connector restored first-position candidates in Yellow and a useful first position in Red. Three of four prayers then supplied 28 correct letters. Red retained one gap and one error.

- **Observed.** [Does a vote across three written words preserve both digital gaps in BB00038?](https://github.com/empyrien/wordofgod/blob/8b57691a60ba1b95778d1e38ce27ac309f321825/research/paired-petitions/README.md) Both transitions disappear. Voting loses ر and ع. Keeping both outer initials on mismatch gives the known six headings. The ends also disagree in three positions in the other prayers, so keeping both can insert extra letters.

- **Observed.** [Could the second and third rings supply eight consecutive matches under any division?](https://github.com/empyrien/wordofgod/blob/41d4c0a2bc238c4572bc1c23acf0d35187bf0fa3/research/sector-initials/README.md) Both remain too short. At most five and four sectors in succession could match, or seven and four with every uncertain letter free. The first band could reach nine or eleven under fitted divisions.

- **Observed.** [Does the method recover the reported alignment in the Cambridge drawing?](https://github.com/empyrien/wordofgod/blob/41d4c0a2bc238c4572bc1c23acf0d35187bf0fa3/research/sector-initials/README.md) 18 matches out of 19. The longest run had 17 names and the second-best turn had five matches. The accompanying Throne Verse matched four places.

- **Observed.** [Does treating final yá as unpointed preserve the first eight locations in each sample?](https://github.com/empyrien/wordofgod/blob/917a77ea97d7eae36e9d1ca3710a1adf15f0e698/research/short-readings/sources.md#sensitivity-to-final-yá) Opposite-word positions were sensitive to the convention. Alternation was more stable. Reversal is independent of point classification.

## Square grids imposed on prose

**When to revisit.** Identify textual or manuscript evidence for the dimensions, orientation, starting point and reading path before scoring another grid.

- **Exact prediction missed.** [Does the third mapped name in the manuscript point down one unit?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md) The next mapped title is A‘lá. From the start of BH11692, the third definite chart title at 213.12 predicts الأعدل, contradicted by الأعلى on 215.

- **No reliable support.** [Names and sums in 5 × 5, 9 × 9 and 19 × 19 Arabic grids](geometry/grids.json) No excess detected. 521 opening grids yielded no equal-line square. One Aqdas diagonal spells Bahá. No. All 18 adjusted p-values were 1.000 for diagonal equality, border divisibility and name hits.

- **No reliable support.** [Do naturally ordered symbol streams contain complete permutation tables or Latin squares?](reordered-sets/README.md) No such tables in 572,432 streams. Tested all orders on three and four symbols and Latin squares from four to nineteen. Exact screening only. The compiled search passed synthetic controls.

- **No reliable support.** [Do 18-word step-seven readings carry a sustained thought?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/diagonal.md) Zero of twenty diagonals passed the two-reader continuity test. The source comparisons also fell short. Each of the twelve historical and twelve composed examples passed. Masked descriptive result. The criterion is demanding for parallel images. It cannot rule out other kinds of sense.

- **No reliable support.** [Do copies follow different rectangle routes of six to 36 works?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md) No complete fits. Across 436 eligible pairs of series, test unbroken runs and then lists reduced to shared works. Overlapping windows. Descriptive comparison only. 0 of 17,458 and 0 of 37,876. Of those, 333 and 1,532 differed by more than simple reversal.

- **No reliable support.** [Do recurring phrases form larger rectangles across the two collections?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md) Scattered six-block examples occurred at the expected scale. 5,621,104 joined words in 12,309 records. Restrict to distinctive matches, used once on either side. No fit in 396 primary cross-label windows outside the shared families. Overlapping windows. Descriptive comparison only. 10 of 31,051 and 9 of 31,116 under two treatments of endpoints. The inversion-matched means were 10.93 and 11.01.

- **No reliable support.** [Do the rectangular matches follow natural boundaries or fit within 361 words?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md) No compact match. No primary fit respected rows and columns defined by paragraph divisions. Restricting both sides to short passages eliminated every candidate. Overlapping windows. Descriptive comparison only. 0 of 10 primary fits respect the divisions. Compact windows gave 0 of 16,582 and 0 of 16,684.

- **No reliable support.** [Can the fifteen nonempty combinations of four places reorder the answer?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/question.md) No exact order. No permutation of four places and no invertible binary linear map reproduces all fifteen letters. No match survives Holm correction across thirteen optimizations on 9,999 shuffled arrangements. 5/15 for 24 coordinate orders. 8/15 for 20,160 linear maps against mean 8.57, raw p .9676.

- **No reliable support.** [Do letter-compatible maps preserve the geometry of nearby positions?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/question.md) Fourteen of 28 edges at best. The observed maximum is ordinary when all 96 possible assignments get the same freedom under shuffling. No match survives Holm correction across thirteen optimizations on 9,999 shuffled arrangements. 14 retained neighbor pairs versus mean 11.42, raw p .1021, adjusted 1.

- **No reliable support.** [Can nearby variant readings restore the boundary moves?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md) No listed variant restores one. All combinations miss after slot seven. Slot thirteen has a successor only in some readings. Counting possible bare forms separately at the opening also fails. A single catalogue witness with mixed voices. No significance claim or additional language recovered. 96 combinations, 38 reach the last comparison

- **No reliable support.** [Are vertical steps concentrated at the three boundaries in a work?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md) None at the designated positions. All 816 alternative triples of positions tie or exceed their score in each catalogue. Restricting to adjacent pairs also gives none at the boundaries. Exploratory counts on overlapping samples. The movement is rare even at other positions. No confirmatory probability. BB 0 of 272 versus 3 of 1,035. BH 0 of 2,803 versus 2 of 9,433

- **No reliable support.** [What if we read the month heading over the chart row?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md) Row labels do not restore the effect. The position of Ajmal is in the first unit even though the prayer pairs it with month three. Rows 3, 7 and 13 show no downward hit. Exploratory counts on overlapping samples. The movement is rare even at other positions. No confirmatory probability. BB 0 of 271 and BH 0 of 847

- **No reliable support.** [Do two regularly spaced word columns recur with just one in reverse?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/paired.md) No independent case. All five changed-spacing candidates reuse the same eight-word phrase inside one longer span. No BH reversal. Descriptive comparison. 24 orders, steps 2–16. Twelve BH rotations preserve the entire aligned core of 7–22 words.

- **No reliable support.** [Do the two sets of nineteen or square paths order these twenty-five units?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/dervish.md) Neither recovered a reading. The sets defined by opening and blessing overlap by fifteen. The two totals concern different units. Exploratory finite family. The overlap test conditions on the totals.. Conditional overlap tail .453. Best of 31 distinct relative permutations matches 5/25 positions.

- **Observed.** [Where else do nineteen rows of nineteen words have two changing positions?](nineteen/README.md) Only BB00116 met the single-paragraph rule. Across breaks, the rule also found the Red prayer and the Long Healing Prayer.

## Manuscript diagrams, marks and spacing

**When to revisit.** Identify an independent legible witness or obtain a better image of the disputed mark. Define comparison marks and the minimum coverage before counting.

- **Exact prediction missed.** [Does the BB00057 gap require both الملك with dāl and العلاء with sīn?](bab-structure/README.md) The dāl pairing is present but the second noun differs. BB00057 paragraph 10 compared with BYC p. 150 and MKI 4494 image 37

- **Exact prediction missed.** [Does the decree appear between measure and permission in both copies of the Káẓim prayer?](paired-invocations/witnesses.md) One of the two copies includes it. BB00451 paragraph 2 and two photographed copies

- **Exact prediction missed.** [Does the apparent jump from chapter 4 to 18 reverse at the expected location?](text-families/order.md) The standard file repeats image 34 at 14 and supplies the missing passage at 239. The reciprocal exchange forecast and the later prediction of complete absence from the standard PDF.

- **Exact prediction missed.** [Does the NLI preamble include the whole quotation and the lights of the Essence?](third-letter/README.md) The passage is absent. NLI 32 f. 61v, from the blessing into the Persian stages.

- **Exact prediction missed.** [Does the printed Book of Five Modes preserve the alternating run of thirteen and twelve?](word-chains/README.md) The page shows fifteen and fourteen. BB00005 paragraph 1467 compared with pp. 419–420 of the Bayanic scan.

- **Exact prediction missed.** [Is the absence of gate V.3 a jump in both sets of folio numbers?](one-and-he/reproduce.md) Five page faces without body text. Princeton 30 images 221–228 with both pencil and ink sequences.

- **Exact prediction missed.** [Do QA 96 and 97 both include the second part of Q 12.96 in the photographed copies?](verse-spans/witnesses.md) All three split the verse. INBA 3 images 196 and 198, Princeton 41 images 168 and 170, Bayanic images 177 and 179.

- **Exact prediction missed.** [Does any of three manuscript copies of BH01931 identify the text explicitly as an extract or refer to Sarráj?](parallel-tablets/persian.md) No such indication found. INBA 15 pp. 197–198, 26 pp. 197–199 and 38 pp. 100–102. A nearby invocation and similar wording alone did not qualify.

- **Exact prediction missed.** [Does the commentary predict a second negative at Arabic Bayán II.7 and a yā at IX.6?](attestations/bayan.md) Neither forecast holds in the copies checked. II.7 in INBA 43 image 8 and 86 image 10, IX.6 at image 46 of each. Check for لا directly after ما and the initial dots of the verb preceding فيها النقطة.

- **Exact prediction missed.** [Can page numbers alone place the six F.18 delivery notes in INBA 29?](copy-orders/rubrics.md) No full match. INBA 29 within one written page of 273, 430, 466, 510, 526 and 536. The proportional check used VIII.1 and XI.8 to forecast XI.10.

- **Exact prediction missed.** [Do the eleven prayer titles determine the order of a collected manuscript?](index-table/readings.md) All eleven candidates in INBA 91 occur in a different sequence. BB00128 ¶¶25–35 and the title or addressee links for INBA 91. Neither identifying a person nor a title by position was allowed.

- **Exact prediction missed.** [Do the nineteen joined words of BB00632 correspond to nineteen physical sectors?](index-table/circle.md) No circular grid in the cited Harvard collection. BB00632 with conjunctions joined, Harvard digital album 31786009, in particular image 4. No identification of the individual text on that leaf is claimed.

- **Exact prediction missed.** [Do seven rows of four responses or a common division govern both circular settings?](bell/README.md) The circular text ends in different places. BH00759, INBA 36 pp. 466–467 and Sifídvash p. 23. The forecast required an exact join at جمال الوجه and seven rows.

- **Exact prediction missed.** [Can the four circular prayers in INBA 41 identify the prescribed two outer inscriptions?](bell/prayers.md) Each has just one line around the centre. INBA 41 pp. 284–285 and 354–355, with the BH11677 layout as a required condition.

- **Exact prediction missed.** [Does BH08851 keep its circle and exact inner wording in another volume?](bell/prayers.md) The other prayer runs in ordinary lines. INBA 41 p. 354 against INBA 23 p. 52. One ring with a specified physical join and يا الهي were predicted.

- **Exact prediction missed.** [Do the two names delimit nineteen places in ordinary traversals of the transcribed grid?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md) The names enclose nine or 189 entries. Nineteen positions inclusive or exclusive in the sixteen specified traversals of the 19 by 11 transcription, or a one-per-figure selection including both exact names.

- **Exact prediction missed.** [Do all four predicted landmarks recur in the medical lithograph?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/savuj.md) Two broad matches. The four exact landmarks at the specified starting point in this image.

- **Exact prediction missed.** [Would both new figures show the complete four-word forecast in the same positions?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/an-am.md) Neither complete line recovered. Complete identity at the fixed orientation on these two reproductions.

- **Exact prediction missed.** [Does the unlabelled sign strip establish a shift in the next drawing?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/centres.md) Proposed shift missed. Order of the marks on the manual’s page 352.

- **Exact prediction missed.** [Do two blind readers of INBA 3 find the typed letters at 80 or more of the 87 openings not read before?](letter-openings/README.md) Seventy-seven of 87. The 87 chapter openings of INBA 3 on which two typed texts agree or have no letters, read in the standard facsimile by two language-model readers.

- **Exact prediction missed.** [Are alif before lastness and rāʾ before inbisāṭ both written in the copy?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md) No secure alif and no inserted rāʾ. BB00041 ¶¶57–58, Bayanic Tablets pp. 33–34. A doubtful first reading remains doubtful.

- **Exact prediction missed.** [Do either of the two INBA witnesses supply the exact Q 7:29 formula?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/saying.md) Both appear to give the variant. BH05789 in INBA 36 and 38

- **Exact prediction missed.** [Do other copies supply giving life after creation, provision and death?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/transfer.md) Magnification is retained. BB00004 paragraph 630. Last action following creation, provision and death in the three cited manuscripts.

- **Exact prediction missed.** [Does the apparent gap after the verb of provision contain my spirit or my intellect?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/transfer.md) Neither object appears. BB00004 paragraph 628. Text between the verb of provision and وتطمئن in the cited images.

- **Exact prediction missed.** [Do both predicted duals reappear in additional copies of the passage in Joseph?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/lines.md) Only the two names are confirmed. Commentary on Joseph, chapter 101, inventory paragraph 2590. The two further page images and the two specified forms.

- **Exact prediction missed.** [Do four alternative names fill columns 6–9 on Princeton 3 f. 134v?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/nine-subtotals/headings.md) The four-name forecast fails. The proposed complete four-word sequence in columns 6–9 of Princeton 3 f. 134v fails on that leaf. Some individual names remain uncertain.

- **Exact prediction missed.** [Does the epistle actually read second in the disputed line?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/triangle-and-fish/manuscripts.md) Five scored hands read sixth with Paradise. The five scored copies of BB00019 ¶38 contradict the forecast that the disputed line writes الثاني.

- **Exact prediction missed.** [Do the images give 224 for seven times four times eight?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-four-eight/README.md) Both inspected manuscripts give 228. The forecast 224 as the first product in BB00061 ¶13 fails at the specified Princeton and Bayanic locations, each reading 228.

- **Exact prediction missed.** [Do the images give the calculated second product?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-four-eight/second-product.md) Both images preserve 1,567. At the specified second product in Princeton 7 f. 33v and Bayanic Collection 3 p. 31, the handwriting reads 1,567 and contradicts both 1,568 and 1,596.

- **Exact prediction missed.** [Does Berlin 3655 give the intervening name and forty examples?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/alifs-in-eight/README.md) Berlin lacks the expected name. The forecast placed الآنية immediately after المقامية and predicted forty examples in Berlin 3655 f. 39v. The named insertion is absent and the count depends on a disputed stroke.

- **Exact prediction missed.** [Can a missing item be supplied by manuscript proximity?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/order-recovery/README.md) Both rules missed. Only the single INBA 23 triple with BH04450 and BH04091 visible. Nearest three and strictly intervening page rules.

- **Exact prediction missed.** [Is the shared passage sometimes present only at letter 67?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/return-of-titles/asr.md) Reverse of prediction. BB00010, labelled sections 67 and 68 only, compared in INBA 14, 40 and 69. The forecast required one copy retaining only the occurrence in 67.

- **No reliable support.** [Can the address at the opening predict the sparrow at the end?](third-letter/README.md) Both short copies also contain the sparrow. All four have five instructions after a first farewell. Two of four predictions of presence or absence succeeded. Always keeping the bird gets all four. The exact second imperative in INBA 33 is less clear.

- **No reliable support.** [Do the two six-work paths survive substituting official electronic copies?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/paths.md) Two links lost on the Pen route. The fourth work changes an incoming interval from 775 to 774. With two replacements the third work has 90 tied choices, with broader substitution 89. The other route survives limited coverage. Local comparisons only. See the report for the test family, selection and controls.. 596 whole works among 787 candidates. One covered work on each path.

- **No reliable support.** [Does the Pen route survive the visible bounds of NLAI BH1?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/paths.md) Neither fixed join retains any supporting name. Change only the ten-word preface and the 39-word ending in both electronic versions. The incoming and outgoing pairs of votes disappear independently. Local comparisons only. See the report for the test family, selection and controls.. Eight boundary scenarios. Both original successors unique only with both inventory limits and inventory wording.

- **No reliable support.** [Do paragraph pairs one to five apart become equal in another edition?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) No exact rescue. Check both sides in the same edition. Of 32 near pairs, some are unavailable in the older texts. Edition sensitivity only. 0 of 24 comparable pairs in PI and 0 of 6 in AT. None testable in AHM.

- **No reliable support.** [Do other copies preserve the three modern breaks and the two instances of غرتها?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md) None preserves the entire pattern. The six scans and one older print have جبينها in the corresponding second position. INBA 36 is faint. Four manuscripts had a second check. Witness comparison. 0 of 6 scanned copies has all three breaks. The counts range from 45 to 47.

- **No reliable support.** [Are the rim sectors equal units of five words?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) The lengths are unequal. With the detached conjunction counted separately there are 91 units. Joining it gives 77. Selected diagrams and related witnesses. Independence unestablished. 356 letters across 19 sectors. Ranges of 1–8 words and 3–37 letters.

- **No reliable support.** [Is a twenty plus twenty division stable in the prayer?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md) Word spacing moves the midpoint. Joining five isolated conjunctions changes the two halves. A shorter edition lacks the earlier anchor. Descriptive comparison. 20 + 20 becomes 18 + 17. Normalized letters divide 76 + 80.

- **No reliable support.** [Do two gaps of fifty in the Báb provide a stable reading distance?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/paired.md) The gaps depend on editorial divisions. The distances in normalized words differ. Removing short paragraphs changes both gaps. Descriptive comparison. 2/11 pairs at 50 paragraphs. After removing short paragraphs 40 and 46. Word distances 3,380 and 1,484.

- **No reliable support.** [Do nearby inversion, seal and three-rank cues recover the seven-sign figure elsewhere?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-signs/tests.md) No corresponding explicit figure or assignment located. The text screen returned references to inversion, a seal with eight letters and a sent design. It cannot inspect omitted images. Descriptive follow-up with overlapping cues. 16 wāw and inversion pairs, 300 broad graphic windows and five time-rank windows.

- **No reliable support.** [Does a dispatch identify the next item in a manuscript?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/letter-covers/findings.md) No direction. Equal numbers of forward-only and backward-only families. One synthetic control also failed. Development stop. Three versus three among 204 families.

- **Inconclusive.** [The fifth ring of the Báb’s circle](geometry/circle/README.md) Partial reading. Three alifs and four lāms fall in the expected places in the 19-letter invocation. Some dots are faint.

- **Inconclusive.** [The square inside the circle](geometry/circle/README.md) Partly verified. A 7 × 7 grid is visible. Of five sampled cells, two clearly show the 1114 motif, two are partly obscured and one is unreadable.

- **Inconclusive.** [Five refrain counts on the Star Tablet](geometry/manuscript/README.md) One stroke verified. 12 terminal words on the near-horizontal stroke. The five published counts total 95.

- **Inconclusive.** [Do four images in reverse order persist after the quotation across two further witnesses?](unfinished-verses/README.md) INBA 33 supports the sequence, Princeton 19 lacks the middle lights. INBA 35 skips this section. The edition includes the four terms.

- **Inconclusive.** [Which witnesses use the definite article in Arabic Bayán VI.15?](two-counts/readings.md) One of two article forecasts succeeds. Both INBA copies have the article. The later Bayanic check agrees with the shorter quoted form.

- **Inconclusive.** [Do seventeen tenfold instructions account for thirty-four declarations in the second prayer?](friday-counts/README.md) The margin restores a direction and the full list has 37 declarations. The readable directions cover fifteen pairs, a group of three and a group of four. An additional direction after Q 20.8 could pair the 36 verse locations.

- **Inconclusive.** [Can repeated endings explain the ten runs in chapter 101 by simple copying skips?](parallel-tablets/skips.md) One qualified location, outside the five parallels with 17. Words 161 and 318 complete identical three-word phrases. The exact proposed join yields no twelve-word match to the opposite chapter.

- **Inconclusive.** [Does the named seal independently establish the composer of BH09762?](attestations/README.md) Authorship remains open. The unreviewed published record gives no seal. A retrospective account attributes two Qazvín tablets in the son’s name to his father but gives no incipits for them.

- **Inconclusive.** [Can a second copy settle the number of copies and the addressees in X.4 and X.5?](index-table/ends.md) Clear copying instructions with unresolved addresses. A new reader recovered the backward reference and conditional command. The number and both addresses remain uncertain.

- **Inconclusive.** [Do four opening clauses occupy the corners in counterclockwise order?](bell/README.md) The two settings exchange the lower pair. The Sifídvash picture appears to fit the order of subjects. INBA 36 reads in rows and disagrees in the last two positions. Some individual words are uncertain.

- **Inconclusive.** [Does the lower strip of the published facsimile identify a particular succession of praises?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/praise-columns.md) Two readers counted 21 regular starts without a secure transcription. Another edge position is plausible. The alternative 11 and 10 grouping was suggested after the count.

- **Inconclusive.** [Do other copies preserve the 1,172 balance around the gift?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) The wording is recognizable but the arithmetic is unstable. The printed hamza seat gives 1,163 at right. A possible demonstrative variant in INBA 49 gives 1,168 at left.

- **Inconclusive.** [Is the nineteen-position selection stable across copies?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md) Two discrepancies account for seventeen matches in PI. The lower group of figure 10 is absent in PI and 15.1 gives 720. The print supports 480 at 10.6 and 420 at 15.1. The reading of Princeton 3.7 is uncertain.

- **Inconclusive.** [Can the repeated labels and the seven amounts force the same nineteen places?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md) Yes when figure 5 is hidden, ambiguous with all nineteen positions hidden. The seven shares leave four full-grid fits, each yielding exactly the original 19 positions. With the selected cells withheld only four of eight share-compatible fits recover all positions.

- **Inconclusive.** [Can a near miss become exact in two typed copies?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/witnesses.md) العزيز reaches 125 but four works tie. One shared exact distance after strict boundary filters. Applying the word division throughout leaves four eligible destinations. A separate 109 miss stays short.

- **Inconclusive.** [Does the singular reading of dawn hold when earlier and current written forms are restored?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md) The two official editions differ. The older hamza below supports the singular. The current hamza above also permits a plural analysis that changes the syntax. A calligraphic scan leaves the mark unresolved.

- **Inconclusive.** [Which of the nine Days paragraph matches survive a change of edition?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) Only some agreements recur. Using boundaries fixed by text, the PI retained 6,494. AT retained 3,467 and 5,129. The limited editions may be related.

- **Inconclusive.** [Does INBA 8 settle whether a single alif changes 10,449?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) The visible stroke is uncertain. PI BH01010 and the typed INBA text have الملائكة. The library has الملئكة. The original image does not settle the separate alif.

- **Inconclusive.** [Does the 4,718 triple survive a second text?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) The middle sentence varies. PI BH00759 ¶3 has different words before the refrain. Direct comparison after failed automated location gives 4,899. AT and AHM support the library wording.

- **Inconclusive.** [Is the unanimous run of eight longer than expected?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md) It weakens when shared changes move together. All nine versions agree at 28–35 under the main readings. Omitting uncertain responses shortens the longest confirmed run to five.

- **Inconclusive.** [Does this occurrence identify a change in the counting rule?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md) Another edition of the same Báb passage has the long form. BB00078 ¶16 has a short form where a second publication and a printed quotation have the long form. A small handwritten mark is insufficient to choose a digital representation.

- **Inconclusive.** [Does the other eight-band image have the forecast names and wording?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) Guided comparison supports the layout. The letter shapes are compatible with the invocation, names and Q 1.6. A reader who already knows the answer can overread damaged cells.

- **Inconclusive.** [Can image similarity distinguish the two chapter-six rivals?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/an-am.md) Only Tehran passes calibration. Known outer rows could be measured in Tehran. A favorable Konya cross-row result cannot repair failed calibration.

- **Inconclusive.** [Is the proposed sum directly legible in the Ankara square?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/square.md) Only one complete line. All three readers identify 600 in the upper left. The remaining readings disagree on many digits.

- **Inconclusive.** [Does allowing one omission on each side help read the Konya ring?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/centres.md) A different known verse becomes the best candidate. The fifth entry from the Báb’s list, 20:111 without initial wāw, leads alone in all three sets of calls. It was noticed before this broader comparison.

- **Inconclusive.** [Do both cited manuscript locations confirm the Báb’s paired clause?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/opening-copies.md) One does and the other diverges. The target fragment in MKI 4494 is present. One masked reading is complete and the other is less certain. MKI 4515 diverges after a shared opening.

- **Inconclusive.** [Do the headings always precede the same bodies in the other copies?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/opening-copies.md) An invocation can be omitted. Compare BH00232 in INBA 36, the Reference Library and Princeton 23 image 53.

- **Inconclusive.** [Do the copies discriminate الباهي from الباقي in the second invocation?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/opening-copies.md) The published form has support with some readings uncertain. INBA 65A and Princeton 23 favor hāʾ. A masked reading of INBA 38 favors qāf. The other published occurrence has no separate manuscript link here.

- **Inconclusive.** [Do the longer Book of Names headings independently check the seven addresses and both possible square corners?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md) Only one coordinate overlaps the indexed comparisons. All 361 entries reproduce from the summary transcription. The available comparison in the larger text is II.10 أرفع. The manuscript of the summary itself was unavailable.

- **Inconclusive.** [How secure are the two nominal reversed triples in Princeton?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md) Only the first is clear. Two masked AI contexts saw the first reversal, an uncertain interlinear title and a variant in the continuation. Both preferred العظيم at the end of the second example.

- **Inconclusive.** [Do the copies preserve the first word needed for the other six-word mean?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md) The five epithets can survive without the same beginning. BH00778 in INBA 48 has الله. INBA 92 appears to omit it, INBA 49 is less clear and the Library starts with the body.

- **Inconclusive.** [Do the four supplemental year-end cases survive source review?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md) One remains a usable comparison. INBA 33 admits the reading إلّا على. INBA 38 and 45 duplicate earlier wording. Only the latter duplicate matched the return.

- **Inconclusive.** [Does INBA 91 have “the two souls” in the Báb’s two answers?](two-men/README.md) Clear in BB00145 ¶17. In BB00102 ¶10 only as a correction in the margin. The word in the line is faulty. Both blind readers think that the marginal word corrects it. One prefers «النفسين» and the other leaves it open.

- **Inconclusive.** [Does the Book of Names tell the reader to make the Living mirrors of the One?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md) A singular mirror looks more likely than the proposed plural. The two forms on the right of Princeton 30 image 221 differ from the spelling of ranks on the opposite page. A second copy is needed.

- **Inconclusive.** [Does the copy give bāʾ, sīn and mīm where the early petition has gaps?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md) Probable for the beginning only. The image appears to support the early letter names. The doubled lām and hāʾ positions lack secure explicit names.

- **Inconclusive.** [Does the second copy settle the proposed precedence of alif over lām?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md) One word remains uncertain. A separate probable reading of lām concerns the doubling in illā. It cannot resolve the reading in BB00067.

- **Inconclusive.** [Which reading of the third house does Princeton support?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/staff.md) The shorter form is plausible. Three houses are visible. The last word is consistent with نقي but a point is unclear and the doubling is insecure.

- **Inconclusive.** [Do the same two phrases in another work confirm a local reversal?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md) The second work has variants and wide separation. Two readings support both phrases in opposite order but widely separated. Other readings add, drop or change letters.

- **Inconclusive.** [Does another copy supply ṣād, qāf, rāʾ and shīn in order?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/ranks.md) The earlier series does, the photographs do not. INBA 14, 53 and 86 show only ṣād beside the elements. INBA 67 has the four letters shifted by one place.

- **Inconclusive.** [Do the pages support the initiating two associations in the prayers?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/first-and-last/README.md) Printed wording supports both associations with unresolved manuscript details. The *Panj Sha’n* pairs holiness with lastness and self-subsistence with firstness. The sermon uses ends and beginnings in reversed order. Princeton readers differ on details in both texts.

- **Inconclusive.** [Can the full nineteen-word sequence be read across the star?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/beside-the-star/README.md) The prose copies support the order and the star shows only part securely. The comparison puts كل اركانها with the prior description of the gates. The location of اليوم اول remains unresolved. Readers differ on the refuge expression and a boundary word.

- **Inconclusive.** [Does a fifth run begin at figure 16?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-meets-eight/witnesses.md) No such run appears in the typeset table. The Princeton reading remains uncertain in places, including a mark after 572. In the ordinary product model, a shared value must reach at least 2,448 and row 16 reaches only 1,728.

- **Inconclusive.** [Are eight uprights stable in the words preceding the Khalíl Tablet’s eight letters?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/eight-bearers/counts.md) The two published readings give different counts. The longer reading gives seven alifs and one lām. The older print has six alifs and one lām. The filters were set after observing the longer source.

- **Inconclusive.** [Does the National Archives copy corroborate the instruction?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/epistle-context/README.md) Section absent. The continuation on page 172 resumes in paragraph 12. The page omits the instruction.

- **Inconclusive.** [Does the comparison with separate typed volumes expose a longer text within these placements?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/complete-quotations/README.md) No gain of twelve or more words within supported spans. Both body edges and the notice were located for 33 of 106 strict slots.

- **Could not test.** [Does the haykal for the Báb’s uncle specify a calculation and its target?](manuscript-screening.md) The Council could not establish the input, operation and target together. The screen concerns INBA 58, manuscript p. 155, a copied witness. The proposed calculation was never run.

- **Could not test.** [Can whitespace in the Bayanic opening independently establish the verse divisions in chapter I of the Qayyúmu’l-Asmáʾ?](manuscript-screening.md) The Council confirmed one of the three required comparison points. The Bayanic opening and INBA 3 did not yield enough legible matched controls to classify the spaces. The proposed independent count of 42 remains unresolved.

- **Could not test.** [Do the names continue around a separate figure in the predicted order?](letter-points/witnesses.md) No matching image identified. Two incomplete grids give no access to a full column. The nearby stars are catalogued separately.

- **Could not test.** [Does another copy give recitation directions after Q 20.8 and 20.98 in the prayer for Niʿma?](verse-spans/witnesses.md) Two directions outstanding. The Cambridge catalogue gives the opening. It does not give the words at either join.

- **Could not test.** [Do nineteen verse boundaries transfer between two Cambridge illustrations?](index-table/circle.md) The second diagram has a different arrangement. The second object appears to have five bands. The first name pair and the split around the word for throne cannot be securely read in that reproduction.

- **Could not test.** [Does another manuscript give a legible independent complete grid?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) No additional grid in the screened pages. INBA 1, 82, 6007C and supplementary contents checks did not supply a scorable grid. The BnF scan returned 403.

- **Could not test.** [Is the skipped paragraph a list of nineteen numerals?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) The omitted material denotes graphics. The catalogue skip refers to bands three through five. The omitted paragraph does not provide the proposed numerical key.

- **Could not test.** [Do the four checked witnesses of the prescription show the sign list there?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) No comparable list visible at that locus. The images contain the instruction about the letters. None displayed the whole drawn key at the specified point.

- **Could not test.** [Can the small Ankara and Konya reproductions verify the eleven distinctive position checks?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/savuj.md) Stroke detail insufficient. The four specific landmarks and the seven comparisons with unanimous earlier matches could not all be read securely.

- **Could not test.** [Do seven previously read Bábí album examples contain measurable Ankara-like centres?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/centres.md) A repeated motif instead. The plate predictions were retained. None supplied sixteen distinct numerical entries in a square.

- **Could not test.** [Are both other reserve catalogue entries eligible?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md) No independent title trial. BH01935 contains a quotation with no usable pair. The heading for BH11685 names Mírzá Músá as the letter writer.

- **Could not test.** [Can manuscript headings in VIII–XI supply enough independent joins?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/four-amounts/README.md) Too few usable neighbors. The 53 readings were recorded before extraction. Only 15 usable gates remained and the sample minimum was ten joins.

- **Could not test.** [Can an independently transmitted chart check all twelve cells?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-meets-eight/other-copies.md) No suitable new chart was confirmed. Princeton 3 is a known partial witness. A BnF catalogue lead did not supply verifiable pages with the necessary numbered chart.

- **Could not test.** [Can a collection preserve the order of two distinct additional addresses?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/letter-packet/README.md) Too few. No further volume yielded two different qualifying units.

- **Observed.** [The Báb’s circle, Cambridge B.6](geometry/circle/README.md) Matched both counts. 19 sectors, each with one sign group in the third ring.

- **Observed.** [Names in six chambers of the Star Tablet](geometry/manuscript/README.md) Matched counts, unequal sums. 19 designated positions. Mirrored arm pairs have 3 and 3, then 4 and 4 positions. Their name values differ in both pairs.

- **Observed.** [Do the named letters in the nineteen prayer openings survive a manuscript check?](prayer-witness/README.md) All nineteen markers are legible in sequence. The headings include an uncertain numeral, but the markers form the same nineteen-letter invocation.

- **Observed.** [Does the apparently missing ‘ayn petition occur between sīn and fāʾ?](nineteen/friday.md) Both the expected letter and attribute appear. The manuscript and PI paragraph 17 agree. The original calculation took only one marker per paragraph.

- **Observed.** [Do the two copies of BH01570 have the same transition from qāf to wāw?](letter-streams/visits.md) Four whole rhyme sections and part of qāf differ. INBA 73 p. 60 goes directly from صاحب يوم الطلاق to ثم عليك يا رافع العلو. Majlis 210461 pp. 177–178 includes kāf, lām, mīm and nūn.

- **Observed.** [Does BB00057 contain a petition addressing dāl between qāf and the last sīn?](bab-structure/README.md) Both photographed readings include يا حرف الدال. The opening formula places dāl in this gap in the digital text of paragraph 10. The fuller forecast about the following noun failed separately.

- **Observed.** [Does the earlier divine attribute in BB00395 read قدرك before the later قدرتك?](paired-invocations/witnesses.md) Princeton and Collection 3 support both forms. The corresponding adjectives have masculine and feminine endings. The first reading in INBA remains less clear.

- **Observed.** [Do parallel texts supply readings at printed ellipses?](parallel-gaps/README.md) Two short readings supported, one long miss and one unresolved. Images support جان and منك اقدمه. A repeated declaration is absent.

- **Observed.** [Does lām-alif have a separate petition between hā and yā?](second-alphabet/README.md) Present in Miscellaneous B, variable in INBA 6007C. BB00180 shows an earlier lām, a later lā and the corresponding attribute.

- **Observed.** [Do the doctrinal and legal cautions recur across the four copies?](third-letter/README.md) Both occur in all four. The phrase about ascent and descent differs in NLI 32.

- **Observed.** [Does the shift of twenty persist in the Princeton grid?](letter-points/witnesses.md) Nine clear matches and four tentative ones. At 15.7 the predicted 920 accompanies the name. The printed numeral is 930.

- **Observed.** [Where does the Báb compare two names with nine?](last-gate/nine.md) A numbered witness places the passage at XV.12. The prayers and reference to eleven years accompany the pair. The Princeton XIX.18 extract instead ends with the rooms of paradise.

- **Observed.** [Does the one-place displacement identify a lost section boundary?](last-gate/README.md) A gap within paragraph 2339. Both numbers skip one across Princeton images 284–285. Bayanic D 7 shows gate VI.2 with the predicted epithet and D 140–141 shows VI.19.

- **Observed.** [Is BH08663 a single copied address through the closing prayer, despite a sharp change of typing?](parallel-tablets/README.md) One invocation and a collation note. INBA 27 pp. 80–81 give the sequence continuously, with the Qurʾān and the Bayán reading where the royal text speaks of books. The precise spelling after the word for sweetness remains open.

- **Observed.** [Can the seven gaps of the electronic index be restored in two other witnesses?](index-table/readings.md) Three of six lexical predictions and the structural check agreed. Two lexical successes were known quotations. Only one of the remaining four matched.

- **Observed.** [Do the two Arabic sources behind older Bell translations put the maidens before the nightingale?](bell/README.md) Both preserve the predicted order. Reading down columns of INBA 36 produces this order. Reading rows gives the modern order. Neither proves the origin of the edition.

- **Observed.** [Do the headings in the Báb’s letter use all ordered pairs of four expressions?](weekday/README.md) Sixteen combinations in print. The print and Princeton 13 supply the damaged heading. The final six change order across witnesses. The five middle lists do not total the predicted 64.

- **Observed.** [Do two Princeton copies preserve the same nineteen invocations?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/praise-columns.md) Nine plus ten and eleven plus eight use different members. Two further terms in the margin of Princeton 13 give twenty-one. Their placement is uncertain.

- **Observed.** [Do the equalities survive counting written double consonants and checking other editions?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) Four of 19 pairs retained equality somewhere with marked consonants counted twice. The pinned Additional Tablets reproduced three pairs in matching frames. An example at 142 led to two different continuations. The Persian candidate at 91 breaks under marked doubling.

- **Observed.** [Can one position be followed through all nineteen figures?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md) Eleven series of nineteen distinct labels each. The Báb gives eleven Váḥids of names and nineteen figures. In BH00132 Bahá’u’lláh gives the first three names in line 11 and names the final term with the article.

- **Observed.** [Can the relative positions of identical labels reconstruct line changes?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md) Both fitted shifts agree with the earlier numerical study. Hide cell numerals and letter sums. Score each equal-spelling pair once. Every best fit gives −4 in line 5 and +20 from figure 7 in line 7.

- **Observed.** [Does overweighting a three-way match determine the result?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md) Removing all three copies of ترف preserves the two adjustments. Scoring one point per complete label gives 24 of 29, and 23 of 28 without the triple. Both methods leave eight tied starts.

- **Observed.** [Do names that occur once support the changes found using repeated names?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md) Eleven of sixteen recorded numerals and twelve letter sums match. Original products give one matching numeral and no matching letter sum in those positions.

- **Observed.** [Does withholding whole figures change the recovered offsets?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md) The offsets are forced in seventeen of nineteen omissions. Withholding figure 5 retains all eight fits. Omitting 11 or 19 admits competing adjustments.

- **Observed.** [Can anonymous bundles be ordered using ordinary multiplication or earlier shifts?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) Fourteen then seventeen positions fixed in Ocean. Using the published construction, multiplication alone gives 120 best orders in Ocean and 840 in partial PI. The earlier shifts leave two orders in either.

- **Observed.** [Can the figure order and two unknown changes be solved together?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) All best solutions fix seventeen positions. Given only starting steps, slots and anonymous equality links, two orders remain. The changes are +20 on line 7 and −4 on line 5. Only figures 1 and 13 have no cross-links.

- **Observed.** [How many consecutive AQA invocations share the four names?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md) Eight printed invocations, seven identical ten-word lists. Two printings of no. 248 order the first names differently from BH06575. A fifth recognized form enters the ten-word window.

- **Observed.** [Do manuscript collections preserve recurring ordered blocks?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/witnesses.md) Two reference pairs and further shared runs. The two described overlaps supply 197 and 118 same-direction adjacencies. Twelve successive prayers were checked in both 49 and 92.

- **Observed.** [Do differently arranged books retain the same local sequences?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md) Groups as long as twelve works survive. 107 book comparisons with absolute rank correlation below .5 retained 165 forward and 48 reversed adjacencies. Shared ancestry remains possible.

- **Observed.** [Does the four-work interchange occur in actual volumes?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md) A single exchange is visible in INBA 15 and 26. BH06101 and BH10073 frame BH03851 and BH10227. The order of the inner pair differs in the related copies. There is no visible square of these works.

- **Observed.** [Can the full response sequence in INBA 19 predict INBA 32?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md) All 47 agreed. All five departures from alternation recur at 13, 15, 24, 26 and 41. The catalogue relates the volumes.

- **Observed.** [What explains a later Tablet within an inventory record labelled BB?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md) The printed history quotes both. BB00322 ¶9 contains three blocks from BH00354 ¶13. The preceding page context explicitly introduces the borrowed text.

- **Observed.** [Do the three streams of separated letters occupy radial rows?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) The Afnán plate shows three rows of nineteen. The expansions match exactly. The joined versions are in editorial brackets in PI, with no second copy in the diagram.

- **Observed.** [Do three middle triangles and three hooks identify the same four positions in Cambridge?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) The four forecast locations agree. From the outer start, the triangles fall at 12, 13 and 16, the hooks at 19. One of 38 orientations keeps all three triangles.

- **Observed.** [Can masked readers locate the other fifteen signs after separate shuffles?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) One perfect placement and two single exchanges. Three AI readers in the same model family compared shuffled signs. Two saw the folded example in different orders. The third compared the Afnán plate.

- **Observed.** [Can the sign assignments put supplied letters back in order?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) One reader restored all 57 letters. Attach previously transcribed letters after assigning signs and replace four known landmarks. The two single swaps have different effects on repeated letters.

- **Observed.** [Can readers pair fifteen shuffled signs with the medical illustration?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/savuj.md) The order travels outside the comparison drawings. Three AI readers share seven exact matches. All three send 14 to 18. No other rotation or reflection gives more than two correct pairs.

- **Observed.** [Which nineteen-letter Qurʾānic line best fits the Tehran image?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/an-am.md) The beginning of 6:122 leads alone. Two readers received shuffled cells without the chapter clue. Each independently selected this phrase by the score.

- **Observed.** [Can the readings choose the line sum without seeing a verse?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/square.md) One best square and sum on three scores. Among consecutive numbers and sets with one extra step, the matrix wins on entries, suffixes and individual low digits.

- **Observed.** [Can moving the opening verse change the word-by-word comparison?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/opening-copies.md) Nearly every position changes. In BH00746 the two half-lines change sides of the invocation across editions. The opening in INBA 38 leads directly to prose.

- **Observed.** [Does the standalone prayer contain both الأرفع and الأمنع in the manuscript lines?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md) Both copies have the seven titles. Princeton 3 folio 4r changes line after الأرفع. MKI 4511 folio 14r changes line after الأمنع.

- **Observed.** [Does the shorter quotation lack الأمنع in an image of the text?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md) The quoted passage has six. INBA 31 printed page 43 moves directly from الأرفع to الأعزّ. The printed edition and Library have the same title sequence.

- **Observed.** [Does the outside example in AB10854 keep its equality across spelling variants?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md) One written alif changes the verdict. The printed page gives الرحمان and INBA 84 appears to read الرحمن. The change affects both the sum and its target.

- **Observed.** [How closely do the typed verse marks follow the marks in the manuscript?](forty-two-verses/README.md) 339 of 352 places. All 13 differences are typed marks that a second reader also did not find in the ink. Seven are inside the text, three follow the invocation and three close a chapter.

- **Observed.** [Do the lines of the Afnan Library’s typed volumes follow the lines of the manuscripts?](line-acrostics/README.md) Yes, with slips. Both readers confirm 165 of 180 first letters and 169 of 180 last letters. INBA 3 pp. 67, 175, 186, 215; INBA 29 pp. 99, 103, 388, 596; one page each of INBA 49, 53, 67, 69, 82, 86 and 91

- **Observed.** [Does the INBA 3 manuscript depart from the Qur’án at runs where both typed texts of the commentary have the Qur’án’s wording?](restored-runs/README.md) None found: 36 of 36 sampled runs read as the Qur’án by both readers; prediction of 0 or 1 held. 36 of the 1,604 runs of four or more words where INBA 3 as typed and BB00002 both repeat the Qur’án exactly, drawn with seed 20261215, plus three known changed words as unlabelled controls; standard Afnan Library photographs of INBA 3

- **Observed.** [Do blind model readers report a scribe’s changed word inside a familiar Qur’ánic run rather than the remembered wording?](restored-runs/README.md) Yes at 3 of 3: «الحق», «ذكر الله» and «المعلومات», each by both readers and confirmed on the image. Chapter 97 (Qur’án 9:5 and 2:190) and chapter 110 (20:14) of INBA 3, shuffled unlabelled among the 36 sampled runs

- **Observed.** [Does the INBA 3 manuscript depart from the Qur’án at runs where its typed text has the Qur’án’s wording and the second typed text does not?](disputed-runs/README.md) Yes at 6 of 41: the scribe departs from the Qur’án and the typist restored it, each time as the second text has it; 26 as typed, 7 readers differ only by a lone verse mark, 2 not found; prediction of 1 to 6 held. All 42 remaining Qur’ánic runs of four or more words where INBA 3 as typed repeats the Qur’án and BB00002 does not; 41 placed on a page, 1 not placed; standard Afnan Library photographs of INBA 3

- **Observed.** [Do blind model readers given whole pages report known departures inside familiar Qur’ánic runs, and leave known typed wording alone?](disputed-runs/README.md) Yes: 4 of 4 positive controls reported by both readers; no departure at either negative control, one of which one reader did not find. Chapter 56 (Qur’án 2:165), 97 (9:5, 2:190) and 110 (20:14) as positive controls; chapter 84 (4:105) and 107 (5:3) as negative controls; shuffled unlabelled among the 41 places

- **Observed.** [Does the INBA 3 manuscript depart from the Qur’án at the three disputed runs that the earlier reading could not find or place?](disputed-runs/chapter-57/README.md) No: all three as typed, as predicted; total of the parent study 10 departures in 56 resolved places (95% interval 9–30%). Chapter 57 on Qur’án 16:51 and 4:34 (written page 114) and chapter 63 on Qur’án 4:33 (written page 125), pages taken from the typed transcription’s own page headings; standard Afnan Library photographs of INBA 3

- **Observed.** [Do blind model readers given six crops per page report a known omission and leave known typed wording alone?](disputed-runs/chapter-57/README.md) Yes in both rounds: all four readers report the missing «الله» at chapter 56; no counted departure at chapter 84. Chapter 56 (Qur’án 2:165) as positive control and chapter 84 (4:105) as negative control, shuffled unlabelled into each of two rounds

- **Observed.** [Does a copy change the formula counted opposite Áminah?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/aminah/README.md) The article varies. A title can introduce a personal name. Reading the printed formula literally still leaves the wrong difference with either article choice.

- **Observed.** [Can ending patterns flag missing or damaged section labels in the Book of Names?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/collation.md) Partial check in eight difficult cases. Three paragraph starts and one 3 then 4 ordering are corroborated. The transcription repeats 3 in that case. Three other starts miss and a physical gap prevents one check.

- **Observed.** [Does a separate witness retain both orders of the three elements?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md) Princeton supports the two arcs. Earth is treated separately. Water, air and fire reverse order when the Báb describes the other direction.

- **Observed.** [Are the points in the ascent best read as additions to the written number?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md) Two witnesses support the reading by addition. A raised alif goes to ten. The number of added points follows the decimal place, unlike the letter dots.

- **Observed.** [Do both pilgrimage witnesses contain all three links?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md) A likely omission in one copy. INBA 83 includes air. In INBA 73 the chain appears to pass over the air link. The readings cannot be ranked by fit.

- **Observed.** [How many successful BH reversals can be read outside the initial transcription?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md) Fourteen have corroboration. Five remain PI-only here. The later PI release retains the doubled then in a failed case.

- **Observed.** [Does the printed Five Modes have the two expected second-person verbs?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md) Both read as predicted. The reading supports the repeated verb at both ends where PI has a different ending. The original counts are retained.

- **Observed.** [Does the fourth Persian exchange return to دنو?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/names.md) Yes in the comparison witnesses. PI has باطن instead. The choice was strongly constrained by the preceding Persian and the Arabic parallel.

- **Observed.** [Do the two short BH returns give two independent examples?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ladder.md) Both are the address to the Tsar. The conjunction and an article vary. Neither supplies a third name or intervening movement cue.

- **Observed.** [Do near-duplicates give independent evidence for 444?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/life.md) No, and one spelling differs. The aligned records give different values in PI. The comparison printings support the spelling worth 444.

- **Observed.** [Does the newer inventory change the main opportunity count?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/reproduction.md) No new life and death test. The later archive adds BH records, changes one normalized reading and alters three other surfaces.

- **Observed.** [Would another copy include ‘Alí in the fifth place among the repeated names?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens.md) Both longer copies agree. INBA 14 and Princeton 2 supply the word. INBA 40 and its transcription have only six entries in the second group.

- **Observed.** [Is the inventory example independent of the Reference Library version?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dates.md) One text crosses paragraph breaks. BH02033 paragraphs 2–10 align to one published paragraph. Requiring a single paragraph in the inventory misses the relation.

- **Observed.** [Does the three-out-of-four near miss have support in another witness?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/point-corners.md) The manuscript supports the expected word. A corrected name and a spelling difference in the verb are separate issues. The transmitted string still differs.

- **Observed.** [Do the two counts of square line come from the same chapters?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/veil.md) One location differs on each side. Both transcriptions contain the phrase three times. Chapters 26 and 90 coincide. The remaining places are 79 and 88.

- **Observed.** [Do all archived tables reproduce from the specified inputs?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/reproduction.md) No changed outputs. The build reruns the calculations in an isolated directory. Compressed tables are compared after decompression.

- **Observed.** [Do the twenty focal texts and the dated comparisons survive the release change?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) The focal text bytes and dates agree. Two of 4,748 referenced IDs change paragraph boundaries. BH00124 and BH00271 retain the same normalized sequences.

- **Observed.** [Can all fifteen stages be run again without using earlier output tables?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/reproduction.md) All outputs match byte for byte. Input manifests remain separate. The driver checks missing and extra files as well as contents.

- **Observed.** [Do both readings of BH08352 keep the same five address heads?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/five.md) The heads survive, the middle complement varies. The inventory reads أهل التبيان where the Reference Library reads أهل البيان.

- **Observed.** [Can a change of exactly 400 occur just from switching a textual witness?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/five.md) Yes, usually by one written tāʾ. Matching flanks are evidence for alignment. They cannot decide which spelling is original.

- **Observed.** [Can the original numerical and subject experiments be rebuilt from the recorded sources?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/reproduction.md) All parent files match. Three isolated replays agree byte for byte, including the calibration splits and scoring steps.

- **Observed.** [Can the subsequent realm, gate and request tests be replayed in order?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/reproduction.md) All additional files match. The follow-up checks earlier output before further reuse. The separate standard-library audit checks arithmetic and principal scores.

- **Observed.** [Can another witness account for any of the six other failures?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/README.md) One plausible variant. A printed edition gives يكفى where the test has تكفي. At another location إن introduces a condition. All six errors remain.

- **Observed.** [Were any strict readings printed as context elsewhere in the project?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/paired.md) One success repeated verbatim. An older study quoted eleven words around one successful position. Removing all exact local matches still leaves both signs.

- **Observed.** [Can the two additional sets of recorded answers be reproduced from their input files?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/reproduction.md) Both sets agree byte for byte. The supplementary audits check the recorded counts, locations, letter differences and ordinary comparison scores.

- **Observed.** [Do two copies support the paired change of address in the Book of Names?](https://github.com/empyrien/wordofgod/blob/980058bb1ef8a0bdbc920f171dc09396109f3912/research/when-four-hundred/requests/replication/README.md) Paris supports both forms. BnF Arabe 5806 has خلقت … بقدرتك and خلق … بقدرته. The end of Princeton MS 30, image 70 admits conflicting readings. Both copies have لم in ¶601. Paris also has خلق after وأمسكت in ¶552.

- **Observed.** [Do two new readers see the same nineteen groups in the third prayer?](https://github.com/empyrien/wordofgod/blob/8b57691a60ba1b95778d1e38ce27ac309f321825/research/paired-petitions/manuscript.md) Nineteen groups, three disputed initials. Both readers found the paired groups. They differ on at least one initial in groups 4, 5 and 10. A comparison to the previous spread supports keeping حقك provisionally at group 10.

- **Observed.** [Do the chosen words in the banner comparison survive a second reading of the page?](https://github.com/empyrien/wordofgod/blob/ccb5a37e59f2e1a4a4b1fa4b8590962575f86d31/research/refrain-endings/witnesses.md) The choice changes with the witness. Two readers of the same Princeton page recorded additional words at two points. The longer stream changes. No distinct version from the page obtained acceptance from both of its readers.

- **Observed.** [Are the two extra letters worth 400 visible in the Book of Names?](https://github.com/empyrien/wordofgod/blob/10caf9b48c95d56fd5f79bb89c8662249bf6d2e8/research/four-realms/witnesses.md) The page images favor the shorter spelling. In two later spans الياقتوت has an extra tāʾ in the digital text. Two readers see qāf followed directly by wāw in Princeton MS 30. A separately photographed copy supports one site.

- **Observed.** [Does the Báb explicitly explain ruby as certitude in the photographed text?](https://github.com/empyrien/wordofgod/blob/e3399d982c9e68d6d0d71cc4aaf724bd17aa77a6/research/ruby-and-certainty/witnesses.md) Two clear copies support the reading. The Princeton and Bayanic pages place the human being before the ruby and its explanation. The prayer that names Nāsūt belongs to an earlier part of the gate.

- **Observed.** [Does the photographed page confirm the Báb’s join of two resurrection verses?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/every-mountain/README.md) Both continuations are present in one sentence. BB00506 ¶55 runs from the continuation of Qur’an 70:43 into the locust comparison of 54:7–8. The repeated ‘as if’ is the hinge visible in Berlin 3655.

- **Observed.** [What operation does the historical miniature diagram illustrate?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/forty-eight/README.md) Each row rotates the last written letter to first place. The third row distinguishes the rotation from repeated reversal. The poem-based width and the bottom annotations are described in the reply. The source questions the proposed supplementation of the second poem.

- **Observed.** [Can demonstrative and count cues locate displays absent from the digital text?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/third-word/gaps.md) One restored number, one figure and one printed asterisk. The twelve preceding tokens were checked for a count or shape term and the demonstrative for a following conjunction-like word or numeral. The original manuscript behind the asterisk was unavailable.

- **Observed.** [What follows the title and questioner in two witnesses to BB00076 ¶31?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/answerer/README.md) The longer copy gives a clearer reading through names. H-Net facsimile has اسمه اسم between God and the Answerer. INBA 98 lacks both words and allows two grammatical readings.

- **Observed.** [Does the earlier explanation give the ordinary Imám succession?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-signs/README.md) Twelve Imáms in the customary order. BB00105 ¶13 preserves the figure in four copies. Siyyid Káẓim’s SK062 names the Imáms through the seven signs, with the opening point and the overbar treated separately.

- **Observed.** [Is the thirteenth invocation شكور in the Princeton witness?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/thirty-names/README.md) The masked manuscript transcription agrees. BB00038 ¶77 gives مشكور in the inventory. Princeton fol. 198v line 11 has شكور. Slot 28 and the marginal placement at slot 30 remain less certain.

- **Observed.** [Do the Báb’s two copies support the reversed three-term sequence?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/land-and-lord/fatimih.md) Both record the same four written forms. On the nominal reading, the last three have the reversed order and compatible senses. A verbal reading changes one sense. The predicted fourth term differs in the two passages. The inventory’s digit 183 is a page number.

- **Observed.** [Does the line of sixes end in 72 or 73?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/nine-subtotals/witnesses.md) Three manuscript locations give 72. The inventory gives 73. Twelve sixes and the letters of بساط each give 72.

- **Observed.** [Where are the four alternative words on the Princeton table?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/nine-subtotals/headings.md) Four extra labels sit over columns 6–9. Three plausible labels recur inside the other grid. The seventh heading and one reading over column 9 remain disputed.

- **Observed.** [Do the margin, line below the table and back of the star leaf read continuously?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/a-line-across-the-page/README.md) A continuous Princeton copy confirms the proposed join. Princeton 3 goes from the right margin to below the grid and resumes on the star leaf’s back with one overlapping word. Princeton 2 places the wording in one sequence, with one occurrence of the boundary word.

- **Observed.** [Does the bracketed prayer gap contain precisely يبق in the prose copies?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/beside-the-star/README.md) Two Princeton prose locations support the one-word repair. Separate masked AI readings return the same word from each prose image. The star remains disputed between يبق and يكن. The published version follows Princeton 2.

- **Observed.** [Do the handwritten copies preserve both runs of seven?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-gates/README.md) Three locations support the two grammatical runs. The first series has seven endings in ذنب. The second uses seven repeated nouns with His. Count after the cancelled repetition in Princeton 3 f. 52v and allow detached negation and hamza seating.

- **Observed.** [Do the three al-Kawthar copies support fish or sound?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/triangle-and-fish/manuscripts.md) The copies support fish. All three support للحوت in context. The passage actually says there is no mention of the fish.

- **Observed.** [Does the first station read Will?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-paradises/witnesses.md) The handwriting and the edition support Will. The first spring and related correspondences place Will first, followed by the written sequence to Book.

- **Observed.** [Does the image at 10.3 give قيدور and 320?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-meets-eight/witnesses.md) Both witnesses checked support the predicted cell. The printed page and Princeton 2 agree. An unprimed AI reader also read all three handwritten 320s. Both Princeton copies appear to give alternative words at 3.3 and 4.5, whose values would break the first two runs.

- **Observed.** [Do the two disputed names in the Báb’s repetition chain read bāʾ?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/from-alif-to-ha/pages.md) Four handwritten copies support bāʾ in both places. The two points below the letter support one repeated pivot. The numeric chain is alif, bāʾ, dāl and ḥāʾ. A subsequent letter has independent spelling uncertainty.

- **Observed.** [Do photographs give the predicted first letters at 12, 17 and 18?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/nineteen-positions/pages.md) Both Princeton copies agree at all three first letters. The letters expected were bāʾ, zāʾ and ḥāʾ. Whole pairs score 3/3 in Princeton 2 and 0/3 under strict pointing in Princeton 3. INBA 64’s image skips 18, while the typesetting includes it.

- **Observed.** [Do the witnesses support the outer edges of the seven-letter clause?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/before-and-after-seven/README.md) The outer edges support a 7 + 2 + 14 count with the conjunction joined. Handwritten INBA 3 supports the exterior divisions of the two typed editions. Writing continues across the proposed inner split. The last word is uncertain in Princeton and Bayanic, with either reading occupying one token.

- **Observed.** [Which words does the Tayyibi treatise assign to the signs?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/reading-the-signs/README.md) It explicitly gives a five-word declaration. The opening seal supplies the final hā in الله, and the text groups the signs into five words. It also compares the signs with the four-word testimony. Some internal assignments remain implicit.

- **Observed.** [Does Princeton 14 give the intervening name and forty examples?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/alifs-in-eight/README.md) Princeton supplies the name at position 19. The manuscript spells it الانية. Count the initial example and each new label introduced by ثم.

- **Observed.** [Where does the Tablet for the friends of Sháhrúd end?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/manuscript-units/README.md) Both ends found. Both collections preserve the continuation after the blessing and stop at the predicted praise.

- **Observed.** [Do report markers locate other separately headed passages?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/manuscript-units/README.md) Nine more. Nine distinct passages in six reports survived inspection. An invocation also exposed an incorrect endpoint.

- **Observed.** [Does the same test transfer to nineteen more volumes?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/manuscript-extension/README.md) Four more. Four additional texts already had catalogue entries. No shifted placement passed the screen.

- **Observed.** [Can a repeated prayer ending reproduce a shorter version exactly?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/long-additions/README.md) Yes. The same two titles occur twice in INBA 42. The additional petition asks for the good of every world.

- **Observed.** [Does the letter to Amín have a second dated closing?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/long-additions/amin.md) Located. The later date was where predicted. Distinct index entries received only partial support.

- **Observed.** [Can the realms and headings locate the later passage in two further images?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/return-of-titles/asr.md) Position supported. The later passage precedes Násút after the fourth reference, followed later by heading 69.

- **Observed.** [Does the shorter handwriting give notices without the full addresses?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/letter-packet/README.md) Yes. Eight addressed units in the longer presentation account for 2,213 tokens. Shorter pages contain notices instead.

- **Observed.** [Can instructions about the page establish a reading order?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/page-directions/literal.md) Only locally. Readers agreed on five sequences involving specific activities or objects.

- **Observed.** [How far does one justice-first copy predict the interior of another?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/hidden-words.md) Two adjacent pairs change places. INBA 36 and Princeton 22 contain the same 68 Arabic bodies. Saying 1 stands eighteenth. All three absent sayings have plural addresses.

- **Observed.** [Do the same two volumes preserve the same neighbors in both languages?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/persian.md) Far more agree in Persian. In both languages keep bodies present exactly once in INBA 36 and Columbia. The Persian introduction to the first line travels with what follows.

- **Observed.** [Do the same named recipients follow each other across copies?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/packet.md) Two copies agree, a third rearranges them. INBA 19 and 32 agree including one name absent in typed 32. Among the nineteen shared with 41 only two directed joins survive across all three. Neither requires continuation.

- **Observed.** [Is the 233-token interval in a Tablet of counsels a continuous addition?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/counsel.md) Earlier clauses return in another sequence. Inversions within individual pages rule out moving entire leaves as the only explanation.

- **Observed.** [Do the two entries under BH07906 differ by a whole passage?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/twins.md) A paragraph in the second address. The paragraph about the stranger and the distant one lies between shared phrases. Both forms occur on the photographed spread.

- **Observed.** [How often does an automatic gap correspond to a shorter body on the page?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/refrains.md) Six of twenty-two. Three more are shorter transcriptions. A missing marker alone is insufficient.

- **Observed.** [Why does a speech to Moses break off at a dervish address?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/dervish.md) The marginal passage belongs elsewhere. The page links the address to the first dervish section. A translation gives the same set of 25 units in another order.

- **Observed.** [How many flagged passages can we locate in the scanned witnesses?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/physical.md) 103 comparisons have a finding. The ledger gives page locations and separate categories. One missing stretch in 14 can be read in 53. The count includes one outside-author control.

- **Observed.** [Where does the line about light in the days of the Spirit belong?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/margin.md) Between two mentions of this light. Three other copies place this phrase in the main text of the Commentary on the Disconnected Letters. Four neighboring notes offer variant words.

- **Observed.** [Which page continues the Tablet of Job in INBA 36?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/turns.md) The catchword identifies an earlier scan. The word at the foot of p. 177 recurs at the head of p. 178. INBA 73 confirms the join.

- **Observed.** [Does a first mention precede the repetition at the twenty-fourth letter?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/short-copies.md) Two readings found. Three grants are present in four reproductions. INBA 69 passes directly from the first to the repetition.

- **Observed.** [Does the Arabic opening survive counting a word split over two lines as one?](https://github.com/empyrien/wordofgod/blob/3028f13acf32f8de263195ae6c7bf358677ca7cf/research/open-passages/README.md#one-word-across-a-line-break) Both readers doubted the transition at word fifteen. INBA 29 p.155 and its related typesetting explain a space inside ساجدون. Changing only that space shifts the selected words.

- **Observed.** [Does the longer Book of Names praise repair the reading every nineteen words?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/witnesses.md#the-book-of-names-ix1) A second version removes a doubled conjunction and loses a negation. Two further copies have seven extra words before the opening and two within it. A longer difference begins after the tested selection.

## Abjad totals, divisibility and periodicity

**When to revisit.** Specify the modulus or period and normalization from a source independent of the observed peak. Fix passage boundaries, repeated formulas and corrections for the full search.

- **Exact prediction missed.** [Do both Long Healing Prayer counts hold across copies and word divisions?](nineteen/healing-editions.md) Both counts change. The 744 and 775 totals fail for the 40-response printed version and when the Reference Library conjunctions are attached.

- **Exact prediction missed.** [Can a lower analogue of ظهور at 121 enfold هو?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md) None of 53 scorable four-letter types at 121 has that centre. All four-letter primary inventory types totalling 121, tested for literal هو in the middle.

- **Exact prediction missed.** [Are all nineteen pairs and sums also distinct in the eight-band design?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) Three positions have the same pair. The unshifted sixth and seventh bands of BB00381 ¶¶8–9, adding the same positions.

- **Exact prediction missed.** [Does Princeton 41 have all three of the openings that are multiples of 171?](letter-openings/README.md) Two of three. Chapters 16, 17, 21, 27, 65 and 105 in Princeton 41, read in the library’s photographs.

- **Exact prediction missed.** [Without the vocabulary test, does the letter give another exact next word?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) No exact hits. First available occurrence per remaining BH work, separate conjunction and unfiltered proposed word.

- **Exact prediction missed.** [Does inserting tāʾ in another word predict a word after the sun?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) No new base succeeded. Bare shams, first eligible occurrence per BH work, attested answer outside the work and at least four base letters.

- **Exact prediction missed.** [Do the two lights transfer the same pair of rising verbs?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/lights.md) No complete pair. Fixed two verbs at the two qualifying lights.

- **Exact prediction missed.** [Does the same refrain produce the paired letter change elsewhere?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/witness.md) No further instance in either panel. Short coordinated shape at the specified distance from this refrain.

- **Exact prediction missed.** [Do the reversed realms in BH04242 give the two opposite nouns?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/README.md) Both exact forecasts missed. The exact two-word offset in the three families of realm and record names.

- **Exact prediction missed.** [Does reversing whose path is named recover both sacrificial verbs?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/mirror.md) The direction fits, the whole word does not. Both words in the specified path and كما frame, no stripping pronouns.

- **Exact prediction missed.** [Did any signed gain or loss work in the least exposed transfer group?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/bounty.md) All eleven missed, including both horizon cases. Strict prior work, paragraph, target, exposure and Library screens for the two-word transfer.

- **Exact prediction missed.** [Does keeping alif while adding or removing tāʾ transfer at the broader distances?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/reckon.md) The literal four hundred failed. Fixed connectors and positions in the broad alif comparison.

- **Exact prediction missed.** [Without the amount, do joined cues recover the opening forms on the strict screen?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/specificity/README.md) Every forecast missed. Only these predictions from the specified joined cues and donor scheme.

- **Exact prediction missed.** [Does a distinct exchange of image words reproduce the fit?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/measure-of-rising/exchanges.md) No further group with that construction matches. None of the seven additional distinct-work head-only exchange groups matches the stipulated place difference to the first prefixed attribute.

- **Exact prediction missed.** [Does the square recur after either complete cue?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/maryam/later-sums.csv) Zero five-word recurrences. The prescribed five-word calculation failed at all 81 occurrences under the recorded spelling rules.

- **Exact prediction missed.** [Does the suffix calculation connect any other eligible openings?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/masud/counts.md) No second pair and no reverse match. Removing opening-specified endings in the next verse produced zero matches to a different same-length opening on the 24 eligible comparison chapters and missed the reverse 42-to-19 test.

- **Exact prediction missed.** [Does 278 recur in the five- or nineteen-word window after either cue in the Báb?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/masud/counts.md) No predicted fit in the Báb’s cue windows. The specified suffix deletion and 278 pairing failed at all 15 Báb cue occurrences in both the five- and nineteen-word windows.

- **Exact prediction missed.** [Does another paragraph opening reproduce inner ḥāʾ–mīm and the total 2,304?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/forty-eight/counts.md) No eligible non-Qur’anic opening meets both conditions. In the pinned BB and BH paragraph openings with six valued words and a four-letter third word containing حم at positions 2–3, no opening sums to the specified 2,304.

- **Exact prediction missed.** [Do the exact shape phrases predict the first seven-letter word’s value?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/before-and-after-seven/counts.md) The motivating first word is neither triangular nor square. Within 48 tokens of the exact triplication phrase in BB00002 ¶2188, the first seven-letter word counted once per written letter was predicted to be triangular. الشيطان at 401 contradicts that prediction.

- **Exact prediction missed.** [Do the six images support uninterrupted abjad through the four elements?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/ladder.md) The two branches turn at fire. The proposed assignment ṣád, qáf, ráʾ and shín to fire, air, water and earth in these six images of BB00029 ¶69.

- **No reliable support.** [Aqdas paragraph sums divisible by 9 or 19](aqdas/results.json) No excess detected. 18 of 190 paragraphs were multiples of 9 and 11 were multiples of 19. Shifted boundaries averaged 21.07 and 9.97. No. Both Holm-adjusted p-values were .824. The numbered paragraph divisions are editorial.

- **No reliable support.** [The alternate hamza rule in another work](aqdas/transfer_results.json) Did not replicate. Omitting standalone hamza gave 17 of 190 multiples of 19 in the Aqdas. The first 101 Súriy-i-Haykal paragraphs gave 7 against 5.37 expected. No on follow-up. Exploratory Aqdas p = .024 before adjustment. The fixed follow-up rule gave p = .288.

- **No reliable support.** [Uneven remainders modulo 70 in the Book of Names](audit/audit.md) Sensitive to headings. The initial signal weakened when trailing section-mode headings were removed. Alternative letter weights also changed it. No after removing headings. Initial nominal p < .001 after a broad search. The cleaned test gave p = .0532.

- **No reliable support.** [Section totals in the Qayyúmu’l-Asmáʾ](audit/audit.md) Did not survive filtering. After excluding very short segments and those containing بسم, none of 71 moduli passed the original screen. No after filtering. Zero passed the notebook’s 10% false-discovery threshold, also after deduplicating.

- **No reliable support.** [Do the saved passage series show lag-9, lag-19 or spectral periodicity?](handoff-review.md) No tested period cleared the nominal .05 threshold. The comparison covered three saved passage series in notebook cell 13. No nominally significant permutation result. The smallest unadjusted p across the reported lag and spectral comparisons was .0619.

- **No reliable support.** [Do different words with the same abjad totals as the preceding images predict the sequence?](imagery/README.md) 7 of 897 slots against 6.08 expected under displaced clues. The constrained method supplied 407 guesses. Empty slots count as misses. Exact copies of the image term after article removal were excluded. Within-author clue displacement, 9,999 permutations. Follow-up p = .4046. No full set recovered.

- **No reliable support.** [Can prayer bodies identify their letters after removing the opening?](nineteen/other.md) Neither primary measure met the .025 threshold. Five of thirteen repeated-label prayers had a nearest neighbor with their own label. Local label permutation. Joint similarity p = .04730 and own-letter share p = .64518.

- **No reliable support.** [Do more context-matched alternatives preserve value than under shuffled letter weights?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/alternatives.md) 30 of 17,403 BB and 5 of 1,337 BH after removing the known change. Each remaining letter difference votes once. The Báb and Bahá’u’lláh share two of those changes. Adjusted upper tails .1809 and .0762. 9,999 draws per control. Use the larger full or decade-blocked tail and Holm over BB and BH. Neither passes .05.

- **No reliable support.** [Does the adjusted value of the next two words agree with another named letter?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/added-words.md) One of 3,470 sites, the motivating example. The raw value supplied no exact site. More flexible placement finds other values. Within-stream upper tail .56073. Within-book label reassignment leaves the motivating example invariant.

- **No reliable support.** [Do running abjad multiples of 19 select branching words unusually often in Bahá’u’lláh’s Writings?](https://github.com/empyrien/wordofgod/blob/5ac20c1548fe29a888205ddca56b1f2f401d835e/research/order-clues/crossing.md) 30,633 joint positions against a reference of 30,472.58. The two rules independently marked the ends of running sums and words after a predecessor with several successors. Each numbered paragraph began a new sum. Upper-tail p = .397. 396 of 999 letter permutations equalled or exceeded the excess over the within-paragraph reference. All 64,238 eligible paragraphs were included.

- **No reliable support.** [Does counting the high hamza restore agreement or continuation in omitted Persian material?](https://github.com/empyrien/wordofgod/blob/5ac20c1548fe29a888205ddca56b1f2f401d835e/research/order-clues/crossing.md) 11,001 overlaps against 10,994.49 expected and no shared six-word span in 22 readings. The 11,483 recovered paragraphs were tested separately. Three ranked readings and 19 additional cases failed. Five of six ordinary openings passed. Upper-tail p = .534. 533 of 999 shuffled alphabets matched or exceeded the excess for the standard values extended by U+0674 counted as one.

- **No reliable support.** [Is an exact balance on either side of a changing word unusual across the full search?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) One of 86,816 positions in Bahá’u’lláh’s two sets. BH00154 word 1,125 lies between sums of 1,172. Three BB positions and one AB position also balance exactly at other totals. Search-wide p = .258. 257 of 999 shuffled keys gave at least one exact balance. Requiring unequal word counts gave .238.

- **No reliable support.** [Does a fixed neighbor on either side predict doubled values across works?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) Three forward works in Bahá’u’lláh against 3.39 expected. 9,916 BH comparisons in 1,990 works. The Báb had 25 positive works among 382 and ‘Abdu’l-Bahá had two among 351. Upper tails .408, .011 and .158. The Báb comparison gives .066 after adjustment for six author and frame combinations.

- **No reliable support.** [Do doubled pairs persist in excess when actual vocabulary and letter values are kept?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) The Báb had 115 distinct doubling pairs against 129.16 expected. Bahá’u’lláh had three against 9.16 and ‘Abdu’l-Bahá seven against 6.44. No trial had as few as three in the BH set, a lower tail noticed afterwards. No support in the planned upper tail. 1,999 within-work relabelings matched length and partner-count bands. Forward coverage for the Báb gave .2435.

- **No reliable support.** [Does the factor of 17 persist in new pairs when both neighbors move out one word?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) No qualifying pair in 2,744 new comparisons of distinct words. The one new doubling was 66 and 132. It occurs in both BH00006 and BH00545. Upper tail 1, low coverage. 8,186 of 9,999 restricted keys also gave zero qualifying pairs. Two in different works were required.

- **No reliable support.** [Does the factor transfer with immediate neighbors held fixed in additional editions?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) Zero doublings in 543 additional distinct pairs. 876 Reference Library texts and 244 related inventory records. The Library recovers the known titles at BH00722 positions 357 and 535. Upper tail 1, low coverage. 9,591 of 9,999 restricted keys also scored zero. Both prior BH pair sets were excluded.

- **No reliable support.** [Is equality in matched title positions more frequent than expected under both controls?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) Only the reassigned-title test passed. 19 against 15.22 expected from shuffled letter values and 12.79 from titles reassigned by length and frequency. Upper tails .134 and .020. 9,999 trials per null. Omitting the known pair gave .2033 and .045. Six pairs occurred within both halves. Both controls were required.

- **No reliable support.** [Does the frame in X except Y signal a change from middle to large?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md) No matches across 196 different BH pairs. The only match in 323 BB pairs was the model example. Keeping articles gives zero in both samples. Exploratory, no significance claim. 9,999 right-side permutations within length. One-sided ranks .3671 in BB and 1 in BH against .025.

- **No reliable support.** [Do whole sentences in different works add to the same value unusually often?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) The second panel had fewer matches than expected. Of 1,703 eligible sentences, 43 repeated a histogram. In 55 works this left 1,140 and 520 sentences. No replicated effect after Holm correction across six tests per panel. 56 of 627,094 pairs against 40.50 expected, raw p .0453. In B, 2 of 103,144 against 3.93, p .8939. 9,999 matched alphabets.

- **No reliable support.** [Does the next sentence retain the same total in two works?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) No two consecutive agreements. No exact pair continued in either direction. Such a continuation is also rare for the comparison alphabets. No replicated effect after Holm correction across six tests per panel. 0 in 532,910 and 0 in 85,330 opportunities. Null means .005 and zero.

- **No reliable support.** [Can a fixed difference between sentence totals persist?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) None of 69 equal steps extended. Matching the change from one sentence to the next permits two passages to be offset by a constant. Neither spelling check supplied a third sentence at the same displacement. No replicated effect after Holm correction across six tests per panel. 59 versus 45.05 and 10 versus 5.43, p .0733 and .0622. Doubling shadda gave .0052 and .0665. Counting seated hamza separately gave .2271 and .7586.

- **No reliable support.** [Do sentences from three works converge on one total?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) One triple at 4,718. Days 16.17.2, 26.3.1 and 35.2.3 have 15, 17 and 12 words. No further agreement. No replicated effect after Holm correction across six tests per panel. A had 221,805,980 triples of candidates and 1.21 expected hits, p .6665. B had zero hits, p 1.

- **No reliable support.** [Does a common change or exact equality continue in the paragraph tests?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) No extended alignment. Preserve source gaps. Look for a second equality or a third position at the same offset in either direction. No replicated sequence. No continuation across four panels. The stricter comparison held all hundreds fixed.

- **No reliable support.** [Do neighboring works in source volumes have equal paragraph totals?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md) A small raw excess fell short after adjustment. Excluding earlier families left 10,359 adjacent pairs and 369,606 paragraph comparisons. No equality continued. Four planned checks. 16 against a mean 8.69 in 9,999 matched draws, p .0248, adjusted .0992. Local estimate 12.94.

- **No reliable support.** [Are exact matches more frequent next door than two to five works away?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md) No reliable proximity advantage. Compare neighbors with 833,939 paragraph pairs two to five positions apart. Holm correction over four comparisons. 16 against 33 matches in the respective samples. Both raw and local rate comparisons have adjusted p .6366.

- **No reliable support.** [Do the fixed pairs of verse bodies balance?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md) None had equal totals. Take disjoint pairs of successive responses from the start. Compare the bodies and then add the responses. The sums of the pairs were distinct. Descriptive checks on specified words and copies. 0 of 23 on either convention, one body left over.

- **No reliable support.** [Do changes inside a quotation keep the same value?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md) No exact equality for distinct letter counts. A comparison between the two gaps requires different letter histograms. The result also holds after separate diagnostic spelling normalizations. No excess. Low expected count. 0 of 182 gaps and 0 of 168 distinct comparisons. Matched mean .53 in 9,999 draws.

- **No reliable support.** [Do the same signs keep their numerical sums across designs?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) Zero in the expected places. No agreement even modulo 19. The multisets also differ. At the specified positions no second-band name treatment or rim total supplies the proposed number. Descriptive comparison on an existing example. 0 of 19 for both the sum and residue. No rim orientation produced a full solution.

- **No reliable support.** [Does a third band restore distinct sums?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) Nineteen triples have only seventeen sums. Between rows 6 and 8 there are 17 sums and between 7 and 8 there are 18. The full triples collide at 6 and 7, then 12 and 16. Descriptive comparison on an existing example. 632 of 1,444 rigid comparisons and 4,741 of 12,154 substitute expressions achieve 19 different totals.

- **No reliable support.** [Do the Báb’s purpose clauses also supply their answers by sum?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) No direct equality. The third purpose لطلب الهداية gives 127. Alternate manuscript readings are reported separately. Descriptive comparison on an existing example. 0 of 20 purposes. No explicit 1,073 in the digit and spelled forms searched across BB, BH and AB.

- **No reliable support.** [Do other calendar positions or letter values identify a position in the remaining two long runs?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md) Neither test matched. Use all nineteen calendar entries and all unarticled word values in their actual positions. Counts concern consecutive forms and marked boundaries. A few formulas cannot establish usage by author. Zero of 38 positions on each measure.

- **No reliable support.** [Does a penultimate word at the mean recur more than expected outside length six?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) No excess under either matched alternative. Count each set of words and penultimate spelling once. Compare grouped changes of the numerical alphabet and changes within each word set. Holm .5042 for the two specified tests, without correction for discovery. Four of 8,090 against 3.4 expected. Upper tail .4383. Within-set comparison .768. Remaining six-word readings zero of 246.

- **No reliable support.** [Do the opening line or the first 20 words of a dated text add up to the year in which it was written?](year-words/README.md) No. 3 opening lines and 234 runs, against 1.2 and 216.1 by chance. 4,262 texts dated to the month without “?” or “ca.” (4,160 by Bahá’u’lláh, 102 by the Báb); typed texts; ة = 5, hamza 0, figures not counted No. p = .10 and .07, adjusted .60 and .51; neither count is largest at the true year. Different pairs of phrase and month whose sum is the year. Chance: months dealt again among the years of the same block of about four years, 9,999 times; second control: years moved by −10 to +10. Holm over seven tests

- **No reliable support.** [Do the last 20 words, later short lines, or the words after «سنة», «تاريخ», «عام» or «سال» add up to the year of the text?](year-words/README.md) No. 213 runs, 1 short line and 11 phrases after a date word, against 219.9, 2.2 and 7.3. 4,262 texts dated to the month without “?” or “ca.” (4,160 by Bahá’u’lláh, 102 by the Báb); typed texts; ة = 5, hamza 0, figures not counted No. p = .72, .90 and .10, adjusted 1, 1 and .60. Different pairs of phrase and month whose sum is the year. Chance: months dealt again among the years of the same block of about four years, 9,999 times; second control: years moved by −10 to +10. Holm over seven tests

- **No reliable support.** [Does a single word of the opening line or the last 20 words have the value of the year less 1200, as حين is 68 for 1268?](year-words/README.md) No. 162 hits against 155.1 by chance. 4,262 texts dated to the month without “?” or “ca.” (4,160 by Bahá’u’lláh, 102 by the Báb); typed texts; ة = 5, hamza 0, figures not counted No. p = .24, adjusted .73. Different pairs of phrase and month whose sum is the year. Chance: months dealt again among the years of the same block of about four years, 9,999 times; second control: years moved by −10 to +10. Holm over seven tests

- **No reliable support.** [Are 1260, 1269 and 1280 more often the sum of an opening line or short line than numbers near them?](year-words/README.md) No. 14 phrases, 0, 12 and 2, against 10.8 for triples within 30 of them. All texts of both authors in the Partial Inventory collection, dated or not No. p = .18, adjusted .71. Distinct opening lines and short lines of all texts, 9,312; 9,999 triples with each year replaced by a number within 30 of it

- **No reliable support.** [Do other fourfold repetitions give ten times a paired title?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/mirrors.md) Only the starting case. Four bare spellings of Quddús give 680, ten times the value of the First with its article. The result is spelling sensitive. Descriptive comparison. 13 BB and 2 BH exact fourfold runs. No second case.

- **No reliable support.** [Is the sum alone enough to determine a new word or continuation?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/crown.md) Order remains ambiguous. A parallel letter chain is compatible with a name related to guidance. No independent spelling or continuation is fixed. Descriptive comparison. No additional continuous passage identified.

- **No reliable support.** [Do the other citations of year nine supply an instruction to choose six?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/fifteen.md) The instruction is absent. The Kitáb-i-Badí‘ and Tablet to Siráj mention the year without the extra step. The Persian Bayán lacks the fuller forecast. Descriptive comparison. Two quoted references without the relevant operation.

- **No reliable support.** [Does the equal value of glory and dust identify a turn between them?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dust.md) The one close pair is in the opposite order. The two spellings exchange their opening letters. The close occurrence runs from dust to a salutation in a new paragraph. Descriptive comparison. Both give 9 or 14. One pair within forty positions, separated by 27.

- **No reliable support.** [Are two numerical matches exceptional across the full countable set?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) No excess under the wider comparison. Across all templates, random reassignment within ranks produces 1.119 matches on average. Selected-template diagnostic, without a project-wide correction.. 30,599 of 99,999 draws give at least two. Plus-one tail 0.306.

- **No reliable support.** [Does removing tāʾ before the sun work across different word families?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) One familiar oath. BH08912 gives تالله followed later by الله. Two different successful bases were required. Descriptive comparison. 1/227 eligible works, one base.

- **No reliable support.** [If the stem is given, do the person markers choose a final tāʾ?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/address.md) The bare form did better. Irregular verbs can change other letters as well. Descriptive comparison. 2,143/2,986 against 2,297. In the additions 8/11 against 9.

- **No reliable support.** [Do two opposite markers give a directed change for the same stem?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/address.md) Most words stay put. Six correctly predicted gains and four losses. Five of these ten successes are forms of hearing. Descriptive comparison. 10/55 against 39 exact bare pairs. In 43 the spelling repeats.

- **No reliable support.** [Is the loss of a final tāʾ diverse when the two article conditions are removed?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/named.md) Most cases are another أنت to إن. An orthographic resemblance repeats in quite different uses. Descriptive comparison. 14/15 losses have those spellings.

- **No reliable support.** [Can a target of nineteen choose between the original nouns?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/dots.md) The frequent shorter form wins. Alternative counts for final letters do not help. Descriptive comparison. 56/160 versus 159. Alternative conventions 50/145 and 39/108.

- **No reliable support.** [Does a new first-person clause take an extra alif or a final tāʾ?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/gates.md) A real alif gain in one passage. BH02736 gives تكلم to أتكلم, a change of one. The return failed. Descriptive comparison. Initial change 1/170, ending 0/170. First 1/136 against 5 from the Báb’s modal response.

- **No reliable support.** [Can the three particles also decide whether to add a letter at all?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/bounty.md) Always bare wins. With no guarantee of an extra letter, the simple particle rule loses its advantage. Descriptive comparison. 1,757/3,294 first against 2,153. Both spellings in a work correct in 35/119 pairs.

- **No reliable support.** [Do the remaining pairs worth 110 occur closer together than alternative pairings?](https://github.com/empyrien/wordofgod/blob/e3399d982c9e68d6d0d71cc4aaf724bd17aa77a6/research/paired-tens/README.md) No local advantage for either Author. With the original two pairs withheld, the historical choice scored below many alternatives. The comparison after removing the four discovery letters also had too few forms. Ranks include ties. Both differences are negative. Báb 7/553 near and 5/278 far, rank 710/945. Bahá’u’lláh 13/701 and 9/463, rank 550/945. Keeping the two starting pairs fixed gives ranks 9/15 and 10/15.

- **No reliable support.** [Does the midpoint recur among other similarly constructed pairs?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-middle-number/README.md) Zero fresh exact centers. The nearest three pairs have both complements beginning with lām. The two comparable clauses in the Báb and the Long Obligatory Prayer have the same 500 gap and a midpoint of 586. Nested searches and repeated vocabulary preclude an independent success probability. 1/3 in the closest subset, 1/42 in the single-substitution subset and 1/3,030 overall, always the motivating prayer. Alternate sets 0/567, 0/3 and 0/16.

- **No reliable support.** [Does dropping opening position or using other letter pairs sustain a distinctive middle-pair rule?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/forty-eight/counts.md) Interior hits occur and other pairs perform similarly. The sole BH exact interior span cuts expressions and crosses a clause boundary. The manuscript checks preserve three of four one-unit interior misses. The general comparison allows the square of any pair from word three. Descriptive controls with overlapping windows and a selected seed. 1 of 3,809,756 BH and 0 of 1,475,188 BB interior-inclusive windows for the exact target. Two AB hits. Six BH pair-position counts run from 44 to 102 with 96 for the middle.

- **No reliable support.** [Does the exact twelve-letter inventory occur in continuous original-language words?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/twelve-letters/README.md) Zero exact sets in all six panels. The screen first used four whole words within paragraphs or verses, then allowed any number of complete words. Alternative folding and an extended historical formula yielded zero. Counts describe the specified text and spelling. The closest Bahá’u’lláh window shares six letters. 11,937,160 four-word windows, 651 with 12 letters and value 561, three with 12 distinct letters. The broader screen tested 3,091,082 fully valued runs, or 3,095,699 with alternate folding.

- **No reliable support.** [Does the subtotal 576 identify a meaningful entry or sequence?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/nine-subtotals/products.csv) Four written 576s follow ordinary product structure. The nine subtotals sum to 576, while the text gives 662 for all eleven. Four cells give one شروع and three عتوق. The fifth ordinary 576 would be 572 in the shifted column. No support for a separate label or sequence. 576, 288 and 480 each arise five times among 209 ordinary products.

- **No reliable support.** [Do conventional letter weights single out the closest parallel over plausible controls?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/copyweights.md) Strong effect of a few common spelling changes. Weights learned on variation do better. Pair selection already depends on textual similarity. Unrestricted p = .041, Holm p = .123.. 7,943 queries, 763 families. Conventional 69.38%, shuffled 58.76%, six weights fixed 67.64%, learned 79.25%.

- **Inconclusive.** [The Báb’s chapter openings divisible by 171](headers-review.md) Arithmetic confirmed in one witness. Six manuscript occurrences reduce to three distinct letter strings. All begin with alif–lām–mīm.

- **Inconclusive.** [Do different names in like contexts preserve all five values in another row of the Báb’s table?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/alternatives.md) No new match in 265 differences with two-token flanks, or 1,820 with one. The prior two pairs and four-token findings were excluded. This screen had low sensitivity.

- **Inconclusive.** [Does the written name of Tháʾ match the length of the preceding refrain?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/tha.md) The digital reading gives 533 letters followed by 33. The same spelling gives 533 and the named letter 500. The letter and counts were visible before the hypothesis.

- **Inconclusive.** [Do other five-word frames with two changing nouns double the first value?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) No forward doubling among seven comparisons. Two BH pairs, four BB pairs and one AB pair meet the close rule outside the motivating family.

- **Inconclusive.** [Is the nineteenth match in figure 9 stable?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md) The tie changes with a single attested variant. Substituting PI 432 for Ocean 342 at 9.6 increases the ninth result from 19 to 20. The three forms of كتيب sum to 432.

- **Inconclusive.** [Does switching from sentences to paragraphs preserve an excess of exact totals?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) An excess in two of four panels. A had nine agreements and B none. After excluding repeated material, 683 paragraphs in C yielded eleven and 5,905 in D yielded 270.

- **Inconclusive.** [Why does a printed title equal the sum of the last line?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) Both can give 1,073. دعای حفظ and Q 1.6 coincide under written letters. Other spellings and doubled consonants change the answer. The title is editorially transmitted.

- **Inconclusive.** [Does the square alone determine which verse to read?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/square.md) Two counting methods lead to different verses. Subtracting the two known rings gives 784 and selects 6:122 within chapter six. Taking the line alone selects 6:99. Both start and end alike.

- **Inconclusive.** [Is the chosen mean special to the regular letter values?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Most alternate alphabets miss this chosen comparison. Preserve the original words and relative magnitude groups. Assign one common alternative alphabet at a time.

- **Inconclusive.** [Do the chapter openings divisible by 171 survive a second text and a check of the photographs?](changed-word-reading/README.md) Three strings in each. The strings are المق, الميص and المعرا in every version. In the second text chapter 17 drops out.

- **Inconclusive.** [Is any of the ten new openings in the Báb’s other works a multiple of 171?](letter-openings/README.md) None of ten, with 0.05 expected. The sample is so small that a miss was almost certain either way.

- **Inconclusive.** [How many openings of INBA 3 are multiples of 171 when all 111 are read in the photographs?](letter-openings/README.md) Two strings, not three. Chapter 21 has الميس (141) where the typed texts have الميص (171). المق and المعرا remain.

- **Inconclusive.** [Does the center remain 900 under related spellings and counts?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/nine.md) It depends on retaining the contraction. A mechanical initial article rule leaves both lāms. Counting the doubled rāʾ also changes the value.

- **Inconclusive.** [Does an exchange of endpoints explain the variant يقين?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/staff.md) It works after a selective doubling. Repeating the final yāʾ gives 170. Exchanging the ends gives the other reading. A full reversal fails.

- **Inconclusive.** [Does a nearby nine identify the extra letter between secret and line?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dates.md) The answer depends on the witness. Adding ṭāʾ gives 269 from 260 in two copies. A different spelling gives another operation. The following number also fails the extension.

- **Inconclusive.** [Does the new pair of letters uniquely identify ‘Alí?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/second-rank.md) The work supplies an interpretation. Nūn and sīn sum to the value of ‘Alí. Addition does not distinguish their order or other words of equal value.

- **Inconclusive.** [Does the prayer identify a unique second sum after the first name?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/one-temple.md) Two starting values remain possible. Muḥammad plus mā gives 133. The next addition can give 202 or 220 depending on the base. The first phrase also has a grammatical reading.

- **Inconclusive.** [Does a five-position letter forecast have fresh, attested targets?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) No eligible record remained. All six eligible works across the full BH sample had already appeared earlier. Four were the known successes.

- **Inconclusive.** [Can a single work reverse the written gain at a second horizon?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/horizon.md) Both directions occur with earlier overlap. The changes all reduce to the final letter. The two pairs free of earlier light targets both failed.

- **Inconclusive.** [Is a following علي enough to establish 1,111?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/thousand.md) The final-letter convention matters. The normalized word can also be the preposition على.

- **Inconclusive.** [Do two parallel negative clauses tell us which letter to remove?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/between.md) One loss of exactly four hundred. BH05031 gives تحركت then تحرك. The paragraph was already within searches.

- **Inconclusive.** [How sensitive is the equality to which matches count?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/measure-of-rising/comparisons.json) The comparison rate rises as choices expand. The same alphabet permutation applies to every word within a trial. The final comparison allows nineteen petitions, the selected image contrasts and bare or prefixed forms.

- **Inconclusive.** [Can repeated names outside the four runs recover the change?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-meets-eight/arithmetic.md) The amount survives excluding twelve cells, with the timing unresolved. All tied best fits after excluding the twelve choose −4 for line five. Earlier inheritance amounts and the observed 284 narrow onset. Excluding the first ten figures removes the necessity of −4.

- **Inconclusive.** [Do four opening bases determine all four three-figure products?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/forty-and-eight/independent.md) One progression fits the supplied products and permits alternative completions. Withholding one total and relaxing recurrence leaves several replacements. Using literal 33 in place of 32 or requiring every factor to be a single abjad letter eliminates full fits.

- **Inconclusive.** [Do the Báb’s own counts justify the starting lām?](https://github.com/empyrien/wordofgod/blob/f20139a94d513780b6fa9a4d549db4e8d64cd8c2/research/number-readings/moses.md) The count is attested but the start is unexplained. BB00043 ¶4 discusses a doubled lām and a name. The Persian Bayán uses a second total. Neither directs the proposed word selection.

- **Could not test.** [Can the detached-opening abjad rule transfer to the Kitāb al-Rūḥ?](abjad-transfer/eligibility.md) Unscored at eligibility. The source review verified zero fresh chapters with a comparable detached opening. The scorer received neither an edition file nor an opening transcription packet.

- **Could not test.** [Does PI record BB00009 provide testable chapter openings for the 171 comparison?](partial-inventory/comparisons.md) Forty candidate locations require collation. The 620 paragraphs include 309 standalone opening formulas. In 40 instances the next token begins with الم and continues. The positions have now been seen.

- **Could not test.** [Can the Báb’s Selections supply the same full-stop sentence comparison?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) Comparable boundaries missing. The original-language edition did not supply the required sentence punctuation. It was excluded from this comparison.

- **Could not test.** [Do new openings in the Báb’s other works that begin with alif–lām–mīm add up to multiples of 171 more often than chance?](letter-openings/README.md) One new string, where ten were needed. In 650 texts, 612 invocations are followed by 19 different groups of detached letters. Nine also open chapters of the commentary on Joseph. A wider search of every paragraph by both authors added none.

- **Could not test.** [Can a second agreed explanation produce the four terms by the same substitution?](https://github.com/empyrien/wordofgod/blob/448d885259c81afbb22ca621a8f214353bb54524/research/explanations/README.md) No fresh explanation even allowed the arithmetic. Each new word had to use the same pair of replacement letters in the same order and be attested. Across the larger screen only the prompting example yielded two attested nouns.

- **Could not test.** [Can the direct cue test be applied to Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/masud/counts.md) No eligible cue. The searchable inventory lacks either complete opening under the stated cue rule.

- **Observed.** [What happens when the Báb’s pairings are applied to the four decimal levels in BH00020 ¶46?](groups-of-ten/README.md) Both products equal 1,000 for the four named letters. The values of alif, yāʾ, qāf and ghayn are 1, 10, 100 and 1,000. Their Eastern elemental classes follow fire, air, water and earth.

- **Observed.** [Does the four-place construction reproduce the nine digit totals and the named sum?](fourteen/table.md) The nine sums with the first two lines give 662. The limit with the article is 2,041. Adding alif and lám to 662 gives 693, equal to the fourteen distinct disconnected letters.

- **Observed.** [Are the differences in the nineteen temples isolated to numerals?](fourteen/table.md) The seventh column has a sustained difference of twenty. From row 7 to 19 the number fits 60 times the row plus 20 in twelve cases. The word fits in twelve. Both fit in eleven.

- **Observed.** [Can forms of address resolve a name written in shortened decimal values?](constraints/letters.md) Five spellings for 1454 reduce to Mahdí alone. The full spelling of the letter values, 104540, leaves one answer among 68,988 word types. A word following the exact preceding term was unavailable.

- **Observed.** [How well does 693 identify the Báb’s four-word mnemonic?](word-steps/sources.md) 138 matching totals narrowed to nine BB occurrences without repeated letters. Eight show the familiar phrase and one interchanges two letters. The corresponding BH screen has 338 totals and no repeat-free match.

- **Observed.** [Do the two forms of Muqtadir match counts in the Long Healing Prayer?](nineteen/README.md) 744 and 775 in the Reference Library Arabic under a specific convention. The article adds 31, equal to the introduction and short coda combined.

- **Observed.** [Can two ways of totaling nineteen recover the last letter of the Point?](two-counts/README.md) The forecast tāʾ appears in Princeton 2. The letters also agree with the published Cambridge transcription. The inventory ends in rāʾ.

- **Observed.** [Do hāʾ outside and wāw inside occur together with eleven elsewhere?](one-and-he/names.md) Two matching paragraphs. Images confirm the prayer reference and the Persian statement about 28 letters and eleven degrees.

- **Observed.** [Does the isolated word for striking in the Friday instruction identify one entire chapter?](friday-counts/arithmetic.md) Q 112 alone totals 1,002. The unprefixed word gives the named chapter. Keeping the conjunction or adding the opening invocation removes the match.

- **Observed.** [Which distinct groups of three or four joined words share a value?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/evidence.md) All equal BB lists draw on the same four words worth 14. Three unordered triples and one quadruple occur in BB. None in 28,187 triples or 7,488 quadruples in BH.

- **Observed.** [What do the three distinct BH doubling pairs have in common?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain.md) Their smaller values are 51, 68 and 136. They share the factor 17 and two pairs share 136. One ratio runs backwards. A second occurrence of the divine titles counts only once.

- **Observed.** [Does the long expression with three possible titles at 172 force that value?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) Only six of 27 endings have that total. The five shared words take fourteen different final titles. The three at 172 become 172, 202 and 222 when marked consonants are doubled.

- **Observed.** [What happens if only first appearances count in the seven openings and the quoted pair?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md) The same five letters give 361 in both. The seven groups in BB00045 paragraph 34 give 1,267 with all repeats, 734 without repeated groups and 361 without repeated letters. The two headings in the tradition cited in BH00020 give 432 or 361.

- **Observed.** [How often do the fourteen distinct letters worth 693 cover every digit group?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md) 122 of 269 possible sets. All nine rows are represented in the fourteen disconnected letters. This also holds for many other subsets with the same total.

- **Observed.** [Does a middle count uniquely select the five opening letters worth 361?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md) Five of seven qualifying sets from the fourteen also yield 19. The conventional spelling of all things gives 361, 10 and 1. The opening set gives 361, 19 and 1.

- **Observed.** [Does the same five-letter set surface in whole words in the BH texts?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md) Two exact sets in geographical expressions. Both instances spell المصر. Neither supplies a numerical instruction.

- **Observed.** [Do spellings outside the matched paragraphs predict 360 or 361?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md) All four decisive record majorities agreed. Exclude the 203 marked paragraphs. Two BB records favor the shorter spelling, two BH records the longer. BH00373 abstains.

- **Observed.** [Do the two lettered rows in the seven-band drawing distinguish nineteen positions?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) All nineteen pairs and sums differ. Add the invocation and the six names position by position. No specified name or expression agrees numerically with its sum at the same place in any of six comparisons.

- **Observed.** [Does 1,233 select the actual phrase on the manual page from the Báb’s twenty?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/centres.md) The sixteenth phrase was correct. Before checking the surrounding label the unique list answer was 48:1. We abstained for 624.

- **Observed.** [Does the sum of the title and its two endpoints identify one word?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/two-scales.md) عظيم remains alone in each vocabulary. Arithmetically there are still two orders for the middle letters. The vocabularies distinguish them.

- **Observed.** [How unusual is uniqueness with a total and both endpoints?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/two-scales.md) Most four-letter types are identified. These clues are generally informative in this vocabulary. The outcome for the title is common.

- **Observed.** [Why do the letter inventories match across the two title constructions?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md) The grammatical additions supply exactly the same six letters. The words attached to the two bases supply two alifs, two lāms, one hāʾ and a wāw on either side. One construction crosses a clause boundary.

- **Observed.** [Why is there a difference of 93 in every aligned column of two invocations?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md) Only the first difference is free. Moving the extra alif changes neither of the last two totals relative to one another.

- **Observed.** [Can adding a report change a past doubled-letter search?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/doubled-letters/replay.md) Yes, and freezing the earlier index restores the run. Rerunning the submitted search counts its own evidence links as previous knowledge. The historical replay preserves the original scoring.

- **Observed.** [Does the text support one Point plus eighteen apart from the arithmetic?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md) Yes in a calendar example. The Persian Bayán ¶1154 distinguishes one day of the Point from eighteen of the Living. A difference of one by itself cannot dictate article handling.

- **Observed.** [Do the hand, face and two accompanying names have a common value?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens.md) Four written forms give fourteen. In the surrounding passage the hand plus hāʾ reaches nineteen. Repeating a consonant in the calculation can change a total.

- **Observed.** [Do the numerical instructions reproduce the head letters of the commentary on the Pen?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/pen.md) All published initials recovered. Applying the stated qualifications and the destination ranks produces the 22 heads. Omitting a qualification changes two answers.

- **Observed.** [Does the Báb state a partition of five verses using the letters of His title?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/five.md) Two groups surround one central verse. The two bāʾs and intervening alif explicitly allocate the portions in the Book of Names. Witnesses differ near the transition.

- **Observed.** [Can all three readings be reproduced without altering the fixed letters?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/fifteen.md) The same difference accommodates all three. The fixed letters leave fifteen. Assigning the variable sign one, ten or six leaves fourteen, five or nine.

- **Observed.** [What single replacement takes fire into light by adding five?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/light.md) Alif becomes wāw. The Báb names the difference and the Gate. Changing the middle letter of نار to give نور preserves both outer letters.

- **Observed.** [Is the sun worth exactly the difference between the two endpoints?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) Yes, with the written article retained. The nouns differ only by tāʾ. The reverse follows arithmetically from the forward reading.

- **Observed.** [Does the interval persist without either article in the Persian Hidden Words?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) Yes, in number 78. Both nouns and the sun are present. Subḥān intervenes. The exact seven-place phrase is absent.

- **Observed.** [How many five-place templates have both an exchange and the numerical difference?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) Only the sun of wisdom. The sun of remembrance gives the same equality in one direction. The second mirror has difference 599 against 110.

- **Observed.** [Could alternative conventions for letter values explain additional mirrors?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) One additional equality without a mirror. Both assignments to tāʾ marbūṭa give the same extra example. The endpoints are heaven and holiness.

- **Observed.** [How often do rank-preserving changes keep this particular sun equal to tāʾ?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) One in eighty-one for the fixed letters. The two tens have to supply one hundred. The two hundreds must be consecutive.

- **Observed.** [Can a change of 400 link a sea and rains with different verbs?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/rain.md) Both directions occur. ماج and هطل are both 44. هطلت is 444. The first two locations led to the comparison, with a third earlier exposure.

- **Observed.** [Does a rising moon followed by the sun add one final tāʾ in the Báb?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/lights.md) One clean transition. In BB00226 the moon of prophecy is followed by a sun. BB00012 also gives the shorter form with a sun.

- **Observed.** [Does BH08342 add four hundred in each of the first three declarations?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/witness.md) Yes if the conjunction is separated. Moon and sun, star and sky, tongue and things show the same change of agreement.

- **Observed.** [Does the name of a letter follow the loss of that letter in BB00047?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/named.md) The strings align with a separate conjunction. أنت to إن gives 451 to 51 before التاء. The attached conjunction raises the second total to 57.

- **Observed.** [Can a single line of praise rise and fall by four hundred?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/praise.md) Both changes in the official text. Power, greatness and choice take جل then جلت then جل.

- **Observed.** [When the verb is given, can its attribute select the ending?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/praise.md) One exception among the first cases. The unexpected short form at BH01381 is supported in two sources.

- **Observed.** [Do the two original phrases each contain nineteen letter points?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/dots.md) Under one counting convention. The four-point and six-point nouns exchange positions. Any exchange preserves an additive total.

- **Observed.** [Are the first four hundreds all present in أشرقت?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/thousand.md) The letters include all four. After the initial alif, the hundreds are in order 3, 2, 1, 4.

- **Observed.** [Does either noun pair occur at an adjacent comparison position?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/README.md) One previously observed Persian exception. The lower realm has بیان and the higher تبیان in BH00587. The whole phrases gain 515.

- **Observed.** [In the Persian example do the first two values equal the nineteenth?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/sunset.md) The sum and last spelling agree. شمس and بیان total 463, the value of تبیان. بیان also appears at position sixteen.

- **Observed.** [Given just فتح or فتحت, does one gate or many predict the correct spelling?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/gates.md) A strong conditional association. The two endings give 488 or 888. Many gates more often take the longer word in this restricted task.

- **Observed.** [Do otherwise matched clauses give the short and long verbs in different Tablets?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/between.md) Both verbs correct in multiple pairs. BH00616 and BH05492 share the words around the two changed terms. The complete changed phrase gains 407.

- **Observed.** [Does the Báb put the extra letter at opposite ends with the same gates of bounty?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/bounty.md) Both placements occur. The Prayer of Light has أن تفتح لنا أبواب فضلك. Another prayer has قد فتحت فيها أبواب فضلك. The bare form is also attested.

- **Observed.** [Does the choice of end work on other supplied bases?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/bounty.md) Largely yes when the extra letter is guaranteed. Five strict first cases all share the initial cue.

- **Observed.** [Can a similar change of speaker leave the alif in one word and remove it in another?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/reckon.md) Both changes in the same passage. BB00247 has أحصي to أحصيت and أعلم to علمت. Another prayer has أثني to أثنيت.

- **Observed.** [Can the same Tablet move tāʾ from the first position to the last at constant value?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/reckon.md) Both forms in BH05693. The gates of mercy and the prison gate give تفتح and فتحت. The earlier noun rule failed on both positions.

- **Observed.** [If 888 is supplied, does the choice of opening work with joined particles?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/specificity/README.md) One miss in 32. The joined group tests one side only. Three exceptions in the Báb also restrict the separate-particle generalization.

- **Observed.** [Do the three opening verbs before a key differ by 400?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/README.md) Only one comparison adds 400. The sequence of readings is فتح, يفتح, تفتح. Address also changes the last letter of اسمه.

- **Observed.** [Does the Báb have the same change of 400 and 15 at opposite ends of one phrase?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/paired.md) Two visible changes. Princeton 30 confirms the creation example. Another pair concerns mercy. The added tāʾ can have different grammatical functions.

- **Observed.** [Can the same marked phrase be found independently in two Tablets of Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/paired.md) One reciprocal parallel. BH00487 and BH08635 express creation as a manifestation of bounty. The two directions use each other. Three manuscript copies support the longer reading.

- **Observed.** [Which definite terms ending in وت total 548?](https://github.com/empyrien/wordofgod/blob/10caf9b48c95d56fd5f79bb89c8662249bf6d2e8/research/four-realms/numbers.md) Only الياقوت and الناسوت in both vocabularies. The common letters contribute 438. The other two contribute 10 + 100 or 50 + 60. Both terms change position together among the five in the two examples.

- **Observed.** [Which letters balance the two pairs in the Book of Names?](https://github.com/empyrien/wordofgod/blob/e3399d982c9e68d6d0d71cc4aaf724bd17aa77a6/research/ruby-and-certainty/README.md) The same substitution preserves 548 and 193. In ruby and certitude the two changing letters contribute 10 and 100. In Nāsūt and a human being they contribute 50 and 60. The identical difference of 355 follows algebraically.

- **Observed.** [What spelling gives 602 for the sixth petition?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/measure-of-rising/README.md) The prefixed holiness matches the difference. The setting and rising place words give 1,242 and 640. The sixth group of BB00038 has بقدوسيتك, worth 602. Both clauses with the place imagery use the unprefixed 600.

- **Observed.** [Do the four written words in BH03676 give the same gap and mean?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-middle-number/README.md) Both quantities are 500. Two verbs differ only by ض and ش, producing a 500 gap. The written complements with prefixed lām have values 502 and 498.

- **Observed.** [How often do same-author complement exchanges make a midpoint?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-middle-number/README.md) Centers can arise from reassigning intact complement pairs. The nearest two Bahá’u’lláh prayers share the same gap, so swapping their complements moves the success. The broad counts are controls for vocabulary reuse.

- **Observed.** [Do the first verses give the square of 48?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/maryam/README.md) The written letters give 2,304. Qur’an 19:1–2 totals 2,304, and حم at 42:1 gives 48. British Library Or 2165 supports the base forms. Counting رحمة with ة worth 5 gives 1,909. Expanding shaddas gives 2,316.

- **Observed.** [How specific is the combination of endings and sum in the Qur’an?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/masud/verse-counts.json) Only the motivating pair has both properties. Two implementations count adjacent pairs within verses and require each word to have at least two letters.

- **Observed.** [Does the scanner retrieve the known fourteen Qur’anic initials?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/twelve-letters/README.md) Nineteen positive-control matches. Two runs write the initials separately. Seventeen use four words, including nine Báb runs with two digital spellings of the final word.

- **Observed.** [Which operation reproduces the nine end words?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/nine-subtotals/README.md) Digit addition matches all nine restored rows. The permitted repeated-digit numbers stay at or below 2,041. The first two lines use different counts, 28 letters and 58 decimal places.

- **Observed.** [Can one edit restore the three affected lists?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/nine-subtotals/choices.csv) Each line has one joint solution. Summing digits alone allows multiple repairs. Requiring both distinctness and order gives deletion of the repeated 1,001 and insertions of 220 and 505.

- **Observed.** [What changes by 400 between the two endings?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-last-two/README.md) Each verb gains 400 and the full clauses gain 310 and 206. The written final tāʾ adds 400. The complete clauses omit من, and the second also omits قد. The unvocalized voice of نزل remains open.

- **Observed.** [Where do all three-row equalities start?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-meets-eight/arithmetic.md) Four digital runs start at 1, 2, 4 and 8. The corresponding totals are 96, 144, 240 and 320. The first three follow ordinary multiplication with the recorded base values. The last uses the known shortfall of four at 9.5.

- **Observed.** [How special is a change of four in the model?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-meets-eight/arithmetic.md) The fourth run uses the unique smallest single-cell change. Keeping all other cells fixed, 9.5 moves from 324 to 320. Changing the fifth line by −4 also leads the name-supported comparisons in its stated offset panel.

## Name forms, letter changes and order

**When to revisit.** Give a source-based transformation and a fresh eligible passage. Specify which written forms must be present and which positions they must occupy.

- **Exact prediction missed.** [Do the Báb’s middle name forms predict words in two fresh Bahá’u’lláh passages?](healing-key/README.md) Both predictions missed. The three predicted forms were absent from the two checked editions of the Surah of the Sacrifice. In the fresh prayer the predicted forms also missed the registered 19-word window.

- **Exact prediction missed.** [Does the literal Book of Names triple appear in the expanded BH corpus?](partial-inventory/comparisons.md) Zero consecutive triples in all six orders. The same three written forms, including final alif, never occur consecutively within a paragraph in the 11,659 nonempty five-digit BH records at PI Browser revision c6ce6b9. Only BH00004 had all three forms anywhere in the record for any root.

- **Exact prediction missed.** [Does a verse named by purpose recover a fixed six-word lead-in and its triplet?](last-gate/extracts.md) Zero of four complete predictions. Five names from the XI.13 comparison, outside BB00003 and BB00016, with a fixed ending before word 56.

- **Exact prediction missed.** [Does reversing a time expression predict the seven following words in the first Tablet of the Hair?](bell/names.md) The time phrase itself differs. The second noun, direct repetition, full reversal, fixed outer positions with reversed interior and last word were all specified before reading the continuation.

- **Exact prediction missed.** [Do two manuscripts bring the seven letter terms into the order of the seven weekdays?](weekday/letters-results.md) The last two terms are still reversed. Positional equivalence of BB00175 paragraphs 12 and 14 in INBA 67 and 91.

- **Exact prediction missed.** [Do two sets of sixteen praises imply a complete nineteen in the next recitations?](products/earlier.md) The proposed substitution fails. BB00003 paragraphs 3362–72 and the frozen nineteen terms.

- **Exact prediction missed.** [Is a missing realm supplied nearby or in the prayer quoted immediately before it?](products/earlier.md) Neither location supplies it. BH00004 paragraphs 721–22 and BB00060 paragraph 20.

- **Exact prediction missed.** [Does the difficult clause in BB00342 end with the proposed wording starting وزن?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md) The first word failed in both scanned readings. BB00342 ¶6 following the three named letters, with وزن fixed before collation.

- **Exact prediction missed.** [Is the lone missing final alif supplied by another copy?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/two-streams-words.md) All three inspected BB00427 copies favor the short form. BB00427 ¶5 after ظهوراتك, Princeton 3, INBA 58 and Collection 3.

- **Exact prediction missed.** [Do the two missing names appear in reverse order in the second prayer?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md) Neither forecast name occurred in place. Only the two specified additions to the known reversal in BB00408, using the fixed markers in those paragraphs.

- **Exact prediction missed.** [Does the Báb also give الباهي البهي الأبهى in that order?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md) No such triple occurred. The exact next three words with articles and no intervening words in a single BB paragraph, order 213 for بهي.

- **Exact prediction missed.** [Do all fifteen interior titles recur every six words?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) Ten titles differ. The BB00411 ¶7 descriptions at positions 4–18 applied to BB00011 ¶302 starting at word 12 with step 6.

- **Exact prediction missed.** [Does the next prayer keep all six of the same pairings?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) The six definite forms miss. The paired nouns and titles in slots 1, 2, 3, 10, 19 and 20 of BB00011 ¶302 sought side by side in BB00096 ¶12.

- **Exact prediction missed.** [Can ADM2 no. 66 supply a second calendar forecast?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md) Aqwam follows among chart words. Printed p. 121 lines 10–11 in the BH00446 excerpt. Neither الأنور nor الأرفع is the next indexed title after الأعظم.

- **Exact prediction missed.** [Does the year-end prediction repeat on INBA 51 p. 178?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md) The same title recurs. INBA 51 export line 492 tokens 54 and 66. After الأفق الأعلى the next indexed title is in قلمي الأعلى, not الأبهى.

- **Exact prediction missed.** [Are the recipients of those four names the four elements?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/lists.md) The elements occur in a separate sequence. SA002 ¶230, recipients in the reversed clauses

- **Exact prediction missed.** [Do ‘Alí and Muḥammad immediately follow the elemental chain?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md) The forecast pair is absent. BH00058 ¶52 after the last element

- **Exact prediction missed.** [Are the two letter assignments then exchanged?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md) No reciprocal assignment in the interval. After the paired assignments in BH00073 ¶33

- **Exact prediction missed.** [Do three other exact token calls find the same names?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ladder.md) The specific positions fail. BB00288 ¶9, positions 68, 70 and 85

- **Exact prediction missed.** [Can a direction word before one name predict the next?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ladder.md) No BH call succeeds. Movement within 20 positions before a state and the next state within 40 under the named rule

- **Exact prediction missed.** [Does another short frame contain the predicted name of ẓāʾ or noun of manifestation?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/nine.md) Related verbs occur, the specified forms do not. BH frames of the exact outer terms within 250, between the two الملك tokens

- **Exact prediction missed.** [Do Answerer and God occur as the two adjacent bare words?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/answerer/numbers.md) The two Authors supply zero exact pairs. مجيب الله and الله مجيب were both absent as adjacent bare words inside paragraphs of the family-representative Báb and Bahá’u’lláh samples.

- **Exact prediction missed.** [Can first or last appearances give either historical letter order?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/twelve-letters/README.md) All 800 distinct outputs miss. Under the specified 12-name roster, ی/ى and ؤ/و folding and standard personal spellings, every first- or last-occurrence order and full reversal misses the historical strings listed in the study.

- **Exact prediction missed.** [Does the grammar manuscript put ‘Alí before Ḥasan?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/one-more-ali/sources.md) The checked site has Muḥammad. In BB00677 at Berlin f. 56v lines 11–13, the predicted ‘Alí before Ḥasan is contradicted by ومحمد والحسن.

- **Exact prediction missed.** [Does another neighboring call pair reverse the first content word and repeat the fourth word?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/land-and-lord/tests.md) Only the motivating address pair matches. In the sampled free-yā frames, another pair was predicted to reverse distinct whole first content words and share the fourth token with the compact three-term turn. Only the already known BH00505 pair satisfies the rule.

- **No reliable support.** [Do the Báb’s epithet initials and actual words transfer to the four Temple letters?](order/README.md) Two initials and one exact epithet matched. The four letters occur at positions 1, 3, 1 and 3 within the four Temple words. Only the first is an exact match to BB00504. Targeted comparison with a familiar work. Neither the four initial positions nor the full list of labels worked as predicted.

- **No reliable support.** [Does the subject help predict exact Arabic glosses of letters?](semantics/README.md) 3 of 34 with a subject clue and 8 without. The Báb’s three household names were correct in order. One long prayer accounts for six comparison hits. Only one fresh Bahá’u’lláh reading qualified. Five selected readings with dependent words. Equal weight per reading gives 20.0% versus 18.0%. The top-three counts were 5/34 versus 14/34.

- **No reliable support.** [With more word-form information, does the subject improve two new letter sequences?](semantics/README.md) Both forecasters recovered 2/9 words. The same two words were correct in a prayer and the two words assigned to Rá’ were reversed. Three further guesses occurred later in BB00344, outside the required slots. Two additional Báb sequences after inspecting the first results. 4/9 within three choices on both sides. In BB00247 both frequency rules got 2/6.

- **No reliable support.** [Does giving more weight to related theological subjects improve reconstruction of word order?](imagery/README.md) 75 of 207 versus 74 without weighting, then 206 of 299 versus 212. Given the correct words scrambled, the theological model gained two exact orders and lost eight in the follow-up. Within-author clue displacement, 9,999 permutations. First p = .6693. Follow-up p = .9183.

- **No reliable support.** [Does knowing the address improve prediction of the complete later word?](parallel-composition/README.md) 15 correct against 12 for the formula alone. The two methods had shared coverage on 65 reserved examples. Paired p = .345. On disagreements the address won 14 and lost 11.

- **No reliable support.** [Does the same address echo reach backward into the preceding invocation?](parallel-composition/README.md) None of four comparisons passed. In 792 reserved records there were 22 ending matches against 14.50 expected. Ending p = .02895 against .0025 required. Exact match, initial pair and abjad equality also missed their thresholds.

- **No reliable support.** [Does a short opening predict spelled names of the sparrow’s five letters?](third-letter/README.md) One of two predictions correct. NLI and Princeton both use single-letter labels. Single letters everywhere give two of two. The two INBA copies supplied the proposed contrast.

- **No reliable support.** [Does the explanation transfer to a new document with one of four forms?](two-counts/nine.md) No additional explicit explanation. Of fourteen candidate pair analyses with changed stems, three were exposed, ten had false numeral matches and one concerned a period. Descriptive concordance. The equal-value controls include a genuine year near unrelated words.

- **No reliable support.** [Does the Báb’s identification of a name through a verb predict a further three names?](bell/names.md) The extension occurs only in the prayer that suggested it. A first-person verb and two terms for eternity do not supply an independent six-name sequence. No test of a preferred order available. All 720 permutations have zero external contexts at 160 letters.

- **No reliable support.** [Do explicit shape directions predict the actual ordered name within three paragraphs?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md) No exact local confirmation in six additional masked cases. Among eight directions two had already motivated the test. The full screen included 42 shape pairs. No formal significance test. Exact paired names or separate identifications were required. A missing explanation does not refute an identity.

- **No reliable support.** [Can the same 172 pair follow two other words starting with the article?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/cadence.md) Only 2/15 against 4 for the most common word. There were 1,575 possible two-article positions before filtering. Four similar BB trials all missed. Adjusted upper tail .867. The exact upper tail conditioned on the two leading words was 1.

- **No reliable support.** [Can اد and اب select the other paired closing words at value 45?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/cadence.md) 3/4 in the direct address and 0/4 in the third person. The best constant scored 3 in each. Only الوهاب succeeded, never الجواد. Holm-adjusted .50 and 1. These comparisons share the three-test correction with the third-person 172 rule.

- **No reliable support.** [Will letter similarity detect the original word pairing across a split?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/matched-language.md) 73 wins and 51 losses for the Báb, 20 and 17 for Bahá’u’lláh. The fixed alert missed most engineered joins and also flagged intact pairs. Adjusted one-sided tails .0589 and .7428. Correction covers the two collections. The first result weakens further after excluding shared text.

- **No reliable support.** [Does the Báb favor the smaller word before its double?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) The directional difference was inconclusive. 25 works forward and 18 reversed. Fourteen were forward-only and seven reverse-only. One-sided exact tail .0946. 9,999 keys preserving the prefix and magnitude bands gave .142 for the difference and .0378 for forward coverage alone.

- **No reliable support.** [Does the Báb’s 176 exchange yield an ordering in Bahá’u’lláh’s texts?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/arithmetic.md) No transferable sequence. Neither complete formula occurred. A shorter shared environment did not extend to a directed sequence. Local comparisons only. See the report for the test family, selection and controls.. For the final pairs, zero versus 432 exact occurrences. Conditioned slot tests had minimum adjusted p .1275.

- **No reliable support.** [Do the positions of repeated attributes indicate which work comes first?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md) More wrong directions than right. Of 176 distinct links across the reordered books, 43 had conflicting evidence. Of 133 left, 41 correct and 52 wrong with 40 ties. Local comparisons only. See the report for the test family, selection and controls.. Connected group reversals p .8663, adjusted 1.

- **No reliable support.** [Do sections aligned proportionally across 9, 6 and 4 share unusual wording or attributes?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md) The proportional alignment did not stand out. Same-form overlap and weighted vocabulary similarity were below shuffle means. No different equal-value forms could add a match. Local comparisons only. See the report for the test family, selection and controls.. All four primary adjusted p values 1. Extended vocabulary adjusted p .17924.

- **No reliable support.** [Do other prayers give six names in uninterrupted reverse order?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md) No extension elsewhere. A separate screen used both the strict marker and the shorter alternative. Overlapping windows. Descriptive comparison only. 14 other strict and 35 shorter-marker comparisons.

- **No reliable support.** [Does the rule for name initials recover a stream in the eight-band drawing?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/names.md) One agreement with each local row. The known formula gives two agreements. Neither orientation and no rotation gives five on the initials. Descriptive comparison of connected witnesses. 1/19 at the stated start against each of three inscriptions.

- **No reliable support.** [Does the same three-consonant transformation supply further full expressions?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md) Individual words recur, the full frame stops. Keep الله العلي and لهو with العليم in their specified positions. Compare the distinct changes of form in BB and BH. Repeated formulas, overlapping vocabularies and selection from the same materials restrict inference. Two previously noticed matches. Zero of six more even with the three letters permuted. Seven of eight component forms occur.

- **No reliable support.** [Does the marked construction improve the order over ordinary uses of these two names?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md) The ordinary order makes the same single error. Omit paragraphs containing either construction and compute the distribution from empirical pair frequencies. Pairs are treated as independent draws conditional on observed vocabulary. 14 of 15, expectation 13.90. Conditional upper tail .8310.

- **No reliable support.** [Does a following ولله distinguish the pairs after matching vocabulary?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md) The apparent excess weakens under the matched comparison. Keep both words on the 191-title list and require each individually possible in its position. Repeated formulas, overlapping vocabularies and selection from the same materials restrict inference. Before conditioning, 15/81 versus 59/5,966. After conditioning, 15/37 versus 51/183. One-sided descriptive tail .0923.

- **No reliable support.** [Does the alif rule extend beyond those two families?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md) Another opening confirms the second family but the third family fails. Remove the requirement for هو and check the longer candidate before the final letter as well. Very small numbers of distinct word families and overlapping quotations limit transfer. Two of three additional sites in BH, both بهي. الطهر الطاهر gives zero of one in BH and zero of five in BB. Longer variant zero of three.

- **No reliable support.** [Can other insertions or rearrangements expand the set of triples?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md) No additional family passed. Compare the other alif positions, arbitrary rearrangements of the interior letters, and bare forms. A third base ending in yāʾ lacks its required ending in BH. Very small numbers of distinct word families and overlapping quotations limit transfer. Zero extra completed families. Other words between البهي and الابهي show the endpoints do not force one middle.

- **No reliable support.** [Are all the two-word reversals confined to complete triples?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md) Reversed pairs can occur without a third title. For علي compare the short form with the one having alif inserted, away from triples. Counts concern consecutive forms and marked boundaries. A few formulas cannot establish usage by author. One forward in BB, five in BH, with one reversed in BH. For بهي a reversed pair occurs in BB00003 paragraph 5361.

- **No reliable support.** [Can any of the full invocations supply an adjoining triple of the same form?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md) The three-word pattern stops. Allow all six orders of any eligible base immediately before or after the three. Counts concern consecutive forms and marked boundaries. A few formulas cannot establish usage by author. No adjoining triple across the inventory, Qur’án or overlapping volumes.

- **No reliable support.** [Do the same six combinations occur in another paragraph?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) Only the source supplies all six. Allowing possessives adds 29 BB paragraphs with five. No BH paragraph has more than two. Exploratory comparisons on overlapping lists in related material. 77 BB and 425 BH paragraphs with at least one

- **No reliable support.** [Does the joint rule restore other lists of names?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) It never uniquely restores an entire fresh list. Both correct insertions come from one pair. Suppressing links entirely inside the seven in the inclusive panel gives 8 right and 8 wrong. Descriptive. Matched words and positions in a list are dependent. 32 clean lists, 2 right and 100 ties out of 102 placements

- **No reliable support.** [Does expanding the month dictionary preserve the apparent direction?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) Only one clean pair appears, in both directions. The inclusive panel contains known calendar material. Unadjusted .015625 for dependent pairs, absent after excluding the seven. 6 forward only and 0 reverse only in the inclusive panel

- **No reliable support.** [Does a downward turn at Ajmal recur in earlier texts outside the source families?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md) No fresh counterpart in the older data. Of ten BB cues with following titles, five continued to the next calendar month. Both directly preceded by Ajall did so. The one available BH continuation repeated Ajmal. Descriptive comparisons only. Copies, ordinary vocabulary and multiple related tests preclude a claim of significance. Downward 0 of 10 BB and 0 of 1 BH, within 19 words

- **No reliable support.** [Does the noun Jamál predict ‘Alá before Bahá?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md) The first step failed. No first step in the 53 conservative contexts, including index matter. Two joined bare spellings also miss. The older control gives ‘Aẓamat 80 and 25 times. Descriptive comparisons only. Copies, ordinary vocabulary and multiple related tests preclude a claim of significance. 0 of 53 immediate, 0 of 6 wider. Earlier 0 of 189 BB and 0 of 525 BH

- **No reliable support.** [Does the fourth-month control continue to Anwar or Arfa‘?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md) Neither wins in the conservative screen. The first INBA 7 control continues Aqdam. No qualifying INBA control gives either rival first. Descriptive comparisons only. Copies, ordinary vocabulary and multiple related tests preclude a claim of significance. 0 of 29 immediate and 0 of 16 wider

- **No reliable support.** [Do runs in the additional 27 volumes reproduce a turn after the third title?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md) The familiar quotation turns at slot four. Only one maximal run type was absent from the old sample. Its vertical step went up. Exploratory counts on overlapping samples. The movement is rare even at other positions. No confirmatory probability. 0 of 28 eligible types, 0 of 41 eligible occurrences

- **No reliable support.** [Is the figure that the Báb’s register gives for a day named in that day’s text?](day-register/README.md) Only Fáṭimah is most frequent in her own group. Seven predictions, score 0.79 against 0.50 by chance. The book says “that Letter” instead. No, p = .18, adjusted .71. One of five tests with Holm correction. 99,999 deals of the predictions among the twelve groups.

- **No reliable support.** [Do the texts of days 11, 12 and 14 name the Imáms that the order of the register implies?](day-register/README.md) None of three. Score 0.21 against 0.17 by chance. No, p = .31, adjusted .92. One of five tests with Holm correction. 99,999 deals of the predictions among the twelve groups.

- **No reliable support.** [Is the recipient in the register named more often in that day’s text?](day-register/README.md) Two of six are most frequent in their own group. Score 1.23 against 0.50 by chance. Two of eight recipients were left out because the readers did not confirm the word. No, p = .013, adjusted .063. One of five tests with Holm correction. 99,999 deals of the predictions among the twelve groups.

- **No reliable support.** [Are the meanings that Bahá’u’lláh gives to letters in the Báb’s list of letter meanings more often than by chance?](letter-meanings/README.md) 1 of 26, where chance gives five. The one match is Alif for the oneness of God. Counting what either reader found gives 7 of 41 against 8.8 expected. No, p = .999, adjusted 1. Exact one-sided test. Chance draws words with the same first letter from his phrases “X of God”. One of two with Holm correction. Power .96 if the key were right half the time, .37 at 30%.

- **No reliable support.** [Does the Báb’s list give Bahá’u’lláh’s letter meanings more often than the older Shí‘í explanations of the alphabet do?](letter-meanings/README.md) Neither gives any of the 26. Both lists were cut to the same number of words for each letter. No, p = 1, adjusted 1. One-sided sign test. One of two with Holm correction. Both were needed for a hit.

- **No reliable support.** [Is a name written with نبيل found in plain writing in the same text, with محمد in its place?](name-code/README.md) 3 of 30, with 1.9 expected. The development half had 6 of 36 against 3.7. No, p = .30, adjusted 1. One of four with Holm correction. Exact upper tail, with chance from the 200 texts most similar in plain names and length. Power .41 at the rate found for names written in full.

- **No reliable support.** [Is a name written with a letter found in plain writing in the same text, with a name that begins with that letter?](name-code/README.md) 3 of 21, with 2.0 expected. The development half had 7 of 26 against 2.5, which did not return. No, p = .33, adjusted 1. One of four with Holm correction. Exact upper tail, with chance from the 200 texts most similar in plain names and length. Power .22 at the same rate.

- **No reliable support.** [Is a name written as one letter before another found in plain writing in the same text?](name-code/README.md) 2 of 33, with 3.0 expected. The development half had 6 of 35 against 2.6, mostly from Ḥá before Sín. No, p = .85, adjusted 1. One of four with Holm correction. Exact upper tail, with chance from the 200 texts most similar in plain names and length. Power .30 at the same rate.

- **No reliable support.** [Does “A before B” give the order in which the same text writes the name plainly?](name-code/README.md) 42 of 51 texts, with 40.2 expected. Most pairs, such as Muḥammad-‘Alí, are far more common in one order, so chance already gives the coded one. No, p = .33, adjusted 1. One of four with Holm correction. Only texts with one of the two orders were counted.

- **No reliable support.** [Does the scribe of INBA 29 write the short middle word at the other two gates with a doubled root?](names-photographs/README.md) Not borne out: neither place resolved, and no reader saw the short form. First-mode openings of الأضرر (p. 108) and الأظلل (p. 549); the middle word after the first «انه كان» Two places; no test of significance was planned. Hit needed both readers to give ضارا or ظالا

- **No reliable support.** [Can subject alone fix the direction in an earlier commentator?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md) Two readings within one discussion. Siyyid Kāẓim uses throat and lips as forecast but also describes appearance and concealment. Descriptive comparison. Both orientations in SK004 ¶250. One known four-clause frame in SK125.

- **No reliable support.** [Can the ordered quartet predict a neighboring name in another work?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/ranks.md) The extension stops at the elements. Two BB records contain the four elemental names. Neither supplies the expected next title within the rule. Descriptive comparison. Two full BB quartets, zero BH. Gaps at most twenty positions.

- **No reliable support.** [Does a motion signal tell us when to return to the first attribute?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/pen-test.md) No correct return on the marked starts. Under the short gap rule the cue selects a small subset in each direction. No selected start recovers the intended third name. Descriptive comparison. 7 and 2 BB starts, 14 and 5 BH starts. Zero successes.

- **No reliable support.** [Do those older lists independently choose the three words of the descending example?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/catalogue.md) Initials survive better than names. The historical catalogues do not select all three exact words. Trying their own headwords added no successful triple. Descriptive comparison. No additional three-headword run in the stated tests.

- **No reliable support.** [Can the nearest cue choose ḍād or shīn better than the baseline?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/voice-and-mountain/README.md) 93 of 141 correct versus 126 for a constant. After removing paired works, the five nearest-cue rules call all 15 actual shīn positions but make 48 false alarms. Deduplication and a wider radius preserve the loss. The planned ten-point gain was missed. Repeated phrases limit the nominal randomization comparison. 93/141 versus 126/141. Nominal tail about .000002 under assignment of cases to positions. Accuracy is 23.4 percentage points below the constant. There are 701 uncalled positions of 855.

- **No reliable support.** [Does the same compact repetition and reversal recur for BR and RB or other pairs?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/land-and-lord/tests.md) The controls recover the initiating address and several unrelated turns. The close grammar rule admits some Persian prepositions. The broad rule adds a real Hardegg parallel with different sense order and false parsings. None of the four-term extensions reproduces the proposed BBRB order in BB or BH. Descriptive full-order and spelling comparisons. 476 BH and 512 BB close XXR turns across all eligible reversal pairs. Only the initiating turn after yā meets the following frame. No BBRB within 28 tokens in BB or BH under any of three forms.

- **No reliable support.** [Does the exact exchange recur under fixed spacing in the six panels?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/two-lights-and-fires/counts.md) Only the prompting occurrence gives the forward change. Other count-cued pairs give zero. Removing the cue locates other yāʾ and alif exchanges, including a slot-six change in the opposite direction. Related spellings and post hoc target choice preclude a chance probability. 13 spaced pairs at 245 other cues, zero exact changes. 60,144 uncued pairs including the original, 793 one-letter changes, five yāʾ and alif exchanges and one forward exchange at slot six. Bahá’u’lláh has 0 exchanges among 12,322 uncued pairs.

- **Inconclusive.** [Does the Báb explicitly say to replace yāʾ with alif?](ya-source/README.md) No verified instruction in the sources searched. A digital transcription of Qayyúmu’l-Asmáʾ chapter 48 reads yāʾ at a critical point. Two different manuscript images have bāʾ. The passage describes earlier knowledge of the Book.

- **Inconclusive.** [Do the same title and number predict a name in the Báb’s correspondence?](constraints/README.md) Three predictions, one qualified editorial corroboration and two unresolved. The family letter has 92. A note identifies Muḥammad but prints 91. We found no independent copy spelling out the predicted word in place.

- **Inconclusive.** [Can the past verb give the exact future verb in each pair?](nineteen/README.md) The mechanical spelling change recovered 13 of 19. It gave six of seven and seven of twelve forms in the two runs.

- **Inconclusive.** [Does the day prayer supply the complete Arabic attribute on the eve?](nineteen/friday.md) 17 of 28 complete forms and 8 of 9 in a related excerpt. The longer comparison missed its 24-word threshold. The shorter met its eight-word threshold.

- **Inconclusive.** [Does another passage explain the nine between وحيد and واحد as an exchange of yāʾ and alif?](one-and-he/names.md) Both names and nine, with two bāʾ readings. Four overlapping windows in BB00016 paragraph 11. The manuscript spelling is unresolved. Substitution alone fails to give the word.

- **Inconclusive.** [Does BB00342 direct a reader to take the first, last and middle of ‘Alí-Muḥammad?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md) Two copies support the middle position, two transcripts repeat the last. Of 367 seven-letter forms in the prior name pool only علي محمد supplies عدم. Three odd-length forms do.

- **Inconclusive.** [Does reversing triangle and square in BB00032 specify Muḥammad-‘Alí?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md) Both name orders appear later in the same answer. Of 182 four-plus-three forms, the total 202 leaves two. The exact reverse is an extra assumption.

- **Inconclusive.** [Do the soft and extended alifs and two points in BB00006 give يا باب?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md) No explicit resolution in the next three paragraphs. The rival يا هو also lacks a local explanation. Both examples of يا باب in the BB search continue with الله.

- **Inconclusive.** [Does the pair-reversal test extend to other chapters?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/araf-survey.md) Only the motivating chapter generated the forecast. There were 176 headings, 78 eligible with strict divisions and 84 with looser boundaries.

- **Inconclusive.** [Will a displaced verb identify another absent word?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/araf-survey.md) No independent proposal in 1,872 bare and 2,228 suffixed candidate triples. The original missing عند was recovered. The suffixed control found BH02622.

- **Inconclusive.** [Can the first title predict the other title after a change between He and Thou?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) Zero switches predicted correctly in three forward cases and one in five reverse cases. After omitting all 41 maximum-path records the results were 0 of 3 and 1 of 4. Every actual ending counted.

- **Inconclusive.** [Will a different sequence of intervening titles allow the same reversal to predict an ending?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) One of seven and zero of five. Removing all maximum-path works gave 1 of 4 and 0 of 4. A target outside the list remained a miss.

- **Inconclusive.** [Do reversed invocation pairs and a return worth 176 recur?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md) A printed example with few comparable neighbors. BH09398 and BH09961 reverse two names in their openings. The second closes with المهيمن worth the same as الاقدم. No other three-way example met the conditions.

- **Inconclusive.** [Does the sequence inside otherwise identical opening lists add information?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md) Few comparisons can distinguish orders. Among 77 AQA pairs with identical title multiplicities only eight pairs could change when exchanging observed permutations within the book.

- **Inconclusive.** [Does the next list of names spell the full opening formula in every version?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/names.md) One printed list does. The order differs at six and seven. Taking the vocative as an initial at both sites merely moves a miss in Cambridge.

- **Inconclusive.** [Does the cross-reference uniquely identify a person?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/witr.md) It narrows a reading without identifying anyone. Single dāl gives 602. Spelled dāl gives 571. The difference between these counts equals the article.

- **Inconclusive.** [Do other lengths preserve the order of the two titles across constructions?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md) Most decisive cases agree. Keep lengths other than fifteen and count possible orders both ways. One matched pair appears in both orders.

- **Inconclusive.** [If differences at either end are permitted, where is الأمنع absent?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Two other comparisons with the same final pair differ at the first epithet. Include all positions. Distinguish an alternative spelling pair from a single observed shorter counterpart.

- **Inconclusive.** [How specific is the assignment of four months?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/gate-month.md) Two assignments return the quotation alone. Reversing either direction or cutting the year after 19 changes the result.

- **Inconclusive.** [Does the same score settle the seven-name reading?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/gate-month.md) The standalone reading ties with many others. The additional title has no calendar step or vertical partner among these words.

- **Inconclusive.** [Can reserving the calendar endpoints reproduce six and seven?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) The visitation allows both known readings. The longer prayer permits the six but keeps the extra name ahead of Arfa‘ for the seven.

- **Inconclusive.** [Can a fresh pair test the direction between neighboring units?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) Only I.11 and II.11 provide evidence. The correct order occurs in BB00096 ¶16 and is supported by INBA 58. One pair cannot establish the rule.

- **Inconclusive.** [Can the start of an uninterrupted invocation change the answer?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md) BH00996 changes slot number. The title in the preceding paragraph moves the apparent third transition to fourth. Its source word denotes month four.

- **Inconclusive.** [Do openings by the Báb use a word from the root of the recipient’s name?](recipient-names/README.md) 26 of 158 texts, score 55.9 against 16.6. Some matches are address lines that name the person. The invocations that remain concern about four people, chiefly ‘Aẓím and ‘Abdu’l-Karím.

- **Inconclusive.** [Do the verses on the coming one that the Báb quotes from Akhláṭí give the name ‘Alí-Muḥammad?](bab-answers/README.md) مح joined to مد gives Muḥammad. The step for ‘Alí gives 121 and not 110. The Báb says in BB00090 ¶18 that هو multiplied by itself shows ‘Alí. Three typed copies and one photograph were compared. “After Rá’ and Ghayn” is 1200.

- **Inconclusive.** [Is the letter Wáw as a meaningful “six” a key of both authors?](two-men/README.md) In 5 of Bahá’u’lláh’s 7 texts that give it a meaning, and in 4 of the Báb’s 28. Both predictions were met as worded, but the wording was too loose. The Báb’s four are hours, stages, names and a six like John’s. The riddle of the alif between two Wáws is in six texts of Bahá’u’lláh’s and in none of the Báb’s.

- **Inconclusive.** [Do the typed triplets of the names-order rule stand in the photographs of INBA 29, or could an editor have regularized them?](names-photographs/README.md) Seven of eight resolved typed hits stand; one is written in the short form. Ten randomly drawn first-mode openings with the exact typed triplet

- **Inconclusive.** [Do new blind readers repeat the earlier collation of four exceptions in INBA 29?](names-photographs/README.md) Agree at two, disagree at two, so the protocol’s stop rule applied. Manuscript pp. 132, 170, 383 and 535 of INBA 29

- **Inconclusive.** [Is the name fourteen above Áminah’s actually ‘Alí?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/aminah/README.md) A supported candidate. The title precedes two men named ‘Alí elsewhere, and another passage relates ‘Alí to 110. Neither supplies the entire substitution in BB00014 ¶93.

- **Inconclusive.** [Does reference to a human or pentagonal form explain the other orientation?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md) Five further Báb cases fit. The five use hāʾ outward and wāw inward. There is no additional BH site to disentangle authorship from subject.

- **Inconclusive.** [Do the first representatives of 200, 20 and 2 occur together in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/pen-test.md) One filtered match. Two other attributes intervene. Keeping whole predicates together makes a match quite ordinary.

- **Inconclusive.** [Does the order starting with Lāhūt distinguish the authors after accounting for repeated prayers?](https://github.com/empyrien/wordofgod/blob/10caf9b48c95d56fd5f79bb89c8662249bf6d2e8/research/four-realms/README.md) A difference too uncertain to generalize. The first representative spans gave 6/11 in Bahá’u’lláh and 20/68 in the Báb. Counting all recurrences of one book separately would make the comparison look far stronger.

- **Inconclusive.** [Is the reversed order of effacement and sobriety visible in the sermon?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/petition-words/four-words.md) The decisive word remains difficult in the manuscript. Four words appear within 50 positions in four typed passages. The unique reflected adjective and noun order in BH00181 vanishes if word 71 is excluded.

- **Inconclusive.** [Does the Imám succession give the stated two-to-one orientation?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/three-neighbors/junctions.md) The traditional list has the proposed counts. There are two immediate ‘Alí to Muḥammad junctions and one in the other direction. The ninth Imám contributes to both directions. The passage supplies no position numbers.

- **Inconclusive.** [Does stating a word length favor one-letter changes at that length?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/two-lights-and-fires/counts.md) Rates overlap with comparisons at other lengths. The descriptive matrix uses the sixteen-word windows before and after length cues, with the seven-letter prompting case excluded. Common forms and quoted material make overlapping hits.

- **Could not test.** [Can the prayer’s specific threefold letter change be tried in other Additional Tablets?](sequence-echo/README.md) No eligible comparison outside the prayer. The prayer supplied 22 consecutive groups of three four-letter names under the repeated address rule. None of the other 874 entries supplied one such group.

- **Could not test.** [Does the Book of Names word order recur in Bahá’u’lláh’s Additional Tablets?](names-transfer/README.md) Zero exact triples in 875 entries. The scanner found 60 occurrences across 49 roots in INBA 29 when each triple had to fit on one transcription line. It found none in 914,029 words in the target collection.

- **Could not test.** [Can the three yāʾ changes be tested beyond the Long Healing Prayer in the expanded BH corpus?](partial-inventory/comparisons.md) No eligible starting triple outside BH00870. Five other records supplied 14 four-letter triplets. Each failed the starting-letter condition in at least one name.

- **Could not test.** [Can the order of heykal and hayʾa decide when shape order is ambiguous?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md) No explicit word expansion at the one discriminating location. BH00335 ¶11 reverses the relation. The other three examples do not distinguish the two new readings. The commentary sample had no directional pair.

- **Could not test.** [Do the emphatic pronouns supply other title switches?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) No eligible work in either direction. The specified لهو and لانت expressions with the same two intervening titles had no eligible source and target.

- **Could not test.** [Do the four descriptions occur close enough to compare their cyclic order elsewhere?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) No other window qualifies within 29 words. The only two wider cases are from the same visitation. Both give a different order.

- **Could not test.** [Can fresh pairs test the strict month score?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) No calendar pair remains outside the seven. The dictionary has only five mapped titles and the only possible steps use these familiar words.

- **Could not test.** [Is the third-month title present in a fresh continuation in the 27 volumes?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md) Only the original quotation qualified. INBA 31 line 139 matched the quotation in BH00033. Extra checks of attached particles found no other example.

- **Could not test.** [Can the same test use the ends of months seven and thirteen?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md) Neither description supplies a unique starting cell. The two descriptions in BB00011 ¶302 lack unique entries in the indexed titles.

- **Could not test.** [Do the letters of a four-letter name take fire, air, water and earth in order in passages outside the recipe that gave the rule?](letter-recipes/README.md) No passage met the conditions fixed in advance. Of 155 passages none names a four-letter word and gives elements to two of its letters in the same paragraph. The word is named elsewhere, or has two or three letters.

- **Could not test.** [Does the place of a letter in the word predict its element better than the older fixed table does?](letter-recipes/README.md) No passage met the same conditions. The words noticed afterwards are listed in a separate row.

- **Could not test.** [When the Báb explains the letters of a word as God, Muḥammad, ‘Alí and others, do the letters follow the order of rank?](letter-rank/README.md) Four usable words where the protocol asked for five. Seven pairs of letters are in the order of rank and one is reversed, in كن.

- **Could not test.** [Do the letters follow the order of rank when Bahá’u’lláh explains them?](letter-rank/README.md) One usable word where the protocol asked for five. The word is الم in BH00020, the commentary that raised the question. Two pairs are in order and one is reversed.

- **Could not test.** [Does the rule of initial letters hold for the Báb’s place letters?](place-letters/README.md) Six of 28 texts have an independent answer, too few for a test. Read in context, Ṣád is Iṣfahán in three texts and Fá’ is Shíráz or Fárs in three.

- **Could not test.** [Do three title forms in Bahá’u’lláh supply an independent named or numerical comparison?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/aminah/README.md) No qualifying comparison. The two title hits do not introduce an explicit name or equation. BH00097 separately explains the traditional group of fourteen and four.

- **Could not test.** [Can all three names form the same series in another work?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ladder.md) No independent opportunity. The two occurrences of the rarest name in BH do not give a joint opening.

- **Could not test.** [Does another complete alphabetic invocation repeat the two particular names?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/thirty-names/tests.md) No second eligible invocation. The paragraph scan and whole-record replay search three explicit markers. Bahá’u’lláh offers lists with enough calls only after crossing paragraph boundaries. A separate search finds the two written forms together in a tablet with a geographical address.

- **Could not test.** [Does Bahá’u’lláh supply an eligible pair after the seven-letter cue?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/two-lights-and-fires/README.md) Its one cue supplies zero pairs. Within sixteen words after the cue, the plan requires two seven-letter words with exactly one intervening word. The nearby names occur before the cue.

- **Observed.** [Do five names associated with the Promised One in the Persian Bayán recur in order in the Long Healing Prayer?](five-attributes/README.md) All five occur in a cyclic rotation. The Long Healing Prayer places Sultan, ‘Álim, Qádir, ‘Ádil and Fáḍil in that order. Earlier prayers already give the first three in order and the final two as an adjacent pair.

- **Observed.** [Does the Báb use the same forms of Majesty, Beauty and Bounty as the Long Healing Prayer?](healing-key/README.md) All six names attested in one manuscript opening. INBA 29 pp. 407–408 gives the three families with a third form between each pair. For Bounty, the prayer also uses the third form, giving the reverse of the Báb’s sequence in invocations 18, 19 and 33.

- **Observed.** [Do two invocations in Bahá’u’lláh’s Long Healing Prayer change one letter across all three names?](sequence-echo/README.md) One exact stanza pair. In invocations 18 and 33, all three four-letter names keep their positions while their third letter changes from yāʾ to alif. The same pair occurs in parallel texts of the prayer.

- **Observed.** [Can the opening epithet predict three later Arabic words in the Book of Names?](names-order/README.md) Predicted a missing word. The predicted middle word شارفا appears on manuscript p. 132 and is missing in the downloadable transcription. On p. 535 the scan supplies missing letters in the predicted middle word ذاهبا.

- **Observed.** [19-letter openings in the Book of Names](invocations/results.json) Recurring form. 240 of 264 openings have 19 written letters. The count is 76 of 89 distinct formulas.

- **Observed.** [Do lists in the prayer have the fourteen members described in its opening?](fourteen/README.md) Fourteen attributes, fourteen parallel forms and fourteen people. The second count includes two occurrences of a word with a doubled consonant. A strict six-letter screen finds twelve. The people have seven distinct given names.

- **Observed.** [Which external list predicts the order of theological terms?](order/stages.md) The BB00064 order exactly matched two of five distinct partial lists. The alternate seven-stage order matched one. The six-name order matched none. Both winning passages matter to the result.

- **Observed.** [Can ordinary pair frequencies restore a three-word order absent as a complete set in the training lists?](imagery/README.md) 66 of 131 orders recovered, including 46 with a unique maximum. A check restricted to paragraph endings recovered 36 of 64 with 27 unique correct maxima.

- **Observed.** [Do the nineteen letters of the six names in the Báb’s commentary recur as a complete group?](name-fragments/README.md) Two exact windows in BB and none in BH. Allowing articles separately gave four BB occurrences, all in the same order.

- **Observed.** [Can an address predict the final two letters of a different word in the next phrase?](parallel-composition/README.md) 11 of 93 against 2.25 expected. The 11 matches use ten distinct pairs. Four other addresses repeat in full.

- **Observed.** [Can the outer words of the two short lines in the Book of Five Modes predict what stands between them?](panj-forms/README.md) Both predicted middle forms appear in print. المشتمخ and المبتهج are visible on pp. 370–371. The printed text could be the source of the digital one.

- **Observed.** [Does the Báb ever name the nine between two cognate forms?](two-counts/nine.md) The inventory explicitly compares العالم and العليم. BB00003 paragraph 5376 names nine in the same context as 28 letters and the One.

- **Observed.** [Does the 361-verse series locate openings in the long Book of Names?](last-gate/README.md) 119 names and 85 triplets match their addresses. Among 176 headings, 77 match both features. Thirteen names match one gate later, all in unit VI.

- **Observed.** [Can another series predict the two distinct intervening names in list three?](bell/counts.md) Both predicted endings are present at positions 32 and 33. The repeated openings and the four differences in length are separate from their exact spelling. Two other positions among repeated words differ across editions.

- **Observed.** [Can the central alif and two bāʾs resolve the written word باب?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md) The Arabic Bayán gives the prefixed word, and BB00657 explicitly writes باب. BH08535 gives the counted letters and an editorial heading. Neither an address nor an identification with the Báb follows automatically.

- **Observed.** [Do the cue endings ام and ان choose the next word after انك انت المقتدر العزيز?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/cadence.md) 34/39 exact compared with 28 for the strongest fixed answer. Six العلّام and 28 المنّان were anticipated. Four المستعان and one الوهّاب missed. There were 338 possible positions before filtering.

- **Observed.** [Does the choice at 172 transfer to انه هو المقتدر العزيز?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/cadence.md) 27/30 first calls against 26 for the best constant answer. All positions gave 28/31. The choice for 13 distinct inputs was right ten times. No prediction differed from the nonnumerical BH rhyme control.

- **Observed.** [Can three ranks of al-Aʿraf supply a fourth title order?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/four-ranks.md) The proposed order is present in the longest of three readings. That page has five titles. The others have four and three. The shorter readings cannot by themselves establish the order.

- **Observed.** [Do different BH records put equal-value titles in the same expression?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge.md) 19 distinct pairs in 4,487 possible substitutions. 16,202 candidate title runs in 7,123 records yielded 5,895 cross-record matches. The two familiar titles worth 172 account for 5,684.

- **Observed.** [Do two Tablets reverse the same two equal-value names when the address switches?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge.md) BH00102 and BH01124 exchange العلّام and المنّان. The He and Thou expressions exchange endings in the inventory at paragraphs 6 and 12 against 5 and 12.

- **Observed.** [Do adjacent opening title lists recur beyond their formula category?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md) An excess in the printed AQA panel. Require the same local position group, initial word class and opening title count in shuffles. The manuscript panel does not reproduce the stricter result.

- **Observed.** [Do two readings of a repeated ten preserve the listed sequence?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/two-scales.md) Only keeping the last yāʾ gives the five letters. Dropping the first yāʾ takes the ordinary name to 1,010 while preserving the order printed in PI. A second edition has a gap.

- **Observed.** [Where can a repeated ten be restored in the five-letter inventory?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/two-scales.md) Only one spelling is attested. One restored letter, allowing all one- and two-token spellings in the other texts, leaves شيخ علي. Some occurrences are ambiguous in context.

- **Observed.** [How many of the seven comparison names have a prefix worth 130?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/remainder.md) Only Fāṭima. Two prefixes are divisible by ten. If the multiplier floats, the seven names give other single-letter differences.

- **Observed.** [Can other corpora supply the preferred order without the construction?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md) The preferred order often agrees elsewhere too. Only pairs with a decisive majority in the comparison corpus count. The shared forms can be conventional.

- **Observed.** [Does the one decisive reversal continue beyond two titles?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md) Every reversed opening leads into a third title. Compare paragraph ends with the cases followed by a further word with the article.

- **Observed.** [Does moving an inserted alif supply the next word after another هو opening?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md) One additional family gives the third word exactly. The word with the definite article is followed by its longer form with inserted alif. Move that alif to the front of the base for the third word.

- **Observed.** [Which short pairs from the Báb occur as completed triples in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md) Only the two most frequent target pairs complete. Enumerate every definite three-letter base with its prefixed-alif form. Do not require a dictionary word.

- **Observed.** [Do the same three forms occur in another order?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md) The first two terms exchange places. Test all permutations of XYZ, XاYZ and اXYZ with the article and first consonant different from alif.

- **Observed.** [Which permutations of the second invocation occur?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Three orders of the same three middle epithets appear. BH00778, BH00696 and BH05930 preserve العلي الأعلى as the final pair. Count complete words after بسم.

- **Observed.** [Do common alternate letter forms change the earlier title and suffix counts?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) The run and suffix counts are stable. Fold alternate heh and yāʾ shapes and the variant tāʾ marbūṭa. Preserve the chart and all other spelling rules.

- **Observed.** [Does the shared gate place the repeated title among the known five?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/gate-month.md) I.9 followed by II.9 puts it fifth. Only Ajmal and A‘lá share a gate. Increasing the unit by one is an assumption.

- **Observed.** [What happens with all six positions free?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/gate-month.md) Gate and month links leave two winners if the tips are the ends. Keeping the order of the tips in the longer prayer selects the quotation without supplying the four middle positions.

- **Observed.** [Do the three early months and their titles recur?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) Five short BB windows keep the circular order of the first three. Joined forms and hamza spelling affect the paired readings. There is no fourth title in these short windows.

- **Observed.** [What is the next indexed title in the first eligible manuscript pair?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md) The year-end forecast matched. Two additional blinded AI readers agreed on the phrase. A conjunction and a noun intervene. Who is speaking at this point remains uncertain.

- **Observed.** [Do openings by Bahá’u’lláh use a word from the root of the recipient’s name?](recipient-names/README.md) 425 of 5,185 texts, score 331.6 against 218.6. Examples are «الهادي» to Hádí and «الصادق» to Ṣádiq. On invocations without ‘Alí and Amín, 33 of 3,454 texts remain. The common formula with «العلي» shows no excess.

- **Observed.** [Does the Báb give a letter the same meaning from one text to another?](letter-meanings/README.md) Seldom. 84 of 318 meanings return in a second text. Alif has 56 meanings and Há’ 30. He writes that a letter “has many stations”. Bahá’u’lláh explains الم three times in one commentary, each time differently.

- **Observed.** [Does either author read a name from the order of detached letters?](letter-meanings/README.md) Yes. Bahá’u’lláh reads ‘Alí before Muḥammad from الم. Lám is the letter of guardianship and Mím the letter of prophethood, and Lám stands first. He applies this to the name of the Báb. The Báb reads the same letters as Muḥammad, ‘Alí and Fáṭimah.

- **Observed.** [Do letters that Bahá’u’lláh calls one after another in a tablet spell a name in order?](name-code/README.md) Three of the three untouched texts that could spell one. Ḥasan, Ṣádiq and Báqir. In the third, one letter stands inside a quotation. Seven other texts have letters that cannot spell a name of the table.

- **Observed.** [How many tablets spell a person’s name by called letters?](name-code/README.md) Ten of 11,661. Eight spell a whole name and two most of one. Báqir three times, Mihdí twice, Ḥasan, Ṣádiq, Muḥammad, and in part ‘Andalíb and Muḥammad. Where the catalogue names a recipient, the name agrees in all but the doubtful case.

- **Observed.** [Who is the unnamed recipient of BH00254, whose letters spell Mihdí?](name-code/README.md) Very probably the Mihdí of BH00365. Both tablets greet Maḥmúd, Muḥammad-Riḍá and Muḥammad-Ṣádiq in this order. The catalogue gives BH00365 to Mírzá Mihdí Khán of Fatḥ-Ábád, and BH00254 greets the friends in Fatḥ-Ábád.

- **Observed.** [Does the name that the scribe writes above a tablet agree with the coded name inside it?](name-code/README.md) Three named, three agree, none contradicts. Muḥammad-‘Alí twice and Háshim once. One other heading repeats the code and seven places have no name. The third name stands in a sentence that introduces the tablet, so there are two headings in the strict sense.

- **Observed.** [Do the authors explain the code themselves?](name-code/README.md) Yes, in at least three places by Bahá’u’lláh and one by the Báb. BH06472 speaks of a name that matches the number of Nabíl. BH00365 and BH11650 call a namesake of Bahá’u’lláh by the first two letters of Ḥusayn and of ‘Alí. In BB00614 the Báb writes to one whose name equals Waḥíd.

- **Observed.** [Does the Báb give the letters of other words to the elements in the same order?](letter-recipes/README.md) Yes in all three words noticed, محمد, انا and كن. ح is air in محمد and water in واحد. م is fire in محمد and earth in رحيم. The Alif of انا is both fire and water. A fixed table cannot give this.

- **Observed.** [Does either author read persons from the order of letters in another place than الم?](letter-rank/README.md) Yes. In BB00657 ¶21 the Báb gives ك to ‘Alí and ن to Muḥammad, and the reverse “in the arc of descent”. He does not say that the order gives a name. The sentence depends on reading «فالكاف» for the typed «بالكاف».

- **Observed.** [Do the authors tie the order of letters to an arc of descent or ascent?](letter-rank/README.md) The Báb does, for كن and for لا and الّا الله. No such place was found in Bahá’u’lláh’s texts. The Báb mentions the arcs at 16 places in 9 texts, four of them with letters named beside.

- **Observed.** [Do the letters in “the land of Ṭá’” and similar phrases begin the name of a town in the recipient’s surname?](place-letters/README.md) More often than chance. 18 of 72 recipients, 12.0 expected. A surname tells where a family came from, so many misses are expected. Without Ṣád the result falls to p = .096.

- **Observed.** [Do these letters fit a town written out in the same text by Bahá’u’lláh?](place-letters/README.md) More often than chance. 41 of 885, 26.7 expected. A wrong rule, the last letter of the name, gives 22 where 18.9 are expected. Groups of two or more letters carry most of the result.

- **Observed.** [Do the Báb and Bahá’u’lláh use the same letter for the Báb’s home?](place-letters/README.md) Usually not. The Báb writes the land of Fá’, Bahá’u’lláh usually the land of Shín. The Báb has Fá’ in five texts and Shín in none. Bahá’u’lláh keeps Fá’ in BH02858 and BH00327, which speak of the Báb’s life.

- **Observed.** [What does Bahá’u’lláh mean by “The Ṭá’ is in turmoil, and from the land of Fá’ My Herald has appeared”?](place-letters/README.md) He explains it himself in BH00843 ¶9, with “the land of Shín” where the verse has Fá’. The turmoil is linked there with the coming of Badí‘. In BH00173, of 1881, the turmoil of Ṭá’ is said not to have happened yet.

- **Observed.** [Where does Bahá’u’lláh’s pen name Darvísh stand in his poems?](name-acrostics/README.md) In the last couplet or the one before it in eight of 18 poems, and nowhere else in them. 18 texts taken to be poems by the investigator, typed texts only

- **Observed.** [Are the five unread exceptions to the names-order rule in INBA 29 in the manuscript or only in the typing?](names-photographs/README.md) Two are not in the manuscript, two are, one cannot be read. First-mode openings of INBA 29 preceded by typed page markers 68, 178, 208, 352 and 543; the three words after the first «انه كان»

- **Observed.** [Do two prayers explicitly enumerate the same fourteen letters as people?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/aminah/README.md) The ordered names agree. The Báb lists fourteen people with seven distinct given names. In a further copy of the second prayer the list survives and key wording is marginal.

- **Observed.** [Is the same fourteen-name roster followed by the four corners elsewhere?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md) One case in the Niʿma prayer. The given names match the prior order. No other hit immediately introduces the first corner. Four Gates are not identified as the four corners by this result.

- **Observed.** [Which letters indicate the inward and outward in Bahá’u’lláh’s Commentary on He?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md) The prediction from an earlier commentary works. The paragraph first discusses outward and inward. Then it assigns hāʾ to inward and wāw to outward, preserving the written word.

- **Observed.** [Does the Báb’s named ascent return to the first name?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ladder.md) Bahí returns after Quddús. The first rise is tenfold. The second has an additional eighty, the value of fāʾ. The connection to eighty is explicit and the equation is an interpretation.

- **Observed.** [Can the two groups be read off an invocation of fourteen people?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens.md) First and later appearances agree. Separating the seven first occurrences from the seven subsequent ones preserves the complete order inside both lines.

- **Observed.** [Does an older list preserve order among names sharing an initial?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/catalogue.md) Strong agreement with a traditional enumeration. In the al-Majlisí comparison the eight shared bāʾ entries differ by one exchanged pair. Other initials show different operations.

- **Observed.** [Can اسمائهم serve as a subject in the spelling of these texts?](https://github.com/empyrien/wordofgod/blob/448d885259c81afbb22ca621a8f214353bb54524/research/explanations/fragment.md) Yes, including in Bahá’u’lláh’s own prose. The provisional printed text and official parallels have the disputed form in subject position. The standard modern carrier of hamza is an unreliable veto here.

- **Observed.** [Do eligible spellings put ḍād before shīn?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-two-bows/README.md) Both author panels met the direction criterion. The test takes the first same-shape pair within 19 positions per work. Excluding conjunction-only pairs and spellings containing the two motivating nouns leaves the preference intact.

- **Observed.** [How often do name-token windows reproduce the known succession?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-signs/tests.md) Eleven strict matches in the Báb. Every match was in a different work and spanned at most 150 tokens. Skipping a name after a patronymic particle changes which windows are eligible.

- **Observed.** [Does the visible Imám list contain a fifth ‘Alí?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/one-more-ali/sources.md) Three longer readings give the anticipated insertion. In BB00008 ¶207 the shorter INBA line lacks the ‘Alí immediately before Ḥasan. Princeton 40, Princeton 2 and Tehran 6014.C have it in the text. Two longer witnesses supply the third name above the line.

- **Observed.** [Does the prayer omit the Muḥammad before Ḥasan?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/one-more-ali/README.md) Three witnesses give the expected five-name ending. BB00096 ¶11 gives the complete roster of fourteen after this deletion. A second reader confirmed the four sites’ name order. The last conjunction in Princeton remains unclear.

- **Observed.** [Does the initial-order detector retrieve older explicit alphabets?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/thirty-names/tests.md) A full abjad list and two near matches. SA058 gives the whole abjad sequence through a repeated marker. The two near matches have variant or editorial readings. Most whole-pattern rows trace back to the same prayer.

- **Observed.** [Do the two nouns agree in six written positions?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/two-lights-and-fires/README.md) Only slot six changes. In BB00002 ¶2189 the article makes both nouns seven letters and one word intervenes. Three manuscripts agree on yāʾ and alif at slot six. The first yāʾ’s doubling belongs to a different position.

- **Observed.** [What numerical operations accompany the written name of hamza?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/all-records/README.md) The joint cue finds one numerical omission and the concordance finds other uses. The accepted cue hit is Bahá without hamza in BH00004. The other joint hit concerns spelling names and an incidental phrase. BH00060 assigns hamza six by its shape in sites outside the operation flag.

- **Observed.** [Who comes between al-Ḥasan and the Qāʾim in BB00054?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/series.md) The intervening name is al-Ḥusayn. Princeton has the specified comparison with the unbent alif. Another list in the letter agrees through four positions and then diverges.

## Calendar order and groups of nineteen

**When to revisit.** Establish the passage count in the witness and an independent reason to align the units. Freeze the starting position and boundaries before measuring.

- **Exact prediction missed.** [Is the projected expansion of nineteen prayers written out in five-word clauses?](last-gate/extracts.md) No written square found. Exact five-token spacing within records of the pinned BB and BH inventory, using the pairs of BB00003 paragraph 5361.

- **Exact prediction missed.** [Do the weekday prayers share a 38-word formula and an opening of 19 pairs?](bell/names.md) All seven days begin at the same word but lengths vary. BB00328 ¶2 and ¶¶5, 8, 11, 14, 17, 20 and 23. Same vocative split for every day.

- **No reliable support.** [Does the Báb’s calendar predict the order of divine names in the Long Healing Prayer?](sequence-echo/README.md) No excess in calendar order. Twelve of nineteen selected lexical families occur. Their first appearances agree with the calendar on 23 of 66 pairwise orderings in the Tasbíḥ va Tahlíl text. No excess under stanza shuffling. The shuffle mean was 32.29 and the one-sided p was .928. The calendar also showed no reliable advantage over a previously documented Dawn Prayer ordering.

- **No reliable support.** [Do eighteen sayings reflect the words of the first?](mirrors/README.md) Scattered echoes in both languages. A rule inspired by the Báb’s sun-and-mirrors image recovered 5 words in 54 Arabic positions and 26 in 72 Persian positions. No connected instruction emerged. No excess of shared words. Compared with alternative passages of similar vocabulary size, adjusted p = .8480 in Arabic and .7904 in Persian.

- **No reliable support.** [Do the first seven names identify the later words of the alternate blessing list?](paired-invocations/README.md) Eight of 35 attributes in three visitations. Seven were exact written forms with the article. Standard calendar order scored zero at those positions. Below the required 75 percent. A separate 44 calendar continuations gave 67 of 462 positions. Missing positions counted as failures.

- **No reliable support.** [Can the short weekday prayers or the seven action stages identify the longer prayers without headings?](weekday/days.md) Both assignments fail. The correct alignment gives two points with the short prayer and one with the sermon. The sole unique day in the second test depends on a different sense of the same spelling. Two exact permutation tests. 3,912 and 3,216 of 5,040 tie or beat the calendar. Both adjusted probabilities equal 1.

- **No reliable support.** [Does láhút fill the exceptional position in a second complete series of seven domains?](weekday/letters-results.md) No complete instance. The short prayer of Bahá’u’lláh has neither the three predicted intervening words nor an explicit day ordering. All mappings checked. At most two same-direction stage associations under any of 5,040 assignments. Five were required in each of two documents.

- **Inconclusive.** [Does the Báb’s calendar organize the couplets of Bahá’u’lláh’s Rashḥ-i-‘Amá?](calendar-poem/README.md) No positional matches. The official Persian edition has 20 couplets, so a one-to-one alignment with 19 months fails its entry condition. A published 19-couplet transcription matched zero assigned months.

- **Inconclusive.** [Can the balance followed by reckoning date the passage to the transition from year six to seven?](one-and-he/README.md) No independent local date. One of 35 broad pairs has year vocabulary. The annual wording in the answer to Azghandí is uncertain in the image.

- **Inconclusive.** [Does Abhá occupy the eighteenth place in another list of nineteen?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md) The other sequences lack Abhá altogether. Using a fixed stop list, BB00011 places Abhá at eighteen. Its word sum and its year name agree by construction. The list length changes under two plausible conventions.

- **Observed.** [How far does each of four orders of attributes run without interruption?](paired-invocations/README.md) Nineteen positions in the Báb and four in Bahá’u’lláh. After removing four sources, BB00011 and BB00096 still have complete calendar runs. The seven-position cutoff missed shorter quotations.

- **Observed.** [Do the days after the three letters of ʿAlí carry the four letters of Muḥammad?](weekday/days.md) All four letters in place. Princeton 30 shows the four letters in sequence. A one-day shift recovers five of the six additional stage terms. One term differs.

- **Observed.** [Does the short-pair spelling occur at neighboring years?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md) The seventeenth and eighteenth years give the same endpoints. The published names are بهي and ابهي. The year list itself supplies no intermediate form.

## Quotation, vocabulary and passage retrieval

**When to revisit.** Fix the reference set and prediction on unseen passages. Compare with nearby passages and common phrases, and specify whether the target is a known reference or new text.

- **Exact prediction missed.** [Does the Báb’s model reply recur in the Kitáb-i-Badíʿ?](bayan-reply/README.md) Opening word and distinctive phrases missed. The first word and three distinctive strings predicted from the Báb’s model reply were absent at their predicted opening or search locations in the tested Kitáb-i-Badíʿ text. The separately attested Qur’ánic formula has a different evidential status.

- **Exact prediction missed.** [Do the words changed by the Báb in six Qur’ánic paraphrases point to text in Bahá’u’lláh?](changed-words/README.md) All six positions empty. For these six allusions, neither the nine altered five-word windows nor their nine Qur’ánic counterparts occurred in the 875 Additional Tablets entries searched under the stated normalization.

- **Exact prediction missed.** [Do the next sections repeat sixteen endings under each of two suggested formulas?](panj-forms/README.md) Neither series appeared. BB00005 paragraphs 1221–1304, openings سبحان الله and الحمد لله, with optional قل

- **Exact prediction missed.** [Does the new ولله series in BB00296 continue in the calendar order?](paired-invocations/README.md) None of fifteen later positions matched. BB00296 from paragraph 32 through the end, after بهاء جلال جمال العظمة

- **Exact prediction missed.** [Does Qur’ánic sequence place the long address only at the end of chapter 53?](text-families/endings.md) Princeton and Bayanic both give it in chapters 50 and 53. Exclusive placement in chapter 53 in the tested witnesses.

- **Exact prediction missed.** [Does a closing paraphrase anticipate the next chapter five more times?](text-families/endings.md) Zero of five word pairs came one chapter early. A uniform one-chapter advance for five closing pairs in Princeton 41.

- **Exact prediction missed.** [Can two verse references carried over from the Fifteen Letters predict a third?](third-letter/sources.md) Zero of 170 outside the Seven Valleys. Fifteen Arabic letters and the pinned two-author inventory, first eligible four-word target completing a triple across at least two surahs within the stated windows.

- **Exact prediction missed.** [Do three matching pairs in reverse order predict a fourth?](word-chains/README.md) Zero of ten proposals. Constant steps of one to five, centers at most sixty positions apart, on 5,820 remaining BH records.

- **Exact prediction missed.** [Can the exact six-word promise locate its source in the Báb’s texts?](two-counts/readings.md) No exact BB match. The wording quoted at BH00132 paragraph 20 searched in the pinned 651 BB records.

- **Exact prediction missed.** [Does the order of al-ʿAdīla give the remaining eight gate headings?](one-and-he/stages.md) Zero of eight at the predicted numbers. Fixed topics for II.12–19 after the gate on resurrection in the Persian Bayán, Arabic Bayán and Haykal-i-Dín.

- **Exact prediction missed.** [Can six shared endings in BB00411 recover the remaining seven in the Súriy-i-ʿIbád?](one-and-he/recitations.md) Zero of seven. BB00411 paragraph 2 after token 36, four-token steps and ordered gaps up to fifteen.

- **Exact prediction missed.** [Does the ʿArafa prayer in Iqbāl preserve Q 40.65 and yield 34?](friday-counts/README.md) Both checked versions skip Q 40.65. Q 2.163 through Q 73.9 in Iqbāl pp. 380–381 and II pp. 132–134 compared with Biḥār 95 pp. 249–251.

- **Exact prediction missed.** [Do at least two of five fixed eight-word continuations in QA 96 recur at the same anchors in QA 101?](verse-spans/results.md) Only one full continuation. First eight normalized words after the winning fragments of Q 8.45, 47, 64, 65 and 72 in chapters 96 and 101 of BB00002.

- **Exact prediction missed.** [Do two counterparts advance without exception over at least eight alternating stretches?](verse-spans/controls.md) No strict six-word example. Twice occurring six-word strings outside the Qurʾān, at least 40 words per counterpart, two spans each and no overlap or reversal. QA chapters and 900-word BB and BH blocks.

- **Exact prediction missed.** [Does Sarráj recover the whole long interval in BH01931 or its longest additional string?](parallel-tablets/persian.md) Neither is exact. After normalizing, require equality between anchors 13 and 14 or an exact occurrence of the fixed 74-letter insertion in the target interval.

- **Exact prediction missed.** [Is BH03626 the other quoted letter to ‘Alí or the promised book?](attestations/controls.md) Neither forecast supported. Or 15710 f. 249b in the inventory against AB00005 ¶95. A fulfilment had to explicitly mention the earlier promise and present dispatch.

- **Exact prediction missed.** [Do the source verses predict additional wording in the longer gates?](copy-orders/roots.md) No hits at the available targets. Ten specified phrases at the matching BB00003 headings. Missing gates VII.15–16, IX.17, XIII.10–11 and XVI.11–12 were excluded from scoring.

- **Exact prediction missed.** [Is a fourth future declaration present in the manuscript of the verses for a child?](bell/names.md) The manuscript also has the short reading. INBA 29 p. 596, between the clause about glory and the clause about sanctity. The test required a specific full future parallel there.

- **Exact prediction missed.** [Do the four weekday praises after Saturday follow the proposed four Qurʾānic openings?](weekday/days.md) None matches exactly. Five named probes within 180 normalized letters of BB00062 openings after removing the basmala.

- **Exact prediction missed.** [Does replacing both third-person references by the first person recover the fourth station?](weekday/voices.md) The fourth statement changes form. Exact wording and position in BH01401 paragraph 6 and the secondary forecast in BH00434.

- **Exact prediction missed.** [Does the familiar saying restore the Báb’s last word at the same three pronoun pairs?](weekday/voices.md) A different word completes the sentence. Word after the final conjunction and first-person pronoun in BB00002 paragraph 1890.

- **Exact prediction missed.** [Does changing the predicate of the testimony to مظهر امره preserve the exact predicted subject?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md) Zero of three mechanical matches gave عليا قبل محمد. The three matches in the defined one-to-eight-token subject screen ending مظهر امره lacked the predicted expression.

- **Exact prediction missed.** [Does the shorter work give nineteen corresponding responses?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md) Fifteen including the alternate wording. Nineteen responses in BH11879 in the selected editions, allowing the stated alternate form.

- **Exact prediction missed.** [Does the related letter identify the pictured design by its passages?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) No section matched. Only the four specified sequences from the eight-band example against BH11677 under the circle plan.

- **Exact prediction missed.** [Can the first three titles of the longer prayer predict the following six?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md) Both attempts diverged in the first additional triple. Other maximal runs beginning المكنون المخزون المصون with grammatical stops in the stated original-language collections, requiring exact continuation.

- **Exact prediction missed.** [Does Bahá’u’lláh reuse any of the 55 Qur’ánic phrases that the commentary on Joseph changes by one word?](changed-word-reading/README.md) None of 55 in 11,661 texts. For the 55 qualifying one-word changes in the typed transcription of INBA 3, no changed five-word phrase occurs in the 11,661 eligible original-language texts of Bahá’u’lláh in the Partial Inventory collection at commit c6ce6b9.

- **Exact prediction missed.** [Is every wording found only in the quotation absent from the two photographed copies?](quotation-copies/README.md) One of four is present in both. Four places in chapters 29 and 57 where the quotation differs from both typed texts, read in Princeton 41 images 48 and 98 and Bayanic images 47, 101 and 102.

- **Exact prediction missed.** [Does Princeton 41 differ from the quotations at no more than half as many places as INBA 3?](quotation-copies/README.md) Eleven places against fourteen. Eleven quoted stretches of chapters 4, 24, 28, 29, 30, 54, 57, 58 and 93 in Princeton 41, as two language-model readers transcribed them, against 18 quoting passages in the Partial Inventory collection at commit c6ce6b9.

- **Exact prediction missed.** [Does the printed Kitáb-i-Badí‘ have «اجبناك», as typed, in the Báb’s promise to ‘Aẓím at ¶224?](badi-print/README.md) No: both readers read «أجبنا», without the kāf. Typeset edition of the Kitáb-i-Badí‘ (BH00004) in the project’s local sources, which names a manuscript in the hand of Zayn al-Muqarrabín as its source; edition pp. 55–56, 86, 135, 154–155 at ¶¶224, 346, 532 and 608 of the pinned Partial Inventory text

- **Exact prediction missed.** [Does the Persian section of each day rhyme least?](five-modes-rhyme/README.md) Miss: mean rank 3.71 of 5, one-sided p = .044, above the corrected limit of .025; the four modes after the verses are close together. BB00005 (Book of Five Modes), pinned Partial Inventory text, ¶¶2–1566: twelve days of five sections, 1,494 paragraphs measured; the afterword, the الاظهر fragment and the register excluded

- **Exact prediction missed.** [Can we assign colors to the four rivers simply by position?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md) Honey and wine exchange places. BB00041 ¶¶65–67 against the direct assignments in BB00008 ¶193 and INBA 69 p. 216.

- **Exact prediction missed.** [Do the three evenly spaced nouns in BH01697 form the predicted four-faculty paragraph?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/parallel.md) The heart belongs to the earlier sentence. BH01697 ¶2 with positions 61 and 93 and a fixed comparison of the seven preceding words.

- **Exact prediction missed.** [Does the first Tablet to Salmán prescribe the literal reverse or the predicted replacement?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md) It describes removing negation. First Tablet to Salmán, next lines after the discussion of priority

- **Exact prediction missed.** [Does the mention of speaking lead to speech, sight and hearing in reverse?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md) The strict repeat is absent. BH00020 ¶48 following the three verbs

- **Exact prediction missed.** [Does the reversed triple of motions extend to a reversed quartet?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md) The fourth motion remains last. BH00952 ¶¶8–9 against Q 34:2 and Q 57:4

- **Exact prediction missed.** [Does Násút follow the mirrored sequence of realms?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/lists.md) The continuation says and above that. First Tablet to Salmán ¶39, following second Malakút

- **Exact prediction missed.** [Do two other works give the four acts at a change of gesture?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md) Only a partial match. BH00071 and BH01536, same four acts with the specified gestures

- **Exact prediction missed.** [Does the same point and origin expression precede the river and motion quartets?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md) The proposed cue is absent before the rivers. BH01787 before the four river nouns

- **Exact prediction missed.** [Does the surrounding context supply the missing milk and a fourth comparable member?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md) There are three liquids. BB00009 ¶524 and the immediate context

- **Exact prediction missed.** [Do at least four exceptions continue with to Him you return?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md) None does. The seven strict BH failures after then

- **Exact prediction missed.** [Does the second center continue with the word first?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/life.md) The next words are in the house of. BH00595 after the selected حيوتك

- **Exact prediction missed.** [Can the two following titles be supplied in BH03547?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/palindromes.md) One right, one wrong. Following both 222 expressions in BH03547

- **Exact prediction missed.** [Does the phrase اول مرة reliably announce the return to Sixty?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dates.md) The new case misses the cue. All three dates within one paragraph. Test اول مرة within five words before Sixty in the wider search. BH02033 in Reference Library paragraph 2337.

- **Exact prediction missed.** [Does the earlier text have the predicted extra preposition or omit Last?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/mirrors.md) Neither forecast fits. BB00005 paragraph 935 and the shorter citation in BH01771 paragraph 4, including the preposition before the final Inward.

- **Exact prediction missed.** [Does adding five to each day predict the subjects and stones at gates 11 and 12?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/stones.md) The offset fails without an omission. The Five Modes and the Haykal al-Dīn. Compare days 6 and 7 with gates 11 and 12 under a fixed shift of five.

- **Exact prediction missed.** [Do the next cups continue with the predicted devotional acts?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/transfer.md) The second and third diverge. BB00004 paragraph 139. Second and third cups in sequence after paragraph 138.

- **Exact prediction missed.** [Given another repeated group of three nouns, can we anticipate their modifiers?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/opponents.md) No complete line recovered. BH00500 paragraph 12 and BH11130 paragraph 8. The six words immediately preceding the three selected nouns.

- **Exact prediction missed.** [Are all six paired nouns in the prayer present in reverse in the comparison Tablet?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/one-temple.md) Only part of the set is there. BB00096 paragraph 18 and BH02437 paragraph 5. The six definite dual nouns and their order at first occurrence.

- **Exact prediction missed.** [Does a reversed blessing in the Tablet of the Maiden repeat the predicted words of witnessing?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/temples.md) The speaker’s role changes. BH00454 paragraph 4. Words after the opposite order of the two blessings, following movement to right and left.

- **Exact prediction missed.** [Is the missing relation between recognition and proof present with the same luminary?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md) Neither direction occurs. Exact forms in the BH panel with سماء and بنير and the two specified nouns in either order.

- **Exact prediction missed.** [Is a separate conjunction the next token in at least six of eight sky passages?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md) None of the eight. Eight specified BH sky occurrences with the luminary or sun. No split prefixes.

- **Exact prediction missed.** [Do utterance and recognition exchange in another setting outside sea and sky?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md) No qualifying exchange. Distinct words and matched heads outside the sea, pearl and sky families in BH.

- **Exact prediction missed.** [Does the partner predict both words across the paragraph break?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md) Same root, different form. First two tokens of BH08445 ¶3 immediately following the exchange.

- **Exact prediction missed.** [Do mention and recognition choose the right noun in the additional works?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/nouns.md) All first switches missed. First marked noun by work with the eight-place lookback.

- **Exact prediction missed.** [Can both members be placed when the opposite pair is promised?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/nouns.md) Neither order recovered. Only the two supplied nouns and stated surrounding triggers.

- **Exact prediction missed.** [Does a world of one noun predict a people of the other?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/five.md) Neither form of the trigger worked. Given the realm and next qualifying people in the fixed window.

- **Exact prediction missed.** [Does the first sea or rain clause supply the proposed next clause?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/rain.md) The opening failed. First predicted words at the specified second clause.

- **Exact prediction missed.** [Can we recover both words of praise in opposite directions in the strict group?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/praise.md) Neither full pair transferred there. Both named positions and the strict prior-exposure rule.

- **Exact prediction missed.** [Can the rising verb and its subject both be forecast at a new horizon?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/horizon.md) No complete answer in six stricter paragraphs. Two exact words in each of the six fixed windows.

- **Exact prediction missed.** [Do four new places after the long form supply the word worth 110?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/thousand.md) Neither the word nor another 110 appeared. Stated new cases after the long form, retaining all original readings.

- **Exact prediction missed.** [Do the Báb’s common complete responses also supply the words of those strict requests?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/README.md) No complete response. The four learned responses at each length, with no additional predictors.

- **Exact prediction missed.** [If the initial changes by 390, can the object ending be copied?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/README.md) The object differs. Only the two following words and the BH request comparison.

- **Exact prediction missed.** [If the preceding word must match but can be any word, are there strict successes from the Báb?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/paired.md) Three misses. The identical preceding word and a fixed suffix change with a BB source.

- **Exact prediction missed.** [Can the name after the key supply the opening verb and the next two words?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/requests/paired.md) No full reading on the trial works. The exact key and name constructions with room for two continuation words.

- **Exact prediction missed.** [Does the specific beginnings and ends pairing recur in two other works?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/petition-words/two-names.md) No repetition of the stated pairing. The specified beginnings of self-subsistence and ends of holiness pairing failed to recur across the 80 comparison pairings in the two panels.

- **Exact prediction missed.** [Does the shared four-word opening predict the next four content words?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/first-and-last/continuation.md) None appears at its assigned position in the inventory and reproduced page. The positions following the shared opening in BB00055 ¶31 and inventory BB00005 ¶282 were fixed for two heads and two attributes. None of the four assignments matches in the inventory comparison, which the reproduced and typed Panj Sha’n readings support. The Princeton attribute differs.

- **Exact prediction missed.** [Does the literal seven-echo pattern recur in Bahá’u’lláh’s inventory?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-gates/counts.md) The specified screen finds zero runs even of two. In 11,417 Bahá’u’lláh representatives, the defined echoed-noun construction yielded no two-unit run and therefore no seven-unit run.

- **Exact prediction missed.** [Does the selected parallel also have the seven preceding nouns?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-last-two/counts.md) Zero of seven expected bare forms. The seven bare headwords from BB00082 ¶3 were predicted before the stages in BB00298 ¶8 under the stated inventory normalization.

- **Exact prediction missed.** [Do the last two nouns predict the two second-person verbs in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-last-two/counts.md) Both known opportunities missed both verbs. BH00634 ¶¶2 and 11 lack اجلت and نزلت in the predefined slots after the verified stage nouns under the fixed tokenization.

- **Exact prediction missed.** [Do either direction’s six remaining sign forecasts fit the neighbouring domes?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/triangle-and-fish/domes-plan.md) Neither ordering yields a new sign at its expected position. The six predicted signs in each orientation miss their designated major domes in the specified contiguous subseries of SK006.

- **Exact prediction missed.** [Does the answer to ‘Abdu’l-Jalīl enumerate the six specified classes?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-paradises/tests.md) The named taxonomy occurs in Hā instead. The specified order of prophets, humans, jinn, animals, plants and minerals is absent from the checked answer BB00318.

- **Exact prediction missed.** [Does the rest of the answer to ‘Abdu’l-Jalīl name all seven recognitions?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-paradises/tests.md) The forecast gives scattered terms and no list. The proposed ordered recognitions are absent from BB00318 ¶¶8–17 under the stated checks.

- **Exact prediction missed.** [Does the earlier literature explicitly arrange seven letters across three levels?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/before-and-after-seven/README.md) The one known text applies three worlds to every letter without arranging rows. SA058 ¶117 was predicted to enumerate all seven letters at each level in succession or to prescribe three rows of seven. It lists the seven names in letter order and applies the same three worlds to every letter in one general statement.

- **Exact prediction missed.** [Does the longer paragraph 9 clause use either predicted wording?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-third-clause/README.md) Both exact forecasts missed. The Bayanic witness for BB00063 ¶9, scans hujat04–05, contradicts قدر إلا ذات قدره and قدرة إلا ذات قدرته under the stated comparison.

- **Exact prediction missed.** [Does Persian pass the same immediate-join check twice?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/swapped-endings/audit.md) Replication missed. Immediate Persian swaps in the two reserved panels under the fixed lower-bound rule. This does not exclude other Persian reading tests.

- **No reliable support.** [Can Persian exposition identify the same-numbered neighboring Arabic Bayán gate?](bayan-gate-retrieval/README.md) 4 of 9 reserved gates retrieved from three candidates each. The exact-word rule retrieved 8 of 15 development gates. In the reserved ninth unity some matching chapter numbers concern different subjects. Exact local permutation p = .333. 72 of 216 relabelings retrieved at least four reserved gates. Masking exact four-word runs did not affect that outcome.

- **No reliable support.** [Can a local object pick out the associated predicate in the praise sequence BB00445?](semantics/README.md) Neither the actual nor displaced subjects recovered a word. Two forecasters each saw 14 real subjects and 14 displaced ones with the same letter and suffix constraints. One sequence with a shared grammatical form. 0/28 versus 0/28. Omitting the uncertain label leaves 0/27 in both arms.

- **No reliable support.** [Can preceding images identify the exact words in a new series?](imagery/README.md) 8 of 621 words in the first screen and 245 of 897 in the tighter follow-up. Seven of the first eight words were already visible. In 11 fresh selected passages only one of 41 words matched. Within-author clue displacement, 9,999 permutations. First p = .4153. Follow-up p = .4662, with 246 hits for plain frequency.

- **No reliable support.** [Do corresponding alphabetic sections predict identical terminal words?](letter-streams/visits.md) One of 56 exact endings after editorial alignment. The literal split in the Báb texts mostly returns the final response. The only precise match after realignment is المستغاث. No matching terminal pair. Seven and four terminal words respectively occurred somewhere inside the corresponding sections.

- **No reliable support.** [Do eight noun and modifier pairs transfer to two other prayers after Will?](paired-invocations/README.md) Three of sixteen complete pairs. The first three pairs matched in BB00435. The specified من wording missed the entire list in BB00451. Exact word comparison. Changing the grammar to a conjunction uncovered related lists afterward. The original score is unchanged.

- **No reliable support.** [Does the sequence of seven stages return to Knowledge and Power outside the fourteen prayers?](paired-invocations/README.md) The only further match overlaps extensively with a development prayer. BB00261 shares 577 aligned words with BB00257 after excluding the entire selected paragraph in both. The two BH examples return to Persian prose. No independent confirmation. The search covered 637 further BB records and 11,661 BH records. Two examples within the cycle suggested the test.

- **No reliable support.** [Can changes learned from other Qur’ánic verses restore an interior word?](quotation-windows/README.md) 7 of 72 changes correct against 63 source matches. Six spelling differences and one conjunction. The relevant change of verb is outside the mask. Corrected one-sided probability 1. Restricting group, source word and surah gives two wins and six losses.

- **No reliable support.** [Do four source words predict how the following word changes?](quotation-windows/README.md) 4 of 97 changes correct against 58 source matches. All four changes are orthographic. Corrected one-sided probability 1. Two wins and ten losses after removing repeated groups, source words and surahs.

- **No reliable support.** [Do the two rarest eligible words from a broken verse reappear in order after eight words?](unfinished-verses/README.md) 2 of 2,261 BH pairs, both quotations. No isolated success remained. All three paired tests tie. Thirty-three trials remained after controlling for prior exposure, dependence and length.

- **No reliable support.** [Does the later series from Joseph predict Arabic in the Valley of Search?](unfinished-verses/README.md) No exact four-word matches. The transition to Love evokes the scent of Joseph in Persian. Six selected source segments. The theme was familiar before scoring.

- **No reliable support.** [Does adding one to the Persian letter number identify the Arabic passage?](third-letter/sources.md) One success in eleven after the first three. The wraparound also fails. Two Persian pages are missing. Unshifted order gives zero of eleven. Only the two specified verse locations in order qualify.

- **No reliable support.** [Can the next link in a chain of clauses predict a word in another group?](word-chains/README.md) Three of eleven, two of eight retained. Copying the word two positions back gives exactly the same successes. Adjusted paired sign probability 1. Eight successes and superiority to all controls required.

- **No reliable support.** [Does a second rare anchor in a distant passage predict the next six words?](last-gate/extracts.md) Three of 34 against four for a shorter prompt. Two BB and one BH successes. A match in the Tablet of Joseph is equally predictable from the final three prompt words. No overall gain. Three rules for selecting the second anchor without seeing it scored zero. The design selects for jumps.

- **No reliable support.** [Do the eleven topics repeat together in other passages?](one-and-he/stages.md) No full ordered transfer. The closest BH window contains eight of twelve distinct terms. At most six align in sequence. Short windows. Eleven BB and fourteen BH windows reached six subjects. The corresponding gates can exceed the length limit.

- **No reliable support.** [Can the next Qurʾānic declaration supply the next two words in a different writing?](friday-counts/sermons.md) All successes are in the same ordered litany. Four of five in BB00041 and zero of ten elsewhere. No BH pair met the unique source condition. Dependent trials. 4/15 after deduplication. Copying gave zero, the modal pair and the previous pair one each. The ordinary list order explains all hits.

- **No reliable support.** [Can ordered Qurʾānic matches choose two missing words better than local, near or reversed readings?](verse-spans/results.md) No unique ordered success. QA 66–88 gave 8 of 32, QA 89–111 gave 7 of 57 and BH gave 29 of 49. Near matches equalled or exceeded the ordered rule. No reliable advantage. All nine adjusted sign-test probabilities equal 1.

- **No reliable support.** [Can a third quotation identify the audience of the call from prison or of the answer about assistance?](attestations/controls.md) No additional named source. BH08663 supplies all eight distinguishing phrases. BH01931 and Sarráj share the other form. A Traveller’s Narrative gives the expected royal text. Descriptive search. The broader question screen returned 58 loci in 49 of 23,220 originals.

- **No reliable support.** [Is Bídábádí the friend in the short answer to Nahrí?](copy-orders/travellers.md) No positive identification. The short prayer has no such name. A separate prayer associates Maḥmúd with Nahrí. A third witness remains unchecked. Manuscript comparison. BB00564 and BB00145 checked against INBA 91, the Báb’s index and Princeton 4 where available.

- **No reliable support.** [Do adjacent names predict the direction of adjacent Qurʾānic words?](copy-orders/roots.md) 15 forward pairs and 11 reversed outside unit X. The strongest comparison keeps neighbourhoods intact and finds no reliable directional advantage. Exact unit reversal p = .216. Independent and common shuffles give .00380 and .00346. Neither passes .01 divided by six. The sole triple is a familiar description of a messenger.

- **No reliable support.** [Does the order of thirteen shared passages extend to the other passages in the same two records?](products/route.md) The extension fails. The thirteen agree but the other material often moves. The earlier tablet also breaks order. All order reversals counted. 114 of 946 pairs reversed. After masking, 64 of 406 reversed. Four of eleven exact openings in their predicted intervals.

- **No reliable support.** [Does the four-word group worth 14 recur within 25 tokens in Bahá’u’lláh’s Writings?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/evidence.md) No complete BH group. Four BB paragraphs contain all four. BH00291 paragraph 28 has three and lacks جواد. Descriptive search. A 25-token window within one paragraph, allowing an optional conjunction and article. No synonym substitutions.

- **No reliable support.** [Are عدم and حين unusually common around seven-letter signals?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md) Zero and one hits, or zero and three in the expanded screen. The first comparison had 237 signals and 5,846 window tokens. Including the extra written forms gave 242 and 6,004. No excess by the rate comparison. The wider expectation was 0.631 and 5.987. Removing two motivating works left zero and two hits.

- **No reliable support.** [Can the cue ending predict all three words after انك انت without seeing the lead?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/cadence.md) 668/2,401 complete triples, below the fixed baseline of 684. The one-letter rule gave 673 and training the two-letter predictor on the Báb alone gave 15. Unseen cues gave 62/401 versus 75. Descriptive held-out result. Compared with the most frequent triple there were 47 gains and 63 losses. First per work scored 489/1,528 against 500.

- **No reliable support.** [Does a separate list run from علم to مقت across paragraph boundaries?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md) No qualifying span. Allowed definite articles and tested words and marked invocations separately, within each representative work. Descriptive comparison on previously studied material. 617 BB and 11,414 BH representatives. Neither 19 inclusive nor 19 interior units.

- **No reliable support.** [Do other Tablets reproduce three or more consecutive names from any row or line?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md) One ordinary Persian triple without the fourth entry. The controls recover two triples in BH00132. The remaining match in BH01301 ¶7 includes a common verb and the expression light of joy. diagnostic or descriptive unless specified in the reported comparisons. One family in 11,412. 572/999 permutations match or exceed it. Upper fraction .573, Holm 1 for two channels.

- **No reliable support.** [Do the six ratio assignments survive new candidate pools or support a reading?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md) No stable order. In the larger graph the six belong to an inconsistent component. Quotation and composition boundaries matter. Local comparisons only. See the report for the test family, selection and controls.. 0 of 999 seeded samples reproduced the six, 0 of 6 complete readings versus 4 of 6 intact.

- **No reliable support.** [Do other lists of the three titles prescribe one order?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md) Five of six orders occur. BH05904 ¶5 uses 9, 4 and 6. References concern gathering or supplying texts among other purposes. Local comparisons only. See the report for the test family, selection and controls.. 21 complete lists in 19 document families among 148,554 paragraphs.

- **No reliable support.** [Do whole sentences sorted by value lead into one another?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) No advantage for numerical order. Test rare vocabulary, three-word reuse and transitions. The transition check also worked poorly on genuine neighbors. No corrected result. Smallest of 12 matched ranks .2239. One vocabulary score reached .1008 after adjustment under length-stratified controls.

- **No reliable support.** [How far beyond a match do the two texts continue in the same words?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md) No twelve-word continuation. Two forward chains agree for seven and eleven extra words inside reused quotations. All six extensions of isolated runs come from the same BB paragraph. Descriptive audit. Repeated passages are not independent trials. At 6, 12 and 19 further words, 2, 0 and 0 of 70 chains and 6, 0 and 0 of 31 isolated matches.

- **No reliable support.** [Does a matching title pair specify the next pair across works?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md) Successive matches do not exceed the controls. Compare both the full transition lists and the lists restricted to common vocabulary. Repeated formulas, overlapping vocabularies and selection from the same materials restrict inference. 1 of 170 with .730 expected, tail .5489. Filtered 5 of 31, 4.635 expected, tail .5380. No three-pair link. All four Holm values 1.

- **No reliable support.** [Is the chain stable to removing its sources or restoring excluded cases?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md) The endpoints depend on the choice of inputs. Give the vocabulary and one chain as constraints. Mask one source record at a time and compare with keeping the fifteen-letter examples. Repeated formulas, overlapping vocabularies and selection from the same materials restrict inference. Four of five links restorable. Both ends change on restoring the examples. Without BB00004 one edge remains.

- **No reliable support.** [Does choosing the more familiar closing pair improve omission forecasts beyond familiar answers?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) The advantage disappears when both possible answers are withheld. Split related BH records together. Compare choosing a more common ending with dropping the second word on the same trials. The split tests a diagnosis on previously processed texts. 156 versus 139 of 173 at first. On unseen alternatives six versus six of eight. The beginning scored four of nine.

- **No reliable support.** [Do the same two endpoint reversals and interior selection reproduce whole lists elsewhere?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) No further ordered example, even allowing one substitution. From ten take positions 2, 1, 6, 7, 8, 10, 9, or omit position 1. Also search internal windows and any other order of the same set. The test concerns one very specific order and has limited power. 28, 5 and 2 distinct final tens in BB, BH and AB, or 222, 16 and 3 under the window test. Zero exact, near or rearranged matches.

- **No reliable support.** [Do the three positions skipped in the long list fix the middle of another invocation?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) The third word disagrees. The earlier list contains الأبدع الأظهر الأقدر in the inventory. Another reading favors الأنور. BH01036 gives الأطهر. Near match seen before the comparison. Only the last form stood directly before العلي الأعلى.

- **No reliable support.** [Do repeated names separated by prose let the rule select a fresh reading?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) Neither other eligible group meets the required mean. Allow up to nineteen chart words in the same paragraph. Require the component of the repeated title to contain at least three. A nineteen-token span gives no trials. Neither miss is close to one point. Zero new sequences for the reading test. Two BB intervals meet the relaxed structure. Total less size times endpoint is +84 in BB00058 and −290 in BB00040.

- **No reliable support.** [Is the exact six-name order written elsewhere at constant spacing?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) The quotation alone has the order. The other four spans are 7, 9, 115 and 126 words. Exploratory comparisons on overlapping lists in related material. 5 paragraphs contain the six, 1 constant-step fit

- **No reliable support.** [Is the stone that the register names for days 1, 3 and 4 most frequent in that day’s text?](day-register/README.md) No reliable excess. Score 0.43 against 0.33 by chance. The count includes a common formula with the word for ruby. Among the fines themselves, only day 3 has the stone named for it alone. No, p = .27. All 504 deals among nine groups. A sixth test, fixed after the first five and after days 5 to 7 had been seen.

- **No reliable support.** [Does any other text by the Báb open with the name of a day missing from the Book of Five Modes?](missing-days/README.md) One candidate, for day 10. No text opens with the names of days 8, 13, 15 or 16, apart from one section of a visitation. Fifteen texts have the name of day 10, and only BB00654 has the length of a piece. Not tested. Search of 651 texts and fourteen typed volumes. The fixed phrases of the five modes find 41 of 59 known pieces.

- **No reliable support.** [Is BB00654 the missing commentary of day 10?](missing-days/README.md) It is unlike the known commentaries. Its score of 0.083 on the commentary measure is below all twelve known commentaries, the lowest of which has 0.101. The planned rule had no power for commentaries, as was found afterwards. No, p = .61 as planned. p = .29 on the commentary score alone, chosen afterwards. Cosine likeness of letter groups, against 261 other texts. Holm correction over three candidates. All twelve known commentaries exceed 95% of other texts.

- **No reliable support.** [Are the letters BB00243 and BB00264 pieces of day 10?](missing-days/README.md) Neither passes. Both open with the divine name of day 10. No, adjusted p = .65 and .22. Cosine likeness of letter groups, best of four modes, against 261 other texts. Holm correction over three candidates.

- **No reliable support.** [Do the three candidates have the rule about “that Letter”?](missing-days/README.md) None of the three. Four of the twelve known commentaries have it, and 18 of 261 other texts use the words. Not tested. Absence was not to count against a candidate. Descriptive count fixed in the protocol.

- **No reliable support.** [Does the Báb’s rule of two oceans predict the meanings that Bahá’u’lláh gives to words better than a plain reading does?](two-oceans/README.md) No. Each alone is right in three places. In 95 places the rule and the plain reading are each right 35 times. They differ only for words about God and the Last Day. No, p = .66, adjusted .66. One-sided sign test, one of two with Holm correction. Both were needed for a hit.

- **No reliable support.** [Does Bahá’u’lláh explain words about God as the Manifestation more often than other words?](two-oceans/README.md) 3 of 41 places against 16 of 271. The upper bound for the first share is 18%. Counting “his appearance” as well gives 7 of 41 against 20 of 271, p = .047, noticed afterwards and not corrected. No, p = .47. One-sided Fisher test, fixed before the explanations were coded and outside the passing rule. Power .98 if the rule were right in 30% of places.

- **No reliable support.** [Does the rule of two oceans predict how Bahá’u’lláh explains verses of the Qur’an?](two-oceans/README.md) No. The rule alone is right in 4 places, the plain reading alone in 7. Words about God are explained as the Manifestation in 3 of 17 places, other words in 7 of 38. One of the four successes was a wrong split. No, p = .89 and .66, adjusted 1 and 1. Sign test and Fisher test with Holm correction, on 78 explanations in 23 texts. Power .54 if the rule were right in half of the places.

- **No reliable support.** [Does the Báb explain a sentence by letters more often than Bahá’u’lláh, when the sentence names no letter or number?](bab-answers/README.md) One of 24 against one of 31. The count takes the kind of the first explanation. The Báb’s case is Qur’an 36:82, where he takes the six from هو and reads the Há’ that is left as God’s command. No, p = 1. Fisher’s exact test, two-sided, with Holm correction over four tests.

- **No reliable support.** [Do words of the Báb’s answer stand in the text that the sentence comes from?](bab-answers/README.md) More often than in texts of similar length, but no more than words of his other answers. 40% of the words against 19%, in 12 cases. Dealing the answers among the sources, as a stricter comparison made afterwards, gives 40% against 37%, p = .30. Planned test p = .0002, adjusted .0008. Not upheld by the stricter comparison. Rank among the fifty nearest texts by the same author, 9,999 random draws, with Holm correction over four tests.

- **No reliable support.** [Do the two authors differ in how often the longer answer reads the letters of a sentence that names none?](bab-answers/README.md) 5 of 25 for the Báb, 2 of 31 for Bahá’u’lláh. Both of Bahá’u’lláh’s concern verses on inheritance that name letters beside the sentence. The question was asked after part of the material had been seen. No, p = .22. Fisher’s exact test, two-sided, not corrected.

- **No reliable support.** [Does the Báb’s own rule for explaining the Bayán predict whom Bahá’u’lláh takes his words to be about, better than their plain sense does?](bab-quoted/README.md) Better at 28 places and worse at 19, of 81. The rule refers praise to the Promised One and blame to his deniers. Where all readers agree it is right at 37 of 62 places, the plain sense at 35, and the fixed answer “the Manifestation” at 35. No, p = .060, adjusted .12. Sign-flip test, one-sided, 99,999 draws, with Holm’s correction over three tests.

- **No reliable support.** [Does Bahá’u’lláh apply the Báb’s words to himself or his opponents more often than the Qur’an’s?](bab-quoted/README.md) 70% of 89 places against 54% of 36. Only ten texts have usable quotations of both kinds. No, p = .51. Labels dealt again within each text 99,999 times, two-sided, with Holm’s correction over three tests.

- **No reliable support.** [Where Bahá’u’lláh explains a quotation of the Báb whose words name a letter, a number or a count, is a step by letters or numbers more frequent than at the 47 unmarked explained quotations of the short-quotation study? (L from either reader)](marked-quotes/README.md) Not supported: 0 of 7 marked against 0 of 47 unmarked. Matches of 5 to 40 words between all of Bahá’u’lláh’s and the Báb’s texts in the pinned Partial Inventory collection whose words name a letter, a number or a count, with no cue, one place for each paragraph of the Báb’s, leaving out paragraphs sampled earlier; 33 places; typed texts One-sided Fisher p = 1, Holm-adjusted 1 over two tests. Rules out a rate much above a third (95% bound .35). One-sided Fisher test, fixed before reading, with at least five explained places required

- **No reliable support.** [The same comparison with L from both readers](marked-quotes/README.md) Not supported: 0 of 7 marked against 0 of 47 unmarked. Matches of 5 to 40 words between all of Bahá’u’lláh’s and the Báb’s texts in the pinned Partial Inventory collection whose words name a letter, a number or a count, with no cue, one place for each paragraph of the Báb’s, leaving out paragraphs sampled earlier; 33 places; typed texts One-sided Fisher p = 1, Holm-adjusted 1. One-sided Fisher test, fixed before reading

- **No reliable support.** [Do Bahá’u’lláh’s letter passages share a run of five or more words with a text of the Báb more often than other windows of the same length in the same texts?](letter-objects/README.md) Not supported: 36 of 538 touch a match, 32.3 expected. The 546 passages of Bahá’u’lláh in the pinned Partial Inventory collection in which the letter-meanings frame finds a named letter (389 texts); typed texts; 538 passages with a comparison window One-sided p = .26, Holm-adjusted .26 over two tests. Poisson-binomial draws (100,000) from the share of windows of the same length in the same text, outside the frame, that touch a match; fixed before counting

- **No reliable support.** [Are words of the Báb a third or more of the words that Bahá’u’lláh takes apart by letters?](letter-objects/README.md) Not a usual object: 6 of 86 agreed steps (share .07, one-sided 95% upper bound .13). The other 446 alone give 4 of 72 (upper bound .12). Qur’an 34, the writer’s own words 26, Shaykh Aḥmad or Siyyid Káẓim 5, names 5, readers disagree 8. All 546 passages of Bahá’u’lláh in the pinned Partial Inventory collection in which the letter-meanings frame finds a named letter (389 texts); typed texts; 86 letter steps agreed by both readers, 72 of them in the 446 passages read in the second part One-sided binomial p = 6 × 10⁻⁹ for a share below a third, Holm-adjusted 1 × 10⁻⁸ over two tests. Clopper–Pearson bound against a third, with at least 10 agreed steps required, fixed before reading; pooled over both parts as the second protocol specified

- **No reliable support.** [Do Bahá’u’lláh’s number passages share a run of five or more words with a text of the Báb more often than other windows of the same length in the same texts?](number-objects/README.md) Not shown: 15 of 165 touch a match, 9.9 expected. All 168 passages of Bahá’u’lláh in the pinned Partial Inventory collection with a form of «عدد», «ابجد» or «حساب الجمل» (133 texts), leaving out 13 that overlap the letter-meanings frame; typed texts One-sided p = .054, Holm-adjusted .054 over two tests. Poisson-binomial draws (100,000) from the share of windows of the same length in the same text, outside the frame, that touch a match; matcher of the letter-objects study unchanged

- **No reliable support.** [Are words of the Báb a third or more of the words whose number value Bahá’u’lláh works with, where he writes «عدد»?](number-objects/README.md) Not a usual object: 11 of 65 agreed steps (share .17, one-sided 95% upper bound .27). The writer’s own words 46 (23 of them nine, the number of Bahá), Qur’an 2, names 2, cannot tell 1, readers disagree 3. All 168 passages of Bahá’u’lláh in the pinned Partial Inventory collection with a form of «عدد», «ابجد» or «حساب الجمل» (133 texts), leaving out 13 that overlap the letter-meanings frame; typed texts One-sided binomial p = .0025 for a share below a third, Holm-adjusted .005 over two tests. Clopper–Pearson bound against a third, with at least 10 agreed steps required, fixed before reading; kappa .99 on step and .89 on source

- **No reliable support.** [Do Bahá’u’lláh’s Arabic tablets rhyme more than his prayers (share of adjacent paragraphs ending in the same letter)?](baha-modes-rhyme/README.md) No: mean R .317 against .283; difference .034, one-sided p = .095. Arabic texts of Bahá’u’lláh in the pinned Partial Inventory collection, extracts and duplicates left out: 6,082 texts, 780 prayers and 5,168 tablets by their openings; 3,390 with three or more retained paragraphs in tests 1–2, 2,654 with four or more in test 3 Permutation of the labels prayer and tablet within four groups of retained paragraph count, 20,000 permutations, seed 20261216; Bonferroni over three planned tests, α = .0167. Mean R of tablets minus mean R of prayers

- **No reliable support.** [Do Bahá’u’lláh’s mixed Arabic and Persian prayers end their paragraphs in ي (the Persian second person) more than his mixed tablets do?](persian-modes-rhyme/README.md) No: 8 of 47 prayers (17%) against 256 of 2,325 tablets (11%); difference .060, one-sided p = .19. Mixed Arabic and Persian texts of Bahá’u’lláh in the pinned Partial Inventory collection, extracts and duplicates left out: 4,183 texts, 60 prayers, 741 praise texts and 3,382 tablets by their openings; 2,372 with three or more retained paragraphs, 47 of them prayers Permutation of the labels prayer and tablet within four groups of retained paragraph count, 20,000 permutations, seed 20261216; Bonferroni over six planned tests, α = .0083. Share of prayers with ي among their most common last letters minus the same share among tablets

- **No reliable support.** [Do Bahá’u’lláh’s mixed Arabic and Persian tablets end their paragraphs in د (the Persian verb) more than his mixed prayers do?](persian-modes-rhyme/README.md) No: 1,024 of 2,325 tablets (44%) against 17 of 47 prayers (36%); difference .079, one-sided p = .21. Mixed Arabic and Persian texts of Bahá’u’lláh in the pinned Partial Inventory collection, extracts and duplicates left out: 4,183 texts, 60 prayers, 741 praise texts and 3,382 tablets by their openings; 2,372 with three or more retained paragraphs, 47 of them prayers Permutation of the labels prayer and tablet within four groups of retained paragraph count, 20,000 permutations, seed 20261216; Bonferroni over six planned tests, α = .0083. Share of tablets with د among their most common last letters minus the same share among prayers

- **No reliable support.** [Does the nearest ascent or descent stem predict the order of four faculties?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/order.md) No transferable direction rule. Even the source descent list comes before the explicit label. The BH forward match crosses a change of subject. Descriptive comparison. Within 180 words outside the source, BB 1/4 cued windows and BH 1/5. With 500 words, 1/7 and 1/9.

- **No reliable support.** [Is there a second two-way devotional assignment or a matching reversal command?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/order.md) No comparable case established. Full reversed pairs are absent with the primary vocabulary. Adding qalb gives two long incidental reversals. Neither has the required parallel assignments. Descriptive comparison. 122 candidate first and last expressions. The contiguous instruction occurs at the original site alone.

- **No reliable support.** [Do the surrounding words name a direction in the three covenant comparisons?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/order.md) No explicit direction cue. The one matching stem concerns what befell the speaker. It does not tell readers to reverse the list. Descriptive comparison. Up to 250 words on either side of BB00008 ¶207, BB00023 ¶66 and BB00026 ¶3.

- **No reliable support.** [Does adding spirits find another four-member covenant series?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/order.md) It fills the known gap alone. The broader form adds BB00001 ¶1192. No further list in the BH records. Descriptive comparison. 16 original hits across five BB works. One additional spirit construction.

- **No reliable support.** [Is there an excess of switching between the two prepositions in the Báb?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/parallel.md) Too few informative cases. Counts and marker positions remain fixed in each first block. Only two blocks have variable scores. Exact Holm-adjusted p = .556. 3 changes vs 2.67 conditional mean across 28 works.

- **No reliable support.** [Is there an excess of switching in Bahá’u’lláh outside the discovery passage?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/parallel.md) The comparison does not pass. The first mixed block and duplicate-context checks also fail to establish an excess. Exact p = .103, Holm-adjusted p = .206. 60 changes vs 55.13 conditional mean across 57 works.

- **No reliable support.** [Do the two shorter parallels restore the forecast eye clause?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md) Only two clauses recur. The ear and heart portions do not suffice to establish the full rotation. Descriptive comparison. 0/2 complete continuations.

- **No reliable support.** [Does nearby descent followed by ascent pick out a reverse list?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/lists.md) The eligible BH case stays in order. The descent refers to sending down verses. The list is part of a blessing. Descriptive comparison. 0/1 in BH01269.

- **No reliable support.** [Do the first two members in reverse predict the third?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/lists.md) Three completions in thirteen chances. Some longer lists contain a reversed triple even when a same-length search misses them. Descriptive comparison. 3/13 among the specified BH conjunction runs.

- **No reliable support.** [Do the properties supply the directed order in another Tablet?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md) They preserve membership better than direction. The ring admits two routes from earth. The second Tablet exchanges which property comes first in two pairs. Descriptive comparison. 4/4 unordered matches and 2/4 ordered matches.

- **No reliable support.** [Does the quotient improve on predicting kāf and nūn by their phrase?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md) The phrase already predicts both. After the same opener with two definite letter names all the comparison pairs also spell Be. Descriptive comparison. 12/12 other BH cases.

- **No reliable support.** [Does the turn of the faculties reverse the four functions of Q 30:40?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md) The familiar order survives. The adjacent series stays in order. A different Báb passage exchanges the last two functions. Descriptive comparison. 4/4 BH series in source order.

- **No reliable support.** [Does this generalize to other pairs with then?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md) The control pairs do not turn. The comparison requires two different words of at least three letters and their immediate return with conjunction. Descriptive comparison. 0/1,731 other BH starts.

- **No reliable support.** [Does learning the preceding context from the Báb identify the exceptions?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md) It predicts the same ending every time. Only three starts use a nonempty previous context. The score is identical to always choosing the frequent answer. Descriptive comparison. 19/26 correct. 0/7 exceptions identified.

- **No reliable support.** [Is before and after a reliable independent signal?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md) No transfer. Another use in the same paragraph and a separate opening in BH04164 do not repeat the four verbs. Descriptive comparison. 0/2 extensions.

- **No reliable support.** [Does grammatical person determine the longer continuation?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md) No new full success. The second-person passage in the Báb and the two BH third-person examples were all previously exposed. Descriptive comparison. 1 BB and 2 BH known successes.

- **No reliable support.** [Does grammatical form choose the two missing words and their endings?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md) Only a small minority of starts complete the form. The successful past verbs put death first. The successful nouns put the Giver of Life first. All nine were previously exposed. Descriptive comparison. 4/49 BH past verbs and 5/26 noun openings.

- **No reliable support.** [Does conversely direct readers to reverse a word list elsewhere?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/names.md) The local relation changes. Return and beginning can be reciprocals. Elsewhere inward and outward exchange roles. No general procedure is specified. Descriptive comparison. 7 BB and 22 BH occurrences of بالعكس.

- **No reliable support.** [Can a point or repeated one identify these short mirrors?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/names.md) The cues add no new strict example. Only the known passage in Gems follows the repeated one cue. None has the technical marker nearby. Descriptive comparison. 1/17 starts at 40 words. 1/39 at 100 words.

- **No reliable support.** [Can rotating a raw four-title window demonstrate a change of direction?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/saying.md) A false example starts halfway through a list. Review of the underlying earlier passage shows three lists in the same ordinary order. Descriptive comparison. 3 normal lists. A window at token 66 gives a misleading turn.

- **No reliable support.** [Does the broader family of completion phrases select another four-term saying?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/saying.md) Only two additional matches to the same four names. The expanded phrase family includes a Persian construction. The forecast opposing sequence of stages is absent. Descriptive comparison. 6/21 lead to the familiar quartet. 0/15 others give another list by the same proxy.

- **No reliable support.** [Do both movement words precede the two BH examples of changing the order of pairs?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md) Neither has both movements as forecast. Only one compact quartet has both earlier flags in the expected order. They concern sending down a book and the passing of a person. Descriptive comparison. 0/2 initial examples. 39/44 compact occurrences have neither preceding flag.

- **No reliable support.** [Do other lexical seeing and hearing pairs have equal adjacent objects?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md) No independent strict instance. The eligible forms include ambiguous words. Under the strict screen the one success comes from the starting prayer. Descriptive comparison. 1/11 BH second-person candidates and 1/137 across panels and persons.

- **No reliable support.** [Do the longer intervals favor a single internal order?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/palindromes.md) Nearly even. Keeping remote choices of endpoints increases overlapping comparisons. The two starting records are excluded. Descriptive comparison. 44 agreeing and 43 disagreeing beyond 250.

- **No reliable support.** [Do fourteen words in Bahá’u’lláh repeat at the prayer’s exact positions?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md) No exact repetition pattern. The further rule removing articles and conjunctions also finds none in BH. Its two BB matches refer to the traditional list. Descriptive comparison. 3,603,041 normalized BH windows, 1,496 with seven words of distinct form, 57 with matching counts, zero exact.

- **No reliable support.** [Does a changed order recur intact in another record by the same author?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md) No different record confirmed the rearrangement. We tried either group order and a full reverse on windows with seven distinct words. Descriptive comparison. Zero changed matches across records with either normalization.

- **No reliable support.** [Does the assigned order improve the next fourteen words?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md) Original prose usually scores higher. The rearrangement beat shuffled words much more often than it beat the other direction or the source. Descriptive comparison. 102/105 above mean shuffle, 28/105 above opposite, 12/105 above source.

- **No reliable support.** [Does any changed text make a sustained reading across the following words?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md) No convincing new statement. The broader search for adjacent labels gives six supported changes worth examining. A particularly fluent change only exchanges grace and mercy. Descriptive comparison. 11/105 beat the source in context. 9/84 with full following context. Six of 797 met the separate broader screen.

- **No reliable support.** [Do other nearby references to a beginning after Nine and Eighty lead to Sixty?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dates.md) No additional supported return. Outside the examples the one forward pair with a cue lacks Sixty. An uncued apparent return includes a Persian negative. Descriptive comparison. One cued pair among eleven remaining forward pairs.

- **No reliable support.** [Does the order of the offices predict that of ‘Alí and Muḥammad?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/offices.md) No gain over the common order. In the Báb panel the common order beats the prediction. In BH the sole case supplies no opposite example. Descriptive comparison. BB 1/3 against 2/3. BH 1/1.

- **No reliable support.** [Do ascent and descent improve the prediction of the order of offices?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/offices.md) The common order performs better. The forty-position vocabulary gives few calls outside BB. Descriptive comparison. BB 17/34 against 22/34. BH 0/1.

- **No reliable support.** [Do consecutive planetary correspondences select the next metal?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/ranks.md) No qualifying run. The two six-word BH candidates include a different order and a repeated metal. Descriptive comparison. No four unbroken names in either direction in BB or BH.

- **No reliable support.** [Does dāl select the same four subjects in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dal.md) No complete narrow comparison. Widening the list adds two overlapping windows in BH00388. They do not establish the same instruction. Descriptive comparison. Zero narrow BH lists within 300 positions.

- **No reliable support.** [Do all four action assignments recur together in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/point-corners.md) The order changes without the four actions. In BH00073 the two pairs exchange places. The word for creation has a different grammatical role. Descriptive comparison. 3412 to 1234. No fourfold assignment in BH under the rule.

- **No reliable support.** [Do the first two pairs predict a following series of actions?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/mirrors.md) No independent gain. A fixed order does as well on BB verbs. The gain among agent titles is the original example. Descriptive comparison. BB verbs 5/18 against 5/18. BH verbs 0/1.

- **No reliable support.** [Do the movements around the square add an independent constraint in the three examples?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/colours.md) The sentence already enforces the route. The three geometrically successful cases are forced by the paired wording. The two BH orders compared refer to different things. Descriptive comparison. Three redundant walks. BH examples 4132 and 1423.

- **No reliable support.** [Does motion vocabulary decide which of the two six-letter names comes first?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/transfer.md) Both orders have the same kinds of cue. BH has 84 and 46 instances of the two orders. Ascent and descent give similar proportions of the rarer order. Descriptive comparison. Ascent 3/8 and descent 4/11 against 46/130 overall.

- **No reliable support.** [Do Bahá’u’lláh’s two lists follow either of those orders?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/water.md) Neither order repeats exactly. One places wine first and water last but keeps milk before honey. The other places water third. Descriptive comparison. 4231 and 4213 compared with 4321 and 2341.

- **No reliable support.** [Does the opposite order of lights and luminaries in Bahá’u’lláh carry a marker for lines?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/luminaries.md) The two apparent reversals bridge repetitions. Both opposite examples join one ordinary pair to another. Neither supplies the expected marker. Descriptive comparison. 52 usual-order comparisons, 50 adjacent. Two opposite comparisons within forty positions.

- **No reliable support.** [Does the forward association survive matching rhyme, positions, articles and conjunction?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) The association weakens. The unrestricted expectation of 3.51 rises to 6.54. Only five matched groups can vary. Exact conditional tail 0.5148 using the first eligible sun in each work.. 7/77. One-sided tail moves from 0.0154 to 593/1152.

- **No reliable support.** [Do direct invocations in the preceding forty positions separate the directions?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) Both directions include an invocation. Neither of the two focal passages was flagged by those exact prayer words. Descriptive comparison. Six of 146 forward and one of six reverse close pairs.

- **No reliable support.** [Does the address distinction improve on shorter first without requiring the sun?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) It performs worse. Use the nearer cue before the first pair in the paragraph. Requiring the full prayer expression gives only one correct. Descriptive comparison. 2/8 versus 8/8 on the same cases in 134 works.

- **No reliable support.** [Does a ten-position allowance distinguish the two complements?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) No improvement. Always choosing bayān gets all four eligible BB works and ties on the one BH work. Descriptive comparison. BB 1/4 against 4/4. BH 1/1 for both.

- **No reliable support.** [Does the unqualified substitution travel to any noun?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md) The ordinary alternative is better. Among the marked settings no answer repeats bayān, yet most do not give tibyān either. Descriptive comparison. 6 versus 46 correct in 159 places involving 45 nouns.

- **No reliable support.** [Is the complete set rare once repeats and rhyme are controlled?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md) Common in the restricted comparisons. When the ten sites keep both word counts and avoid self-pairs, 48 of 76 arrangements are complete. Descriptive comparison. Across 42 positions, 664 of 1,588 rhyme-matched draws without self-pairs contain a complete trio.

- **No reliable support.** [Does the final noun predict a complete continuation in another work?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md) Two exact matches, both the same wording. Twelve first words match but only four first pairs do. The common continuation wins on whole phrases. Descriptive comparison. 2/15 versus 6/15 complete. First words 12/15 versus 9/15.

- **No reliable support.** [Does into or from predict the order of sea and pearls?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md) The simpler orders do better in the inventory. Removing both starting passages leaves small favorable Library counts and larger unfavorable BH counts. Descriptive comparison. BH Arabic 8/23 versus 16/23. Persian 7/15 versus 8/15.

- **No reliable support.** [Are these exchanges unusually concentrated in the same month?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md) Little difference from expected. Stratified assignments give a mean of 31.12 against 34 observed. Removing common sources does not establish an excess. One-sided simulation tails 0.3038, 0.1948 and 0.8593.. 34/235 within-year pairs. Stricter 32/206. Without shared sevens 15/111.

- **No reliable support.** [Does copying the other continuation beat the most common next word?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md) Lower accuracy for the copied word. Each target is weighted equally. The comparison respects the 78 connected groups. One-sided tail 0.8128 by component sign randomization.. 20.73% versus 24.78% across 1,905 targets. Both words match in 4.42%.

- **No reliable support.** [Does a title on just one side mean an exchange on the other?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/nouns.md) Repetition is much more common. Titles predict a short form singly but do not supply the opposite noun. Descriptive comparison. 160/161 single, 0/39 paired against 38 short repetitions. Other repeated frames 0/55.

- **No reliable support.** [Does a fourth call returning to B predict a closing A?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/five.md) Repeating B was more successful. The completion was uncommon at the stated distance. Descriptive comparison. 3/27 first works against 7 for B. Three mirrored windows among 1,132.

- **No reliable support.** [Can a time marker recover the verb before the sun?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/lights.md) Shining is a better expectation. The alternate verb justified a separate test of its subject. Descriptive comparison. 0/5 stricter against 4/5. In the wider group 3/71 against 48/71.

- **No reliable support.** [Does the same change continue through the other four declarations?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/witness.md) One further success and three failures. The third pair included the predicted أقر. The later declarations lack the parallel verb. Descriptive comparison. 1/4. A conditional ordering of three known successes is descriptive only.

- **No reliable support.** [If the verb is withheld, does the named attribute recover it?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/praise.md) Ordinary language predicts more words. The four additional first examples work for both approaches. Descriptive comparison. 30/52 versus 47 in the strict set. 914/1,520 versus 1,421 overall.

- **No reliable support.** [Can a preference learned from the Báb place both known nouns?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/README.md) Short first did better. The two nouns were supplied in unknown order. Descriptive comparison. 20/26 versus 25/26. Conditional tail .269.

- **No reliable support.** [Can the same gate rule restore the actual previous word with no alternatives supplied?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/gates.md) Most positions have a different word. A control using the noun and next word in other works recovers more. Descriptive comparison. 371/2,261, first 303/1,526 against 528 learned. No successes in 17 strict positions.

- **No reliable support.** [Does a nearby speaker cue beat the singular or plural of the gate?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/gates.md) It loses when they disagree. No exact answer on the three strict disagreements. A prior يفتح in each led to a new placement. Descriptive comparison. 102/463 versus 136. Where they disagree, 6 versus 40 among 215.

- **No reliable support.** [After به, is arithmetic needed to recover the word before gate or gates?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/between.md) Another language rule duplicates every prediction. Learning from preceding word and noun elsewhere agrees even when identical four-neighbor contexts are withheld. Descriptive comparison. 83/93 versus 50 short, 38 long, 54 from noun and next word. The closer language control gets the same 83/93.

- **No reliable support.** [Can the gates and particles restore an unrestricted word or its continuation?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/bounty.md) Few exact words. None of the two longer bounty frames had a new exact instance. Descriptive comparison. 23/283 verbs. First 22/263 versus 121 bare. Full continuation 5/113.

- **No reliable support.** [Can two following words locate a base in the Báb for a different BH particle?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/bounty.md) The transfer trails other BH works. Partial repetition explains far more answers. On common cases the transfer won 27 and lost 812 against the other-work control. Descriptive comparison. 173/3,954. First 111/2,491 versus 99 bare. On 2,395 shared first trials 104 versus 889.

- **No reliable support.** [Does the verb rule recover a second word too?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/reckon.md) Only one recurring expression. All three instances give كتبت لهم as in the Báb’s example. None forms new continuous text. Descriptive comparison. 3/787, first 2/628 with paired tail .25. Strict continuations 0/3.

- **No reliable support.** [Can two visible following words select a Báb base for the joined construction?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/specificity/README.md) Ordinary continuations win. The twelve full hits all move the letter without changing the sum. The proposed gains and losses miss. Descriptive comparison. First per work 11/389 versus 162/389. Strict 0/8. Full signed 0/14.

- **No reliable support.** [Do genuine endings outperform borrowed ones across all agreed Arabic roles?](https://github.com/empyrien/wordofgod/blob/2464b70509c38355704018b26cc208c48be69ee8/research/parallel-clause/README.md) Borrowed endings scored highest. Six readers, two panels, 32 works. The reference pair agreed on 14 subjects and four direct objects. The shorter context was visible. The readers shared one model. Descriptive sensitivity comparison. Role hits 16/36 real, 14/36 local, 20/36 borrowed. Real compared with borrowed gave two wins and six losses. Exact word hits 10, 10 and 11.

- **No reliable support.** [Do the four images or the four following words recur beside the assigned realms?](https://github.com/empyrien/wordofgod/blob/10caf9b48c95d56fd5f79bb89c8662249bf6d2e8/research/four-realms/README.md) No other ordered set. The discovery family was set aside. No set recurred with either reading of the third image. The sun, moon and star passage elsewhere introduces a tradition. Below the two-family requirement. 0/79 first spans. No full recurrence among all 407 other spans. One Persian reading remains open.

- **No reliable support.** [Do all four terms occur together inside another paragraph?](https://github.com/empyrien/wordofgod/blob/e3399d982c9e68d6d0d71cc4aaf724bd17aa77a6/research/ruby-and-certainty/README.md) Only one complete gate and no complete paragraph. The only triple in any order occurs in the motivating paragraph. One gate permits seven orders of the four words using repetitions. The compact recurrence condition failed. 0 of 12,312 inventory records with a four-term paragraph. One of 176 gates contains the set. No 80-word result.

- **No reliable support.** [In later Tablets do the Báb’s explanations beat exchanged partners at a distance of nineteen words or less?](https://github.com/empyrien/wordofgod/blob/448d885259c81afbb22ca621a8f214353bb54524/research/explanations/README.md) One win, two losses and two ties. Each exchange kept the same four nouns. Vocabulary losses and a repeated endpoint limited comparison. Adjacencies with the wrong antecedent could also recur. The minimum of ten non-tied blocks was missed. No evidence of a transferable rule. 11,364 representatives. 4,075,319 words. One-sided exact p = .875 for three non-tied blocks. Restricting to definite forms gives one win and one loss.

- **No reliable support.** [Do the seven first close contacts in Bahá’u’lláh restate the Báb’s explanations?](https://github.com/empyrien/wordofgod/blob/448d885259c81afbb22ca621a8f214353bb54524/research/explanations/README.md) No explicit identification or metaphor in the seven examples. Two fresh readers assessed the surrounding clauses. One match used the personal name of a Sultan. Another read the first letter of Bahá as a preposition. A contextual check on seven selected examples. No inference about all other contacts. Seven pairs, fourteen readings. Six agreements and one disagreement on a weaker connection.

- **No reliable support.** [Does the full order recur in another work?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/petition-words/README.md) Long partial matches have many equally good orders. No complete order or two successive groups covering six or more attributes recur. The longest partial Báb match spans hundreds of paragraphs. Permutation controls show no advantage. 616 Báb and 11,414 Bahá’u’lláh representatives. Maxima 14 and 6. All 192 same-initial orders tie or exceed the source in each panel.

- **No reliable support.** [Does the proposed assignment recur after the known works are excluded?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/first-and-last/README.md) No assigned pair in the remaining narrow or broad screens. Two of 24 rival assignments tie on the same two links in one work. Other explicit wording pairs self-subsistence with ends. Mechanical matches can cross phrase boundaries. Descriptive control over all 24 assignments. 612 BB plus 11,410 BH representatives after excluding nine works. Zero narrow matches, nine broad positions with zero assigned pairs, and zero assigned pairs in seven third-person positions.

- **No reliable support.** [Do the paired roots also predict the specified complements in fresh works?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-two-bows/README.md) No fresh four-part example. The prescribed Lordship, Godhead and eternity combinations occurred only in the three motivating works. The joint preceding clue occurs with a matched pair only in the Long Obligatory Prayer. Descriptive extension of the pair search. Three starting works contribute the complement combinations. Zero fresh constructions.

- **No reliable support.** [Does the shared mountain wording also bring a distinctive phrase from Abraham’s story?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/every-mountain/README.md) No mountain occurrence meets the second-source test. Qur’an 59:21 supplies clear continuation in the initiating comparison. Flight imagery alone can have other sources. Both Authors refer to Abraham’s birds in passages without the target three words. Descriptive check of an observed example. 0 of 17 occurrences with an independent Qur’an 2:260 phrase under the direction and nineteen-word rule.

- **No reliable support.** [Does the longer wording point to a new shared second source across both Authors?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/every-mountain/README.md) No new shared shorter-source case. The independent directional word-pair rule readily recovers the longer phrase’s own verse. Using strict spelling reduces longer-source counts without changing the shorter-source conclusion. Independent counting program agrees. Occurrences can repeat wording. 6,236 verses yield 1,538 source combinations after exclusions. 306 longer phrases occur in one or both Authors and 70 in both. At 19 words there are 1,203 BB and 845 BH occurrences, with shorter-source support at 2 and 0. Longer-source controls find 41 shared combinations, or 30 with strict spelling.

- **No reliable support.** [Can exact phrases from both ends of a source find another nearby pair?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-four-birds/reproduction.md) The known forward case is the sole pair. Two separate six-word matches had to come from different ends of one of 299 earlier works. The paraphrased end in Bahá’u’lláh misses the rule. No additional case within either window. 292 locations across 617 Báb, 11,414 Bahá’u’lláh and 10,902 ‘Abdu’l-Bahá texts. One pair within 250 words, also one within 500.

- **No reliable support.** [Do the examined texts instruct the reader to square the value of ḥāʾ–mīm?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/forty-eight/counts.md) No located instruction specifies the proposed square. The lexical pass includes numerical lists and unrelated mentions of multiplication. Earlier commentators relate the initials to Muḥammad and mercy without the selected calculation. SA063 and SA064 share the same normalized body. Finite source and reference comparison. 625 verbal rows including overlaps and false positives. Eight written 48 tokens. Zero 2,304 tokens or tested word forms.

- **No reliable support.** [Do the candidate passages explicitly assign the name groups to three scriptures?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-signs/tests.md) No second explicit assignment. A 100-token window can gather nearby references without making an assignment. The eight apparent additional 3, 4, 5 combinations all come from SK062, whose explicit reckoning is 4, 4, 5. No inferential test. Surface forms and overlapping windows can inflate counts. 259 three-book combinations across five panels. Two broad windows joining the name-count cues, neither semantically eligible.

- **No reliable support.** [Do other paired personal names use the same refrain or repeated count?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/three-neighbors/tests.md) Only the starting discussion has the repeated count and both realm cues. A short list of intervening grammar allows incidental patronymics and blessings. Contextual reading distinguishes the relevant name pair from unrelated persons and the folded preposition. Repeated hits within that discussion have a common source. 2,705 forward or reverse positions and 92 cue hits. Three qualifying positions are one discussion in BB00032 ¶¶18–19.

- **No reliable support.** [Do the four final nouns reproduce the paired continuation elsewhere?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-gates/counts.md) The starting passage and its other representation account for the exact continuations. Height and nearness are followed by manifestation and concealment. The instruction then has اليه in BB00349 and اليك in BB00108. The relaxed order count reuses passages and overlapping tuples. Controls depend on shared vocabulary and overlapping windows. Four exact formula locations. Of 39 BB lexical tuples in six clusters, 24 arise from the two representations. Zero BH windows of four terms within 48 positions.

- **No reliable support.** [Does the fixed four-image screen recover a new passage?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/triangle-and-fish/counts.md) Only the two known Báb passages pass. The literal geometry phrase had to lie within a 192-token span with fish, sea and fire. A tighter ±48 check retained only the epistle. No Bahá’u’lláh passage passed even with broader geometry terms or the two names. Lexical proximity includes false senses and cannot establish a reference. 2 literal matches with shortest spans 29 and 109 words. Zero literal or broad Bahá’u’lláh matches. There were 14 fish, sea and fire clusters there.

- **No reliable support.** [Is the whole writing sequence or even the last pair repeated literally?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-paradises/tests.md) The first passage accounts for the sole complete match. The search uses stated spellings and a 192-word window. Bahá’u’lláh has five works with partial opening phrases, and individual last stages appear separately. Literal corpus screen with possible paraphrases outside scope. Starting passage spans 68 words. Zero other complete sequences, zero other terminal pairs and zero reversed terminal pairs in five panels.

- **No reliable support.** [Does a compact distribution cue accompany eight and all seven creative terms?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-paradises/tests.md) The test returns anchors without a qualifying list. The search checks adjacent paragraphs on either side. The primary source develops the instructions across several paragraphs. No compact recurrence under the fixed vocabulary and boundaries. 6 anchors across five panels and 0 qualifying lists. A broader surface screen produced 15 matches.

- **No reliable support.** [Does the combination of repetition and positions recur as an explicit direction in later writings?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/from-alif-to-ha/search.md) The later lexical matches concern different operations. The Aqdas inheritance passage doubles a share. Wider candidates include repeated mentions or reading of correspondence. The finite vocabulary can miss indirect wording and unindexed material. Retrieval counts with contextual review. 23,519 records and earlier editions. Two 128-token directional matches occur in Rashtí. Zero later directional matches even at 300 tokens. One literal threefold repetition chain is BB00022 ¶85.

- **No reliable support.** [Do isolated literal omitted words favor the original side of a protected quotation?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/before-the-quotation/isolated-counts.md) None of ten panels reaches the adjusted threshold. One literal source word had to fall 9–24 words from the edge, with no near hit or adjacent omitted source pair. Differences were averaged by work and tested by sign flips. Directional comparison with limited sensitivity to paraphrase. Every Holm p = 1 and minimum raw p = .3862. The Báb’s Qur’an panel gives 12 original, 14 opposite and 10 distant hits, with 5.91 expected from matched other original sides.

- **No reliable support.** [Does the complete seven-clause frame occur elsewhere in the two authors?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-third-clause/counts.md) Only the prompting paragraph has all openings and refrains. Other passages attest the sequence of concepts. The scan counted the corresponding written formulas. Descriptive corpus check with a shared repeated frame. 1 paragraph in 12,312 available BB and BH originals.

- **No reliable support.** [Does the later corpus repeat the five-word reading near graphic instructions?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/reading-the-signs/counts.md) The closest passage puts the phrase and the figure in different circles. The cue screen checks graphic vocabulary within 300 tokens. The one proximity within 100 tokens is BB00032, quoting Qur’án 2:255. A figure missing from searchable BB00105 remains in four copies, and its prose supplies no five-word assignment. No confirming instruction in the searched passages. Báb and Bahá’u’lláh panels have 259 and 128 five-word formula occurrences and 422 and 22 four-word occurrences. The added 278 records provide four and eight more, respectively, with zero nearby cues.

- **No reliable support.** [Do omitted records add a compact cover for the seven orders of being?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/all-records/README.md) The only full cover is wider and has a different order. The same omitted record passes both spelling rules at the wider width. The original order code classifies it as other. An unchanged supplemental screen. 0 full covers at 128 words. BB00063 ¶5 yields a 301-word cover at the 512-word limit, order 3751246.

- **No reliable support.** [Do omitted records extend the two-address dialogue pattern?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/all-records/README.md) Reply wording recurs without the tested question and continuation. The omitted BH records add no exact good-news anchor or title pair. One alternative frame lacks a speech term and one highest-to-lowest turn lacks the news anchor. An unchanged supplemental screen. Six exact replies and nine shortened forms. Zero exact replies with their prior question frame or sensory continuation.

- **No reliable support.** [Does a complete recognition or existence list or a two-list window occur in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/orders-of-being/counts.md) The fixed vocabulary yielded no eligible BH window. The search used standard and expanded spelling rules. The Báb’s Hā commentary combines recognition and action in 219 words. Other apparent matches can join distinct passages or ambiguous words. No corroboration for the literal bounded screen. 23,241 primary records across five panels. Limits of 128 and 512 words, with zero full recognition, existence or combined BH hits. The omitted-record audit added zero BH full or combined hits.

- **No reliable support.** [Does a third place use the complete question, reply and sensory continuation?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/two-addresses/README.md) Only the two starting dialogues pass. BH00505 ¶¶18–20 and BH03400 ¶¶3–4 share the complete preceding question frame and the subsequent four sensory terms in order. The other reply formulas lack at least one requirement. Overlapping windows can cross speakers and clauses. 92 exact BH replies, two full frames within 48 preceding tokens and two continuations within 72 following tokens. Six omitted-record BH replies add no full case.

- **No reliable support.** [Does a third tablet reuse both titles within the fixed window?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/two-addresses/README.md) Only BH01217 and BH02517 have both titles. The titles occur three tokens apart in both. With the later Carmel in BH02517 the four post-opening elements have reversed order. The additional good-news opening lacks both titles. The diagnostic follows exact forms and allows crossing paragraph boundaries. Two occurrences per title in 23,355 corpus records. Two pairs within 100 words. Zero additional exact titles or good-news anchors in 278 omitted records.

- **No reliable support.** [Do independent texts direct multiplication of mīm by ḥāʾ?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/forty-and-eight/operands.md) The closest instructions give five repetitions of ḥāʾ to produce mīm. Candidates included named and isolated letters, number words and digits. Three standalone 320s are the known figure entries. The additional word-form candidate is from a date. Finite lexical review at two widths. 23,519 records at 64 and 256 tokens. Zero eligible 320 windows and no verified independent 40 × 8 instruction.

- **No reliable support.** [Can a continuous parallel isolate three pieces that read better in their actual order?](https://github.com/empyrien/wordofgod/blob/4269dd396c6d2b21d7da101ed401fffd10ad520c/research/inserted-words/README.md) Little separation from reversing the intact pieces. Keep every word at three uniquely bracketed interruptions of a shared passage. Two AI readers judged each distinct string. Descriptive paired comparison across related texts. 259 qualifying starts across three authors. Among the 21 BH readings, 9 originals, 8 reversed groups, 1 individual shuffle, 6 shifted selections and 20 ordinary excerpts passed both readers.

- **No reliable support.** [Does another three-gap reading continue the thought?](https://github.com/empyrien/wordofgod/blob/4269dd396c6d2b21d7da101ed401fffd10ad520c/research/inserted-words/README.md) Two lists continued in the Báb. Neither distinguished the right order by grammaticality.. One sequence restates names and the other identifies fathers. Both orders of each following selection read fluently. No fourth interruption in the 25 qualifying BH paths. Two of 39 sampled cases supplied three further gaps. Both continuations and both reversed groups passed twice. No independent continuing statement.

- **No reliable support.** [Can another copy or one different letter supply the next gap?](https://github.com/empyrien/wordofgod/blob/4269dd396c6d2b21d7da101ed401fffd10ad520c/research/inserted-words/README.md) No extra BH continuation under either check. Including other records changed which beginnings met the frequency cutoff. Seven of eight BB gains trace to one letter in a prayer. Sensitivity to copy coverage and two separate allowances at the stopping point. All 26 BH paths in the larger scan stopped at three gaps. Neither allowance added a fourth in the 25 original cases. The visual reading of BB00231 is tentative.

- **No reliable support.** [Do the disputed spellings follow the printed edition?](https://github.com/empyrien/wordofgod/blob/9cca28072f43804c7ad2560dd5071fac57a36d5e/research/two-verses/README.md) The prediction failed. Only the middle version shows جلال at this place, with a reading close to باذخ. Two show جمال. Some dots in the names remain doubtful. Qualitative check. One apparent match with spelling allowances. Full literal agreement across the three versions fails.

- **No reliable support.** [Do other inventory paragraphs preserve long passages of the same poem?](https://github.com/empyrien/wordofgod/blob/9cca28072f43804c7ad2560dd5071fac57a36d5e/research/two-verses/README.md) Only the known entry qualified. 492 successive half-line pairs and 492 displaced alternatives against 148,554 paragraphs. The shorter winning windows for line two omit its last word in two versions. Retrieval diagnostic. Six locations, all in BB00675, none in displaced pairs. 4,320 constructed and 1,968 direct comparisons agree with the optimized search.

- **No reliable support.** [Does a second Tablet give a unique answer to the question about the Book of the Temple?](https://github.com/empyrien/wordofgod/blob/86866951b4d0e553849d2c17650afd00855bec38/research/one-volume/README.md) Two direct answers. All three readers identified BH00018 and BH00132. Two preferred BH00018, one tied them. No explicit reference back to this letter. Exploratory masked reading. 3 sessions, 9 passages, 2 direct answers. Both leading answers known before the check.

- **No reliable support.** [Do the same predictions work in sixteen more volumes?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/return-of-titles/README.md) Apparent hits confounded. One work accounts for all Bahá’u’lláh hits. The Báb has 33 successful predictions in each arm. Concentrated repeats. 64 vs 29 sites in one prayer, 14 vs 13 sites across five families for the Báb.

- **No reliable support.** [Is there a 450-word omission in the Book of Names?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/return-of-titles/README.md) No evidence. Parallel prayer language permits the same join across different invocations. Image and text check. Two end hits and one displaced hit in INBA 58.

- **No reliable support.** [Does a reply inserted at each notice explain the longer arrangement?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/letter-packet/README.md) Insufficient. The Ḥusayn address precedes Aḥmad, while the notice follows him. The short source also has an explicit dual outside the addresses. Grammar and manuscript comparison. Two forms of the correspondence. Priority unknown.

- **No reliable support.** [Do distinctive phrases mark a dependable return to a prior thought?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/return-seams/findings.md) No support. The main comparison ran in the opposite direction and the stricter check found no reliable practice. Separate development and reserved panels. 581 and 421 families in the first comparison.

- **No reliable support.** [Can a third record independently continue an unmarked passage?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/unmarked-copies/findings.md) No full example. No eligible family had the proposed third copy under the fixed conditions. Small sample. 0 of 13. Planted checks recovered 51 of 52 genuine joins and zero wrong joins.

- **No reliable support.** [Does the Arabic advantage persist across a gap?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/swapped-endings/audit.md) No comparable advantage. The matched exchanges with 24 words missing are much closer to chance. Different trial panels. 52.22% of 608 and 50.41% of 604.

- **No reliable support.** [Can the 21 petition classes find a whole reply across the library?](https://github.com/empyrien/wordofgod/blob/d863d66bbab8993398f334e9615af81239031423/research/notice-replies/readings.md) No reliable lift. No answer was uniquely first. The best tied position in a restricted pool still had eleven candidates. Sign test did not pass .025. 16 better, 9 worse and 15 tied among 40. One-sided p = .11476.

- **No reliable support.** [Do the readers know when a continuation is missing?](https://github.com/empyrien/wordofgod/blob/d863d66bbab8993398f334e9615af81239031423/research/notice-replies/readings.md) Reliability test failed. Both accepted three of ten absent cases. They endorsed the same wrong answer four times and the same right one twice. Below the 80% precision criterion. 4/15 and 4/12 accepted correctly. Both also missed the minimum of five correct endorsements.

- **No reliable support.** [Can the extra agreement features improve on distinctive shared words?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/notice-order/README.md) Improvement below the evidence threshold. Adding the features changes 13 incorrect or tied decisions to wins and three wins to failures. Unconfirmed improvement. Paired one-sided p = .010635 against .005. Five gains in 41 located pairs fall short of the ten-difference minimum.

- **No reliable support.** [Does a complete assignment stay right as the number of candidates grows?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/notice-order/README.md) 42 unique wins in 110, only one with six of six. In the single six-way success BH00101 three other quotations in the letter change the task. Sensitive to the definition of a quotation. Giving all nine puts the documented order at joint rank 67 out of 362,880.

- **No reliable support.** [Can an introduction recover a missing answer from all eligible texts?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/notice-order/README.md) No unique first place among 10,861 for any of 68 known positions. The combined method also endorsed three incorrect bodies. Open retrieval fails on this benchmark. In a different pool of 570 it endorsed 23 of 426 assignments, seven right.

- **No reliable support.** [Do correctly restored longer reply lists form a continuous new thought across boundaries?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/notice-order/README.md) No jointly accepted dependencies in 34 joins. All joins in the 14 correct assignments with three or more replies were tested. No sustained new language at these joins. Two sets agreed on 14/14 intact control joins and 0/34 each for documented, rival and shuffled joins.

- **No reliable support.** [Do phrase links identify the six preserved joins in BH00788?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/counsel.md) No reliable separation. Two retained and one broken join share a qualifying phrase. Five features did not generalize across comparisons. No reliable rule for recovering the other order.. 2/6 versus 1/21. Exact descriptive tail .115.

- **No reliable support.** [Can an object marked by را take the next Persian predicate and sustain six clauses?](https://github.com/empyrien/wordofgod/blob/3028f13acf32f8de263195ae6c7bf358677ca7cf/research/open-passages/README.md#persian-clauses) A line about justice changes the object of the verb. BH00086 substitutes the people of the earth for oppression and transgression. The apparent thought depends on how freely it is translated. Separated original clauses also failed. Both readers accepted 11 of 12 same-length continuous passages and none of the extractions.. Of 1,817 pairs, 96 were excluded for previously attested wording. Neither direction gave a jointly clear six-clause reading in twelve selected works.

- **No reliable support.** [Does removing shared three-word phrases leave a coherent passage?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/README.md#three-other-ways-of-choosing-phrases) All six remainders broke. The shifted mask gave two readable starts and no clear full passage. Small feasibility screen.. Zero of six main openings and zero of six extended passages earned two clear readings.

- **No reliable support.** [Do Arabic stretches ending in the second most frequent letter pair connect?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/README.md#three-other-ways-of-choosing-phrases) Only a displaced comparison continued. A familiar prayer in BH06296 survived a shift of one position. Small feasibility screen.. Zero of six main openings and zero of six extended passages earned two clear readings.

- **No reliable support.** [Does a Persian although clause require the second later contrast?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/persian.md#would-other-endings-work) One ending fits all five beginnings. Among the two initially clear results, a reading about feeding children moves from offspring to teaching. Descriptive exchange after selection. No independent confirmation.. Two of five passed both lengths. In the rereading 12 of 120 assignments tied at three. Zero of eight additional same-work starts passed.

- **No reliable support.** [Can two conditions and replies from four different works carry a thought?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/README.md#a-fair-comparison) One comparison passed both lengths. That opening already occurs continuously in the Commentary on the Súrih of Divine Unity. The exact and shifted readings do not share starts.. Zero of seven exact and one of five one-higher paths passed.

- **No reliable support.** [Can changing author once complete a second cycle?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/README.md#the-next-passage) No complete second cycle at the chosen offset. The exposed change turns a caution into a positive acknowledgment. Both readers doubted it. Retrospective transfer. Unchosen entry offsets do not establish success.. Zero of 32 numerical paths completed another cycle within author. Three of nine gained a pair on transfer and none finished.

- **No reliable support.** [Do shorter Temple diagonals or alternating verbs lead to a connected passage?](https://github.com/empyrien/wordofgod/blob/917a77ea97d7eae36e9d1ca3710a1adf15f0e698/research/short-readings/sources.md#why-the-best-sounding-address-falls-apart) The strongest join lost the expected consequence. Reading by verb number left out the verb that had completed the thought in the source. Neither four-word diagonal survived. Descriptive check with masked sessions. Zero of three sustained readings. All three continuous comparisons passed. No cyclic rotation passed.

- **No reliable support.** [Do the next four pieces continue either of the two leading openings in its original order?](https://github.com/empyrien/wordofgod/blob/917a77ea97d7eae36e9d1ca3710a1adf15f0e698/research/short-readings/README.md#four-more-pieces) Both continuations scored at the bottom. The eighth piece stayed fixed while pieces nine through twelve changed places. Both complete readings received two grades of 1. Descriptive test of reserved material. Arabic scored 3 against a mean of 4. Persian scored 1 against 1.25. All 24 orders equalled or surpassed each observed continuation.

- **Inconclusive.** [Changed words in Qur’ánic echoes](quotation-review.md) Four passages located. Two passages by each author show parallels. In one case a second Qur’ánic source already contains the proposed replacement word.

- **Inconclusive.** [Can a quotation resolve readings in three selected source comparisons?](text-families/witnesses.md) Evidence for the separate word حيث and two contrasting prayer prepositions. The fish gloss failed. A printed version has من الحد حيث but the earlier pronoun differs. INBA 86 and 92 preserve near-identical prayers.

- **Inconclusive.** [Does the longest unique word in skipped verses occur between two quotations?](quotation-windows/README.md) One eligible test and no hit. Neither control matched either.

- **Inconclusive.** [Can the three variant readings and continuation identify the Arabic version of Letter III?](third-letter/sources.md) The Sulaymān print agrees at three loci and in all four subsequent images. An equivalent passage appears in Persian Letter II.

- **Inconclusive.** [Are the four words paired with the seven letters explicitly the basmala?](two-counts/nine.md) No exclusive identification. The formula has the right order. Four words of creation occur with seven letters in the same commentary.

- **Inconclusive.** [Does removing phrases with common four-word parts preserve the ten stretches?](verse-spans/controls.md) 245 words remain in order. The stricter collection-wide check preserves the ten stretches. It removes the observed exception. No other eligible triple reaches the threshold.

- **Inconclusive.** [Does a screen of thirteen royal addresses find another audience change like the one in BH08663?](parallel-tablets/controls.md) One other extensive parallel. The second case involves two explicitly introduced answers on assistance and a related short text. The identity of its listener is unknown.

- **Inconclusive.** [Do other inventory records supply the wording of the later parts of BH08663 as a composite?](parallel-tablets/controls.md) No further extended source found. Only the Czar tablet gave an ordered chain longer than 32 letters in the search from paragraph 3. Other short parallels include a formula of thanksgiving.

- **Inconclusive.** [Do both prayers and the warning against copying transfer together to the other sources?](attestations/controls.md) The warning does not travel with the prayer in the copies checked. AB00024 names the addressee of both texts. Only BH09144 names him in the recipient field. The Persian direction is missing from the matching passages in AB00005 and INBA 81.

- **Inconclusive.** [Can the six anniversaries in the Book of Names be tied to specific nights and witnesses?](copy-orders/road.md) Two copies agree on the sequence of places. The pilgrimage, Isfahan and the two mountain prisons fit the proposed order. The sources do not supply a dated list of those present.

- **Inconclusive.** [Does alternating grammatical person predict a further pair of testimony clauses?](weekday/voices.md) One more opening pair works but the continuation fails. The Sūriy-i-Ḥusayn changes to calling. The reply reverses three prepositions after an additional one. A second text with the same three prepositions concerns recitation.

- **Inconclusive.** [Does less than a moment in BH05909 specifically confirm the seven-letter extraction?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md) The phrase is outside the window and occurs in 26 other BH records. It follows the signal by 75 intervening tokens. Five of 7,418 comparably sized BH records also have the expression.

- **Inconclusive.** [Are returns inside shared four-word phrases unusually common?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) Three hits in 13,513 comparable steps. Upper tails for at least one were .42625 for shifts and .4471 for instruction shuffles. For three they were .028875 and .0287.

- **Inconclusive.** [Does the return transfer using only the last title as the address?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) Four paths fit, none had the word available later. 25 source occurrences in 23 other records yielded 36 unequal-spelling equal-value links.

- **Inconclusive.** [Are three breaks in alternation marked by recurring words?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md) A modern association depends on its edition. غرتها at 25 and 42 accompanies بلى ثم بلى at 27. The chosen motifs were noticed after viewing the responses.

- **Inconclusive.** [Do other images name the circle for extracting an answer?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/question.md) One hand suggests a group of four letters. The uprights and lower point differ from the inventory reading. Readers given the isolated writing did not independently agree on الايقغية.

- **Inconclusive.** [Is the proposed reading of six independently confirmed?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/remainder.md) Pointed transcription reads al-sunna. The transcription has السنة with explicit vowels. I could not verify الستة in an image of the source. A separate example connects the wāw and six.

- **Inconclusive.** [Can all five shared two-pair transitions form a single route?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md) A chain can be assembled by changing works. The links only join after the vocabulary has been selected. Works may contain other material between the selected pairs.

- **Inconclusive.** [Does the passage instruct a reader to replace letters?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md) The Arabic request is addressed to God. The Persian frame mentions the Greatest Name, quotes a prayer of the Báb and resumes in another voice. No averaging or grid operation is specified.

- **Inconclusive.** [Are the other five names in their quoted order within the longer prayer?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-titles.md) The five agree after setting the repeated title aside. The two possible selections of a supplied occurrence place the repeated title at the start or the end. Neither places it next to last.

- **Inconclusive.** [Does the summary provide the final two words in their relative order?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) The relative order occurs, with a word between them. BB00016 paragraph 20 gives أعلى before أبهى. This preference alone still permits five insertion positions. No nearby pair among the other five occurs in that work.

- **Inconclusive.** [Can the preceding words supply the same name that the longer list repeats?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) The same title precedes both forms. The nearest title with a unique chart address before اسمك is الأعلى in both readings.

- **Inconclusive.** [Do the two prayers share the image of fire becoming light?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) The image recurs in both and in other works. Keep only النار followed by نورا within five word steps. BB00011 paragraph 129 has it in the same paragraph and BB00171 two paragraphs later.

- **Inconclusive.** [Does local wording already predict the NLAI completion?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md) The usual continuation gives the same answer. Among older BH contexts with the same intervening horizon, eight continue Abhá and one Asmá. The most frequent indexed title following A‘lá is already Abhá.

- **Inconclusive.** [Do Bahá’u’lláh’s and ‘Abdu’l-Bahá’s quotations of the commentary on Joseph follow INBA 3 or another text?](changed-word-reading/README.md) Second text agrees at 11 of 16 differences. Thirty quoting passages were collated. Twenty have no difference from INBA 3. Photographs confirm the typed wording of INBA 3 at 14 of the 16 places.

- **Inconclusive.** [Do the quotations of the commentary on Joseph side with a second text when agreements with INBA 3 are counted too?](quotation-copies/README.md) Nine places against three. The quotation and the second text agree against INBA 3 at nine places. The quotation and INBA 3 agree against the second text at three.

- **Inconclusive.** [Do both photographed copies share with the second text wordings that the quotations lack?](quotation-copies/README.md) One place, where two were needed. Both have شيء in chapter 58 where the quotation and INBA 3 have بشيء. In chapter 4 the copies split at one place, and neither has the second text’s word at another.

- **Inconclusive.** [Is the Isfahan date that the catalogue gives to BB00654 right?](missing-days/README.md) Probably not. It looks later. It has all five late expressions that were counted. The only other text with all five is the Book of Five Modes of 1850.

- **Inconclusive.** [Does the Báb’s usage elsewhere decide between الحق and المحيي for water in BB00421 ¶1?](letter-recipes/README.md) It favours المحيي, which goes with water in BB00065 ¶22 and BB00022 ¶61. BB00010 ¶141 has المحيي with air, so the usage is not fixed.

- **Inconclusive.** [Is the Lawḥ-i-Sarráj’s «العرش البهآء», “the Throne of Bahá”, the wording of the commentary on Joseph, chapter 93?](bab-quoted/README.md) INBA 3 and both typed texts have «الغرس», “the planted tree”. The words differ only in their dots. Where the quotation’s wording comes from is open.

- **Inconclusive.** [Does the Imam Ḥusayn stand near Joseph more often than near Nimrod and Pharaoh, who mark other persecuted prophets?](joseph-name/README.md) In 5 of 55 texts, against 3 of 93. A lead and no support. Ḥusayn is also Bahá’u’lláh’s own name, which gives another reason for it to appear.

- **Inconclusive.** [Are words that Bahá’u’lláh ascribes to the Báb missing from the Báb’s texts more often than his quotations of the Qur’an are from the Qur’an?](lost-words/README.md) 39% not found against 3%. The test passes, but paraphrase explains most of it. Most of the Báb’s misses are Persian. The one miss of the Qur’an is a Persian translation.

- **Inconclusive.** [Which Arabic pieces ascribed to the Báb keep a fixed wording and have no source in the collection?](lost-words/README.md) Six short pieces, in two to nine texts each. They speak of the nine, of rejecting the highest on earth, of a tiding, of the mirrors (two) and of meeting God in the year nine.

- **Inconclusive.** [Stage 2: are letter or number steps more frequent where the quoted words name a letter or number?](short-quotes/README.md) 0 of 4 marked against 0 of 37 unmarked. Short matches of 5 to 9 words between all of Bahá’u’lláh’s and the Báb’s texts in the pinned Partial Inventory collection, one place for each paragraph of the Báb’s; typed texts; stage 2

- **Inconclusive.** [Does the Báb give all parts of the unbounded mirror analogy found in BH00097?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md) Close parallel, no complete change of orientation. BB00506 ¶104 and BB00575 discuss innumerable mirrors and the effect of facing the sun. The same mirror turning away after reflecting was not established.

- **Inconclusive.** [Are these devotions linked to all four colors in the same order?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md) A published parallel with a variant. Lawson presents the expected sequence. BB00008 ¶708 appears to have tamjīd in place of taḥmīd at the second position.

- **Inconclusive.** [Can the Arabic order restore four unseen tokens in the Persian Bayán?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/order.md) The middle two words match. Acknowledgement of prophethood is correct. Spirits appears where intellects was predicted. The image appears to retain a conjunction absent in PI.

- **Inconclusive.** [Does ascent recur by the remaining two حيوتك tokens?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/life.md) Yes, but the alternative spelling also occurs in this context. The broader after thine ascent wording does not distinguish the two spellings.

- **Inconclusive.** [Do the two labels consistently select the better of the two orders?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md) Too few opposed examples. One direction per record, conditional on the stored scores.

- **Inconclusive.** [Does the recipient’s action identify fire or light in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/light.md) Three scorable cases agree. The action fits the image. Only BH04852 is a complete example outside the 23 previously identified works.

- **Inconclusive.** [Do the reverse direction or other solar works provide a second test of the rhyme?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) Too few opportunities. Only two works begin the comparison with tibyān. Removing previously seen solar pairs leaves no tibyān ending.

- **Inconclusive.** [Does the closer of Thou art and O people tell us which way the solar exchange goes?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) The only available prediction fails. BH05577 ¶3 addresses the people but still begins the exchange with bayān. No other marked solar example tests the prayer condition.

- **Inconclusive.** [Do the two Qur’anic complements select the two nouns immediately before them?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) One close echo. BB00002 ¶2345 echoes the Qur’anic book and elucidation of all things. No immediate BH case qualifies.

- **Inconclusive.** [Could the wisdom rule be evaluated in the other collections?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md) No cue-bearing cases. The same word positions never activated the change there.

- **Inconclusive.** [Does the predicted ending transfer to other nouns usually paired with bayān?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md) Only meanings qualifies. Two of three have tibyān. The usual alternative after excluding bayān does equally well.

- **Inconclusive.** [Do the additional records supply new eligible predictions?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) No marked wisdom cue or eligible letter case. The one ordinary wisdom prediction in BH01982 agrees. It does not distinguish the competing rules.

- **Inconclusive.** [Does the subject rule beat the simpler sun rule?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/face.md) A tie with different errors. They disagree in both directions. The broader test does not isolate a numerical mechanism.

- **Inconclusive.** [Can three immediately following words choose between these forms of sacrifice?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/mirror.md) A useful local phrase with a tie. A control using other works matched the open forecasts. The two-choice case also depends on the supplied alternatives.

- **Inconclusive.** [Does the sun, a gate or the opening verb decide the original nouns by المعاني?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/gates.md) No demonstrated general direction. The strongest complete example already had both positions marked. The second example failed.

- **Inconclusive.** [Does the verb with a recipient recover the plural gates in reverse?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/between.md) Common with substantial overlap. Either search can supply the other with its answer. One strict trigger produced no gate at any requested distance.

- **Inconclusive.** [Does a single following word improve fresh transfer?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/bounty.md) One success, also predicted by ordinary usage. BH04512 gives تقدر from قدرت. The very same spot has a conditional base row.

- **Inconclusive.** [Does either Author define the human realm as a human being in these contacts?](https://github.com/empyrien/wordofgod/blob/e3399d982c9e68d6d0d71cc4aaf724bd17aa77a6/research/ruby-and-certainty/witnesses.md) No second explicit definition found. In the closest Báb passage the human being is contrasted with Satan. Other sources use Nāsūt for a realm of multiplicity or the world of creation.

- **Inconclusive.** [Do the sun and moon independently repeat the two attributes?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/petition-words/two-names.md) Two typed prayers agree, with one spelling variant. BH00612 and BH05800 pair the sun with self-subsistence and moon with holiness. A separate transcription omits a yā in the first. Readers disagree over both images.

- **Inconclusive.** [Do the following clauses continue the mountain allusion?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/voice-and-mountain/mountain.md) The later clauses echo parts of Qur’an 59:21–24. BH01816 ¶2 has the parables, knowledge of the unseen and the names-and-praise construction. The intervening list of divine names lacks a clear equivalent.

- **Inconclusive.** [Do parallel letter explanations establish the missing gloss for nūn?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/third-word/README.md) Light is attested as a gloss, with no matching full sequence. The two copies consulted include the letter in the name and give no gloss in this series. No longer early witness was located, and the Berlin image service was unavailable.

- **Inconclusive.** [Do the bearer and letter screens identify the eight luminous letters?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/eight-bearers/counts.md) The candidate Name remains possible and unassigned. The conjecture counts the written characters of two words including hamza. The Kitáb-i-Badí‘ arithmetic takes one word and leaves out hamza. Other screened passages have different referents.

- **Inconclusive.** [Does another independent report determine which wording came first?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/study-pause/findings.md) Open. The specified search found no earlier independent prayer witness or adequate paired comparison for the Tablet of Wisdom.

- **Inconclusive.** [Does the next part of a quotation answer a question?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/quotation-stops/findings.md) Calibration failed. The test could not reliably detect cases in which relevant material had been planted.

- **Inconclusive.** [Are the three replies of BH00139 independently preserved as a complete set in the screened texts?](https://github.com/empyrien/wordofgod/blob/e51925a30b1c302cd5ddce660e136636ca842380/research/notice-replies/README.md) All three in print, independence unresolved. Printed pages 45–47 show the list, all three replies and the return to the report. Pages 182–183 repeat the first separately.

- **Inconclusive.** [Do the results survive counting all qualifying short and embedded quotations?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/complete-quotations/README.md) Three wins, two ties and two losses on seven new reports. Of 969 spans in 9,352 records, 431 begin within a paragraph. The strict new group contains 15 bodies.

- **Inconclusive.** [Can the two associations be recovered from other four-drink passages?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/rivers.md) One explicit parallel, no matching explanation in Bahá’u’lláh’s two lists. The Cow gives water with unity and milk with prophethood. In another passage the positions of wine and honey change. A nearest-name rule even misassigns Muḥammad.

- **Inconclusive.** [Does moving to and from the same Persian term carry a reference?](https://github.com/empyrien/wordofgod/blob/7aeb182658db4a438143367ccad232563a031bfa/research/two-openings/persian.md#the-missing-action) A readable sentence changes the action in view. The opening drops the action behind “does so” in the Persian Bayán. Further context readings rejected the connection.

- **Inconclusive.** [Do the four words to alternating sides of separate Qur’án parallels make sense in order?](https://github.com/empyrien/wordofgod/blob/917a77ea97d7eae36e9d1ca3710a1adf15f0e698/research/short-readings/sources.md#around-a-quotation) Four trials broke and source sensitivity was low. Neither switching sides nor taking both sides of every other site helped. Cutting into genuine prose was hard to judge here.

- **Could not test.** [Can successive exact matches in a fixed pair of Tablets order eight words?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) Maximum two usable steps. 5,491 pairs. None had two different substitutions under the full frame. All ten two-step cases used the familiar 172 pair.

- **Could not test.** [Does retaining just the pronoun, run length and title position permit an eight-step route?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) The longest path still had two steps. 32,110 work pairs. Thirty-nine had two different substitutions and 18 allowed them in increasing order with successors.

- **Could not test.** [Is there another full-value كلشيء return among tied leaders?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md) No further eligible source. 4,745 paths and 9,121 steps excluding both motivating records. A common لا formula returned once.

- **Could not test.** [Does the exact prayer frame transfer from BB to BH?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) No BH right-frame match. The unbroken left phrase fails even in the prayer because وكل intervenes. In BB the following epithet gives 29 علمك, one عملك and one separate definite form.

- **Could not test.** [Can the endings of Qur’an 87 identify the order of either work?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md) All controls tied. The comparison of verse endings supplies no distinction between the orders being tested.

- **Could not test.** [Does the doubled answer repeat at comparable questions elsewhere?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md) No eligible second work at the main limit. Excluding relatives and applying the stated markers left no other work with an internal comparison at 30 words. Some copies combine the question and answer.

- **Could not test.** [Is there another entire seven-title run in BB which becomes an entire six in BH after one interior omission?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) The direct comparison has no opportunity. Exclude the two known readings, their families and the summary. Keep maximal distinct-word sequences only.

- **Could not test.** [Does retaining the source order inside a smaller component yield a second complete list?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) No separate target of that size is available. Include each connected component of at least three titles within a longer run and compare with other complete runs.

- **Could not test.** [Can the last title before a list choose the starting tip elsewhere?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) No other strict list forms a connected simple path. The weaker test with disconnected tips points to the last word in BB00076. BH11737 has the two tips together in the proposed direction.

- **Could not test.** [Does the expression about the Hereafter orient the last two titles?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) No additional paragraph combines the two expressions. The closing words occur after the quotation stops and have ordinary religious usage.

- **Could not test.** [Can the rule be tested on the formulas «مقصود از» and «المقصود من» alone?](two-oceans/README.md) No. 15 places where 20 were needed. Of 134 terms on which two readers agreed, 119 are outside the rule. A second sample was then fixed and pooled.

- **Could not test.** [Stage 1: are letter or number steps more frequent where the quoted words name a letter or number?](short-quotes/README.md) Not decided: none of the 8 marked places is an explained quotation; 3 were needed. Short matches of 5 to 9 words between all of Bahá’u’lláh’s and the Báb’s texts in the pinned Partial Inventory collection, one place for each paragraph of the Báb’s; typed texts; stage 1

- **Could not test.** [Are words of the Báb a third or more of the words that Bahá’u’lláh takes apart by letters?](letter-objects/README.md) Cannot decide: 2 of 14 agreed steps (share .14, one-sided 95% upper bound .39). Six are the Kāf and Nūn of the Qur’an’s “Be”, three the writer’s own words, one Shaykh Aḥmad’s Wáw, one a place name, one disputed. The 546 passages of Bahá’u’lláh in the pinned Partial Inventory collection in which the letter-meanings frame finds a named letter (389 texts); typed texts; a random 100 passages read, 14 letter steps agreed by both readers

- **Could not test.** [Do Bahá’u’lláh’s Persian texts that open as prayers end their paragraphs in ك, ي, or less in د, than his Persian tablets?](persian-modes-rhyme/README.md) Not testable: only 2 of 11 Persian prayers have three or more paragraphs. ك 0 of 2 against 14 of 290 tablets, p = 1; ي 0 of 2 against 27 of 290, p = 1; د in tablets 150 of 290 against 1 of 2, p = .73. Persian texts of Bahá’u’lláh in the pinned Partial Inventory collection, extracts and duplicates left out: 856 texts, 11 prayers, 86 praise texts and 759 tablets by their openings; 292 with three or more retained paragraphs, 2 of them prayers

- **Could not test.** [Can all four row assignments be compared across two complete lists in a BH text?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md) No pair met the screen. Neither lexical pass found two complete lists in a BH span. Single lists occur and can be quoted language.

- **Could not test.** [Can the point of beginning predict this motion order independently?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md) No second eligible BH passage. A different passage uses different verbs and the usual order. It cannot test this precise cue.

- **Could not test.** [Is there another instance of the narrow two-blank construction ending with Muhammad?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/thousand.md) No eligible passage. Broader relative-clause continuations failed.

- **Could not test.** [Can we apply both original record names with both occurrences of في in BH?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/README.md) No second such construction. The other example in BB has قوله twice.

- **Could not test.** [Does a distinct following finite clause identify the subject or object before كل شيء?](https://github.com/empyrien/wordofgod/blob/2464b70509c38355704018b26cc208c48be69ee8/research/parallel-clause/README.md) Only two contributing pairs. Real endings gave 4/4 roles, local frames 2/4 and borrowed endings 3/4. The entire difference comes from BH04684. Both genuine readers proposed استغنى for يشهد.

- **Could not test.** [Can twelve isolated single additions be aligned across parallel Arabic or Persian paragraphs?](https://github.com/empyrien/wordofgod/blob/02b56cf22c986ee4c1829a4ab863026f4b2f12b7/research/extra-words/README.md) No pair with enough positions. No comparison of different families in the eight author, language and split groups offered twelve possible positions. This leaves the proposed open reading and four-word continuation untested.

- **Could not test.** [Can fresh sun and moon cases test that specific adjective assignment?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/petition-words/adjacency.csv) No further opportunity outside the motivating examples. The adjacency comparison used the named images and looked for the proposed assignment in unseen cases.

- **Could not test.** [Does a fresh witr passage supply the cues needed to test the arithmetic?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/three-neighbors/tests.md) Zero qualifying Bahá’u’lláh passages. The 48-word screen requires three and letter or number cues. The close-title screen also misses the motivating passage because the titles are more than 48 tokens from witr.

- **Could not test.** [Do fresh explicit three-before-four directions allow prediction of the personal names?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/three-neighbors/tests.md) No screened passage supplies a fresh explicit name direction. Proposed calls based on the numeral order were frozen before contextual checking. Nearby numbers concern prayer units, recitations or other counts.

- **Could not test.** [Can independent exact matches to the opening estimate the probability of the repair?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/beside-the-star/README.md) No independent exact opening remains for comparison. Both occurrences of فيك لم come from the records used to propose the repair. One is interrupted by the bracket and the other continues with displaced text.

- **Could not test.** [Are there enough alternating, varied clauses to test one side on its own?](https://github.com/empyrien/wordofgod/blob/59f5568dada26056127880baca867a5f02e9ee8a/research/paired-leaves/README.md) Four works remained for a test requiring 24. Two different pairs of words alternate with each other across seven or more rounds. Every chosen piece must contain two words particular to itself.

- **Could not test.** [Can another letter date the earlier custody instruction?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/custody/findings.md) Order unknown. Eight letters for the same recipient remain unordered relative to the target.

- **Could not test.** [Do other petition lists supply a fresh trial?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/letter-packet/README.md) No qualifying list. After removing the known family, no paragraph met the fixed request syntax and vocabulary.

- **Could not test.** [Do answers to questions about named works appear later?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/questions-by-date/findings.md) Indeterminate. Repairing date parsing did not produce matched comparisons.

- **Could not test.** [Can an Arabic object's grammatical person carry forward to the next acting subject?](https://github.com/empyrien/wordofgod/blob/3028f13acf32f8de263195ae6c7bf358677ca7cf/research/open-passages/README.md#arabic-verbs) Two sequences stop after six and seven actions. 162 forms passed both contextual readings. Agreement on grammatical person cannot establish who the actors are.

- **Could not test.** [Can a diagonal through ten addresses to the members of the Temple be read?](https://github.com/empyrien/wordofgod/blob/917a77ea97d7eae36e9d1ca3710a1adf15f0e698/research/short-readings/sources.md#twelve-addresses) Too few distinct addresses. The inventory supplied six addresses to members and six to the Temple itself. Collecting verb spans across both sets ran short.

- **Could not test.** [Are there twelve Persian interruptions with matching grammatical edges around Qur’án parallels in one record?](https://github.com/empyrien/wordofgod/blob/917a77ea97d7eae36e9d1ca3710a1adf15f0e698/research/short-readings/sources.md#around-a-quotation) Too few interruptions. Nine eligible sites occurred in nine different BH records. None qualified among BB records.

- **Observed.** [Can original questions locate the Arabic Aqdas paragraphs linked by the editors?](aqdas-question-links/README.md) 20 of 65 eligible holdout questions ranked a linked paragraph first. Among 190 Arabic paragraphs, 40 of 65 also placed a linked paragraph in the top five. English supplied editorial reference labels only.

- **Observed.** [Can repeated words restore the local order of two Hidden Words?](hidden-words-order/README.md) 23 wins, 8 losses and 6 ties in 37 local choices. Among decided cases, Arabic gave 10 wins in 13 and Persian gave 13 in 18. Each choice kept the outside sayings fixed.

- **Observed.** [What is the reader asked to ponder in the Fire Tablet?](fire-tablet/README.md) Two verbal pairings recur in the same order in the longer Arabic text. The Mihdí preface pairs pondering with suffering and then with reading. The two pairings return at the Pen’s pause and in the closing sentence. Three handwritten copies begin later and preserve the final pair.

- **Observed.** [Can the Arabic Bayán distinguish two Persian verses with the same boundaries?](bayan-boundaries/README.md) The shorter candidate matches. Two Persian quotations satisfy the opening and closing cues. The corresponding Arabic gate preserves the shorter quotation.

- **Observed.** [Do six successive chapters of the Báb’s commentary on Joseph follow a second Qur’ánic sequence?](bab-sequences/README.md) Six increasing references in chapters 62–67. The source references are Qur’án 5:73 and 6:12, 27, 44, 91 and 148. The readings were located in two manuscript copies.

- **Observed.** [Do successive passages within chapter 107 also follow the order of the Qur’án?](bab-sequences/README.md) Six references to Qur’án 4 in order. The six references are 4:23, 26, 30, 32, 34 and 36. Each appears in a distinct segment. The wording at 4:34 is less distinctive.

- **Observed.** [Does the switch into Arabic mark a quotation?](switches/README.md) Two quotations confirmed in Persian 51. Both Arabic excerpts match Qur’án 35:15. The nine-word Arabic ending of Persian 77 has no full match in the Qur’án or the Báb’s Qayyúmu’l-Asmáʾ witness.

- **Observed.** [Where do the closest pairs in the Kitáb-i-Badíʿ come from?](partial-inventory/comparisons.md) A quotation of the Báb includes the two adjacent pairs. BH00004 ¶127 introduces the Báb’s address to the mirrors. Its next paragraph aligns with BB00365 ¶¶1–3.

- **Observed.** [Do other original paragraphs repeat the Báb’s four instructions about tens?](groups-of-ten/README.md) Two Báb paragraphs matched the specified Arabic wording. BB00421 ¶1 has all four cues. BB00175 ¶15 has a related expression about the head of each ten. No BH paragraph matched any cue.

- **Observed.** [Can a partial list predict the omitted term and its position?](order/stages.md) Both predictions of Will and the additional prediction of قدر matched. BH00634 ¶¶2 and 11 have بمشیّة at positions 20 and 33. Paragraph 11 has قدر at 37. The conjunctions matched too.

- **Observed.** [How often do inventory records share enough consecutive wording to compromise a test split?](text-families/README.md) 283 links among 12,312 records under the main rule. At least fifteen uncommon seven-word strings must cover 30% of the smaller set. The other two rules give 183 and 58 links.

- **Observed.** [Does withholding related records erase the earlier address ending result?](text-families/README.md) 10 of 92 endings remain correct after removing one test row. BH03587 and BH10972 connect through BH00022 despite sharing no seven-word string directly.

- **Observed.** [Which long passages occur in records with both catalogue prefixes?](text-families/README.md) 105 stretches across 62 pairs, with ten short differences flanked by matches. The longest exact match is a 145-word quotation in the Book of Wonder. Cross-prefix matches span 24 BB and 30 BH records.

- **Observed.** [Can two three-word boundaries restore a missing phrase of unknown width?](parallel-gaps/README.md) 2,585 exact hits across 87,652 artificial gaps. There were 5,350 proposals from other record groups. Every success has a literal parallel.

- **Observed.** [Where is the passage quoted near the start of the Seven Valleys?](unfinished-verses/README.md) A close parallel in Letter III of the Fifteen Letters. Both online transcriptions have the prose and the same three Qur’ánic fragments.

- **Observed.** [Which parts of the Book of Names appear together in the Princeton prayer extract?](last-gate/extracts.md) Six source locations in nine paragraphs. Two tied gate scores in paragraph six resolve into matches on opposite sides of a proposed join. Its exact boundary remains unclear.

- **Observed.** [Can we identify the unnamed prayer from death to resurrection?](one-and-he/README.md) Al-ʿAdīla named with the same eleven ranks. Berlin 3655 f. 151v names the prayer with both boundaries and the roots and branches. Folio 117v gives the opening assertion.

- **Observed.** [Which of the two six-part prayers appears in Bahá’u’lláh’s Prayer for the Dead?](one-and-he/recitations.md) All six from the Persian Bayán. The final three differ from those of the Arabic Bayán. The newborn formulas differ at positions three and four.

- **Observed.** [Can the three final positions in the Prayer of the Tens be identified?](friday-counts/arithmetic.md) The three named instructions follow fourteen. The dawn label also corresponds to section 17 of a separate prayer. The value of its label does not transfer to the same ending in the prayer.

- **Observed.** [Do two sermons account for the missing words in the Friday directions?](friday-counts/sermons.md) Two longer Moses passages and two wall continuations confirmed. The seven short BH quotations stop at the Mount. The literal three-word Ghadīr forecast missed. Nearness is a rival reading of the clue.

- **Observed.** [Do ordered references beyond Joseph continue into the following 40 verses?](verse-spans/results.md) 10 of 17 then 3 of 14. The QA 66 and later Q 18 forecasts both succeeded. The second block weakened. BH had only one consecutive qualifying pair and no successful continuation.

- **Observed.** [Where else do the clauses of QA 101 that distinguish it from QA 96 appear?](verse-spans/README.md) Five returns to QA 17. The six-word comparison covers 318 words in 101, including 65 shared with 17. The corresponding passages survive in the copies with variants.

- **Observed.** [Does the earlier printed recension of the Czar tablet already give the generic reference to books?](parallel-tablets/README.md) Both royal recensions give books. In the 1996 reprint the Gospel leads directly to the decree. The printed text has the royal alternatives and the Shah passage has the short transition.

- **Observed.** [Is the appointment at the mosque in the prologue part of the same quotation as the staff and the hand?](parallel-tablets/controls.md) A separate message with a new invocation. The appointment matches BH06776. The form in the prologue joins Sunday and Monday while the separately published text offers alternatives.

- **Observed.** [What follows the Arabic promise to ‘Alí when quoted in the Tablet of the Thousand Verses?](attestations/README.md) A seal in the name of Muḥammad-‘Alí. The whole Arabic opening of BH09762 matches through 198 normalized letters. Two copies of the report give the seal and a new invocation at the point where the other text continues in Persian.

- **Observed.** [Can the name of the poet’s father be recovered from the accounts of Qazvín?](attestations/family.md) The predicted relationship is explicit. The biography in volume VIII names ‘Abdu’lláh as son of Áqá ‘Alí Zargar of Qazvín and gives the pen name Bahháj. Volume VI has a different form of the pen name.

- **Observed.** [Are the strongest parallels to the Báb in the third collection embedded in an older tradition?](attestations/controls.md) All three compared texts introduce a quotation. The words about destiny have an antecedent attributed to ‘Alí. Word order varies within the Báb’s own citations.

- **Observed.** [Are AB00014 and AB00021 independent evidence for the two Bayán readings?](attestations/bayan.md) One commentary is embedded in the other record. The common material starts at paragraph 38 and reaches the end of both records. A printed edition already describes the join.

- **Observed.** [Do the endings of X.4 and X.5 connect two addresses with instructions for copying?](copy-orders/README.md) The second refers back to the first. INBA 29 shows the succession and conditional copying. Some numerical readings are uncertain. BB00314 gives a practical parallel.

- **Observed.** [Who is named in the chapter before the surah of unity?](index-table/README.md) The previous chapter supplies Abū Lahab. Two related letters explicitly use the predicted example. They are not independent answer keys. The positive counterpart Zayd was absent.

- **Observed.** [What is copied inside the Princeton 3 interval for the work between the shrines?](index-table/leaves.md) Three excerpts occur in descending order of their source positions. The final gate precedes the Friday and dawn prayers. Other works intervene. One predicted opening word appears absent.

- **Observed.** [Does the earlier inscription mentioned in a Persian letter match a first field in the Báb’s instructions?](index-table/circle.md) The Throne Verse comes first and names second. BH11677 records a replacement. Persian Bayán VI.10 specifies the earlier verse and the position of the names. More than one construction fits.

- **Observed.** [Is the shorter entry an independent confirmation of the longer letter?](weekday/README.md) The publication continues the same letter. BB00245 stops at the end of printed page 5. The next page continues the same third group and gives both predicted headings.

- **Observed.** [Can the mirrors before the tree be predicted from a second argument?](products/route.md) One quotation matches exactly. The first is exact after normalization. The second differs in one spelling. The later profession fails.

- **Observed.** [Can the three paragraphs ending in the ring be located in a longer visitation?](products/README.md) All three occur in order. The First visitation gives a longer middle passage and looks back to an earlier revelation after the ring comparison.

- **Observed.** [Can the two separately introduced ring sayings be located without their shared ring phrase?](products/readings.md) Two distinct longer contexts. An independent comparison selects the First for one and the Last for the other. The literal forecast of the ending fails.

- **Observed.** [Does another passage fill the same syntactic position as the triangle-before-square title?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md) Zero alternatives for 34 spans with three flanking words, 43 across six queries with two. BB00003 ¶3096 has a parallel in BH01816 ¶1 with عليا قبل محمد. That shorter frame also has 17 other alternatives.

- **Observed.** [Can a whole-document duplication screen account for the 172 result?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/cadence.md) The only pair above 60% in 82 records was the known name-choice pair. The two scored sets were disjoint. Neither score changed after checking full text or distinct masks and grouping above 60% or 80% of the shorter set of five-word strings.

- **Observed.** [Do the other two instances under Bahá’u’lláh have a textual source for their title order?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/five-quotation.md) Both are identified as quotations of the Báb. The wording matches BB00080 ¶20. The second clause appears in a margin in one manuscript.

- **Observed.** [Can readers notice a mixed clause when the vocabulary remains natural?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/matched-language.md) Both readers crossed all 24 engineered joins. Only 17 of 24 were accepted as connected fragments or clauses. Fully scrambled controls crossed zero of 16.

- **Observed.** [Can indirect evidence recover pairings when all four direct links are masked?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/unseen-joins.md) 59 wins to 33 losses and 148 to 69. Eight and three ties respectively. Half credit gives 63 and 68 percent.

- **Observed.** [Do plausible rearrangements pass the same fragment threshold as ordinary excerpts?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/two-streams.md) Seven of eight original passages passed, zero of eight fixed swaps and four of eight high-scoring alternatives. Each alternative was chosen from 22 remaining chunk orders. The numerical threshold did not require identical meanings.

- **Observed.** [How sensitive is the three-word peacock image to spelling and clause order?](https://github.com/empyrien/wordofgod/blob/5ac20c1548fe29a888205ddca56b1f2f401d835e/research/order-clues/crossing.md) One fewer wāw removes both the peacock and sorrow from the numerical selection. The Princeton page appears to have the shorter spelling. The extracted image did not continue into a shared reading. The same ending slots appeared in 1,008 of 4,796 eligible clause shuffles.

- **Observed.** [Does the prayer itself repeat the construction around the gift?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain.md) Yes, in a passage about calamity. Only BH00154 repeats this three-word frame among 33 BH occurrences. The later flanks total 76,880 and 11,654. The first changing noun goes from 89 to 178 and the second from 125 to 253.

- **Observed.** [Can a doubled pair divisible by 17 occur in earlier Arabic devotional works?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md) One pair of transmitters in two books. The ten OpenITI works yielded 38,772 distinct pairs and 62 doublings. Al-A‘mash and al-Mas‘údí give 442 and 221 in IT08 and IT09.

- **Observed.** [How long do the ten correct visible continuations last?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md) One familiar formula reaches four words. Seven stop after one word. Two are reciprocal instances of the same two-word agreement. BH03636 and BH00679 share لا اله الا هو, then change titles.

- **Observed.** [Do adjacent texts use more of the same title spellings?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md) Clustering in all four panels. Within-book shuffles match language, length and number of titles. Grouping can reflect compilation and audience.

- **Observed.** [Where does spelling similarity arise under local shuffles?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md) Strong contributions from openings. Splitting credit across first ten, middle and final ten words shows excess opening overlap in AQA and INBA. No reliable closing to opening direction.

- **Observed.** [Does the opening of the first Ṭaráz contain all three singular forms and the word for knowledge?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md) Four forms together in the first fourteen joined words. The first Ṭaráz concerns knowing oneself. The first Tajallí concerns knowing God. The Íqán and BH00210 explicitly pair these concepts.

- **Observed.** [Can the nineteen units recover shared language in the fifteen Glad-Tidings?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md) Two strong correspondences, both in the Ishráqát. The sixth Ishráq and third Glad-Tiding share eight consecutive words. The eighth and thirteenth share 72. The name rule identified only one of the two.

- **Observed.** [Can the sentence tests recognize actual adjacency and an inserted message?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md) Real neighbors share more phrases. A three-word comparison detected original order in both panels. The extraction test also recovered an inserted twelve-word sequence.

- **Observed.** [Can a phrase comparison recover the four-part Bell example?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md) Yes when ambiguous endpoints are removed. Taking the longest disjoint phrases missed the two middle units. Removing contested words preserved four distinct blocks.

- **Observed.** [Are 47 responses stable across electronic paragraph divisions?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md) The response sequence agrees. The library and PI represent the text differently but have the same 24 A and 23 B. There are 95 PI paragraphs including the heading.

- **Observed.** [Can the order of distinctive phrases recover a named citation?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md) A direct reference to the Persian Bayán agrees. Across the author labels, 70 forward chains outside shared families come from 49 pairs. Four more occur inside families. The longest under the core filter points to VI.8.

- **Observed.** [Does an automatic speaker cue identify these parallels?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md) 63 of 70 have a nearby cue. Inspecting the remaining seven finds editorial remarks, quoted prayers, commentary and a known attribution problem. Two records with a 120-word overlap already point to the same translation.

- **Observed.** [Which passages could enter both sides of a future holdout?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md) 203 paragraph locations flagged. The index includes both definitions of an aligned block, isolated matches and shared families. Some positions are counted in both methods.

- **Observed.** [Does the record preference also work with five words of matching context on each side?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md) Twelve correct and four abstentions. After excluding all five motivating records and shared families, only two cross-author contexts remain. One agrees in spelling and one differs.

- **Observed.** [Are the eight-band sequences repeated in other records?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) Only parts recur. The complete row of 19 names, rim and new six names occur here alone in the chosen spelling. The opening formula is common.

- **Observed.** [Does Bahá’u’lláh use both readings with sum 1,073?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) Both strings occur, with different boundaries. The Seven Valleys treats Q 1.6. BH02026 and BH07424 both precede the other fragment with إن. That yields 21 letters and 51 extra points.

- **Observed.** [Which three positions are absent in the short English list?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/names.md) The attached words resolve two indistinguishable mīms. Three images and the source in print preserve positions ten through twelve. The difference is one complete name, حكم.

- **Observed.** [Do the actual passages in Bahá’u’lláh continue after these nineteen letters?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/an-am.md) All three continue the known verse. The Báb’s staged text has no exact match. No instruction there places this verse in the drawing.

- **Observed.** [Do manuscript images preserve the stages of the multiplication?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/remainder.md) All three preserve the sequence of operations. INBA 14, INBA 40 and Princeton 2 show ten, multiplication by thirteen and a reference to final hāʾ. The order of words for first and alif varies.

- **Observed.** [Are the writings with the repeated subtraction long verbatim duplicates?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/witr.md) No long run with either adjacent gate. The same formula is surrounded by different text in Arabic and Persian. Shared traditions or abridgment remain possible.

- **Observed.** [Do the two short pairs occur in a common clause before expansion?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md) Both pairings appear together in the two inventories. BB00052 has a single intervening word. BH01828 has the same order. Other BH paragraphs can put the pairs in reverse.

- **Observed.** [How far does the last pair in reverse carry across works?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md) A third word isolates one explicit quotation. The order الأعلى الأبهى is common in BH. Requiring الأجمل just before it leaves the Báb’s prayer and its known quotation.

- **Observed.** [Is the one title the only textual difference in this part of the prayer?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md) Other words also differ. The comparison includes مثله versus أعلى منه. A longer stretch present in the standalone inventory transcription was absent from both inspected standalone lines.

- **Observed.** [Does the turn from the last month to the first give the same slot?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/gate-month.md) The calendar puts A‘lá before Abhá. The Báb explicitly names the two ends of the year. Continuing from one to the other is inferred.

- **Observed.** [Is a last-to-first transition actually written in a repeated frame?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) The sequence of nouns follows months 18, 19, 1 in BB00411. The printed inventory supports the sequence. No other eligible paragraph pair repeats the turn.

- **Observed.** [What are the words immediately before the descriptions?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) Calendar nouns occupy all nineteen positions under the wider spelling rule. Medial hamza and attached endings restore four. Allowing مشيتك restores month eleven.

- **Observed.** [What follows the phrase ending in Thy Name in another prayer?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md) BB00051 explicitly compares the number of Mustagháth. The same five-word introduction is followed by a single name. The manuscript supports the numerical comparison.

- **Observed.** [Does one source demonstrate both a year-end return and ordinary continuation through month three?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/README.md) BB00411 does both. Paragraph 7 keeps the next month after Ajmal. Paragraphs 11–13 place Bahá after ‘Alá in a different frame.

- **Observed.** [Does BH11692 have an opening outside the staged text?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md) The short opening check passed. No 16-letter substring at the stated offsets in the joined older works for this or the three reserve incipits. Internal phrases still recur.

- **Observed.** [How much of the commentary on Joseph repeats the Qur’án word for word?](changed-word-reading/README.md) 1,873 runs covering 11.4% of the words. Of the runs of four or more equal words, 1,683 match the Qur’án exactly, 171 differ in one word and 19 in two. They hold 11,178 of 97,999 words.

- **Observed.** [Where do Bahá’u’lláh’s writings repeat the commentary on Joseph word for word?](changed-word-reading/README.md) 24 long runs in ten texts, from eight chapters. Runs of ten or more words with a non-Qur’ánic word form come from chapters 4, 24, 28, 29, 54, 57, 58 and 93. The Lawḥ-i-Sarráj holds seven runs and the Kitáb-i-Badí‘ four.

- **Observed.** [Which verse do the two Tablets catalogued as commentaries on a verse of the Qayyúmu’l-Asmá’ explain?](changed-word-reading/README.md) Chapter 4, typed verses 37 and 38, in both. Paragraph 2 of BH00135 shares runs of 21, 27 and 28 words with those verses in INBA 3. AB00017 quotes the same verses phrase by phrase.

- **Observed.** [Do two texts of the commentary on Joseph have the same changed Qur’ánic words?](changed-word-reading/README.md) Same word at 54 of 55 places. The other place differs from the Qur’án in both texts. INBA 3 also has the Qur’án’s plain wording at 55 runs where the second text differs by a word or more.

- **Observed.** [Do Princeton 41 and the Bayanic scan have the quotation’s wording at the eleven places where the second text does?](quotation-copies/README.md) Eleven of eleven in both. INBA 3 stands alone at every one of these places in chapters 4, 28, 30, 54, 57 and 58.

- **Observed.** [Does the Book of Five Modes repeat the register’s rule for each day?](day-register/README.md) Yes on days 5 to 7 in every detail, with differences on days 1 to 4. The figure is called “that Letter” and is to be mentioned five times each night and day. Days 5, 6 and 7 have the same stones and numbers as the register. Day 3 has another number and day 4 another stone.

- **Observed.** [Does the Báb state a general rule for reading a sacred text?](missing-days/README.md) Yes, in BB00654 and other late texts. Words about God in the “ocean of names” are read in the “ocean of creation” as words about the Manifestation of the age. He works this out on the first surah for each age and says that the meaning of all books is like this.

- **Observed.** [Does Bahá’u’lláh use the pair of the two oceans?](missing-days/README.md) No. He has the ocean of names 32 times in 31 texts and the ocean of creation never.

- **Observed.** [Which texts by the Báb put David before Moses, as Bahá’u’lláh was asked about?](missing-days/README.md) Eight texts. BH00018 ¶28 reports the question and answers it. BB00118 and BB00680 give 500 years from David to Moses and 500 from Moses to Jesus. BB00005 has the other order in two places.

- **Observed.** [Does the rule of two oceans match the meanings better than explanations dealt out at random?](two-oceans/README.md) Yes, but a plain reading does equally well. 35 of 95 places against 11.2 by chance. The matches come from believers, unbelievers, the path and worship, where both readings predict the same.

- **Observed.** [Do the two authors explain the words “Guide us to the straight path” in the same way?](two-oceans/README.md) No. For the Báb the path is what God has revealed in the Book of the age. In the Seven Valleys it is the love of God’s Essence and freedom from self, quoted from Khwája ‘Abdu’lláh.

- **Observed.** [Is the one “whose name equals the name of thy Lord, the Exalted, the Great” in the Book of Names ‘Aẓím?](number-riddles/README.md) Probably. Five of 14 texts to him alone open with «العلي العظيم», against 6 of 266 to others. Only the second divine name, عظيم, gives the number of شيخ علي.

- **Observed.** [Do words of his answer stand in the text that the sentence comes from?](asked-sentences/README.md) More often than in texts of similar length. 36% of the words against 21%, in 27 cases. A stricter comparison made afterwards gives 31% against 24%, p = .014. Verses of the Aqdas show no excess. Shared subject matter is enough to explain it.

- **Observed.** [How often does Bahá’u’lláh explain a sentence by letters or numbers when he is asked about it?](asked-sentences/README.md) Three of 39 by both readers, at most five with doubtful and longer answers. In all five the passage asked about names its letters or numbers. This was noticed afterwards.

- **Observed.** [Does the Báb draw letters only out of passages that name a letter or number, as was noticed for Bahá’u’lláh?](bab-answers/README.md) No. In 5 of 25 answers he reads letters of a passage that names none. In four of them a plain explanation comes first. One of the five continues an answer of Imam ‘Alí. The steps differ each time.

- **Observed.** [Where do the two authors say that something is hidden in words, and how do they say it is found?](hidden-claims/README.md) 142 statements by Bahá’u’lláh in 128 texts and 31 by the Báb in 11. Most of Bahá’u’lláh’s speak of God’s words in general. Where a way is given it is mostly God’s gift, insight or reflection. Twenty-one of the Báb’s stand in the commentary on Joseph, largely as a rhymed refrain.

- **Observed.** [Does the Báb say more often than Bahá’u’lláh that the hidden thing is found by letters or numbers?](hidden-claims/README.md) 4 of 28 statements, against 2 of 122. With one vote for each text it is 4 of 11 against 2 of 112, p = .0005, checked afterwards. The Báb’s cases come from a few long works, so the kind of work may explain the difference.

- **Observed.** [What does the Báb say about who can bring out the hidden meanings of the Bayán, and how?](hidden-claims/README.md) Only the Promised One and those whom he teaches. Persian Bayán II.2 also lets others explain the book in one way only, by referring its “letters” to the Promised One and his Letters or to the gates of fire. Bahá’u’lláh cites the first point in BH00004 ¶364. The rule names persons and uses no letters or numbers.

- **Observed.** [Do the authors tell a reader to take, count or move letters, and from what?](letter-instructions/README.md) 51 instructions, 49 by the Báb in 26 texts and 2 by Bahá’u’lláh in one. The commonest kind works on one word that the Báb names, and in 31 of his 49 the result is stated. The search catches 12 of 46 paragraphs cited by three earlier studies, or a neighbour of them, so it misses much.

- **Observed.** [Is an instruction about letters found in more of the Báb’s texts than of Bahá’u’lláh’s?](letter-instructions/README.md) 26 of 83 texts in the sample, against 1 of 34. The Báb wrote more works about letters, and texts enter the sample by the words they use. The result concerns the device and no intention.

- **Observed.** [Is the same rule specific, or would it do as well with the applications dealt at random?](bab-quoted/README.md) Right at 48.3 of 81 places, where chance gives 35.4. The rule and the plain sense agree at many of these places, so this does not favour the rule over a plain reading. Tested among the places where they differ it gives p = .034, checked afterwards.

- **Observed.** [How does Bahá’u’lláh get from the Báb’s words to what he applies them to?](bab-quoted/README.md) Letters or numbers in one of 84 places, by both readers. He mostly applies the words as they stand. The one case is the nineteen temples in BH00132 ¶31, studied before.

- **Observed.** [Which sentence of the Báb’s does Bahá’u’lláh repeat in many texts?](bab-quoted/README.md) “He shall not be pointed to by My allusion”, from BB00078 ¶11, in 54 texts. It goes on “nor by what is mentioned in the Bayán”. Three other sentences looked up stand in six to nine texts. It counts against a key whose answer is his name or coming.

- **Observed.** [Does Bahá’u’lláh explain the sun that the Báb tells believers to address on Fridays as the Báb does?](bab-quoted/README.md) Yes. “By the sun he meant nothing but My Beauty”, BH02236 ¶1. The Báb says in both Bayáns that the practice prepares them to speak so before the true Sun on the Day of Resurrection. It is an open symbol.

- **Observed.** [Does Bahá’u’lláh comment elsewhere on the Báb’s verse “Joseph, O most great Gate, turn away from this tree”?](joseph-name/README.md) Yes, in BH00135 ¶9, where the prophecy lies in the tree. He takes the tree for “the other one”, who denied the Hour, and does not say who Joseph is. The quotation has «المغرسة», “planted”, where INBA 3 and BH00367 have «المخرجة», “brought out”.

- **Observed.** [Did the Báb explain his own parable of the two men?](two-men/README.md) Very probably, in BB00102 ¶10 and BB00145 ¶17. The outward sense is “the tree of unbelief and its shadow”, the inner sense two who “called to Your Cause without right”. No letters are used. He condemns both souls, while the parable praises one of two, so he may mean the pair of deniers it also mentions.

- **Observed.** [Do the sayings that match no text word for word have a source in the Báb’s texts?](lost-words/README.md) 41 of 46 sayings, 17 of them in the same words or a close translation. Both readers accepted 65 of 79 proposed passages and 1 of 105 decoys. Four sayings have no source, and one was accepted by one reader only.

- **Observed.** [Does Bahá’u’lláh also give the Báb words that are no quotation?](lost-words/README.md) 16 of 116 stretches are speeches in the present. He lets the Báb reproach the people of the Bayán from the next world.

- **Observed.** [Stage 1: where Bahá’u’lláh explains a short quotation whose words name no letter or number, is a step by letters or numbers given at no more than one place?](short-quotes/README.md) Holds: 0 of 10 such places. Short matches of 5 to 9 words between all of Bahá’u’lláh’s and the Báb’s texts in the pinned Partial Inventory collection, one place for each paragraph of the Báb’s; typed texts; stage 1, cued by a word of saying

- **Observed.** [Stage 2: where Bahá’u’lláh explains a short quotation of the Báb introduced by his title, and its words name no letter or number, is a step by letters or numbers given at no more than one place?](short-quotes/README.md) Holds: 0 of 37 such places. Short matches of 5 to 9 words between all of Bahá’u’lláh’s and the Báb’s texts in the pinned Partial Inventory collection, one place for each paragraph of the Báb’s; typed texts; stage 2, cued by «نقطه» or «مبشر»

- **Observed.** [Which typed volume does the Partial Inventory text of BB00029 follow?](alphabet-ladder/README.md) INBA 53: 93.4% of words matching, against 92.5% for INBA 86 and 89.0% for INBA 67, as the protocol expected. BB00029 ¶¶69–70 and the whole commentary in four typed texts: the pinned Partial Inventory text and the typed Afnan transcriptions of INBA 53 (pp. 125–156), 67 (pp. 52–85) and 86 (pp. 154–193)

- **Observed.** [Do the verses section of each day rhyme more than the other four sections (share of adjacent paragraphs ending in the same letter)?](five-modes-rhyme/README.md) Yes: the verses rank first in 11 of 12 days, mean rank 1.25 of 5, one-sided p = .00002. BB00005 (Book of Five Modes), pinned Partial Inventory text, ¶¶2–1566: twelve days of five sections, 1,494 paragraphs measured; the afterword, the الاظهر fragment and the register excluded

- **Observed.** [Do the first three sections of each name in the Book of Names end most often in the letters the Five Modes gives its first three modes (ن verses, ك prayers, ه homilies)?](names-modes-rhyme/README.md) Yes: 106 of 168 sections in positions 1–3 have the predicted modal letter, against about 49 by chance, one-sided p < .0001; ن 56/56, ك 24/56, ه 26/56. BB00003 (Book of Names), pinned Partial Inventory text: 176 name units, 112 with sections 1–4 in order; 56 units in the letter tests and 24 in the rank test

- **Observed.** [Does the position of a section in the Book of Names carry a usual last letter, whatever the letter?](names-modes-rhyme/README.md) Yes: mean share of sections with their position's most common letter .53, one-sided p < .0001. BB00003 (Book of Names), pinned Partial Inventory text: 176 name units, 112 with sections 1–4 in order; 56 units in the letter tests and 24 in the rank test

- **Observed.** [Does the first section of each name rhyme most (share of adjacent paragraphs ending in the same letter)?](names-modes-rhyme/README.md) Yes: mean rank 1.67 of 4, one-sided p = .00007. BB00003 (Book of Names), pinned Partial Inventory text: 176 name units, 112 with sections 1–4 in order; 56 units in the letter tests and 24 in the rank test

- **Observed.** [Do Bahá’u’lláh’s Arabic texts that open as prayers end their paragraphs most often in ك, more than his tablets do?](baha-modes-rhyme/README.md) Yes: 217 of 307 prayers (71%) against 190 of 3,083 tablets (6%); difference .645, one-sided p = .00005. Arabic texts of Bahá’u’lláh in the pinned Partial Inventory collection, extracts and duplicates left out: 6,082 texts, 780 prayers and 5,168 tablets by their openings; 3,390 with three or more retained paragraphs in tests 1–2, 2,654 with four or more in test 3

- **Observed.** [Do Bahá’u’lláh’s Arabic tablets (texts not opening as prayer or praise) end their paragraphs most often in ن, more than his prayers do?](baha-modes-rhyme/README.md) Yes: 1,521 of 3,083 tablets (49%) against 50 of 307 prayers (16%); difference .331, one-sided p = .00005. Arabic texts of Bahá’u’lláh in the pinned Partial Inventory collection, extracts and duplicates left out: 6,082 texts, 780 prayers and 5,168 tablets by their openings; 3,390 with three or more retained paragraphs in tests 1–2, 2,654 with four or more in test 3

- **Observed.** [Control: do the Báb’s Arabic texts, classified by the same opening rule, end prayers in ك and tablets in ن, and do his tablets rhyme more?](baha-modes-rhyme/README.md) ك in prayers: yes, 60 of 122 (49%) against 39 of 294 (13%), p = .00005. ن in tablets: yes, 162 of 294 (55%) against 26 of 122 (21%), p = .00005. Rhyme: no, R .307 against .338, p = .64. Arabic texts of the Báb in the pinned Partial Inventory collection, without BB00003 and BB00005, extracts and duplicates: 550 texts, 131 prayers and 329 tablets; 416 in tests 1–2, 388 in test 3

- **Observed.** [Do Bahá’u’lláh’s mixed Arabic and Persian texts that open as prayers end their paragraphs most often in ك, more than his mixed tablets do?](persian-modes-rhyme/README.md) Yes: 8 of 47 prayers (17%) against 82 of 2,325 tablets (4%); difference .135, one-sided p = .00025. Mixed Arabic and Persian texts of Bahá’u’lláh in the pinned Partial Inventory collection, extracts and duplicates left out: 4,183 texts, 60 prayers, 741 praise texts and 3,382 tablets by their openings; 2,372 with three or more retained paragraphs, 47 of them prayers

- **Observed.** [Are the selected PR 8–10 reruns stable across two clean checkouts?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/review-december/README.md) The same eight files differed from the submission twice. Fourteen PR 8 calls left their outputs unchanged. Three numerical files and five doubled-letter files differed in the other studies.

- **Observed.** [Are all four rivers explicitly linked to their expected devotions in a different work?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md) All four in the Commentary on All Food. The four rows implied by separate lists in the prayer appear as actual pairs in BB00247 ¶¶66–69.

- **Observed.** [In the Commentary on All Food what becomes last on ascent?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/README.md) The faculty order reverses. The same four faculties from the opening list occur in reverse, paired with the same devotional acts expressed as words to say.

- **Observed.** [Do two Arabic covenant lists reverse their faculties while retaining the religious themes?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/order.md) Reversed faculties and three close thematic positions. The noun for bodies differs and the fourth explanations are not identical. INBA 69 and 98 confirm the two orders.

- **Observed.** [Do six alternating عند and لدى markers recur in another Tablet?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/parallel.md) A filtered recurrence only. The official BH00305 wording includes an intervening clause with في. The six-clause frame of the original does not recur.

- **Observed.** [What does the Báb change after descent is complete and ascent intended?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md) The faculties trade places. Changing heart, intellect, soul and body to their reverse preserves the devotional functions. Both middle assignments change.

- **Observed.** [Where do numerical figures, geometry, points, the four names and hearing then sight meet in the reader?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md) Only the two starting examples in the searched material. The Báb and Bahá’u’lláh both illustrate how a single subject can have different names. No additional instance passed the full screen.

- **Observed.** [Does the three-clause use of Q 7:179 reverse the order?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md) It rotates the first to last. The eye, ear and heart clauses occur in order 2 3 1. Another parallel with different sentences has 3 1 2.

- **Observed.** [How often do other three-clause source matches change order?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md) Most keep the source order. The lexical matches overlap and need individual review. The calibration verse and Tablet were excluded.

- **Observed.** [How common is reversal among repeated lists of three to five items?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/lists.md) Retention predominates. In the two reversed BH cases the conduct is condemned in both directions. The Báb’s demonstration changes grammatical construction.

- **Observed.** [Can a grammatical search find reversal marked by an author in another tradition?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/lists.md) An explicit local change of perspective. Shaykh Aḥmad reverses four linked names with their recipients. The surrounding enumeration is longer.

- **Observed.** [Which extended chains in the Báb really link successive elements?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md) One of the three does. Two repeat each element with itself. In BB00051 tracing source to product gives air, fire, water, earth.

- **Observed.** [Which recitations accompany a change from a pilgrim to others above the pilgrim?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md) All four stay in the same order. The plural verbs are followed by with you. There is no corresponding second opposite gesture directly introducing the list.

- **Observed.** [Does an earlier Arabic account share the second BH river order?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md) A precedent in Biḥār al-anwār. The four drinks occur as wine, milk, honey and water. Other orders occur too.

- **Observed.** [Does then predict the reverse of gives life and causes death?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md) It often introduces this particular mirror. The BH comparison with and has only one such continuation in seven. The Báb has a similar contrast.

- **Observed.** [Can seeing two additional words predict the exceptions more closely?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md) Three exact continuations. The repeated then case and both how He wills cases worked. The forecasts about graves and justice failed.

- **Observed.** [Where are first and last and inward and outward both predicated reciprocally?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/names.md) Five sites in the Báb. The second pair can start on either side. No BH case passed the full double test.

- **Observed.** [Do shorter possessive exchanges carry over to Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/names.md) Two recurrent wordings. The first and last expression and the inward and outward expression have different possessives. The predicted their inward construction in Gems fails.

- **Observed.** [Do the two paired contrasts in Gems recur in the Commentary on He?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/saying.md) Yes, with a pair exchange. The title gaps are 3, 4 and 3. Five of seven internal words match. In another copy the transition verb differs.

- **Observed.** [Does ليكمل القول lead to the four names?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/saying.md) All four give the received order. The predicted final محيط in BH05789 fails. Both copies have عليم. Keeping the usual four names in order is as accurate.

- **Observed.** [Which pairs correspond to descent and ascent in the earlier explanation of Q 57:3?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md) First and Last take descent, Outward and Inward take ascent. Shaykh Aḥmad discusses why one precedes the other. The values 5, 6, 6, 5 annotate his letter assignments.

- **Observed.** [Are the two 260 sums grammatically parallel?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md) The objects are parallel. The speaker asks God to see the tears of the eye and hear the yearning of the heart. Including the two verbs breaks equality.

- **Observed.** [When equal-sum word pairs return in other Tablets, what order is common?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md) Keeping each phrase together dominates full reversal. The original eye and heart words have no comparison within 250. The other phrases often exchange places as units.

- **Observed.** [Can the reported numerical and order counts be checked from the committed tables?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/reproduction.md) The independent structural checks pass. The audit also compares two implementations of the multiplier search. This checks output consistency separately from source interpretation.

- **Observed.** [Which list changes when the seen is named before the unseen?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens.md) Two entire groups exchange places. The commentary on wāw has first appearances then later ones. The inventory of the commentary on Kun gives the opposite order.

- **Observed.** [Can the same score recover an order deliberately disturbed in advance?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md) Context makes recovery easier. The source was changed by the inverse of the test operation. The wider version includes the joins at both ends.

- **Observed.** [When the earliest year is named last, do the other two also trade places?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dates.md) Nine stays before Eighty. The Tablet to a Letter of the Living places an appeal about beginning and end between Eighty and Sixty.

- **Observed.** [Does a corresponding Tablet have the reported phrase near its end?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/offices.md) The Tigris passage has both orders. The wording in the letter of Khádim points to BH00394. The looser location prediction holds, the stricter location and extra title or place do not.

- **Observed.** [How much of the four-pair construction survives the quotation?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/mirrors.md) The first two pairs recur. The Báb has Inward to Outward, Outward to Inward, First to Last and Last to First. The shorter citation moves directly to Last.

- **Observed.** [Must an ascent at the mineral reverse the sequence of letters?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/ranks.md) The next rank continues forward. The journey in the commentary on hāʾ changes direction. The letters in the comparison series continue through the next worlds.

- **Observed.** [Do all five candidate endings occur together in another order in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/five.md) One short group in the Súriy-i-Haykal. Section 22 gives their order as 3, 2, 4, 5, 1. The five-verse instruction does not recur with them.

- **Observed.** [When does the highest become lowest in the explanation of the inverted wāw?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/waw.md) At the end of the first six. The alif between two wāws marks the transition to another creation. The comparable passage identifies the upright alif with the Point.

- **Observed.** [Do the four stations specify four verbs in another passage of the Báb?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/point-corners.md) All four verbs fit. First, Last, Outward and Inward correspond to creating, providing, causing death and giving life.

- **Observed.** [How often do four colours appear in either of the two simple orders?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/colours.md) The ordinary order is more common. The Báb’s initial vocabulary gives 61 overlapping strings of four different colours. A predicted action with white is present as a participle in another copy.

- **Observed.** [Given inward and honey, which drinks accompany the other three positions?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/transfer.md) Three expected pairings in order. The first with water, the last with milk and the outward with wine occur in paragraph 138 of the Book of the Reckoning.

- **Observed.** [Does putting water last require reversing every river?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/water.md) The Báb gives two different orders. In Kawthar the ascent reverses all four. In the red dome milk, honey and wine stay together before water.

- **Observed.** [What trades places between the passage on the elixir and the Tablet of Job?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/lines.md) Two nouns change order. The Báb has the two lines before the two secrets. Bahá’u’lláh has secrets before lines. The Báb also uses that order elsewhere.

- **Observed.** [Do the first four distinct nouns reverse between chapters 101 and 108?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/luminaries.md) The four first occurrences reverse. Chapter 108 repeats lines after completing the four. The adjective relevant to the proposed instruction occurs on that repetition.

- **Observed.** [Are the same three groups named in reverse with the two links intact?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/opponents.md) The outer groups exchange places. BH00283 and BH00459 both use two negative links. The middle term stays fixed. Two further passages lack both links together.

- **Observed.** [Do the two symbols keep a middle position between matters and names?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/one-temple.md) The ends exchange places. BB00564 and BB00238 keep concealment at the two symbols. The verbs differ.

- **Observed.** [What changes between the two clauses about beauty and the temple?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/temples.md) Former and latter exchange their roles. The beauty of the former in the temple of the latter gives way to the beauty of the latter in the temple of the former in BH00084.

- **Observed.** [Can we recover the proposed insertion and direction calculation without rerunning the original search?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/reproduction.md) The row-level checks agree. Testing each deletion locates the unique missing position. Enumerating the labels reproduces the direction calculation on stored scores.

- **Observed.** [Do two Tablets exchange just the third and seventh words of the same phrase?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) Both orders verified in page images. BH09507 ¶2 and BH00948 ¶17 keep the horizon, sun, wisdom and conjunction. Both describe a rising.

- **Observed.** [Does a single Tablet return to the shorter word after the sun of elucidation?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) A lexical return in BH02532. Bayān as a book precedes the sun of tibyān and a return to bayān. The second interval lacks a second sun.

- **Observed.** [How often do the original nouns recur on either side of the sun?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) A minority of opportunities in both directions. Ten forward sites belong to nine works. Two starts in BH00154 share one later answer.

- **Observed.** [What happens without the lām before all things?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) The two Bahá’u’lláh sources repeat one passage. BH11278 ¶22 and Additional Tablets ¶2439 overlap. Four of the eight BB instances come from BB00002.

- **Observed.** [Does bayān two places before wisdom predict the exact word after and?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md) Nine of ten changed forecasts succeed. The other word is recognition in BH00585. The default and the new rule both miss it.

- **Observed.** [Does the ending rely on a single repeated opening?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md) Seven distinct four-word openings. Taking only the first of each gives six wins and a tie. Rains has both endings.

- **Observed.** [Does allowing the conjunction to join the next word change the result?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md) A second miss appears. BH11283 ¶2 gives rains and recognition. The primary score is unchanged.

- **Observed.** [Does the two-place cue outperform nearby distances?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md) Nine wins at two, six at three. Searching the previous forty positions admits many more triggers and thirteen losses.

- **Observed.** [Does the choice persist outside the solar and date clusters?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md) Some examples remain. Removing the five solar records or the five with a 1290 label leaves four of five each. Removing both leaves two of three.

- **Observed.** [Does the opening of a blessing repeat in other complete sky expressions?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md) Three further occurrences. All three continue with the specified next word. The most frequent single-word comparison gets one right.

- **Observed.** [Do all six directions occur in the heaven of stars?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md) Every ordered pair of distinct nouns. Ten records put utterance, recognition and proof in both roles. No other complete trio appeared in the same search.

- **Observed.** [Do the complements exchange without moving the images?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md) One pair across records. BH00849 ¶20 and BH08445 ¶2 give the two orders. The spelling of the pearl plural varies.

- **Observed.** [Is this the only same-month pair among the dated sea examples?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md) Yes, within the small frame. The common 1299-09 label occurs in 126 inventory records. A catalog date does not imply a common day of composition.

- **Observed.** [How many other seven-word settings exchange positions five and seven?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md) 489 different templates in both directions. The intervening token is the conjunction in 12,763 of 12,904 comparisons.

- **Observed.** [Can a second calculation reproduce the matched probability and the main counts?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/reproduction.md) The independent arithmetic agrees. Counting allocations of the right words gives the same fraction as allocating the left. The audit checks the mirror, wisdom, address, stars, dates and revisions.

- **Observed.** [Does the Báb express both orders using after?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/nouns.md) Both directions on the page. In X after Y the earlier event is Y. The Báb has both orders in distinct discussions.

- **Observed.** [Can a nearby direct or indirect marker complete the profession of faith?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/address.md) A strong grammatical cue. The words are أنت and هو. Their totals differ by 440.

- **Observed.** [Does a visible sun or light improve the choice of shining verb?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/horizon.md) The direct arrangement is informative. The intermediate horizon layout ties the common answer for these two subjects.

- **Observed.** [Is the same light associated with shining more at a horizon than elsewhere?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/horizon.md) Yes in this comparison within works. Keeping the light noun fixed reduces differences in vocabulary.

- **Observed.** [Can the same four surrounding words hide opposite verb endings in two Tablets?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/face.md) One especially clear success and two failed pairings among four. BH01739 gives أشرق and BH05429 gives أشرقت between الوجه إذ and من أفق. Two other pairs kept the shorter form.

- **Observed.** [Does the proposed subject recover the complete written verb?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/face.md) It beats either constant. Six answers were outside the two usual words. Previously unmarked targets gave 19/22. No wholly unused paragraph qualified.

- **Observed.** [Does the Báb pair each of two records with a different noun?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/README.md) The higher takes the longer form. BB00029 moves from the higher record with التبيان to the lower with البيان.

- **Observed.** [Can these words still be anticipated in known formulas?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/corners.md) The immediate continuation can be decisive. The neighboring expression فيكون is especially informative. A comparison in two other authors repeats a single phrase.

- **Observed.** [Does the discussion of a gate of letters consider who speaks?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/gates.md) The Báb uses the example of justice. The same discussion includes both bayān and tibyān. The Báb does not prescribe adding or subtracting 400 here.

- **Observed.** [Is the missing verb sometimes before a recipient rather than right before the gate?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/between.md) The location matters. Before علي the forecast يفتح fits often. With الله intervening, the other four forms have an extra initial letter.

- **Observed.** [Does a final object pronoun help identify the earlier request?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/reckon.md) A real but highly repetitive relation. Of 134 matches 75 have كتبته, 58 قدرته and one كشفته. No success among the two strict reverse positions.

- **Observed.** [What helps identify the subject before كل شيء بقدرتك?](https://github.com/empyrien/wordofgod/blob/980058bb1ef8a0bdbc920f171dc09396109f3912/research/when-four-hundred/requests/replication/README.md) Two parallel continuations favor an active subject. In BH08275 the following phrase refers to everyone with a tongue. BH07679 repeats كل شيء with a second verb of acknowledgment. The reader kept alternative parses open for the remaining three.

- **Observed.** [Can a separate recount reproduce the reader comparisons?](https://github.com/empyrien/wordofgod/blob/2464b70509c38355704018b26cc208c48be69ee8/research/parallel-clause/recount.txt) All 312 recorded decisions accounted for. An implementation independent of the original scoring script matched the role, word and letter comparisons. It verified the assignment of versions and flagged uneven reader workloads by condition.

- **Observed.** [Are the seven apparent matches in a looser search twelve distinct correspondences?](https://github.com/empyrien/wordofgod/blob/02b56cf22c986ee4c1829a4ab863026f4b2f12b7/research/extra-words/README.md) At most three shorter positions. Six of seven pairs reuse a single position, and one has three. Thirteen points of BH00248 all matched word 80 in paragraph 2112 of the Book of Names.

- **Observed.** [Does the Báb’s ruby comparison locate a passage of Bahá’u’lláh mentioning certitude?](https://github.com/empyrien/wordofgod/blob/e3399d982c9e68d6d0d71cc4aaf724bd17aa77a6/research/ruby-and-certainty/README.md) Faith and certitude are each a wing of ruby. One Persian passage of consolation places the two nouns seven positions apart, in reverse order to the Báb. Bare forms are essential. Both pinned inventories have identical readings.

- **Observed.** [Does the definite noun following ‘which is’ identify the previous noun?](https://github.com/empyrien/wordofgod/blob/448d885259c81afbb22ca621a8f214353bb54524/research/explanations/README.md) Two readers agreed on identification at 19 of 236 sites. In 195 places both assigned the pronoun to something else. Two described the same referent, six drew two uncertain judgments and fourteen drew different judgments.

- **Observed.** [What happens to rising and setting when the two attributes recur?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/petition-words/two-names.md) The images exchange positions while the attributes hold their order. BB00070 ¶14 and BB00110 ¶35 both say جعلتني. Searching the 19 preceding words finds that expression at just these two among the relevant rising and setting pairs, leaving two possible orders.

- **Observed.** [Do the two authors share changes to the Qur’anic mountain verse?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/voice-and-mountain/mountain.md) Both add an oath and every mountain. BB00002 ¶978 retains the verse’s predicates. BH01816 ¶2 changes what descends and pairs خاشعاً with خاضعاً. Three manuscript locations per author support the key words.

- **Observed.** [Do the two passages refer to the same commentary endpoints?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-four-birds/README.md) The endpoints occur in opposite order. The Báb’s Ja‘faríyyih moves from pages 1 to 470 to 588. Bahá’u’lláh’s tablet moves from 588 to 3 to 1, with four ordered bird actions and a different noun for dove.

- **Observed.** [Can two exact snippets locate the backward step within the introduction?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-four-birds/reproduction.md) Two matches locate the birds and the Point. Allowing two places within the same end retrieves the known move from birds to Point in Bahá’u’lláh’s extract.

- **Observed.** [Do the two later texts substitute ‘Alí for Zechariah?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/maryam/witnesses.md) The shared wording and ‘Alí survive in handwritten sources. Chapter 6 of the Báb’s commentary and one Tablet of Bahá’u’lláh use the Maryam wording with ‘Alí. Chapter 80 also echoes phrases associated with Sinai, which complicates its proposed connection to chapter 42.

- **Observed.** [What survives when the two endings and sum are searched without a cue?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/masud/counts.md) Thirteen echoes and one grammatically different pair. The independent-looking pair in BH00205 begins هناك, whose final kāf plays a different grammatical role. The Báb’s attested ربك عبده continues with علياً.

- **Observed.** [Which known commentary best fits the Báb’s reference to al-Ḥamd?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/answerer/README.md) BB00032 fits the title and sequence of topics. Among four candidate texts only the long commentary combines a question on the chapter, Qur’an 55 interpretation and both names as alternatives. A traditional Qur’an 55 interpretation can explain some shared material.

- **Observed.** [How often do these exact name orders survive the wider scan?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/one-more-ali/tests.md) The known Báb sites supply all six primary hits. Other panels have zero exact matches under the 48-token rule. One Báb match combines a preposition and transmitters across paragraphs. Interrupted scans add routine roster occurrences, while a quoted variant of BB00657 changes the ending.

- **Observed.** [How many of the prayer’s ordinary names occur under the same letters in earlier lists?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/thirty-names/tests.md) Eighteen of 28 match at least one chosen list. The fixed inventory headwords were compared with manually selected ordinary-letter headwords in SK082 and SK125. Changing only the thirteenth name adds one to the union.

- **Observed.** [Which of the Báb’s candidate commentaries carries both article-bearing terms nearby?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/land-and-lord/fatimih.md) The long al-Ḥamd has the close pair and fits the explicit reference. BB00076 ¶31 directs readers to an al-Ḥamd commentary. The pair occurs after the discussion of Qur’an 55 and the names in the long commentary. The direction may refer to the work more broadly.

- **Observed.** [How often does the land of Syria wording carry the vowel contrast?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/land-and-lord/isaiah.md) Five concordance rows place land and righteousness together. An Arabic printing points both senses. One Persian family reverses their order before quoting the latter part of Isaiah 46:13. An allusion to the omitted first part remains interpretive.

- **Observed.** [Does a distinctive adjacent pair locate another transcription?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/nine-subtotals/headings.md) One pair identifies a previously compared opening. Searches within paragraphs allowed documented particles and kept the variants separate. باسط وازع at BB00108 ¶3 points to Princeton 3, 42v–43r.

- **Observed.** [Are landmarks on both sides of the gap shared by the same inventory records?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/a-line-across-the-page/README.md) Several longer landmarks link the two records. Normalized within-paragraph searches included all record variants. The gap occurs in BB00005 ¶1540 and the fuller wording appears in BB00108 ¶40.

- **Observed.** [Does another text explicitly put both groups of gates together?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-gates/README.md) Chapter 48 of the Báb’s Joseph commentary names seven of each. The gates of hell and bliss occur near its ending. Earlier sources treat the two groups or opposing faculties. Applying the parallel to the prayer’s second group remains interpretive.

- **Observed.** [Can the last two actions forecast the five preceding verbs?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-last-two/README.md) Five of five verbs and their stage nouns matched. In BB00298 ¶8 the planned verb continuation beat the proposed possessive forms. MKI 4494 p. 86 supports the stricter marker in the first clause, where the electronic text reads differently.

- **Observed.** [Which forecasts match the broader al-Kawthar passage?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/triangle-and-fish/README.md) The square follows the triangle. Admitting a wider triangle vocabulary yields one additional window. The two luminary forms, four distinctive Joseph phrases and the two specified fish and sea phrases are absent.

- **Observed.** [Do omitted source forms occur near literal quotation edges more than in matched contexts?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/before-the-quotation/counts.md) Seven of ten panels pass the Holm-adjusted threshold. The screen extends a unique five-word seed. Rare forms weigh more, and removing an attached particle or ending is allowed. Some leading examples continue a variant reading of the same verse.

- **Observed.** [Which of five Arabic Isaiah witnesses matches both quoted stretches?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/before-the-quotation/README.md) Only Van Dyck supplies both quotations in full. The quotation in the second citing work belongs to the same textual family. The match supports a translation family without identifying a particular copy. Parts of Walton’s pointed column are provisional.

- **Observed.** [Does Browne’s printed reading contain the two predicted words in paragraph 12?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/the-third-clause/README.md) The printed extract matches exactly. The third day-person pair in BB00063 was predicted to add يظهر من. Browne prints both words in the expected place and retains the distinct suffix in the first pair.

- **Observed.** [How many distinct seven-word strings do five retention rules omit?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/all-records/README.md) The main rule loses 3.48% of the pooled distinct strings. Windows can cross paragraphs within one record. The losses are set differences against the retained corpus. The longest-record rules use normalized word count.

- **Observed.** [What does the unchanged bearer screen recover among omitted records?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/all-records/README.md) The Kitáb-i-Badí‘ adds seven overlapping eight-and-throne windows. The windows all come from one record, in ¶¶438, 441 and 442. The omitted BB records add one eight-and-letters and two four-and-four windows. Omitted BH records also add six carrying-and-throne windows.

- **Observed.** [Where do witr and the vocabulary of absence and limits occur?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/middle-zero/counts.md) The concordance includes non-numerical uses. The main census checked singular witr and exact or broader anchor pairs. Siyyid Kāẓim supplies a close parallel about stages of action.

- **Observed.** [Where does the complete action order occur in a Bahá’u’lláh-catalogued work?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/orders-of-being/README.md) BH00634 preserves the forward list. The two compact passages belong to Khádim’s opening and an attributed saying. The extended reading draws on the ordered exposition. The Bahá’u’lláh quotation ends in ¶6.

- **Observed.** [Is the order of jinn and angels stable across witnesses and works?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/orders-of-being/README.md) Different explicit passages use both orders. Hā and BB00098 give jinn before angels. BB00075 puts angels before believing jinn. First-occurrence matches can recognize earlier incidental words.

- **Observed.** [Do the explicit turn markers occur with both title orders?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/two-addresses/README.md) The markers are found only in the Tablet to Hardegg. The visible turn describes recognition and rank. The letter-number discussion occurs later. The omitted BH05200 case lacks the pair and the opening.

- **Observed.** [Do the selected words reproduce a contiguous quotation?](https://github.com/empyrien/wordofgod/blob/4269dd396c6d2b21d7da101ed401fffd10ad520c/research/inserted-words/README.md) No intact example in either order within the checked paragraphs. The full source window in four BH examples also occurred in the Reference Library. The selected words do not form an intact quotation there.

- **Observed.** [Why did the largest chain stop at 360?](https://github.com/empyrien/wordofgod/blob/59f5568dada26056127880baca867a5f02e9ee8a/research/paired-leaves/README.md) The last of 361 starts does not open another interval. The alternating formulas occur throughout BB00016, including both at the last entry.

- **Observed.** [Are the two rows of BB00675 separated passages of the same poem?](https://github.com/empyrien/wordofgod/blob/9cca28072f43804c7ad2560dd5071fac57a36d5e/research/two-verses/README.md) Both located, in the same order. Each of three versions in the Princeton codex gives both places. The differences in starting positions are 52, 27 and 68 half-line cells. There is a new basmala between the two rows and BB00674.

- **Observed.** [Does a manuscript group two epistles matching the names in BH00383?](https://github.com/empyrien/wordofgod/blob/86866951b4d0e553849d2c17650afd00855bec38/research/one-volume/README.md) One confirmed physical pairing. BH00085 ends on the same page where BH00018 opens under a repeated red heading in INBA 39. The detailed contents treat each as two units.

- **Observed.** [Can these paragraph breaks be treated as stable across editions?](https://github.com/empyrien/wordofgod/blob/86866951b4d0e553849d2c17650afd00855bec38/research/one-volume/README.md) Same normalized wording, different divisions. BH00085 has 58 and 20 paragraphs. BH00018 has 91 and 49. The two normalized strings match their counterparts in full.

- **Observed.** [Can readers distinguish entire passages from exchanged pieces at five joins?](https://github.com/empyrien/wordofgod/blob/2bb30936eb1948ca8a4efc39b0551d5157a56be1/research/phrase-joins/README.md) Helpful for calibration. 15 of 24 genuine passages and none of their 24 counterparts passed the full check. A separate accidental four-piece opening failed at the next word.

- **Observed.** [Does the preceding letter connect the same region and a volume?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/epistle-context/README.md) Yes, identity open. BH01084 and BH00383 each mention the land of Khá and one volume in a single paragraph.

- **Observed.** [Does the short prayer always end at the titles?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/epistle-context/README.md) Two endings. An identical opening through the titles is followed by two additional petitions in another setting.

- **Observed.** [Does a whole-document similarity cutoff hide genuine additions?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/long-additions/README.md) Yes on controlled insertions. The local search also detects notes, movement and repetitions. Reading the pages is essential.

- **Observed.** [How often does a copy have an extra stretch between matching sides?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/long-additions/README.md) Several candidates. In 33 typed documents, 17 locations survived the rarity and coverage checks.

- **Observed.** [Is the second Tablet to Yúsuf longer in the authoritative electronic edition?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/long-additions/README.md) Shorter there. Paragraph 18 agrees with the short inventory reading. INBA 38 has a different description of resurrection.

- **Observed.** [Can repeated final words predict an exact short reading?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/return-of-titles/README.md) Four typed locations. Handwriting retains the substance at every one. Three locations are outside the earlier hosts.

- **Observed.** [Is the extra counsel to Yúsuf in a printed edition?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/return-of-titles/yusuf.md) Yes. The word sequence is missing from both inventory snapshots. Print and two equivalent online texts have it.

- **Observed.** [Does any additional address appear on its own?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/letter-packet/README.md) One known item recovered. One further address turned up three times in volume 84. The relationships are already represented in the catalogue.

- **Observed.** [Can five petition terms identify a separately filed response without its name?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/letter-packet/README.md) Yes with adjusted forms. BH03388 alone covers all five. Its order differs. The fixed vocabulary works in two of three typed copies.

- **Observed.** [Can a model distinguish the original Arabic pair of joins?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/swapped-endings/audit.md) Replicated. Both reserved panels exceeded the predeclared lower-bound requirement.

- **Observed.** [Can grammatical agreement improve the rank of an embedded work?](https://github.com/empyrien/wordofgod/blob/d863d66bbab8993398f334e9615af81239031423/research/notice-replies/readings.md) Limited rank advantage. The mean fraction of rivals beaten rose from 49.57% to 60.62% in the extension. None was uniquely first. The earlier panel missed the thresholds.

- **Observed.** [Can masked readers assign both openings if given two introductions?](https://github.com/empyrien/wordofgod/blob/d863d66bbab8993398f334e9615af81239031423/research/notice-replies/readings.md) Passed for paired choices. The first reader missed one. Both were shown the same material in separate shuffles.

- **Observed.** [Does assignment survive removing the nearest 24 words on each side?](https://github.com/empyrien/wordofgod/blob/d863d66bbab8993398f334e9615af81239031423/research/notice-replies/readings.md) Passed on these pairs. Both fresh sessions missed the same four pairs. Both flagged two possible names or titles.

- **Observed.** [Do first choices among forty beat unrestricted shuffles?](https://github.com/empyrien/wordofgod/blob/d863d66bbab8993398f334e9615af81239031423/research/notice-replies/readings.md) Weak test passed. Each reader found six of the thirty available texts. A later comparison restricted to the twelve intact pairs did not show a reliable advantage.

- **Observed.** [Can the actual pages distinguish two swapped passages on teaching?](https://github.com/empyrien/wordofgod/blob/d863d66bbab8993398f334e9615af81239031423/research/notice-replies/readings.md) Joins checked. Both readers swapped the same two passages. The physical copies distinguish the openings. Parts of the handwriting remain uncertain.

- **Observed.** [Does a manuscript’s short notice identify the recipients and order of a set of Tablets?](https://github.com/empyrien/wordofgod/blob/e51925a30b1c302cd5ddce660e136636ca842380/research/notice-replies/README.md) One new match. The list in volume 44 matches all three introductions of BH00139 in order. The printed letter shows the same sequence.

- **Observed.** [Does the discovery example preserve the order of a man, his mother and his wife?](https://github.com/empyrien/wordofgod/blob/e51925a30b1c302cd5ddce660e136636ca842380/research/notice-replies/relatives.md) Confirmed as a comparison. Volume 18 names all three. The Reference Library gives the Tablets in that order. The two female recipients’ texts also appear in print.

- **Observed.** [Why did the 24-word comparison miss the address to the wife?](https://github.com/empyrien/wordofgod/blob/e51925a30b1c302cd5ddce660e136636ca842380/research/notice-replies/relatives.md) Heading overlap. The separate record begins with nine tokens of heading. Aligning at the invocation brings the two readings together.

- **Observed.** [Would ordering the two Kháns by page number preserve their sequence in the letter?](https://github.com/empyrien/wordofgod/blob/e51925a30b1c302cd5ddce660e136636ca842380/research/notice-replies/README.md) Opposite order. Riḍá precedes Muḥammad ‘Alí in the short list and fuller report. Their addresses occur in reverse order in volume 23.

- **Observed.** [Which of two passages belongs with each introduction when both passages are given?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/notice-order/README.md) 77 wins, 27 losses and six ties. The sum of fixed grammatical features and distinctive shared words favors the documented order in transfer.

- **Observed.** [Does the current Arabic order link more shared words than the strongest of three manuscript alternatives?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/words-in-order.md) Yes for shared words. Hold the 67 bodies in common and use the same constrained reassignment in all four orders.

- **Observed.** [Does a missing plural saying occur in a separately attributed quotation?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/quotations.md) Yes, Arabic 66. BH00079 ¶29 names the Hidden Words and supplies the plural address before the matched body.

- **Observed.** [Can quotation move the boundary of a Persian saying?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/boundary.md) A short clause changes sides. The phrase about humiliation precedes the dawn passage in the present text and INBA 36. It follows it in the Tablet to the Sháh and the later quotation.

- **Observed.** [Where might the earlier utterance in the Book of the Covenant end?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/covenant.md) One short Tablet spans the two paragraphs. An address to Jaʿfar-Qulī contains the same progression including the Crimson Book and ends before the new address to the world. A Persian difference remains.

- **Observed.** [Do two incomplete digital copies supply the missing intervals in the Immortal Youth?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/poems.md) Three locations verified. Two stretches come from the companion, one from the inventory. The composite restores the order around the refrain.

- **Observed.** [Can neighboring intervals in one copy replace two different withheld parts?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/refrains.md) Both placements often recovered. The method requires pre-identified sections and neighboring matches. The reference words are supplied.

- **Observed.** [Does the first rank in the Báb’s account of the ascent have an end in this respect?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/limits.md) Five images preserve the negative. The longer passage distinguishes beginning from having no end in respect of manifestation.

- **Observed.** [Does any copy preserve the missing discussion of alif in al-Ḥamd?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/hamd.md) Two hands give the longer discussion. A separate transition is on pages skipped by a typed companion.

- **Observed.** [Does a repeated phrase explain why only three of four announced rivers appear?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/rivers.md) Milk separates oneness from recognition of the Prophet. INBA 60 has the short form. INBA 14, 53 and 64 retain milk. Copy 53 has a separate gap near honey.

## Initials and personal identifications

**When to revisit.** Fix which part of a name must be recovered, score overpredictions and abstentions, and use a fresh case with an independent identification.

- **Exact prediction missed.** [Is Ḥusayn-‘Alí glossed by Ḥín or 68 in BH00121 ¶19?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md) Neither specified marker occurs. The required word, spelling or 68 in BH00121 ¶19 was absent.

- **Exact prediction missed.** [Can blind readers name the figure that the register gives for days 3 to 9 from the passages on “that Letter”?](day-letters/README.md) No: 1 of 12 control readings named the register’s figure; the protocol required 9. Book of Five Modes, BB00005, typed text in the pinned Partial Inventory collection; every paragraph with a word containing «حرف» and the paragraph after it, up to 16 per day, for days 3, 4, 5, 6, 7, 9, 11, 12 and 14

- **No reliable support.** [Does the attributed tablet that greets the most of the same people have the same Recipient?](recipient-clues/README.md) 14 of 172 held-out tablets (8.1%), against 1.3% by chance. Real but too weak to use. With four or more shared names none of 54 has the same Recipient. No column was added to the predictions. p = .0001, but below the one in four fixed in advance. 10,000 deals of the nearest tablets’ Recipients among the targets. Development half 16 of 173 (9.2%).

- **No reliable support.** [Does the Báb’s key “Joseph means Ḥusayn” explain Bahá’u’lláh’s use of the name better than the story of the prophet does?](joseph-name/README.md) Better at 1 of 68 places and worse at 28. Both readers see a part of the story beside the name at 65 of the 68. A place could favour the key only without one, so the test mainly shows that he hardly ever uses the name without the story. No, p = 1. One-sided sign-flip test, 99,999 draws. Figures by both readers, without BH00367 ¶14, which suggested the question.

- **No reliable support.** [Does Bahá’u’lláh say anywhere besides BH00367 that Joseph means Ḥusayn, or explain one name by the other?](joseph-name/README.md) In no text, where at least three were predicted. Two passages come near. In BH00032 ¶15 he is “this Joseph” and “this Ḥusayn” in one prayer, and in BH00358 ¶¶9–10 the dying Ḥusayn speaks of Joseph’s shirt. The protocol did not say how to count these. Prediction missed. No p-value. All 69 figures were read by the investigator, and every Ḥusayn within 300 words of them. Counted as widely as possible, the threshold would be reached.

- **Inconclusive.** [Can the Báb’s letter clues identify a person before opening the notes?](blind/README.md) One historical identification, two overpredictions. “First to believe” identified Mullá Ḥusayn once. Twice it assigned his name to a hypothetical believer or rank. No fresh personal Thá’ signature was detected.

- **Inconclusive.** [Who was asked to recite a prayer in the tablet to Ibn-i-Dakhíl?](blind/README.md) Ḥaydar-‘Alí identified by given name only. The manuscript confirms the name and prayer on p. 173. On p. 183 it distinguishes two men named Ḥaydar-‘Alí. Which man was asked to recite the prayer remains open.

- **Inconclusive.** [Can the Báb’s use of an initial identify the Temple?](bab-clue/README.md) Two of four initials match. In the Arabic Súriy-i-Haykal, Bahá’u’lláh addresses four letters and names their attributes. The letters of Haykal occur at positions 1, 3, 1 and 3 in the four words.

- **Inconclusive.** [Does يا سمي worth 121 identify the namesake as ‘Alí alone?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/README.md) No independent confirmation in six occurrences. Five records include a repeated address. One catalogue entry names Ḥusayn-‘Alí among the recipients.

- **Inconclusive.** [Do eight letters in BB00666 ¶5 specify باب الباب?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md) No named local link. There were 29 eight-letter markers in the two-author screen. The actual title was seen elsewhere and another eight-letter form occurs in this work’s opening.

- **Inconclusive.** [Do the scribal headings in the manuscripts name the person predicted for a silent tablet?](recipient-clues/README.md) 3 of 22 headings name someone: 1 hit, 2 misses. Ḥasan agrees. A visitation prayer for three people and a copy sent to Muḥammad-Javád disagree with «هادی» and «جمال», which are not a person. BH10417 reads «سمیع» where «اسمعیل» was predicted, not settled. At 12 controls 6 of 6 named headings agree with the catalogue.

- **Inconclusive.** [Who is “that Letter” on days 11, 12 and 14, if the order of the Fourteen goes on (Músá, ‘Alí al-Riḍá, ‘Alí al-Hádí)?](day-letters/README.md) Unresolved on all three days: day 11 Ḥusayn by both readers, day 12 cannot tell by both, day 14 cannot tell and ‘Alí. Book of Five Modes, BB00005, typed text in the pinned Partial Inventory collection; every paragraph with a word containing «حرف» and the paragraph after it, up to 16 per day, for days 3, 4, 5, 6, 7, 9, 11, 12 and 14

- **Could not test.** [Does AB03527 ¶4 resolve the seven letters of the Greatest Name as بهاء الله?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md) The spelling is not supplied. The passage mentions the number but does not expand the name or prescribe omission of hamza.

- **Could not test.** [Is the name Joseph tied to the Manifestation more than the names Moses, Abraham, Noah and Jesus are?](joseph-name/README.md) 8 comparison figures, where the protocol asked for 10. 24 of the 40 places drawn for Noah have the word for wailing, or no name, and 38 of the 40 for Abraham are people of that name.

- **Observed.** [Does “before” reveal a compound given name?](blind/README.md) Name order matched ten times. Three distinct names matched the authorized English. In two separate tablets, ‘Alí before Akbar referred to two different people.

- **Observed.** [Which two letters are spoken in Persian Hidden Word 77?](hidden-word-clues.md) Known name identified. The account releases two letters of a name before a voice calls a halt. ‘Abdu’l‑Bahá identifies them as B and H of Bahá.

- **Observed.** [Does a second explanation of the two sevens give ‘Alí-Muḥammad then Ḥusayn-‘Alí?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md) The two names occur in order, with a conjunction in one edition. Má’idiy-i-Ásmání 2 p. 75 agrees exactly. The pinned AB02359 ¶6 and Selections 4 p. 193 insert و in the second.

- **Observed.** [Does thāʾ and the fruit support the identification suggested by the shape clue?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md) The two markers coincide in one paragraph per author in the narrow screen. BH09581 is already linked to this symbolism in published commentary. BB00204 has attribution questions. BH00181 has indirect corroboration only.

- **Observed.** [What follows ‘Alí before in the sixteenth epistle, BB00339 ¶7?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md) The committed choice محمد is present in the inventory and printed p. 40. Two other epistles use three before four in testimony. The printed ninth differs from the inventory at المثمر.

- **Observed.** [Does the typed transcription of INBA 3 have what the scribe wrote where two texts disagree?](changed-word-reading/README.md) As typed at 45 of 56 places. At three places the typist restored the Qur’án’s wording where the scribe wrote a changed word. Four groups of detached letters also need correcting.

- **Observed.** [Does the first call by name in a tablet of Bahá’u’lláh give the catalogue’s recipient?](recipient-clues/README.md) 671 of 847 held-out predictions exact (79.2%), 806 share a name (95.2%). The rule predicts for 847 of 3,336 held-out tablets (25.4%). Of 30 misses read, 21 give one name of the catalogue’s two or a title, such as «یا رضا» for Muḥammad-Riḍá.

- **Observed.** [When the call gives two names, as in «یا علی قبل حیدر», is the prediction exact more often?](recipient-clues/README.md) 128 of 139 exact (92.1%). 4.2% of the held-out tablets. 136 of 139 share a name. Of these, the codes with قبل or بعد: 109 of 116 exact.

- **Observed.** [How often does the rule name someone where the catalogue’s Recipient field is empty?](recipient-clues/README.md) 127 of 2,539 silent tablets (5.0%), against 25.4% in the held-out half. Only 8.2% of the silent tablets call anyone with «یا» or «ای», against 36.4%. About nine of the 127 predictions are plainly not a person, such as «ای جمال جود».

- **Observed.** [Does a separate letter by the Báb give the same recipients as the register and index?](day-register/README.md) Yes for seven days, with one divine name that differs. BB00334, to ‘Abdu’l-Karím of Qazvín, pairs names with recipients for days 3 to 9. It has «الجليل» where the register has «الأجمل» for ‘Aẓím.

- **Observed.** [Who is addressed in the text of day 17, which the lists leave without a recipient?](day-register/README.md) Dayyán, in the commentary. BB00005 ¶1533 says «یا اسم الدیان». Bahá’u’lláh quotes the sentence in three works as revealed for Asadu’lláh Dayyán. He also quotes two addresses from day 3 as spoken to him.

- **Observed.** [Who is the “namesake of that Letter” in the text of day 11?](day-register/README.md) A Ḥusayn, if the register is followed. BB00005 ¶980 gives no name. The Persian piece of the same day names Ḥusayn son of ‘Alí as the light it speaks of. The register says the text went to «حسین وهابی».

- **Observed.** [Does a key stated by the Báb fit a reading that Bahá’u’lláh makes of the Báb’s text?](bab-quoted/README.md) Yes, for the name Joseph in BH00367 ¶14. He finds his own coming in “Joseph, O most great Gate”, from chapter 30. The Báb says in chapter 5 that by Joseph God intended Ḥusayn son of ‘Alí, and Bahá’u’lláh’s given name is Ḥusayn-‘Alí. He does not cite the key, and may mean only that he was once Joseph. It opens the Báb’s text and not his own.

- **Observed.** [Whom does Bahá’u’lláh call Joseph?](joseph-name/README.md) The Manifestation in 36 of 61 places, other people in 11, and things such as faith in 10. Among the people are Quddús, whose own name he adds in BH00457 ¶2, and a martyr of Isfahan in seven texts. BH01007 ¶5 has “that Joseph of Shíráz”, probably the Báb.

- **Observed.** [What does the Báb say the name Joseph means?](joseph-name/README.md) Ḥusayn son of ‘Alí, “Our exalted Word”, and the Qá’im by the number 156. BB00002 ¶74 and ¶114 and BB00170 ¶9. All eleven paragraphs where he uses the name for the Imam Ḥusayn are in the commentary on Joseph.

- **Observed.** [Do Bahá’u’lláh and ‘Abdu’l-Bahá explain the parable alike, though only one uses the riddle of the Wáw?](two-men/README.md) Yes at three of five points: the two forerunners, the two Hours, and water that is also fire. None of four readers sees a letter taken out of the words of the parable. ‘Abdu’l-Bahá nicknames the denier “the Lowing”, a name the Báb uses for a man of Valyán.

- **Observed.** [Is “mirror of my generosity” a name that the Báb gave to Siyyid Javád-i-Karbilá’í?](lost-words/README.md) Yes. BB00107 ¶12 calls him the mirror of that Name. Bahá’u’lláh names him as the recipient of the sentence in BH00005 ¶234 and BH00006 ¶70. The play is on Javád and júd.

- **Observed.** [Does the order of the fourteen in the prayers agree with the first Persian Bayán unit?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md) Thirteen names and one title. After the Point, the names and patronymics match. The last four Gates are given as ordinals. The Arabic Bayán gives a collective account.

- **Observed.** [Do the references under BH00042 point to its own ‘Alí address?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/manuscript-units/catalogue-note.md) Different address. Two locators fit the address at BH00040 paragraphs 91–92 better.

## Author-stated numbers, names and units

**When to revisit.** Identify the passage that supplies the numerical target or counting operation. Verify its wording, unit and spelling in the cited edition before extending the claim.

- **Exact prediction missed.** [Is the reference an eleven-word span from death through resurrection?](one-and-he/stages.md) No exact eleven. Definite Arabic forms in the same inventory record up to 60 positions apart, excluding the prompt.

- **Exact prediction missed.** [Are the eleven days followed by ordered words for days five, six and nine?](one-and-he/recitations.md) No consecutive days two through eleven. BH01228 paragraphs 6–11 following the first day, with explicit ordinals required.

- **Exact prediction missed.** [Do the recitations plus fourteen predict the written form of Q 55.78?](friday-counts/arithmetic.md) The proposed sum fails the witness check. 832 plus 202 plus 1,002 plus 14 against Q 55.78 as printed in INBA 98 p. 176 and in the pinned Qurʾān.

- **Exact prediction missed.** [Does the personal pronoun rule select the actual verses in the prayer for Niʿma?](friday-counts/README.md) All three proposed omissions occur. BB00041 ¶¶25–42, read against the literal Qurʾānic sequence and the three alternative lists.

- **Exact prediction missed.** [Does a run from al-qidam to al-mustaqdim give the value of the opening name?](bell/counts.md) Neither count fits the written series. Nearest start within 300 words in all BB and BH originals under the singular word filter. No ruling on devotional practice.

- **Exact prediction missed.** [Does the general visitation prescribe nineteen repetitions at each of the five gates?](products/five.md) Nineteen across the five. BB00207 paragraph 7, checked against MKI 4494 leaf 56.

- **Exact prediction missed.** [Are there nineteen names strictly inside the located eleven-line figure?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/fifth.md) Nine internal cells. Only cells strictly between positions 1 and 11 of figure five, one name per position.

- **Exact prediction missed.** [Are nineteen intermediate numbers recoverable by range, equal increments or one per figure?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md) The first figure falls entirely below 140. Strict range of 140 to 540, one strictly intermediate number in every figure, or the full nineteen equal steps inside the bounds in the transcribed and constructed tables.

- **Exact prediction missed.** [Do the manuscript’s verse marks give each chapter of the commentary on Joseph its stated forty-two verses?](forty-two-verses/README.md) Two of six sampled chapters. Divider marks in chapters 12, 29, 30, 32, 67 and 70 of INBA 3, as two language-model readers recorded them, counting the invocation, the verse of Joseph and the detached letters as units.

- **Exact prediction missed.** [Do 110 repetitions by night and 92 by day explicitly name ‘Alí and Muḥammad?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/aminah/README.md) The required pair is absent. BB00670 ¶8 and the note on INBA 6007C p. 111.

- **Exact prediction missed.** [Does a manuscript restore 224 in the seven by four by eight calculation?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md) Both copies read 228. BB00061 ¶13, Princeton 7 f. 33v and Collection 3 p. 30.

- **Exact prediction missed.** [Does multiplying either proposed first result by seven give the later written number?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md) Both copies read 1,567. BB00061 ¶¶14–15, Princeton 7 f. 33v and Collection 3 p. 31.

- **Exact prediction missed.** [Does omitting the thousand predict fourteen points in descent?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md) The units in the source disagree. The distinct-place model and explicit counts under the hidden-end search

- **Exact prediction missed.** [Does descent necessarily lower the written number?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md) The two directions can coexist. BH00020 ¶¶46–47 under a monotone decrease rule

- **Exact prediction missed.** [Do pilgrimage distances count down by decimal ranks?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md) The second distance is twenty. BH00058 ¶¶37–52, steps only

- **Exact prediction missed.** [Does joining twenty to nūn explicitly give one thousand or seventy?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md) The stated effect concerns creation. BH00020 ¶43 following the association

- **Exact prediction missed.** [Does the reference to al-Ḥamd give the same named arithmetic explicitly?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/answerer/numbers.md) The two readings fail the value prediction. The prediction for the words after the title in BB00076 ¶31 was an explicit multiplication cue, eleven, wāw by name, six, 55 or 66. No cue appears in the 48-token inventory window. The comparison also records the different adjacent readings in the witnesses.

- **Exact prediction missed.** [Is there an eighth numbered paradise in Kawthar’s continuation?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-paradises/tests.md) The numbered series ends at seven. In BB00007 ¶¶737–750 the predicted eighth paradise or bare eighth is absent under the stated ordinal search and reading.

- **Exact prediction missed.** [Does another stated letter count leave its number before and twice that number after the cue?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/before-and-after-seven/counts.md) No other eligible cue fits both outer edges. The prediction requires a second two-word cue for three to ten letters to leave n words before and 2n after within its indexed unit. None of the 459 other eligible cues met both boundaries under any of the three tokenizations.

- **Exact prediction missed.** [Do omitted records supply exact 606 and 66 or 202 and 22 target pairs?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/all-records/README.md) No predicted pair is present. The inherited scan predicts a 606/66 or 202/22 pair under its distance and spelling rules in the 34 omitted BB and 244 omitted BH records. Neither exact pair occurs.

- **Exact prediction missed.** [Does the reported request for seven to end in eight specify eight letters or verses?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/eight-bearers/README.md) The reply names neither predicted unit. The forecast looked for explicit identification of the eight written letters of Bahá’u’lláh’s Name or an explicit count of eight verses in connection with the reported request in BH00892 ¶9. The request and reply in ¶9 specify neither unit.

- **Exact prediction missed.** [Is the continuation exactly 1,000 words across copies?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/manuscript-extension/counts.md) Count varies. BH00043 after the blessing at paragraph 58 through the close at 77, counted in the inventory and INBA 15 and 26 without the collation note.

- **No reliable support.** [Does the four-four-four-four-three division independently predict the five invocations elsewhere?](products/five.md) No second qualifying sequence. The five pairs recur without these counts. The recognized repetition sequence returns the starting example only. Spelled-number screen. One matching run, no other rotations. Fourteen BB records contain the five exact pairs within 420 letters.

- **No reliable support.** [Is the Báb’s raising of eleven applied explicitly to both Muḥammad and Ḥasan?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md) Neither further promotion was demonstrated. BB00067 gives reductions. The expected 110 and 100 promotions were not identified there or in the other bounded screens. Two textual predictions. Five four-letter components in the earlier list lead to ‘Alí under the assumed operation.

- **No reliable support.** [Does the total of a letter expression equal the immediately neighboring word?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md) No matches in 23 BH candidates. In the Báb’s records one coordinated pair with a preceding match reads wāw and sīn for Allah. Descriptive comparison on previously studied material. 129 BB candidates. Two matches on each side. Two spurious BH matches when counting the spelling of a short letter name.

- **No reliable support.** [Do the two bare endpoints recur together literally in the same BH paragraph?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/fifth.md) No eligible ordered pair in BH. The corresponding inheritance amounts occur without this pair of words. Descriptive comparison on previously studied material. Six ordered pairs in five BB paragraphs including incidental occurrences. Zero in BH.

- **No reliable support.** [Do other marked number phrases give ordered triples from the grid?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md) The Aqdas control recovers seven, no further triple. The final four amounts of that passage also occur down line 7. Outside the controls, only two BH representatives offered three eligible numerical mentions in range. diagnostic or descriptive unless specified in the reported comparisons. Zero new matches in 11,412 works. Raw and Holm fractions 1.

- **No reliable support.** [Can the Báb’s numerical steps recover three documented sequences of Tablets?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md) No positions forced correctly. The Báb benchmark recovers 17 positions. The three BH orders have zero, one and zero numerical agreements. Local comparisons only. See the report for the test family, selection and controls.. All six corrected p values 1.

- **No reliable support.** [Does a nearby written number independently supply the phrase total?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md) No matching digits. Check the same and neighboring paragraphs, with and without bracketed material. Number words and allusions remain separate questions. Fixed local search. 22 of 1,451 BB and 133 of 700 BH occurrences had nearby digits. No match.

- **No reliable support.** [Can either numerical rule account for the Báb’s specified centres?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/centres.md) Neither count gives the prescribed number. The earlier example repeats 1114. In the other design 1,073 and 2,745 fail to explain the competing central readings. Restricted number and context search. 31, 107 and 91 paragraph candidates in BB, BH and AB. The only explicit numeral hit was the known 1114 in BB00032 ¶77.

- **No reliable support.** [Do the same additional prayer count and pair of citations recur?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/witr.md) The extra instructions do not transfer. Neither adjacent gate gives the explicit 298 direction with Raḥmān and both verses. X.5 shares a common ending. Two specified gates, targeted comparisons. 298 + name in the letter alone. A possible 602 elsewhere continues to 662.

- **No reliable support.** [Do other windows of six or seven consecutive titles yield the same result?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) No connected or balanced six and no successful projection from seven. Include internal windows of larger lists. Keep all six or seven words distinct with unambiguous addresses. These are spelling comparisons among conventional formulas. Direction of composition and genealogy are unknown. 22 additional sixes and 15 additional sevens. The second-position rule projected 15 shorter sequences but none appeared as an independent whole list.

- **No reliable support.** [Does walking the six touching positions reproduce their order in the quotation?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) The endpoints agree but the interior order is wrong. Follow either direction along the path. The quotation uses only two of the five edges in successive steps. A known failure of this traversal. Neither of the two side-contact paths gives the quotation. Addresses 29, 28, 9, 8, 7, 6 versus 29, 8, 7, 9, 28, 6. No constant step modulo 361 either.

- **No reliable support.** [Are other consecutive titles in Bahá’u’lláh’s Writings unusually often neighbors in the index?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) The distinct-pair comparison gives no reliable excess. Change placements within unit and spelling length. Count each unordered pair only once after removing the pairs in the original examples. Holm .5042 for the two specified tests. Five of 59 versus 3.54 expected. Raw upper tail .2521. One pair accounts for 29 of 35 touching steps when repetitions within different lists count.

- **No reliable support.** [Do figures in the Báb’s running text give the number of the words beside them?](counted-words/README.md) 2 of 66 places, where chance gives 0.6. The rule counted the article. Read one by one, several figures fit a word without it or farther away. No, p = .10, adjusted .21. Figures dealt again 9,999 times among places of the same author with the same number of digits. One-sided, with Holm’s correction over three tests.

- **No reliable support.** [Do figures in Bahá’u’lláh’s running text give the number of the words beside them?](counted-words/README.md) 4 of 425 places, where chance gives 1.5. All four are accidents when read. Most of his figures are dates or stand in place of a name. No, p = .050, adjusted .15. Figures dealt again 9,999 times among places of the same author with the same number of digits. One-sided, with Holm’s correction over three tests.

- **No reliable support.** [Would changing the dots of one letter bring typed words into agreement with the figure beside them?](counted-words/README.md) 2 of 485 places, where chance gives 4.5. A figure in running text is no general check on typed words. No, p = .95. Figures dealt again 9,999 times among places of the same author with the same number of digits. One-sided, with Holm’s correction over three tests.

- **No reliable support.** [Does the same explicit multiplication recur in the comparison sources?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md) No second primary example. The earlier comparison uses six and seven. In another candidate the verb concerns a parable. Descriptive comparison. 0 additional explicit examples in BB or BH.

- **No reliable support.** [Can a remainder of ten identify the intended input?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/second-rank.md) The input cancels. Subtract twenties after multiplying by six, adding one and multiplying by ten. Every integral input leaves ten. Descriptive comparison. 10(6n + 1) = 20(3n) + 10.

- **No reliable support.** [Can another ordered series in Bahá’u’lláh check the heading calculation?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/gates.md) No qualifying second series. The screen required at least two independently checkable heading positions. The separate sum of eight and seven also lacked a new exact parallel. Descriptive comparison. Zero new qualifying BH runs.

- **No reliable support.** [Does Bahá’u’lláh apply the entire longer argument for the five detached letters?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/kun.md) No complete operation found. The earlier commentator supplies the five signs. Individual steps and changed endings elsewhere leave the full procedure unconfirmed. Descriptive comparison. Three search distances, 20, 40 and 150.

- **No reliable support.** [Do independent uses of the candidate numbers explain 328?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/third-word/counts.md) The only attestation is the motivating 328. A separate passage explicitly counts bare رحمن as 298. The searched written forms of the related figures yield arithmetic sequences, a weight and years. The search covers common written numbers and digits, with incomplete coverage of abbreviated or purely implied values. Zero other 328, 329 or 454 hits. Five hits for 288, zero for 289, two for 787 and zero for 785 or 786.

- **No reliable support.** [Do local counts or abjad cues prescribe how to compute the Syria turn?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/land-and-lord/tests.md) No explicit counting instruction links the reversed terms. Bare base letters give 606 for three pairs, written words give 657, and expanding gemination gives 1,008 or 1,059. Nearby candidate cues concern other counts or grammatical forms. Scope limited to the screened cue vocabulary and local reading. 279 close BH transitions, with 21 possible number and seven letter cues. Twelve BB transitions, four possible number and five letter cues. No literal 202, 606 or al-witr in the fixed interval in the six panels.

- **No reliable support.** [Does BB00047 or Bahá’u’lláh restate the same digit-addition rule?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/nine-subtotals/README.md) Both comparisons are partial. BB00047 has shorter and repeated groups. BH00132 names values indirectly and explains the ceiling, with no explicit separate-digit addition or subtotal square in the specified passage. Comparison of identified passages. The BB00047 alif group has 14 terms. BH00132 ¶¶26–37 was read for the stated rule and 32, 40 and 36.

- **No reliable support.** [Is the first member withheld in Ishrāq?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-paradises/tests.md) The text starts with the point and specifies the repeating stations. The first is followed by the second through seventh mirrors, and ¶44 explains how the stations apply to eight series. The explicit wording supports the distribution account. Six named creative terms after the point appear in order across multiple paragraphs.

- **No reliable support.** [Do other passages repeat the combination of factors and product within 128 words?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-four-eight/comparison.md) The motivating passage is the sole complete proximity match. The permissive screen keeps reference numbers and parts of larger numerals. The Ishrāq’s related 56 lacks the nearby literal seven. Siyyid Káẓim similarly gives an apparently short total of 47 under different operations. No second short-distance example under the specified forms. 20 numeral hits and 17 operation hits across five panels. One full nearby configuration.

- **No reliable support.** [Do the starts remain 342 words apart?](https://github.com/empyrien/wordofgod/blob/d9e59313f12ad108de9e27f53e9c08e76817d582/research/return-of-titles/asr.md) No. The electronic counts agree at 76 words per passage. The two portions differ by five normalized letter edits. Observed spacing varies. 342, 343 and 340 between starts.

- **Inconclusive.** [Four references to 202 in Persian passages](audit/audit.md) One of four fits. Only one cited passage says 202 years. The other three refer to 202 thousand years, a weight or a repetition count.

- **Inconclusive.** [Does the direction to judge by seven fix a reading after multiplication?](fourteen/README.md) The operation and output remain ambiguous. A single subtraction, repeated removal of sevens and prior addition give different results. Historical examples assign remainders different functions.

- **Inconclusive.** [Do two reduced counts predict the other written totals?](two-counts/README.md) 304 succeeds and 454 misses. The two commentary passages instead give 304 and 328. The explicit three differences in BH00060 require full values.

- **Inconclusive.** [Do the terminal verse beginnings independently select the wall?](friday-counts/arithmetic.md) The last two first words sum to 268. This is the sole match to a tested word value in 35 adjacent pairs. Relaxing adjacency gives seven pairs for 268.

- **Inconclusive.** [Can the square of هو and the reference to a repeated yāʾ identify one expression?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/README.md) The published reading يا علي gives 121 and fits the letter counts. يا سمي also has one alif, two yāʾs and the same total. The antecedent of the letter clue is uncertain.

- **Inconclusive.** [Is the first of two numerals in BB00022 ¶12 equal to 111?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md) The two witnesses appear to differ by one. INBA 53 supports 111 then 11 and INBA 14 appears to read 110 then 11.

- **Inconclusive.** [Do the paired openings receive an explicit explanation as all things?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md) Two nearby mentions in separate records and no explicit equation. BB00045 paragraph 26 discusses enumeration and BH00151 paragraph 33 uses two conventional expressions after a quotation from Shaykh Aḥmad. The other two BH windows and the seven-group window lack the expression.

- **Inconclusive.** [Does return before all things signal a subsequent One within nineteen words?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md) No informative matched works in BH. There were zero hits out of fourteen marked windows and nineteen out of 1,121 unmarked windows. BH00132 paragraph 13 lacks space before the anchor.

- **Inconclusive.** [Can a nearby decimal or spelled quantity independently check a number phrase?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md) Five raw matches across 24 directional comparisons outside fifteen earlier BH paragraphs. The nine over hāʾ and dāl appears to be an annotation. The same work supplies two of the matches for eleven.

- **Inconclusive.** [Do an intervening adjective or possessive ending resolve additional letter counts?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md) Three changes, two in a single commentary. The revision skips a descriptive adjective in BH01452 and treats اسمنا as a marker twice in BH00132.

- **Inconclusive.** [Does a request to include alif and lām remain active only on the named operand?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md) Two affected repetitions of one terminal name in the same work. The rule reads 2041 in BH00132. An indiscriminate change would turn eleven into 42 elsewhere.

- **Inconclusive.** [Can the stated first-figure total fix all eleven steps?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) Four scales tie. With no line or change supplied, the ten linked steps are a multiple of a vector totaling 151. The second line takes the remainder of 662.

- **Inconclusive.** [What breaks when whole figures or the six supporting names are removed?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) The answer depends on the available links. Every best fit retains the eleven steps in 18 omissions and both changes in 17. Removing figure 11 or 19 allows alternative changes.

- **Inconclusive.** [Can the unknown-step fit restore the seven original shares with figure 5 removed?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) Six forced and one ambiguous. At figure 5 the last six slots force 540 to 240 in decrements of 60. The fifth slot may be 176 or 180.

- **Inconclusive.** [Do the two numerical grids confirm the proposed paired reading?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md) One reading remains doubtful. هو الحافظ gives 1,031. Two masked readings favored 1,021 on the left. On the right 1,114 is plausible and prescribed elsewhere.

- **Inconclusive.** [Is the equality of the first two letters of the calls an instruction to exchange them?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/names.md) The equation holds at a chosen boundary. Both هو and يا have value eleven. The whole يا ذا counts 712. No explicit instruction emerged in the co-occurrence search.

- **Inconclusive.** [Which parts of the Ankara fit depend on a particular reader or corner?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/square.md) Lower digits survive, hundreds need an anchor. Withhold each of the other cells in turn. Withholding the most confident reader removes the whole-entry evidence. Both low-digit scores retain the unique square.

- **Inconclusive.** [Do joining two elevens or adding the One yield a uniquely instructed operation?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/two-scales.md) No independent operation recovered. Adding 11 and 11 gives 22 for حبيب. Juxtaposition would give 1,111 for ظهور. The ordinary additions to 1,010 or 1,020 do not yield 1,111.

- **Inconclusive.** [How often does one qualifying word select a single set of six?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Uniqueness is common among words with an answer. Give every uniquely addressed name the same opportunity to set the mean and count the possible connected groups.

- **Inconclusive.** [Does the one-word reconstruction survive ambiguous places, near sums and diagonal contact?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Robust to duplicate places, sensitive to diagonal steps. Keep the same anchor across variants. Check changes within five points of 666 separately.

- **Inconclusive.** [How much does preserving the two occupied rows change the geometric comparison?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Keeping the blocks in place relative to one another makes contact common. Contrast exact choices of names with shifting the two observed rows independently or together.

- **Inconclusive.** [Does completing a corner specify the word greatest?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Two different completions fit. I.10 أعظم matches a word in the Persian frame. II.8 أكثر also completes a square.

- **Inconclusive.** [How often do comparable shuffles preserve some connected and balanced subset in the longer list?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) The result is sensitive to what is shuffled. Within unit and length change the chart positions. Separately keep those positions and change the grouped abjad assignments.

- **Inconclusive.** [Is the secondary adjacency result in the Báb stable under removing examples?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) One contact changes the inference. Rerun omitting each pair and then the words of the three original lists.

- **Inconclusive.** [Does a manuscript have “the number of Ḥá’” where the typed recipe for الرحيم has “the number of water”?](letter-recipes/README.md) Two related copies have الحآء. The older copy is blotted there and the readers rank ه first. The prediction was written down before any photograph of the page was looked for. A line about water was also expected in the third section and is not there.

- **Inconclusive.** [What is hidden in the Báb’s number of eight Váḥids of mirrors for Quddús?](hidden-claims/README.md) Bahá’u’lláh says that knowledge is hidden there and does not say what. BH00006 ¶209 quotes BB00020 ¶14. The context uses the 152 mirrors to show that “mirror” is no unique title. That 152 is also a later way of writing Bahá was noticed afterwards and is not evidence. Of the numbers 1 to 19, eight and nine would both fit the name.

- **Inconclusive.** [Whose death is asked about in BB00506 ¶11, and what date does the number 698 give?](letter-instructions/README.md) Probably Ḥájí Mírzá Áqásí. Counted in days, the question falls about 3 September 1847. The separated letters ا ق اس ی spell اقاسی. He is reported to have died on 1 August 1849. Any number up to about 1,900 would give a possible date, so this is a prediction and no confirmation.

- **Inconclusive.** [Does the source of BB00436 ¶3 have 360, the number of رفيع, where the typed text has 1360?](counted-words/README.md) Neither of two copies has the 1. Whether the figure is 360 is open. Six blind model readers saw no 1. Princeton 3, f. 141v, has 36, with the same sign as the 6 in its date 1263. In the Qismatí facsimile the figure stands over the word, and its last dot may be a zero or the dot of ف.

- **Inconclusive.** [Can a second seven of written numbers identify the same people?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md) Only the beginning fits. The first four proposed entries occur in BB00047. The continuation diverges and a parallel transcription marks uncertainties.

- **Inconclusive.** [Does gate minus unit give a further number of years?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/years.md) Four further matches, sensitive to selection. All four occur in the Persian Bayán with five or seven years. Some chapters contain several candidate numbers.

- **Inconclusive.** [Does the reverse passage combine all things with an explicit 361?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) The words occur without that number. BH00948 ¶17 is the sole qualifying passage. The phrase at 22–23 precedes the longer noun at 34.

- **Inconclusive.** [Can the three book counts determine the order of the names?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-signs/tests.md) Sixty orders remain with the proposed labels fixed. BB00105 ¶13 has 3, 4 and 5 in four witnesses. Grouping people gives three Muḥammads and four ‘Alís. An earlier graphic partition can also give 3, 4 and 5, with different referents.

- **Inconclusive.** [Do the transmitted repetition and dot counts follow from the stated roster?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/twelve-letters/witnesses.md) The totals depend on the counting scope and editorial convention. Ibn Shahráshúb prints 42 total letters, 28 repeated and 12 unrepeated. The expected dot count of 12 can be obtained with a fourteen-person roster counting dotted positions under one convention.

- **Inconclusive.** [Do the four named starts direct a switch from addition to multiplication in the nineteen figures?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/from-alif-to-ha/README.md) The letter names fit the known starts and the switch remains unassigned. The first three runs have their middle cells at line six, with mīm plus ḥāʾ there. The fourth total equals 40 × 8. The figure legend also names the intervening ordinals.

- **Inconclusive.** [Can neighboring figures and earlier departures determine the ninth figure’s entry and position?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/forty-and-eight/independent.md) The printed neighboring rows identify the value but placement needs another rule. Pure outer products allow 320 and 480 with base 32, or only 480 with base 33. An earlier-row mode ties zero and minus four in print and favors zero by word sums. The minimum-change criterion selects line five.

- **Inconclusive.** [Does the earlier account of the eight worlds yield the figure total 320?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/forty-and-eight/eight-worlds.md) The text gives a series of worlds and no worked total. Each named alif is applied across eight worlds, then the text gives further operations with partly disputed wording. The enumerated names are open-ended. Different witnesses count 39 or 40 examples.

- **Could not test.** [Does the continuation of the prayer on alif give a point total of 17?](fourteen/README.md) No explicit point total to score. The passage names fourteen stages and 31 alifs. Counting implied dots cannot verify a prediction of an explicit number.

- **Could not test.** [Does a numerical gloss on the letters of affirmation test the same change in BH?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md) Four mentions, none with a local count. Ten paragraphs have one complete paired predicate. None gave a longer run under the fixed syntax.

- **Could not test.** [Can a second witness or a complete list verify seven further single-letter quantities?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md) No separate total established for the seven. Letter wording survives in several witnesses. No independent closed list with a secure endpoint was identified.

- **Could not test.** [Can two names in different slots supply the address of a Tablet?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md) Too few occupied rows. With the article removed, matching name values reach two rows of nineteen. The full forms reach none.

- **Could not test.** [Can the stated hundred-bayt length supply several exact prayer groups?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md) Exact length unavailable. No screened prayer proxy supplied the specified 3,000 unmarked letters. Broader length groups were separate tests.

- **Could not test.** [Do the Báb’s first-column counts reach a continuous sequence in these nineteen sections?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md) Most indices exceed the available length. Using 28 times the figure number gives only two occupied positions, or four with longer endings.

- **Could not test.** [Does a dated question verify the proposed 698-day interval?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/question.md) No independent starting date. A proposed identification and the date 1 August 1849 give dates to look for in the record.

- **Could not test.** [Can contact or contact plus the mean choose an interior omission elsewhere?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Neither rule makes a selection. All words need unique places on the chart, and only one admissible omission may work.

- **Could not test.** [Is there another uninterrupted run to test with a repeated endpoint and three different titles?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) No other eligible run contains any repeated title. Require consecutive titles with unique addresses in the summary. Keep only runs with three or more distinct words.

- **Could not test.** [Do amounts of the elements in Bahá’u’lláh’s texts equal the letter values of a divine name?](letter-recipes/README.md) None of 69 passages gives amounts for a mixture. In BH00212 ¶23 each element has two parts, such as heat and dryness. These are qualities.

- **Could not test.** [Where a number near «عدد» equals a nearby word with «ال» in one form only, does it fit the form without the article more often than chance?](article-rule/README.md) Not testable. 4 votes for the Báb in new places, all without the article, and none for Bahá’u’lláh; 5 were needed. All original texts of both authors in the pinned Partial Inventory collection; paragraphs linked by earlier studies and the known tables left out of the main sample; typed texts; «الله» apart

- **Could not test.** [With «حساب» and «اسم» added as anchors, do numbers that both readers call stated fit words without the article more often than half the time?](article-rule/README.md) Not testable. 2 stated numbers in new places, both without the article: الوجه 14 and البهاء 9; 5 were needed. All original texts of both authors in the pinned Partial Inventory collection; paragraphs linked by earlier studies and the known tables left out of the main sample; typed texts; «الله» apart

- **Could not test.** [Where a text states the number of a word with a doubled consonant, does the number count the doubled letter once, as written?](doubled-letters/README.md) Not testable. 3 stated numbers in new places, all Bahá’u’lláh’s and all counted once (بهّاج 11, حبّ 10, وهّاب 14); none for the Báb; 5 were needed for each author. All original texts of both authors in the pinned Partial Inventory collection; typed texts; paragraphs linked by earlier studies kept apart; «الله» and «لله» apart

- **Could not test.** [With «عدّة» added as an anchor and doubled words taken from a lexicon of the whole collection, do stated numbers in new places count the doubled letter once?](doubled-letters/README.md) Not testable. No new stated number in new places; the two new stated votes are in places seen before (متكبّر 662, وهّاب 14), both counted once. All original texts of both authors in the pinned Partial Inventory collection; typed texts; paragraphs linked by earlier studies kept apart; «الله» and «لله» apart; lexicon of 4,918 stems typed with a shadda in at least half their occurrences

- **Could not test.** [Can a fresh passage test the commentary’s 11 × 6 instruction?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/third-word/counts.md) No other passage gives the two factors in an explicit multiplication. The similar wording refers to another operation, a proverb or other senses of the multiplication verb. Seven alif-related paragraphs from each Author yielded no instruction to omit the initial alif.

- **Could not test.** [Does the fixed ordinal study meet its minimum after resolving the remaining exclusions?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/ordinals.md) Insufficient coverage. Six candidates for the Báb and three for Bahá’u’lláh. The list remains unopened.

- **Observed.** [Can the Báb’s number instructions recover a name and a recitation count?](value-pointers/README.md) Mustagháth and 700 recovered. Persian Bayán VII.10 gives the arithmetic for Mustagháth, and VIII.14 gives 700 through the named letter dhál.

- **Observed.** [The dowry numbers in the Persian Bayán, VI.7](persian-bayan-vi-7.md) Both values recovered. Váḥid (واحد) gives 19. For للّه, the two written lāms give a total of 65 with the final hāʾ. Expanding the doubled lām gives 95.

- **Observed.** [The seven allocations in the Aqdas, ¶20](audit/audit.md) Matched all seven. Arabic letter values recover every part count and share count in the Báb’s initial scale.

- **Observed.** [Two Arabic names in the commentary on Joseph](bab/README.md) Exact numerical match. Qayyúm (قيوم) and Yúsuf (يوسف) each sum to 156 when counting written consonants.

- **Observed.** [Ḥín in the Báb’s epistle to Muḥammad Sháh](bab/README.md) Exact numerical match. The written letters حين give 8 + 10 + 50 = 68. The edition links the word to 1268 AH.

- **Observed.** [Do the same fifteen forms account for 32 alifs and for 31 alifs with 17 points?](fourteen/README.md) Omitting 1 is the only single deletion meeting both counts. Use ordinary decimal spellings of all nonempty sums of 1, 10, 100 and 1,000, with each place used once at most. Count 1 as a stroke and 0 as a dot.

- **Observed.** [Does Bahá’u’lláh explain the arithmetic of the nineteen temples?](constraints/commentary.md) The last name falls eleven short of the multiple, corresponding to the eleven lines. BH00132 describes the original values and relates the nineteen stages to nineteen years. It mentions discrepancies in names without identifying the column-seven difference of twenty.

- **Observed.** [What accompanies the second occurrence of eleven years and all good?](one-and-he/README.md) Death at the beginning and resurrection at the end. The second passage is in III.11 in three scans. Two copies place words in the running text that are marginal in Princeton. The exact first preposition missed.

- **Observed.** [Do the two and ten váḥids in the Báb’s verse section account for all five groups?](bell/counts.md) Five series of 38 in the printed text. Exact formula counts give 181 in PI. Five documented variants raise it to 186. The print and another online edition give 190, including one interlinear item in print.

- **Observed.** [Do two consecutive visits give complementary counts at each gate?](products/five.md) Five pairs of twenty. One ascent and one descent end at five gates. The other pair of visits lacks the numbered instructions.

- **Observed.** [Which two words accompany the written numbers 11 and 110 in BB00012 ¶92?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md) Both هو and علي were correctly anticipated. The passage mentions the point and zero. The witnesses differ on the preceding letter and the rule does not explicitly supply a universal multiplication.

- **Observed.** [Can four independent choices reproduce the ordered numerals in all nine rows?](https://github.com/empyrien/wordofgod/blob/1b62012b787cfffe26ab7d8d4d9e5e970f2a05c2/research/fourteen/cube.md) 75 of 75 terms in Ocean of Lights. Counting nonempty subsets of 1, 10, 100 and 1,000 and scaling each row up to 2,041 gives the displayed order.

- **Observed.** [What pairs survive removing 0 and 1 from the four-place cube?](https://github.com/empyrien/wordofgod/blob/1b62012b787cfffe26ab7d8d4d9e5e970f2a05c2/research/fourteen/cube.md) Only the units flip pairs every remaining vertex. That switch gives seven pairs. The other three individual switches give six each.

- **Observed.** [Does moving through decimal places recover the named letters in a second explanation?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md) One known explanation and no further matching paragraph. Only BH00020 paragraph 46 gave the three ordered cues in the 11,414 representative records. Its four letters fit the successive values.

- **Observed.** [What does the quoted commentator omit to obtain 103?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md) Distinct opening groups give 103 short name letters. Distinct letters give 37.. The tradition in BB00045 paragraph 21 explicitly excludes repetition. The next four letters do not distinguish the units.

- **Observed.** [Does the Báb specify when seven letters of affirmation count as eight?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md) Two lists of eight with a doubling explanation. The instruction follows the eightfold invocation in BB00078. BB00304 has a list of eight attributes. The Persian Bayán gives seven in the ordinary count.

- **Observed.** [Does the distinction between numerical unity and the One without number recur in BH?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md) Both no-number hits occur in one commentary, with nineteen units explicitly named nearby. BH00132 paragraphs 12, 13 and 27 distinguish the Point and the count. Two other Library documents give a unit of nineteen.

- **Observed.** [Should every marked shadda add a second letter to a numerical name?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md) Four local constraints in BH00132 agree with written letters once. The extra consonant changes 361 to 391, 11 to 16, 662 to 664 and 108 to 208.

- **Observed.** [How well do five counts recover numbers from bracketed readings?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md) Ordinary sums agree in 786 of 865 marked expressions, expanding the shadda in zero. Only eight distinct marked spelling and target combinations remain. Counting each different letter once matched zero of 1,274 examples with written repeats.

- **Observed.** [Do names followed by numerals outside brackets distinguish doubling from ordinary counting?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md) All four marked examples agree with the written count. Three names are distinct.. Printed وهّاب appears beside 14. Doubling the marked consonant gives 19. The printed حب lacks the mark found in PI.

- **Observed.** [Where do counts of coordinated letter names end in the Báb’s eleven lines?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md) Ten values recovered with two marker variants. Six spellings recur exactly and a seventh is rearranged. Three other forms preserve the sum.

- **Observed.** [Does stopping a chain at the first nonletter preserve the initial share scale?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md) All seven values in the Arabic Bayán and the Aqdas. Stopping at the first letter gives three. The two Persian explanations of eight sixties refer to the same allocation.

- **Observed.** [Do the names at the ends of the outer and inner groups identify the same figure?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/fifth.md) Both numbers and both actual words select figure five. The first line is علم at 140. The last is مقت at 540. The Book of Names gives the same order.

- **Observed.** [Which figure contains the original seven inheritance numbers in order?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/fifth.md) Only figure five, lines eleven down to five. The Báb mentions inheritance before giving the endpoints. Multiplying the last seven bases by five gives the seven sixties-based amounts.

- **Observed.** [Does the Báb associate the fifth stage with inheritance elsewhere in the same work?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md) The enumeration pauses at five to mention inheritance. BB00005 ¶1459 mentions the division of inheritances after the fifth by the fifth. Paragraph 1461 takes up the sixth and continues to nineteen.

- **Observed.** [Which differences from the multiplication rule affect the count?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md) Three positions remove exactly three matches. The ideal products give 22 matches. The prior shifts in lines 7 and 5 alone reproduce all nineteen recorded locations.

- **Observed.** [Does Arabic Bayán X.3 mention both hayákil and the number of hāʾ?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md) Both in the closing sentences of the inheritance discussion. The printed page and the transcription have both expressions. The number occurs in the clause about the Day of Resurrection.

- **Observed.** [How many steps are forced by equal names and one reference number?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) Nine further steps under either anchor. With the two affected slots and earlier start windows supplied, 28 or 108 fixes nine other steps and both changes. Line 2 is free. With 28 this survives every single-figure omission in both sources.

- **Observed.** [Does requiring the last line to be largest resolve the four scales?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) One step vector, with eight starts for the fifth line. The solver recovers the known eleven steps, +20 on line 7 from figure 7 and −4 on line 5 from one of figures 2–9.

- **Observed.** [When do the four scales first cross the limiting name in BH00132?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md) Only the known vector crosses at 19. The first four crossings by scale are at figures 4, 6, 10 and 19. The last yields 2,052. The name alone gives 2,041 and هو accounts for eleven.

- **Observed.** [Do three consecutive titles in BH11577 have nineteen numbered sections in geometric progression?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md) 9, 6 and 4 in the cited order. Each step multiplies by two-thirds. The counts follow uniquely from the sum and decreasing integer progression together.

- **Observed.** [Do other clear squares count the three rings together?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/centres.md) Four fit the last phrase alone, none the combined value. All rows, columns and diagonals in each example agree. All seven share a single order of ranks.

- **Observed.** [Do the two neighboring calculations reach the same name?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/remainder.md) The product reaches the letter just before the end. The father’s name taken as Muḥammad gives 92. Add forty and three. Multiplying ten by thirteen leaves the value five. The text specifies final hāʾ.

- **Observed.** [Does another text give the same operand and subtraction without the intervening place name?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/witr.md) A Persian passage makes the operand clearer. Both link witr, subtraction of dāl and the number of all things. The Persian wording identifies the name witr without the place Ṣād.

- **Observed.** [What happens if every exact title at the end of the long list is placed at its numbered gate?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-titles.md) The component of six is exactly the six names in the quotation. The last eleven words with a unique address begin and end with الأعلى. Adjacency means successive gates in one unit or the same gate in successive units.

- **Observed.** [Which one of the seven omissions gives a connected group?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-titles.md) Only the actual difference, الأمنع. Remove one title at every possible position including either end. The isolated cell is II.4.

- **Observed.** [How many of the six names are recoverable given only a length and one designated word?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-titles.md) One connected group contains أعلى and has it at the mean. Keep length six and all unambiguous addresses. Ignore shape, row preference, word length and the known last word.

- **Observed.** [Can another implementation reproduce the six-cell enumeration?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) Both counts agree. Build the connected groups, then compare against direct enumeration in a small rectangle and across all first-two-row choices.

- **Observed.** [How does matching the lengths of the six constrain a search on the chart?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md) The actual group is unique among a small subset. Keep two three-letter and four four-letter titles beginning with alif. The original all-four restriction is ineligible.

- **Observed.** [Which connected subsets survive without choosing six or specifying 111?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md) The repeated name is enough to locate the same group in the long list. Enumerate every connected subset of at least three different addresses in the final eleven. Check for any member whose value equals the mean.

- **Observed.** [Do the year and the index invoke the same four operations?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/README.md) The four terms agree in order. The Bayán gives month blocks. BB00016 ¶3 invokes the four aspects within each name. Neither passage directs a vertical move.

- **Observed.** [Where the person behind a number riddle of the Báb is known from elsewhere, does the number agree?](number-riddles/README.md) Yes for himself, Dayyán and, if the question is his, ‘Aẓím. For Yaḥyá only in the spelling يحي. No for Áminah. الرب and علي محمد are 202. لله and ديان are 65. عظيم and شيخ علي are 1020. وحيد and يحي are 28, while يحيى is 38. Áminah should be 275 and is 96.

- **Observed.** [Does the Báb’s hint about the elixir and the name شهيد work out?](number-riddles/README.md) Yes if the letter’s name باء, 3, is taken away. 322 less 3 is 319. With the letter’s value, 2, or with the article on the other word it does not.

- **Observed.** [How does the Báb turn a divine name into amounts of the four elements?](letter-recipes/README.md) The letters in order are fire, air, water and earth, and each letter’s value is the amount. For واحد he gives 6, 1, 8 and 4. For رحيم he gives ر to fire, ي to water and م to earth, in sections of one gate.

- **Observed.** [Why does the Persian Bayán call the eighth Imám the tenth successor?](asked-sentences/README.md) Bahá’u’lláh explains it in BH00164 ¶15. The Primal Will is counted first and Fáṭimah third. Counting from ‘Alí he is eighth, and from the eternal Essence eleventh. All three are called true, and the next paragraph sets such matters aside.

- **Observed.** [Do the sums that the Báb states come out when the steps are carried out?](letter-instructions/README.md) 21 of 22 steps. Among them are 2001 and 2032 against 19 times اللهم, the 693 of the Qur’an’s opening letters and المتكبر, and 11 from the digits of محمد and حسين. The exception is 7 × 4 × 8 in BB00061 ¶13, which is 224 where the typed text says 228.

- **Observed.** [Does the Báb’s stated number correct the word «طرب» in the typed text of BB00289 ¶7?](letter-instructions/README.md) Yes. «ضرب» is 1002, the number of the sura of Unity, and the manuscript has it. The word comes from Qur’an 57:13, where بسور is 268 as is الله رب. The typed «طرب» would be 211. INBA 98, image 177, has «ضرب», and the figure 1002 stands over the name of the sura.

- **Observed.** [When the Báb states the number of a named word, does he count the article?](counted-words/README.md) In 8 of 9 words with «ال» the figure fits without it, and in none with it. 16 statements were found by reading and 13 agree. Elsewhere he counts the article for a purpose, as in 693 for المتكبر. The planned comparison repeated without the article has 5 hits for the Báb, where chance gives 0.9.

- **Observed.** [Can a second list of the nineteen temples confirm names corrected by their numbers?](counted-words/README.md) One case could be checked, and it agrees: «عقد», 174, for the typed «عفد». BB00108 is the poorer text. 32 of its 59 names have the number, against 50 in BB00005. The typed numbers of rows 11 to 19 run backwards in the first line, which hid 28 agreements.

- **Observed.** [Where do the Báb and Bahá’u’lláh say that “after a while”, «بعد حين», is a year?](year-words/README.md) Once. In BH06517 ¶8 Bahá’u’lláh says that the Báb quoted Qur’an 38:88 in several places, and that “after a while is the year nine”. All texts of both authors in the Partial Inventory collection, typed texts only

- **Observed.** [Where the Báb names the alif and lám of the article near a word of counting, does he count them?](article-rule/README.md) He names the article whenever he counts it: in BB00005 ¶¶1421 and 1424 and BB00001 ¶1277. In BB00005 ¶1151 he fixes a number “without your counting the alif and the lám”. All original texts of both authors in the pinned Partial Inventory collection; typed texts

- **Observed.** [Across every stated number known to the project for a word with a doubled consonant, which count fits?](doubled-letters/README.md) 25 of 26 places fit the single count, as written; the exception is للّه 95, where writing drops a letter rather than doubling one; 2 known disagreements fit neither. Stated numbers listed in earlier project datasets and found by both stages of this study

- **Observed.** [Where an author names a doubled or repeated letter, does he set a rule for counting it?](doubled-letters/README.md) 222 places found; both readers class 217 as not about counting. Five are the Báb’s; only BB00043 ¶4 decides a count (once). Bahá’u’lláh never discusses it. All original texts of both authors in the pinned Partial Inventory collection; typed texts; paragraphs linked by earlier studies kept apart; «الله» and «لله» apart

- **Observed.** [How does the printed Kitáb-i-Badí‘ spell the years of the Qur’an, «عدد غريس», at ¶346?](badi-print/README.md) «غریس» with yá’, as typed (1270), followed by the editors’ figure [۱۲۶۰]. Typeset edition of the Kitáb-i-Badí‘ (BH00004) in the project’s local sources, which names a manuscript in the hand of Zayn al-Muqarrabín as its source; edition pp. 55–56, 86, 135, 154–155 at ¶¶224, 346, 532 and 608 of the pinned Partial Inventory text

- **Observed.** [Does the printed Kitáb-i-Badí‘ have the typed words at the other four number steps on the Báb’s words (¶224 «تسعة», ¶532 «واحد», ¶608 «المستغاث» and «واحد»)?](badi-print/README.md) Yes at 4 of 4. Typeset edition of the Kitáb-i-Badí‘ (BH00004) in the project’s local sources, which names a manuscript in the hand of Zayn al-Muqarrabín as its source; edition pp. 55–56, 86, 135, 154–155 at ¶¶224, 346, 532 and 608 of the pinned Partial Inventory text

- **Observed.** [Do the two talisman calculations in PR 7 check out?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/review-december/README.md) Yes for the stated inputs. The article supplies the difference between the two sums. This checks arithmetic in an explicit construction.

- **Observed.** [Do the endpoints and adjacency alone determine a four-place reflection?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md) Yes under the two assumptions. Exchanging both endpoints leaves two orders. Requiring adjacent steps selects 4 3 2 1.

- **Observed.** [How does Bahá’u’lláh order the visible subset of the fifteen sums?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md) In increasing order. BH00132 gives the opening series to 111. The passage indicates further terms without spelling out a complete second arc.

- **Observed.** [How is 110 reached in the Throne Verse commentary?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md) The number of letters multiplies a letter sum. Both articles are counted in الحي القيوم. Multiplication by the value of هو gives the ordinary value of ‘Alí.

- **Observed.** [When the text says descend, should the reader always divide by ten?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/second-rank.md) The destination governs the change. The Báb takes wāw to sīn by naming tens. ‘Abdu’l-Bahá takes nūn to hāʾ by naming units. Bahá’u’lláh raises two alifs to tens.

- **Observed.** [Which of the four numbers move to give the attested word?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/crown.md) Only the crown changes place. The text mentions seventy then forty and puts the crown on the head. Read 40, 70, 7, 10 to obtain معزي.

- **Observed.** [Do counting words in headings agree with independently numbered gates?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/gates.md) Most positions agree. Ordinary ordinals and numerical forms can be tested against the sequence. The same word elsewhere need not be a numeral.

- **Observed.** [Can the numbers alone distinguish all four stones?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/stones.md) The last two quantities coincide. A full reversal in the Five Modes is clear from ruby, emerald, laʿl and diamond. Naming only quantities leaves two sixes.

- **Observed.** [Does the Báb expressly put the sun and tāʾ at four hundred?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md) Yes, in the commentary on wāw. BB00047 ¶14 discusses the Point and a servant addressing God. It gives no instruction there to exchange bayān and tibyān.

- **Observed.** [Does the Báb give a table where position fixes the sign?](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/rain.md) Three direct four-place steps. The row reads 4, 40, 44, 400, 404, 440, 444. From the left in this printed list the three steps add 400. Going back subtracts it.

- **Observed.** [Does the Báb’s numerical table contain both 488 and 888?](https://github.com/empyrien/wordofgod/blob/7a996647d4ddeac0ad2c619975d20772daad6969/research/when-four-hundred/specificity/README.md) Only the higher amount. The line with 88 adds 800 across four places. The halfway amount 488 would require an extra operation.

- **Observed.** [What supports the Mas‘úd reading of 278?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/masud/witnesses.md) The passage names the wāw and the number of Muḥammad. The Báb puts the two five-letter openings together. The recorded reading gives 180 + 6 + 92. Splitting the sum into 202 and 76 uses the same arithmetic as the Maryam observation.

- **Observed.** [Which term is explained around the number 328?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/third-word/README.md) The local sequence favors الرحمن. BB00032 ¶45 names the third pillar, refers to a six-letter name and begins explaining its letters. ¶58 resumes the name after a prayer. The nearest phrase محمد رسول الله has twelve letters.

- **Observed.** [Does the nearby dominion comparison work using the named word?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/third-word/README.md) Dominion is two below Muḥammad. Counting ملك without its article gives the stated relation. The running text has الملك.

- **Observed.** [Do the sampled operation windows give either of Al-Bursí’s products explicitly?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/answerer/numbers.md) The Báb explicitly gives the product with wāw. BB00032 ¶26 gives 11 × 6. Candidate windows for 11 × 5 include ordinary questions and replies, with no second demonstrated operation identifying the Answerer.

- **Observed.** [Do the three stated name pairs give the value of witr?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/three-neighbors/README.md) Three times 202 equals 606. BB00032 ¶¶19–20 names ‘Alí and Muḥammad twice in one direction and once in the other. The adjacent titles رب and بر exhaust the two-letter forms of value 202 under the ordinary chart.

- **Observed.** [How do explicit ranks label determination and the fixed term?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/triangle-and-fish/rank-counts.md) Determination is second and the fixed term is sixth. The Báb uses these labels in the seven heavens and the seven paradises. A six-panel proximity screen finds blind mīm with triangle, square and sixth rank only in the known sixth dome.

- **Observed.** [Does the Báb describe seven stages for each of eight?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-paradises/README.md) Hā and Ishrāq directly describe the distribution. Hā links recognition and action and enumerates eight levels of existence. Ishrāq says that each of eight series has the stations, gives 56 after multiplication and relates three more to Mahdī, worth 59. The factors are recovered from context.

- **Observed.** [Why do figures seven and eight share 224?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/seven-meets-eight/quddus.md) The two elementary products give the sole shared boundary value. 7 × 32 and 8 × 28 both give 224. The printed entries are clear. One Princeton numeral can read 224 or 324. The letter to Quddús gives 224 associated with the companions’ forms and does not identify these cells.

- **Observed.** [Does an earlier account supply a rule for placing the letter valued forty?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/from-alif-to-ha/README.md) Rashtí gives an operation and three positions. Five repetitions of ḥāʾ produce mīm. Rashtí puts mīm in the middle, ḥāʾ to its right and dāl to its left. The Báb’s shorter sentence does not state these directions.

- **Observed.** [Do other passages number named letters the same way?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/nineteen-positions/lists.md) Other passages number letters for different purposes. The commentary on al-ʿAṣr assigns letters by position in the quoted sūra and goes to 71. All Food explicitly matches positions 3–9. No second complete figure assignment surfaced.

- **Observed.** [How does the Kitáb-i-Badí‘ relate the Báb’s eight bearers to the Name?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/eight-bearers/README.md) Bahá without hamza has the stated value eight. BH00004 quotes the Báb in ¶438, gives one reading of the throne in ¶441, and gives the numerical reading in ¶442. Manuscript, print and typed version carry the numerical correspondence.

- **Observed.** [What operation explains the written 66 in al-Ḥamd?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/middle-zero/README.md) Two copies state the multiplication. INBA 14 and 69 both give 66 and the operation 11 × 6. Their earlier 102 gives a written middle zero for comparison. A separate witr passage explicitly subtracts the value of dāl.

- **Observed.** [What do the table and named letters establish about the three consecutive 320s?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/forty-and-eight/README.md) Two entries follow the ordinary product and the middle entry departs by four. The names in figures 8–10 also sum to 320. The Báb names mīm and ḥāʾ for the 48 entry. Their product gives 320, and 4 × 80 gives the same result at another opening sum.

- **Observed.** [What precedes the direction to inspect the eleven lines?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/before-table.md) Counting and seeing without number. The first wāḥid is described both numerically and without number. The operational instruction follows separately.

- **Observed.** [Which fourth group fills the classification in BB00354?](https://github.com/empyrien/wordofgod/blob/900fd5f43318d950ce614fa6c3974cf35d044d4c/research/witness-additions/lists.md) The jurists. INBA 53 and a published excerpt preserve all four. Two other copies preserve a separate passage on obedience. No inspected hand has both additions.

## Abjad tables as model weights

**When to revisit.** Specify how the source fixes the matrix, candidate answers and scoring rule. Predict unseen answers and compare with word matching and constant rankings.

- **Exact prediction missed.** [Does deducting eleven in the last cell improve the eleven-line reconstruction?](friday-counts/reproduce.md) The final written expression already contains the eleven. Recorded 209 cells in fourteen/table.json with and without deduction in figure 19 at line 11.

- **No reliable support.** [Do two source-derived matrices rank the right published answer to a natural-language question?](abjad-weights/README.md) Each ranked the correct answer first once in 103 questions. The Báb’s table returned answer 56 first for every question. A matrix made from the Long Healing Prayer also scored one. Ordinary word matching gave 46 unique correct first choices. Neither passed the registered randomization controls. Median correct-answer ranks were 52 and 48. Mean reciprocal ranks were .0504 and .0590 versus .5733 for word matching.

- **No reliable support.** [Can alternating two changing columns of eight repeated lines produce connected new language?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/two-streams.md) Six leading readings all classified as lists. There were 244 readings in 73 Báb families and 18 in six Bahá’u’lláh families. Of 60 four-route controls with inserted prose, 50 placed it first. No adjusted primary result below .05. Bahá’u’lláh gave .0403 for words and .5186 for paired blocks before fourfold correction. Individual parity tests had too coarse a resolution.

- **Observed.** [Can the Báb’s letter table answer a query about the number beside a written name?](abjad-weights/README.md) 165 of 209 numerical entries recovered. The name’s written-letter sum selected its unique correct column 164 times when the row was supplied. A second column tied in one case.

- **Observed.** [Does blessing number n predict the opening of salutation n in BB00678?](bab-structure/README.md) Nine of fourteen later words matched. Each prediction used the first blessing list. Another prediction matched after one substitution from MKI 4515.

- **Observed.** [Which complete products of word forms recur locally without a prescribed vocabulary?](products/earlier.md) Strongest in a known list. The largest product combines twenty forms with three neighbours. No complete off-diagonal set exceeded three members.

## Transfer of original features into English

**When to revisit.** For a translation claim, fix aligned units, editions and a length-matched baseline. Inferences about Arabic or Persian plaintext require a test in the original language.

- **Exact prediction missed.** [Seven Arabic grid hits at the same English positions](geometry/english_trace.json) 0 of 7 retained. At all seven coordinates selected for a name in the Arabic grids, the English text failed to spell the corresponding name under the same grid rule.

- **No reliable support.** [Matching remainders in the Arabic Hidden Words](paired/README.md) No excess detected. 5 of 71 passages matched modulo 19 using English A = 1 to Z = 26. Shuffled pairs averaged 2.63, with a central 95% range of 0–6. No. Holm-adjusted p = .230.

- **No reliable support.** [Mean letter values in the Arabic Hidden Words](paired/README.md) No positive association. Arabic and English mean values per letter correlated at −.043. Raw sums correlated at .902 and lengths at .948. No. Holm-adjusted p = .619 for a positive association.

- **No reliable support.** [Matching remainders in the Báb’s commentary on Joseph](bab/README.md) No excess detected. 3 of 47 represented chapters matched modulo 19, against 2.29 expected. Only the selected material for each chapter was counted. No. One-sided shuffle p = .405.

- **Reported only.** [Symbolic words compared with ordinary nouns in translation](handoff-review.md) No clear advantage reported. In the Hidden Words the correlations were .80 for symbolic vocabulary and .83 for ordinary nouns. In the Aqdas they were .55 and .33.

- **Observed.** [The singular salutation in the Arabic Hidden Words](paired/README.md) 68 of 68 retained. All passages beginning yā ibn open with “O Son of” in English. Both openings are absent in the other three.

## Dots, roots, doubled letters and changes of alphabet

**When to revisit.** Recover the source inputs, executable analysis and complete search space for the reported runs. Compare fully specified rules against matched original-language controls.

- **No reliable support.** [Are words of entirely dotted and entirely undotted letters unusually likely to alternate?](dotted-verse/README.md) Maxima of 21 letters in each corpus. One sequence lists letter names. The other depends on final yā. At least 51 of 99 shuffled maxima equal or exceed each observed value. The spelling convention affects both maxima.

- **No reliable support.** [Does alternation of dotted and undotted letters yield extended new language?](dotted-verse/README.md) All six 36-letter continuous BH maxima are the same invocation. Nine repeats of ای رب account for this result. Minimum adjusted fraction .08. Both shuffles break the repeated invocation.

- **No reliable support.** [Are extended palindromes exceptional at word boundaries?](dotted-verse/README.md) Maxima of eleven letters in BB and nine in BH. The BB phrase repeats a noun with a prefix. At least 71 of 99 controls reach the observed maximum. Reversals require two words and four distinct letters.

- **No reliable support.** [Do the reversed abjad alphabet or the Báb’s word قيوم as a repeating key turn any first or last letters into readable text?](acrostics/README.md) No. What passes under the keys is the same formulas and alphabets, shifted. Four starting places of the key were tried in every stream. The alphabetical verses of BH01570 pass for paragraph endings. No message. Same streams, bound and controls as the plain reading, with five decodings counted in N.

- **No reliable support.** [Does another passage explicitly remove the middle zero?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/middle-zero/counts.md) The three surviving neighborhoods are number tables. The scan checked digits and specified number words within 48 tokens and excluded compounds and BB00032. None names and explicitly connects the intended numbers by deletion. Another 278 records supplied no added target pair. No independent confirmation in the recorded corpus. Three provisional or clear table neighborhoods. Zero qualifying explicit instructions.

- **Inconclusive.** [Do written numeral shapes identify the four signs counted as eight?](one-and-he/names.md) Only the initial commentary met the doubling test. The image supports the sum. The extra pronoun and second word boundary lack confirmation.

- **Inconclusive.** [Which letters are missing beside air, water and earth in BB00029 ¶69?](letter-recipes/README.md) ق, ر and ش, by the order of the alphabet. The passage goes down the abjad order. ف stands just before and ت just after, and ص is given to fire.

- **Inconclusive.** [Does another copy of BB00029 ¶69 have ق, ر and ش for air, water and earth, as restored?](alphabet-ladder/README.md) Partial: the typed INBA 67 has «للنار القاف و للهوآء الرآء و للماء الشين وللتراب التاء», the three letters in order but one rank higher; INBA 53 and 86 have the same gap as the Partial Inventory text. BB00029 ¶¶69–70 and the whole commentary in four typed texts: the pinned Partial Inventory text and the typed Afnan transcriptions of INBA 53 (pp. 125–156), 67 (pp. 52–85) and 86 (pp. 154–193)

- **Inconclusive.** [Does retaining the hamza in قرأنا change recognition at the end of an excerpt?](https://github.com/empyrien/wordofgod/blob/448d885259c81afbb22ca621a8f214353bb54524/research/word-endings/README.md) Thirty definite verb readings with it and twenty-three without. One reader per condition in each packet received seven identical words and the final form. The seven uncertain judgments still included the correct reading. The initiating Tablet was excluded.

- **Inconclusive.** [Are three-digit tokens with a middle zero distinctive in the deletion control?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/middle-zero/zero_extension_counts.csv) All qualifying pairs cluster in three works. The 810-pattern control includes ordinary dates, tables and transcribed digits. A single table puts both 606 and 666 near 66.

- **Reported only.** [Do letter dots, alternate alphabets or date-like sums reveal a pattern?](handoff-review.md) No corrected positives reported. The handoff reports 0/48 modular comparisons and 0/35 distinct-phrase comparisons clearing its screen.

- **Reported only.** [Letter values of approximate Arabic roots](handoff-review.md) No modular excess reported. A simple stemmer was used to estimate roots. Some large word-pair counts occurred in repeated prayers.

- **Reported only.** [A change of cipher near a word meaning “number” or “letter”](handoff-review.md) Initial signal weakened. The handoff reports 0/25 comparisons passed once cue windows were separated and compared with shifted positions.

- **Reported only.** [Doubled letters and the last two letters of a passage](handoff-review.md) Written endings vary. The contributor reports different ending-letter distributions across the Arabic Bayán, Aqdas and Qur’án and no modular result for doubled letters.

- **Observed.** [Is the 320-word dotless passage distinctive elsewhere?](prayer-witness/dotless.md) No other 320-token window met this restriction. BB00432 has 141 distinct forms across the restricted portion under the stated spelling convention.

- **Observed.** [What do written joining breaks determine?](https://github.com/empyrien/wordofgod/blob/7f5bc945d5792004966aeae9b8a71387384ab5a8/research/reading-the-signs/orthography.csv) The four-word phrase has seven parts and the five-word phrase has eight. The segmentation follows spaces and letters that break joining. The historical authorities explicitly describe the four-word division.
