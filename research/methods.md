# Which methods have been tested?

The register covers 564 distinct questions or screening decisions in 14 method families. Each row below counts one entry once, by its main method. Read the cited experiment for its witness, prediction and controls. A missed prediction applies only to the specified rule and inputs. An unlisted method is unassessed here.

| Method | Exact prediction missed | No reliable support | Inconclusive | Could not test | Reported only | Observed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Numerical word positions and shared openings | 1 | 13 | 3 | 0 | 0 | 3 |
| Recovering words and word order from abjad values | 4 | 24 | 5 | 0 | 0 | 13 |
| Letter skips, paragraph endings and repeating keys | 4 | 42 | 0 | 2 | 0 | 11 |
| Square grids imposed on prose | 0 | 2 | 0 | 0 | 0 | 1 |
| Manuscript diagrams, marks and spacing | 16 | 1 | 11 | 5 | 0 | 24 |
| Abjad totals, divisibility and periodicity | 2 | 11 | 4 | 3 | 0 | 9 |
| Name forms, letter changes and order | 7 | 19 | 10 | 8 | 0 | 31 |
| Calendar order and groups of nineteen | 2 | 5 | 2 | 0 | 0 | 2 |
| Quotation, vocabulary and passage retrieval | 26 | 42 | 21 | 4 | 0 | 75 |
| Initials and personal identifications | 1 | 3 | 5 | 1 | 0 | 14 |
| Author-stated numbers, names and units | 7 | 4 | 8 | 6 | 0 | 24 |
| Abjad tables as model weights | 1 | 1 | 0 | 0 | 0 | 3 |
| Transfer of original features into English | 1 | 3 | 0 | 0 | 1 | 1 |
| Dots, roots, doubled letters and changes of alphabet | 0 | 4 | 3 | 0 | 4 | 1 |

## How to read a result

- **Exact prediction missed.** The rule specified an exact text, position or reading. The cited evidence contradicts that prediction on the stated inputs.
- **No reliable support.** The tested rule gained no reliable support in its stated comparison. The score and controls determine the reach of that result.
- **Inconclusive.** Some evidence is available, but ambiguity, sensitivity or limited coverage leaves the proposed inference unresolved.
- **Could not test.** A required input, eligible comparison or legible witness was missing. The proposed test supplied no verdict.
- **Reported only.** The result comes from a handoff whose underlying run is unavailable for independent checking.
- **Observed.** The cited evidence supports the stated observation or benchmark within its reported scope. The evidence for additional plaintext must be assessed separately.

The [experiment data](https://www.empyrien.com/wordofgod/test-register.json) give each test’s method, assessment, statistic and prior attribution. The [classification key](method-families.json) gives the status definitions and conditions for a fresh test. The [earlier handoff](handoff-review.md) keeps the original campaign identifiers and distinguishes saved notebook outputs from reported runs.

## Numerical word positions and shared openings

**When to revisit.** Specify an independently justified source for the addresses, an edition, a starting word and a target. Collate word boundaries against a second witness before looking up the positions.

- **Exact prediction missed.** [Do the four words of the Báb’s invocation point to the linked verse in Bahá’u’lláh’s commentary on letters?](book-pointers/README.md) Zero of four positional predictions. Counting from الحمد in the printed commentary, addresses 102, 66, 192 and 196 recovered none of the four predicted words. The checked INBA 36 readings also missed.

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

- **No reliable support.** [Do the Báb’s single changed words, read in manuscript order, form a statement in 54 unread chapters?](changed-word-reading/README.md) 28 words, no more connected than shuffles. Three of 27 neighbouring pairs stand side by side somewhere in the Qur’án or the commentary. Shuffled orders average 4.0. Three model readers did not pick the true order from five unlabelled lists. p = .86 against a threshold of .01 fixed in advance. 9,999 shuffles. All 99 one-word changes gave 29 of 98 pairs against a mean of 30.2, p = .71.

- **No reliable support.** [Do the words the Báb puts into Qur’ánic sentences when he changes two or more words, read in manuscript order, join into Arabic across places?](loose-paraphrase/README.md) No: 13 of 47 joins attested against 13.8 for shuffled places (p = .73); substituted words alone 3 of 35 against 5.5 (p = .97). 54 held-out chapters of the commentary on Joseph; 62 gapped Qur’ánic paraphrases with two or more changed, added or dropped words; 97 changed words at 48 places after spelling, split-word and stock-phrase exclusions Two pre-registered sequences at .025 each (Bonferroni). One-sided permutation test, 9,999 shuffles of whole places, seed 4662

- **No reliable support.** [Do blind readers find the true order of the looser changed words more connected than shuffles of the same places?](loose-paraphrase/README.md) No: one reader found no list more connected, the other narrowly preferred a shuffle; the one command both found, «فأتوا بشهدآئكم», is a single place rewording Qur’án 2:23. Five unlabelled lists: the 97 changed words in manuscript order, three shuffles of whole places, and the 50 Qur’ánic words replaced Pre-registered: a hit needed both readers to name the true order. Forced choice among five lists, two readers

- **Inconclusive.** [Does a shared opening address predict the first word that follows?](opening-pointers/README.md) One of five predicted words matched. The Báb’s most frequent next words supplied predictions for two addresses in Bahá’u’lláh’s Additional Tablets. The only match was a common particle.

- **Inconclusive.** [Does the number eleven address a particular gate of the Book of Names?](one-and-he/stages.md) Ten available eleventh headings. The instruction about the prayer comes under IX.19. The parallel promise comes under III.11. XV.11 is absent from the available headings.

- **Inconclusive.** [Does a direction in the Báb’s index give a name by the next Qurʾānic word?](index-table/README.md) A real direction with a disputed answer. Princeton and Berlin support “after” and Naṣr. The prediction Fatḥ fits part of one genealogy. Published sources disagree about the person.

- **Observed.** [Can the procedure recover concealed continuations without matching known sentences?](fragments/README.md) 94 of 115 planted 25-word continuations recovered exactly. Among 30 controls without any five-word overlap in the training paragraphs, 20 were recovered exactly.

- **Observed.** [Can we recover a secret starting position and abjad rule in altered copies?](word-steps/README.md) 65 of 148 entire planted fragments and 145 of 148 divisors recovered. The final 13 positions matched in 68 copies. Paths can converge after a different start.

- **Observed.** [Does correcting the typed text of INBA 3 at the six newly read places change the spans that the frozen changed-word rule accepts?](disputed-runs/README.md) No: 56 qualifying spans with or without the six new corrections; none added or lost, so the held-out sequence and its score are unchanged. The frozen alignment and extraction of the changed-word reading on all 111 chapters of INBA 3, typed text corrected at 12 places read in the photographs

## Recovering words and word order from abjad values

**When to revisit.** Supply an independently specified search window, ordering rule or first-word constraint. Test whether it picks one reading from the complete set of alternatives.

- **Exact prediction missed.** [Do the Báb’s five attributes supply five numerical word pointers?](attribute-pointers/README.md) Zero matching five-word windows. Across INBA 61, INBA 49 and the Additional Tablets, no five consecutive words within the tested boundaries had the five prescribed values in any order. The separate order test in INBA 61 had no eligible cases.

- **Exact prediction missed.** [Do the first three column initials and the final name value fit the linked tablet?](three-sources/README.md) No selection met both requirements for 2,041 or 2,052. BH00018 ¶88 with initials ح ط ش, 8–12 distinct letters and three separated words. Neighboring ¶¶86–87 also missed.

- **Exact prediction missed.** [Does the commentary contain four separated words forming the fourteen letters worth 693?](three-sources/README.md) None of the 8,535 selections of fourteen distinct standard letters gave the sum. BH00020 in successive blocks of 95 words including the final short block. Require four nonadjacent words in order.

- **Exact prediction missed.** [Do unique repairs in the inconsistent cells match the other transcription?](letter-points/README.md) Neither of two proposals agrees. 44 discrepancies in the eleven-column table, with proposals at 3.2 and 15.8 scored against BB00005.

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

- **No reliable support.** [Does a word in Bahá’u’lláh’s opening have the same number value as the recipient’s name?](recipient-names/README.md) 41 texts, fewer than by chance. Score 162.5 against 177.9 by chance, in 5,763 texts with a short opening. No, p = .71, adjusted 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.

- **No reliable support.** [Does a word in the Báb’s opening have the same number value as the recipient’s name?](recipient-names/README.md) Three texts, all of them play on the recipient’s root. Score 24.4 against 11.8 by chance. «الأجود» to Javád twice and «أدين» to Dayyán. No, p = .07, adjusted .55. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.

- **No reliable support.** [Does the divine name of a day have the same number value as its recipient’s name?](day-register/README.md) None of nine days. Each day’s name was compared with and without the article and in its simple form. No. Descriptive count of nine days. Looked up after the tests.

- **No reliable support.** [Do four key words in the Báb’s passage on gold pick out substances that blind readers propose?](number-riddles/README.md) One of four has a match. Copper, مس, is 100 like مليك and second in both lists. The keys for the other three fit no name in either list. No, p = .11 for all four together. Copper alone p = .054, adjusted .22. The keys were compared with 332 other words that follow “the name” in the Báb’s texts. Score is 1 divided by the rank of the first match.

- **No reliable support.** [Does the same test succeed when the faulty typed passage is corrected from the photograph?](number-riddles/README.md) Copper is first in both lists. The other three again fit nothing. The corrected text says that the second unnamed thing is an oil. No by the rule fixed in advance. Copper p = .027, adjusted .11, doubled for the second look .22. All four together p = .031, uncorrected for the second look. Two new readers, same keys, score and comparison.

- **No reliable support.** [Is the oil whose name equals الكشيف the oil of wax, شمع?](number-riddles/README.md) Neither of two new readers named wax. شمع and كشيف are both 410. This was noticed after the first round and the correction of the text. No support beyond the equal number. The second round was the test of this reading.

- **No reliable support.** [Does the key term of his answer equal a word or a run of words in the sentence by abjad value?](asked-sentences/README.md) None of 39 fits, 0.5 expected. A reading planted in a tenth of the sentences is found 97 times in 100, and 79 with the second reader’s copies. One planted in a twentieth is not found. No, p = 1 for both readers. Key terms dealt out again 9,999 times among 39 sentences, one-sided, with Holm correction over three tests.

- **No reliable support.** [Does the key term of the Báb’s answer equal a word or a run of words in the sentence by abjad value?](bab-answers/README.md) One of 26 fits, 0.9 expected. A reading planted in a tenth of the sentences is found 76 times in 100, and 40 with the second reader’s copies. No, p = .63, adjusted 1. Second reader p = .71. Key terms dealt out again 9,999 times, one-sided, with Holm correction over four tests.

- **Inconclusive.** [If words can be drawn from anywhere in the text, how much does knowing the first one help?](word-bags/README.md) Thousands of possible sequences remain. Across 19 four-value bags, the median count in INBA 49 fell from 200,640 ordered sequences to 4,704 with the correct first word.

- **Inconclusive.** [Do six names totaling 800 and the initials of the circle predict words after the opening formula?](three-sources/README.md) Zero near and one far window matched in only six pairs. The formula itself was excluded. The additional pair check yielded no matches.

- **Inconclusive.** [Does the paired word result isolate modular arithmetic?](choice/README.md) The interval for equality and remainder features alone includes zero. With richer spelling controls the probability gain remained but the gain in accuracy disappeared.

- **Inconclusive.** [Can two numerical addresses be matched to a known pair of people?](copy-orders/travellers.md) A shared journey gives a possible pair. Muḥammad-Taqí Bídábádí and Muḥammad-‘Alí Nahrí travelled in the same party. The second name reverses the first prediction.

- **Inconclusive.** [Can the number alone identify the person in the Báb’s riddles with no known answer?](number-riddles/README.md) No. Most keys fit between 30 and 116 ordered pairs of common names. For القيوم the only single name is Yúsuf, and the Persian Bayán itself gives that equality. The bearer is still a guess.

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

## Letter skips, paragraph endings and repeating keys

**When to revisit.** Fix the key, alphabet, direction, offsets and target text before opening a fresh sample. Include all tried keys and compare the entire output with ordinary Arabic or Persian.

- **Exact prediction missed.** [Does the word for sickness formed by the fourth invocation recur in the closing petitions?](constraints/letters.md) No occurrence of سقم in the specified close. In the normalized PI text of BH00870 paragraphs 46 and 47 the contiguous string سقم occurred zero times, even inside longer words. The test did not accept synonyms.

- **Exact prediction missed.** [Do the Báb’s compatible maps reproduce any Aqdas answer opening?](order/anagram.md) None of the 96 maps matched in 81 eligible pairs. In the first 15 normalized letters of each of 81 sufficiently long original Questions and Answers pairs, no compatible positional map reproduces the full answer opening.

- **Exact prediction missed.** [Can the opening formula locate the sequence in Yellow and White?](nineteen/lights.md) Both opening predictions missed. Neither BB00212 nor BB00254 begins the sequence with the specified three tokens in the pinned text.

- **Exact prediction missed.** [Do 38 written verbs yield two complete alternating readings?](letter-streams/six.md) One complete reading and one missing ʿayn. Princeton canvas 202, third prayer from بفردانيتك to the second بسبوحيتك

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

- **Could not test.** [Does a general rule that the authors state for taking letters out of a text recover Bahá’u’lláh’s known answers?](letter-instructions/README.md) No rule qualified, so the trial on 39 sentences was not run. Both readers found one general rule for a text, BB00003 ¶1733. It tells the reader to see the First Unity mirrored in all letters and numbers of the Bayán, and has no step that yields words. BB00175 ¶15 and BB00421 ¶1 do not say how numbers become words.

- **Could not test.** [Do the last letters of the verses of the commentary on Joseph spell a hidden text?](verse-acrostics/README.md) Not testable. 4,254 of 4,269 verses end in alif, the rhyme. Same as the whole-book test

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

## Square grids imposed on prose

**When to revisit.** Identify textual or manuscript evidence for the dimensions, orientation, starting point and reading path before scoring another grid.

- **No reliable support.** [Names and sums in 5 × 5, 9 × 9 and 19 × 19 Arabic grids](geometry/grids.json) No excess detected. 521 opening grids yielded no equal-line square. One Aqdas diagonal spells Bahá. No. All 18 adjusted p-values were 1.000 for diagonal equality, border divisibility and name hits.

- **No reliable support.** [Do naturally ordered symbol streams contain complete permutation tables or Latin squares?](reordered-sets/README.md) No such tables in 572,432 streams. Tested all orders on three and four symbols and Latin squares from four to nineteen. Exact screening only. The compiled search passed synthetic controls.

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

- **Exact prediction missed.** [Do two blind readers of INBA 3 find the typed letters at 80 or more of the 87 openings not read before?](letter-openings/README.md) Seventy-seven of 87. The 87 chapter openings of INBA 3 on which two typed texts agree or have no letters, read in the standard facsimile by two language-model readers.

- **No reliable support.** [Can the address at the opening predict the sparrow at the end?](third-letter/README.md) Both short copies also contain the sparrow. All four have five instructions after a first farewell. Two of four predictions of presence or absence succeeded. Always keeping the bird gets all four. The exact second imperative in INBA 33 is less clear.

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

- **Inconclusive.** [Does INBA 91 have “the two souls” in the Báb’s two answers?](two-men/README.md) Clear in BB00145 ¶17. In BB00102 ¶10 only as a correction in the margin. The word in the line is faulty. Both blind readers think that the marginal word corrects it. One prefers «النفسين» and the other leaves it open.

- **Could not test.** [Does the haykal for the Báb’s uncle specify a calculation and its target?](manuscript-screening.md) The Council could not establish the input, operation and target together. The screen concerns INBA 58, manuscript p. 155, a copied witness. The proposed calculation was never run.

- **Could not test.** [Can whitespace in the Bayanic opening independently establish the verse divisions in chapter I of the Qayyúmu’l-Asmáʾ?](manuscript-screening.md) The Council confirmed one of the three required comparison points. The Bayanic opening and INBA 3 did not yield enough legible matched controls to classify the spaces. The proposed independent count of 42 remains unresolved.

- **Could not test.** [Do the names continue around a separate figure in the predicted order?](letter-points/witnesses.md) No matching image identified. Two incomplete grids give no access to a full column. The nearby stars are catalogued separately.

- **Could not test.** [Does another copy give recitation directions after Q 20.8 and 20.98 in the prayer for Niʿma?](verse-spans/witnesses.md) Two directions outstanding. The Cambridge catalogue gives the opening. It does not give the words at either join.

- **Could not test.** [Do nineteen verse boundaries transfer between two Cambridge illustrations?](index-table/circle.md) The second diagram has a different arrangement. The second object appears to have five bands. The first name pair and the split around the word for throne cannot be securely read in that reproduction.

- **Observed.** [The Báb’s circle, Cambridge B.6](geometry/circle/README.md) Matched both counts. 19 sectors, each with one sign group in the third ring.

- **Observed.** [Names in six chambers of the Star Tablet](geometry/manuscript/README.md) Matched counts, unequal sums. 19 designated positions. Mirrored arm pairs have 3 and 3, then 4 and 4 positions. Their name values differ in both pairs.

- **Observed.** [Do the named letters in the nineteen prayer openings survive a manuscript check?](prayer-witness/README.md) All nineteen markers are legible in sequence. The headings include an uncertain numeral, but the markers form the same nineteen-letter invocation.

- **Observed.** [Does the apparently missing ‘ayn petition occur between sīn and fāʾ?](nineteen/friday.md) Both the expected letter and attribute appear. The manuscript and PI paragraph 17 agree. The original calculation took only one marker per paragraph.

- **Observed.** [Do the two copies of BH01570 have the same transition from qāf to wāw?](letter-streams/visits.md) Four whole rhyme sections and part of qāf differ. INBA 73 p. 60 goes directly from صاحب يوم الطلاق to ثم عليك يا رافع العلو. Majlis 210461 pp. 177–178 includes kāf, lām, mīm and nūn.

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

- **Observed.** [How closely do the typed verse marks follow the marks in the manuscript?](forty-two-verses/README.md) 339 of 352 places. All 13 differences are typed marks that a second reader also did not find in the ink. Seven are inside the text, three follow the invocation and three close a chapter.

- **Observed.** [Do the lines of the Afnan Library’s typed volumes follow the lines of the manuscripts?](line-acrostics/README.md) Yes, with slips. Both readers confirm 165 of 180 first letters and 169 of 180 last letters. INBA 3 pp. 67, 175, 186, 215; INBA 29 pp. 99, 103, 388, 596; one page each of INBA 49, 53, 67, 69, 82, 86 and 91

- **Observed.** [Does the INBA 3 manuscript depart from the Qur’án at runs where both typed texts of the commentary have the Qur’án’s wording?](restored-runs/README.md) None found: 36 of 36 sampled runs read as the Qur’án by both readers; prediction of 0 or 1 held. 36 of the 1,604 runs of four or more words where INBA 3 as typed and BB00002 both repeat the Qur’án exactly, drawn with seed 20261215, plus three known changed words as unlabelled controls; standard Afnan Library photographs of INBA 3

- **Observed.** [Do blind model readers report a scribe’s changed word inside a familiar Qur’ánic run rather than the remembered wording?](restored-runs/README.md) Yes at 3 of 3: «الحق», «ذكر الله» and «المعلومات», each by both readers and confirmed on the image. Chapter 97 (Qur’án 9:5 and 2:190) and chapter 110 (20:14) of INBA 3, shuffled unlabelled among the 36 sampled runs

- **Observed.** [Does the INBA 3 manuscript depart from the Qur’án at runs where its typed text has the Qur’án’s wording and the second typed text does not?](disputed-runs/README.md) Yes at 6 of 41: the scribe departs from the Qur’án and the typist restored it, each time as the second text has it; 26 as typed, 7 readers differ only by a lone verse mark, 2 not found; prediction of 1 to 6 held. All 42 remaining Qur’ánic runs of four or more words where INBA 3 as typed repeats the Qur’án and BB00002 does not; 41 placed on a page, 1 not placed; standard Afnan Library photographs of INBA 3

- **Observed.** [Do blind model readers given whole pages report known departures inside familiar Qur’ánic runs, and leave known typed wording alone?](disputed-runs/README.md) Yes: 4 of 4 positive controls reported by both readers; no departure at either negative control, one of which one reader did not find. Chapter 56 (Qur’án 2:165), 97 (9:5, 2:190) and 110 (20:14) as positive controls; chapter 84 (4:105) and 107 (5:3) as negative controls; shuffled unlabelled among the 41 places

- **Observed.** [Does the INBA 3 manuscript depart from the Qur’án at the three disputed runs that the earlier reading could not find or place?](disputed-runs/chapter-57/README.md) No: all three as typed, as predicted; total of the parent study 10 departures in 56 resolved places (95% interval 9–30%). Chapter 57 on Qur’án 16:51 and 4:34 (written page 114) and chapter 63 on Qur’án 4:33 (written page 125), pages taken from the typed transcription’s own page headings; standard Afnan Library photographs of INBA 3

- **Observed.** [Do blind model readers given six crops per page report a known omission and leave known typed wording alone?](disputed-runs/chapter-57/README.md) Yes in both rounds: all four readers report the missing «الله» at chapter 56; no counted departure at chapter 84. Chapter 56 (Qur’án 2:165) as positive control and chapter 84 (4:105) as negative control, shuffled unlabelled into each of two rounds

## Abjad totals, divisibility and periodicity

**When to revisit.** Specify the modulus or period and normalization from a source independent of the observed peak. Fix passage boundaries, repeated formulas and corrections for the full search.

- **Exact prediction missed.** [Do both Long Healing Prayer counts hold across copies and word divisions?](nineteen/healing-editions.md) Both counts change. The 744 and 775 totals fail for the 40-response printed version and when the Reference Library conjunctions are attached.

- **Exact prediction missed.** [Does Princeton 41 have all three of the openings that are multiples of 171?](letter-openings/README.md) Two of three. Chapters 16, 17, 21, 27, 65 and 105 in Princeton 41, read in the library’s photographs.

- **No reliable support.** [Aqdas paragraph sums divisible by 9 or 19](aqdas/results.json) No excess detected. 18 of 190 paragraphs were multiples of 9 and 11 were multiples of 19. Shifted boundaries averaged 21.07 and 9.97. No. Both Holm-adjusted p-values were .824. The numbered paragraph divisions are editorial.

- **No reliable support.** [The alternate hamza rule in another work](aqdas/transfer_results.json) Did not replicate. Omitting standalone hamza gave 17 of 190 multiples of 19 in the Aqdas. The first 101 Súriy-i-Haykal paragraphs gave 7 against 5.37 expected. No on follow-up. Exploratory Aqdas p = .024 before adjustment. The fixed follow-up rule gave p = .288.

- **No reliable support.** [Uneven remainders modulo 70 in the Book of Names](audit/audit.md) Sensitive to headings. The initial signal weakened when trailing section-mode headings were removed. Alternative letter weights also changed it. No after removing headings. Initial nominal p < .001 after a broad search. The cleaned test gave p = .0532.

- **No reliable support.** [Section totals in the Qayyúmu’l-Asmáʾ](audit/audit.md) Did not survive filtering. After excluding very short segments and those containing بسم, none of 71 moduli passed the original screen. No after filtering. Zero passed the notebook’s 10% false-discovery threshold, also after deduplicating.

- **No reliable support.** [Do the saved passage series show lag-9, lag-19 or spectral periodicity?](handoff-review.md) No tested period cleared the nominal .05 threshold. The comparison covered three saved passage series in notebook cell 13. No nominally significant permutation result. The smallest unadjusted p across the reported lag and spectral comparisons was .0619.

- **No reliable support.** [Do different words with the same abjad totals as the preceding images predict the sequence?](imagery/README.md) 7 of 897 slots against 6.08 expected under displaced clues. The constrained method supplied 407 guesses. Empty slots count as misses. Exact copies of the image term after article removal were excluded. Within-author clue displacement, 9,999 permutations. Follow-up p = .4046. No full set recovered.

- **No reliable support.** [Can prayer bodies identify their letters after removing the opening?](nineteen/other.md) Neither primary measure met the .025 threshold. Five of thirteen repeated-label prayers had a nearest neighbor with their own label. Local label permutation. Joint similarity p = .04730 and own-letter share p = .64518.

- **No reliable support.** [Do the opening line or the first 20 words of a dated text add up to the year in which it was written?](year-words/README.md) No. 3 opening lines and 234 runs, against 1.2 and 216.1 by chance. 4,262 texts dated to the month without “?” or “ca.” (4,160 by Bahá’u’lláh, 102 by the Báb); typed texts; ة = 5, hamza 0, figures not counted No. p = .10 and .07, adjusted .60 and .51; neither count is largest at the true year. Different pairs of phrase and month whose sum is the year. Chance: months dealt again among the years of the same block of about four years, 9,999 times; second control: years moved by −10 to +10. Holm over seven tests

- **No reliable support.** [Do the last 20 words, later short lines, or the words after «سنة», «تاريخ», «عام» or «سال» add up to the year of the text?](year-words/README.md) No. 213 runs, 1 short line and 11 phrases after a date word, against 219.9, 2.2 and 7.3. 4,262 texts dated to the month without “?” or “ca.” (4,160 by Bahá’u’lláh, 102 by the Báb); typed texts; ة = 5, hamza 0, figures not counted No. p = .72, .90 and .10, adjusted 1, 1 and .60. Different pairs of phrase and month whose sum is the year. Chance: months dealt again among the years of the same block of about four years, 9,999 times; second control: years moved by −10 to +10. Holm over seven tests

- **No reliable support.** [Does a single word of the opening line or the last 20 words have the value of the year less 1200, as حين is 68 for 1268?](year-words/README.md) No. 162 hits against 155.1 by chance. 4,262 texts dated to the month without “?” or “ca.” (4,160 by Bahá’u’lláh, 102 by the Báb); typed texts; ة = 5, hamza 0, figures not counted No. p = .24, adjusted .73. Different pairs of phrase and month whose sum is the year. Chance: months dealt again among the years of the same block of about four years, 9,999 times; second control: years moved by −10 to +10. Holm over seven tests

- **No reliable support.** [Are 1260, 1269 and 1280 more often the sum of an opening line or short line than numbers near them?](year-words/README.md) No. 14 phrases, 0, 12 and 2, against 10.8 for triples within 30 of them. All texts of both authors in the Partial Inventory collection, dated or not No. p = .18, adjusted .71. Distinct opening lines and short lines of all texts, 9,312; 9,999 triples with each year replaced by a number within 30 of it

- **Inconclusive.** [The Báb’s chapter openings divisible by 171](headers-review.md) Arithmetic confirmed in one witness. Six manuscript occurrences reduce to three distinct letter strings. All begin with alif–lām–mīm.

- **Inconclusive.** [Do the chapter openings divisible by 171 survive a second text and a check of the photographs?](changed-word-reading/README.md) Three strings in each. The strings are المق, الميص and المعرا in every version. In the second text chapter 17 drops out.

- **Inconclusive.** [Is any of the ten new openings in the Báb’s other works a multiple of 171?](letter-openings/README.md) None of ten, with 0.05 expected. The sample is so small that a miss was almost certain either way.

- **Inconclusive.** [How many openings of INBA 3 are multiples of 171 when all 111 are read in the photographs?](letter-openings/README.md) Two strings, not three. Chapter 21 has الميس (141) where the typed texts have الميص (171). المق and المعرا remain.

- **Could not test.** [Can the detached-opening abjad rule transfer to the Kitāb al-Rūḥ?](abjad-transfer/eligibility.md) Unscored at eligibility. The source review verified zero fresh chapters with a comparable detached opening. The scorer received neither an edition file nor an opening transcription packet.

- **Could not test.** [Does PI record BB00009 provide testable chapter openings for the 171 comparison?](partial-inventory/comparisons.md) Forty candidate locations require collation. The 620 paragraphs include 309 standalone opening formulas. In 40 instances the next token begins with الم and continues. The positions have now been seen.

- **Could not test.** [Do new openings in the Báb’s other works that begin with alif–lām–mīm add up to multiples of 171 more often than chance?](letter-openings/README.md) One new string, where ten were needed. In 650 texts, 612 invocations are followed by 19 different groups of detached letters. Nine also open chapters of the commentary on Joseph. A wider search of every paragraph by both authors added none.

- **Observed.** [What happens when the Báb’s pairings are applied to the four decimal levels in BH00020 ¶46?](groups-of-ten/README.md) Both products equal 1,000 for the four named letters. The values of alif, yāʾ, qāf and ghayn are 1, 10, 100 and 1,000. Their Eastern elemental classes follow fire, air, water and earth.

- **Observed.** [Does the four-place construction reproduce the nine digit totals and the named sum?](fourteen/table.md) The nine sums with the first two lines give 662. The limit with the article is 2,041. Adding alif and lám to 662 gives 693, equal to the fourteen distinct disconnected letters.

- **Observed.** [Are the differences in the nineteen temples isolated to numerals?](fourteen/table.md) The seventh column has a sustained difference of twenty. From row 7 to 19 the number fits 60 times the row plus 20 in twelve cases. The word fits in twelve. Both fit in eleven.

- **Observed.** [Can forms of address resolve a name written in shortened decimal values?](constraints/letters.md) Five spellings for 1454 reduce to Mahdí alone. The full spelling of the letter values, 104540, leaves one answer among 68,988 word types. A word following the exact preceding term was unavailable.

- **Observed.** [How well does 693 identify the Báb’s four-word mnemonic?](word-steps/sources.md) 138 matching totals narrowed to nine BB occurrences without repeated letters. Eight show the familiar phrase and one interchanges two letters. The corresponding BH screen has 338 totals and no repeat-free match.

- **Observed.** [Do the two forms of Muqtadir match counts in the Long Healing Prayer?](nineteen/README.md) 744 and 775 in the Reference Library Arabic under a specific convention. The article adds 31, equal to the introduction and short coda combined.

- **Observed.** [Can two ways of totaling nineteen recover the last letter of the Point?](two-counts/README.md) The forecast tāʾ appears in Princeton 2. The letters also agree with the published Cambridge transcription. The inventory ends in rāʾ.

- **Observed.** [Do hāʾ outside and wāw inside occur together with eleven elsewhere?](one-and-he/names.md) Two matching paragraphs. Images confirm the prayer reference and the Persian statement about 28 letters and eleven degrees.

- **Observed.** [Does the isolated word for striking in the Friday instruction identify one entire chapter?](friday-counts/arithmetic.md) Q 112 alone totals 1,002. The unprefixed word gives the named chapter. Keeping the conjunction or adding the opening invocation removes the match.

## Name forms, letter changes and order

**When to revisit.** Give a source-based transformation and a fresh eligible passage. Specify which written forms must be present and which positions they must occupy.

- **Exact prediction missed.** [Do the Báb’s middle name forms predict words in two fresh Bahá’u’lláh passages?](healing-key/README.md) Both predictions missed. The three predicted forms were absent from the two checked editions of the Surah of the Sacrifice. In the fresh prayer the predicted forms also missed the registered 19-word window.

- **Exact prediction missed.** [Does the literal Book of Names triple appear in the expanded BH corpus?](partial-inventory/comparisons.md) Zero consecutive triples in all six orders. The same three written forms, including final alif, never occur consecutively within a paragraph in the 11,659 nonempty five-digit BH records at PI Browser revision c6ce6b9. Only BH00004 had all three forms anywhere in the record for any root.

- **Exact prediction missed.** [Does a verse named by purpose recover a fixed six-word lead-in and its triplet?](last-gate/extracts.md) Zero of four complete predictions. Five names from the XI.13 comparison, outside BB00003 and BB00016, with a fixed ending before word 56.

- **Exact prediction missed.** [Does reversing a time expression predict the seven following words in the first Tablet of the Hair?](bell/names.md) The time phrase itself differs. The second noun, direct repetition, full reversal, fixed outer positions with reversed interior and last word were all specified before reading the continuation.

- **Exact prediction missed.** [Do two manuscripts bring the seven letter terms into the order of the seven weekdays?](weekday/letters-results.md) The last two terms are still reversed. Positional equivalence of BB00175 paragraphs 12 and 14 in INBA 67 and 91.

- **Exact prediction missed.** [Do two sets of sixteen praises imply a complete nineteen in the next recitations?](products/earlier.md) The proposed substitution fails. BB00003 paragraphs 3362–72 and the frozen nineteen terms.

- **Exact prediction missed.** [Is a missing realm supplied nearby or in the prayer quoted immediately before it?](products/earlier.md) Neither location supplies it. BH00004 paragraphs 721–22 and BB00060 paragraph 20.

- **No reliable support.** [Do the Báb’s epithet initials and actual words transfer to the four Temple letters?](order/README.md) Two initials and one exact epithet matched. The four letters occur at positions 1, 3, 1 and 3 within the four Temple words. Only the first is an exact match to BB00504. Targeted comparison with a familiar work. Neither the four initial positions nor the full list of labels worked as predicted.

- **No reliable support.** [Does the subject help predict exact Arabic glosses of letters?](semantics/README.md) 3 of 34 with a subject clue and 8 without. The Báb’s three household names were correct in order. One long prayer accounts for six comparison hits. Only one fresh Bahá’u’lláh reading qualified. Five selected readings with dependent words. Equal weight per reading gives 20.0% versus 18.0%. The top-three counts were 5/34 versus 14/34.

- **No reliable support.** [With more word-form information, does the subject improve two new letter sequences?](semantics/README.md) Both forecasters recovered 2/9 words. The same two words were correct in a prayer and the two words assigned to Rá’ were reversed. Three further guesses occurred later in BB00344, outside the required slots. Two additional Báb sequences after inspecting the first results. 4/9 within three choices on both sides. In BB00247 both frequency rules got 2/6.

- **No reliable support.** [Does giving more weight to related theological subjects improve reconstruction of word order?](imagery/README.md) 75 of 207 versus 74 without weighting, then 206 of 299 versus 212. Given the correct words scrambled, the theological model gained two exact orders and lost eight in the follow-up. Within-author clue displacement, 9,999 permutations. First p = .6693. Follow-up p = .9183.

- **No reliable support.** [Does knowing the address improve prediction of the complete later word?](parallel-composition/README.md) 15 correct against 12 for the formula alone. The two methods had shared coverage on 65 reserved examples. Paired p = .345. On disagreements the address won 14 and lost 11.

- **No reliable support.** [Does the same address echo reach backward into the preceding invocation?](parallel-composition/README.md) None of four comparisons passed. In 792 reserved records there were 22 ending matches against 14.50 expected. Ending p = .02895 against .0025 required. Exact match, initial pair and abjad equality also missed their thresholds.

- **No reliable support.** [Does a short opening predict spelled names of the sparrow’s five letters?](third-letter/README.md) One of two predictions correct. NLI and Princeton both use single-letter labels. Single letters everywhere give two of two. The two INBA copies supplied the proposed contrast.

- **No reliable support.** [Does the explanation transfer to a new document with one of four forms?](two-counts/nine.md) No additional explicit explanation. Of fourteen candidate pair analyses with changed stems, three were exposed, ten had false numeral matches and one concerned a period. Descriptive concordance. The equal-value controls include a genuine year near unrelated words.

- **No reliable support.** [Does the Báb’s identification of a name through a verb predict a further three names?](bell/names.md) The extension occurs only in the prayer that suggested it. A first-person verb and two terms for eternity do not supply an independent six-name sequence. No test of a preferred order available. All 720 permutations have zero external contexts at 160 letters.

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

- **Inconclusive.** [Does the Báb explicitly say to replace yāʾ with alif?](ya-source/README.md) No verified instruction in the sources searched. A digital transcription of Qayyúmu’l-Asmáʾ chapter 48 reads yāʾ at a critical point. Two different manuscript images have bāʾ. The passage describes earlier knowledge of the Book.

- **Inconclusive.** [Do the same title and number predict a name in the Báb’s correspondence?](constraints/README.md) Three predictions, one qualified editorial corroboration and two unresolved. The family letter has 92. A note identifies Muḥammad but prints 91. We found no independent copy spelling out the predicted word in place.

- **Inconclusive.** [Can the past verb give the exact future verb in each pair?](nineteen/README.md) The mechanical spelling change recovered 13 of 19. It gave six of seven and seven of twelve forms in the two runs.

- **Inconclusive.** [Does the day prayer supply the complete Arabic attribute on the eve?](nineteen/friday.md) 17 of 28 complete forms and 8 of 9 in a related excerpt. The longer comparison missed its 24-word threshold. The shorter met its eight-word threshold.

- **Inconclusive.** [Does another passage explain the nine between وحيد and واحد as an exchange of yāʾ and alif?](one-and-he/names.md) Both names and nine, with two bāʾ readings. Four overlapping windows in BB00016 paragraph 11. The manuscript spelling is unresolved. Substitution alone fails to give the word.

- **Inconclusive.** [Do openings by the Báb use a word from the root of the recipient’s name?](recipient-names/README.md) 26 of 158 texts, score 55.9 against 16.6. Some matches are address lines that name the person. The invocations that remain concern about four people, chiefly ‘Aẓím and ‘Abdu’l-Karím.

- **Inconclusive.** [Do the verses on the coming one that the Báb quotes from Akhláṭí give the name ‘Alí-Muḥammad?](bab-answers/README.md) مح joined to مد gives Muḥammad. The step for ‘Alí gives 121 and not 110. The Báb says in BB00090 ¶18 that هو multiplied by itself shows ‘Alí. Three typed copies and one photograph were compared. “After Rá’ and Ghayn” is 1200.

- **Inconclusive.** [Is the letter Wáw as a meaningful “six” a key of both authors?](two-men/README.md) In 5 of Bahá’u’lláh’s 7 texts that give it a meaning, and in 4 of the Báb’s 28. Both predictions were met as worded, but the wording was too loose. The Báb’s four are hours, stages, names and a six like John’s. The riddle of the alif between two Wáws is in six texts of Bahá’u’lláh’s and in none of the Báb’s.

- **Inconclusive.** [Do the typed triplets of the names-order rule stand in the photographs of INBA 29, or could an editor have regularized them?](names-photographs/README.md) Seven of eight resolved typed hits stand; one is written in the short form. Ten randomly drawn first-mode openings with the exact typed triplet

- **Inconclusive.** [Do new blind readers repeat the earlier collation of four exceptions in INBA 29?](names-photographs/README.md) Agree at two, disagree at two, so the protocol’s stop rule applied. Manuscript pp. 132, 170, 383 and 535 of INBA 29

- **Could not test.** [Can the prayer’s specific threefold letter change be tried in other Additional Tablets?](sequence-echo/README.md) No eligible comparison outside the prayer. The prayer supplied 22 consecutive groups of three four-letter names under the repeated address rule. None of the other 874 entries supplied one such group.

- **Could not test.** [Does the Book of Names word order recur in Bahá’u’lláh’s Additional Tablets?](names-transfer/README.md) Zero exact triples in 875 entries. The scanner found 60 occurrences across 49 roots in INBA 29 when each triple had to fit on one transcription line. It found none in 914,029 words in the target collection.

- **Could not test.** [Can the three yāʾ changes be tested beyond the Long Healing Prayer in the expanded BH corpus?](partial-inventory/comparisons.md) No eligible starting triple outside BH00870. Five other records supplied 14 four-letter triplets. Each failed the starting-letter condition in at least one name.

- **Could not test.** [Do the letters of a four-letter name take fire, air, water and earth in order in passages outside the recipe that gave the rule?](letter-recipes/README.md) No passage met the conditions fixed in advance. Of 155 passages none names a four-letter word and gives elements to two of its letters in the same paragraph. The word is named elsewhere, or has two or three letters.

- **Could not test.** [Does the place of a letter in the word predict its element better than the older fixed table does?](letter-recipes/README.md) No passage met the same conditions. The words noticed afterwards are listed in a separate row.

- **Could not test.** [When the Báb explains the letters of a word as God, Muḥammad, ‘Alí and others, do the letters follow the order of rank?](letter-rank/README.md) Four usable words where the protocol asked for five. Seven pairs of letters are in the order of rank and one is reversed, in كن.

- **Could not test.** [Do the letters follow the order of rank when Bahá’u’lláh explains them?](letter-rank/README.md) One usable word where the protocol asked for five. The word is الم in BH00020, the commentary that raised the question. Two pairs are in order and one is reversed.

- **Could not test.** [Does the rule of initial letters hold for the Báb’s place letters?](place-letters/README.md) Six of 28 texts have an independent answer, too few for a test. Read in context, Ṣád is Iṣfahán in three texts and Fá’ is Shíráz or Fárs in three.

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

- **Observed.** [How far does each of four orders of attributes run without interruption?](paired-invocations/README.md) Nineteen positions in the Báb and four in Bahá’u’lláh. After removing four sources, BB00011 and BB00096 still have complete calendar runs. The seven-position cutoff missed shorter quotations.

- **Observed.** [Do the days after the three letters of ʿAlí carry the four letters of Muḥammad?](weekday/days.md) All four letters in place. Princeton 30 shows the four letters in sequence. A one-day shift recovers five of the six additional stage terms. One term differs.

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

- **Exact prediction missed.** [Does Bahá’u’lláh reuse any of the 55 Qur’ánic phrases that the commentary on Joseph changes by one word?](changed-word-reading/README.md) None of 55 in 11,661 texts. For the 55 qualifying one-word changes in the typed transcription of INBA 3, no changed five-word phrase occurs in the 11,661 eligible original-language texts of Bahá’u’lláh in the Partial Inventory collection at commit c6ce6b9.

- **Exact prediction missed.** [Is every wording found only in the quotation absent from the two photographed copies?](quotation-copies/README.md) One of four is present in both. Four places in chapters 29 and 57 where the quotation differs from both typed texts, read in Princeton 41 images 48 and 98 and Bayanic images 47, 101 and 102.

- **Exact prediction missed.** [Does Princeton 41 differ from the quotations at no more than half as many places as INBA 3?](quotation-copies/README.md) Eleven places against fourteen. Eleven quoted stretches of chapters 4, 24, 28, 29, 30, 54, 57, 58 and 93 in Princeton 41, as two language-model readers transcribed them, against 18 quoting passages in the Partial Inventory collection at commit c6ce6b9.

- **Exact prediction missed.** [Does the printed Kitáb-i-Badí‘ have «اجبناك», as typed, in the Báb’s promise to ‘Aẓím at ¶224?](badi-print/README.md) No: both readers read «أجبنا», without the kāf. Typeset edition of the Kitáb-i-Badí‘ (BH00004) in the project’s local sources, which names a manuscript in the hand of Zayn al-Muqarrabín as its source; edition pp. 55–56, 86, 135, 154–155 at ¶¶224, 346, 532 and 608 of the pinned Partial Inventory text

- **Exact prediction missed.** [Does the Persian section of each day rhyme least?](five-modes-rhyme/README.md) Miss: mean rank 3.71 of 5, one-sided p = .044, above the corrected limit of .025; the four modes after the verses are close together. BB00005 (Book of Five Modes), pinned Partial Inventory text, ¶¶2–1566: twelve days of five sections, 1,494 paragraphs measured; the afterword, the الاظهر fragment and the register excluded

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

- **Could not test.** [Can the rule be tested on the formulas «مقصود از» and «المقصود من» alone?](two-oceans/README.md) No. 15 places where 20 were needed. Of 134 terms on which two readers agreed, 119 are outside the rule. A second sample was then fixed and pooled.

- **Could not test.** [Stage 1: are letter or number steps more frequent where the quoted words name a letter or number?](short-quotes/README.md) Not decided: none of the 8 marked places is an explained quotation; 3 were needed. Short matches of 5 to 9 words between all of Bahá’u’lláh’s and the Báb’s texts in the pinned Partial Inventory collection, one place for each paragraph of the Báb’s; typed texts; stage 1

- **Could not test.** [Are words of the Báb a third or more of the words that Bahá’u’lláh takes apart by letters?](letter-objects/README.md) Cannot decide: 2 of 14 agreed steps (share .14, one-sided 95% upper bound .39). Six are the Kāf and Nūn of the Qur’an’s “Be”, three the writer’s own words, one Shaykh Aḥmad’s Wáw, one a place name, one disputed. The 546 passages of Bahá’u’lláh in the pinned Partial Inventory collection in which the letter-meanings frame finds a named letter (389 texts); typed texts; a random 100 passages read, 14 letter steps agreed by both readers

- **Could not test.** [Do Bahá’u’lláh’s Persian texts that open as prayers end their paragraphs in ك, ي, or less in د, than his Persian tablets?](persian-modes-rhyme/README.md) Not testable: only 2 of 11 Persian prayers have three or more paragraphs. ك 0 of 2 against 14 of 290 tablets, p = 1; ي 0 of 2 against 27 of 290, p = 1; د in tablets 150 of 290 against 1 of 2, p = .73. Persian texts of Bahá’u’lláh in the pinned Partial Inventory collection, extracts and duplicates left out: 856 texts, 11 prayers, 86 praise texts and 759 tablets by their openings; 292 with three or more retained paragraphs, 2 of them prayers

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

## Initials and personal identifications

**When to revisit.** Fix which part of a name must be recovered, score overpredictions and abstentions, and use a fresh case with an independent identification.

- **Exact prediction missed.** [Can blind readers name the figure that the register gives for days 3 to 9 from the passages on “that Letter”?](day-letters/README.md) No: 1 of 12 control readings named the register’s figure; the protocol required 9. Book of Five Modes, BB00005, typed text in the pinned Partial Inventory collection; every paragraph with a word containing «حرف» and the paragraph after it, up to 16 per day, for days 3, 4, 5, 6, 7, 9, 11, 12 and 14

- **No reliable support.** [Does the attributed tablet that greets the most of the same people have the same Recipient?](recipient-clues/README.md) 14 of 172 held-out tablets (8.1%), against 1.3% by chance. Real but too weak to use. With four or more shared names none of 54 has the same Recipient. No column was added to the predictions. p = .0001, but below the one in four fixed in advance. 10,000 deals of the nearest tablets’ Recipients among the targets. Development half 16 of 173 (9.2%).

- **No reliable support.** [Does the Báb’s key “Joseph means Ḥusayn” explain Bahá’u’lláh’s use of the name better than the story of the prophet does?](joseph-name/README.md) Better at 1 of 68 places and worse at 28. Both readers see a part of the story beside the name at 65 of the 68. A place could favour the key only without one, so the test mainly shows that he hardly ever uses the name without the story. No, p = 1. One-sided sign-flip test, 99,999 draws. Figures by both readers, without BH00367 ¶14, which suggested the question.

- **No reliable support.** [Does Bahá’u’lláh say anywhere besides BH00367 that Joseph means Ḥusayn, or explain one name by the other?](joseph-name/README.md) In no text, where at least three were predicted. Two passages come near. In BH00032 ¶15 he is “this Joseph” and “this Ḥusayn” in one prayer, and in BH00358 ¶¶9–10 the dying Ḥusayn speaks of Joseph’s shirt. The protocol did not say how to count these. Prediction missed. No p-value. All 69 figures were read by the investigator, and every Ḥusayn within 300 words of them. Counted as widely as possible, the threshold would be reached.

- **Inconclusive.** [Can the Báb’s letter clues identify a person before opening the notes?](blind/README.md) One historical identification, two overpredictions. “First to believe” identified Mullá Ḥusayn once. Twice it assigned his name to a hypothetical believer or rank. No fresh personal Thá’ signature was detected.

- **Inconclusive.** [Who was asked to recite a prayer in the tablet to Ibn-i-Dakhíl?](blind/README.md) Ḥaydar-‘Alí identified by given name only. The manuscript confirms the name and prayer on p. 173. On p. 183 it distinguishes two men named Ḥaydar-‘Alí. Which man was asked to recite the prayer remains open.

- **Inconclusive.** [Can the Báb’s use of an initial identify the Temple?](bab-clue/README.md) Two of four initials match. In the Arabic Súriy-i-Haykal, Bahá’u’lláh addresses four letters and names their attributes. The letters of Haykal occur at positions 1, 3, 1 and 3 in the four words.

- **Inconclusive.** [Do the scribal headings in the manuscripts name the person predicted for a silent tablet?](recipient-clues/README.md) 3 of 22 headings name someone: 1 hit, 2 misses. Ḥasan agrees. A visitation prayer for three people and a copy sent to Muḥammad-Javád disagree with «هادی» and «جمال», which are not a person. BH10417 reads «سمیع» where «اسمعیل» was predicted, not settled. At 12 controls 6 of 6 named headings agree with the catalogue.

- **Inconclusive.** [Who is “that Letter” on days 11, 12 and 14, if the order of the Fourteen goes on (Músá, ‘Alí al-Riḍá, ‘Alí al-Hádí)?](day-letters/README.md) Unresolved on all three days: day 11 Ḥusayn by both readers, day 12 cannot tell by both, day 14 cannot tell and ‘Alí. Book of Five Modes, BB00005, typed text in the pinned Partial Inventory collection; every paragraph with a word containing «حرف» and the paragraph after it, up to 16 per day, for days 3, 4, 5, 6, 7, 9, 11, 12 and 14

- **Could not test.** [Is the name Joseph tied to the Manifestation more than the names Moses, Abraham, Noah and Jesus are?](joseph-name/README.md) 8 comparison figures, where the protocol asked for 10. 24 of the 40 places drawn for Noah have the word for wailing, or no name, and 38 of the 40 for Abraham are people of that name.

- **Observed.** [Does “before” reveal a compound given name?](blind/README.md) Name order matched ten times. Three distinct names matched the authorized English. In two separate tablets, ‘Alí before Akbar referred to two different people.

- **Observed.** [Which two letters are spoken in Persian Hidden Word 77?](hidden-word-clues.md) Known name identified. The account releases two letters of a name before a voice calls a halt. ‘Abdu’l‑Bahá identifies them as B and H of Bahá.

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

## Author-stated numbers, names and units

**When to revisit.** Identify the passage that supplies the numerical target or counting operation. Verify its wording, unit and spelling in the cited edition before extending the claim.

- **Exact prediction missed.** [Is the reference an eleven-word span from death through resurrection?](one-and-he/stages.md) No exact eleven. Definite Arabic forms in the same inventory record up to 60 positions apart, excluding the prompt.

- **Exact prediction missed.** [Are the eleven days followed by ordered words for days five, six and nine?](one-and-he/recitations.md) No consecutive days two through eleven. BH01228 paragraphs 6–11 following the first day, with explicit ordinals required.

- **Exact prediction missed.** [Do the recitations plus fourteen predict the written form of Q 55.78?](friday-counts/arithmetic.md) The proposed sum fails the witness check. 832 plus 202 plus 1,002 plus 14 against Q 55.78 as printed in INBA 98 p. 176 and in the pinned Qurʾān.

- **Exact prediction missed.** [Does the personal pronoun rule select the actual verses in the prayer for Niʿma?](friday-counts/README.md) All three proposed omissions occur. BB00041 ¶¶25–42, read against the literal Qurʾānic sequence and the three alternative lists.

- **Exact prediction missed.** [Does a run from al-qidam to al-mustaqdim give the value of the opening name?](bell/counts.md) Neither count fits the written series. Nearest start within 300 words in all BB and BH originals under the singular word filter. No ruling on devotional practice.

- **Exact prediction missed.** [Does the general visitation prescribe nineteen repetitions at each of the five gates?](products/five.md) Nineteen across the five. BB00207 paragraph 7, checked against MKI 4494 leaf 56.

- **Exact prediction missed.** [Do the manuscript’s verse marks give each chapter of the commentary on Joseph its stated forty-two verses?](forty-two-verses/README.md) Two of six sampled chapters. Divider marks in chapters 12, 29, 30, 32, 67 and 70 of INBA 3, as two language-model readers recorded them, counting the invocation, the verse of Joseph and the detached letters as units.

- **No reliable support.** [Does the four-four-four-four-three division independently predict the five invocations elsewhere?](products/five.md) No second qualifying sequence. The five pairs recur without these counts. The recognized repetition sequence returns the starting example only. Spelled-number screen. One matching run, no other rotations. Fourteen BB records contain the five exact pairs within 420 letters.

- **No reliable support.** [Do figures in the Báb’s running text give the number of the words beside them?](counted-words/README.md) 2 of 66 places, where chance gives 0.6. The rule counted the article. Read one by one, several figures fit a word without it or farther away. No, p = .10, adjusted .21. Figures dealt again 9,999 times among places of the same author with the same number of digits. One-sided, with Holm’s correction over three tests.

- **No reliable support.** [Do figures in Bahá’u’lláh’s running text give the number of the words beside them?](counted-words/README.md) 4 of 425 places, where chance gives 1.5. All four are accidents when read. Most of his figures are dates or stand in place of a name. No, p = .050, adjusted .15. Figures dealt again 9,999 times among places of the same author with the same number of digits. One-sided, with Holm’s correction over three tests.

- **No reliable support.** [Would changing the dots of one letter bring typed words into agreement with the figure beside them?](counted-words/README.md) 2 of 485 places, where chance gives 4.5. A figure in running text is no general check on typed words. No, p = .95. Figures dealt again 9,999 times among places of the same author with the same number of digits. One-sided, with Holm’s correction over three tests.

- **Inconclusive.** [Four references to 202 in Persian passages](audit/audit.md) One of four fits. Only one cited passage says 202 years. The other three refer to 202 thousand years, a weight or a repetition count.

- **Inconclusive.** [Does the direction to judge by seven fix a reading after multiplication?](fourteen/README.md) The operation and output remain ambiguous. A single subtraction, repeated removal of sevens and prior addition give different results. Historical examples assign remainders different functions.

- **Inconclusive.** [Do two reduced counts predict the other written totals?](two-counts/README.md) 304 succeeds and 454 misses. The two commentary passages instead give 304 and 328. The explicit three differences in BH00060 require full values.

- **Inconclusive.** [Do the terminal verse beginnings independently select the wall?](friday-counts/arithmetic.md) The last two first words sum to 268. This is the sole match to a tested word value in 35 adjacent pairs. Relaxing adjacency gives seven pairs for 268.

- **Inconclusive.** [Does a manuscript have “the number of Ḥá’” where the typed recipe for الرحيم has “the number of water”?](letter-recipes/README.md) Two related copies have الحآء. The older copy is blotted there and the readers rank ه first. The prediction was written down before any photograph of the page was looked for. A line about water was also expected in the third section and is not there.

- **Inconclusive.** [What is hidden in the Báb’s number of eight Váḥids of mirrors for Quddús?](hidden-claims/README.md) Bahá’u’lláh says that knowledge is hidden there and does not say what. BH00006 ¶209 quotes BB00020 ¶14. The context uses the 152 mirrors to show that “mirror” is no unique title. That 152 is also a later way of writing Bahá was noticed afterwards and is not evidence. Of the numbers 1 to 19, eight and nine would both fit the name.

- **Inconclusive.** [Whose death is asked about in BB00506 ¶11, and what date does the number 698 give?](letter-instructions/README.md) Probably Ḥájí Mírzá Áqásí. Counted in days, the question falls about 3 September 1847. The separated letters ا ق اس ی spell اقاسی. He is reported to have died on 1 August 1849. Any number up to about 1,900 would give a possible date, so this is a prediction and no confirmation.

- **Inconclusive.** [Does the source of BB00436 ¶3 have 360, the number of رفيع, where the typed text has 1360?](counted-words/README.md) Neither of two copies has the 1. Whether the figure is 360 is open. Six blind model readers saw no 1. Princeton 3, f. 141v, has 36, with the same sign as the 6 in its date 1263. In the Qismatí facsimile the figure stands over the word, and its last dot may be a zero or the dot of ف.

- **Could not test.** [Does the continuation of the prayer on alif give a point total of 17?](fourteen/README.md) No explicit point total to score. The passage names fourteen stages and 31 alifs. Counting implied dots cannot verify a prediction of an explicit number.

- **Could not test.** [Do amounts of the elements in Bahá’u’lláh’s texts equal the letter values of a divine name?](letter-recipes/README.md) None of 69 passages gives amounts for a mixture. In BH00212 ¶23 each element has two parts, such as heat and dryness. These are qualities.

- **Could not test.** [Where a number near «عدد» equals a nearby word with «ال» in one form only, does it fit the form without the article more often than chance?](article-rule/README.md) Not testable. 4 votes for the Báb in new places, all without the article, and none for Bahá’u’lláh; 5 were needed. All original texts of both authors in the pinned Partial Inventory collection; paragraphs linked by earlier studies and the known tables left out of the main sample; typed texts; «الله» apart

- **Could not test.** [With «حساب» and «اسم» added as anchors, do numbers that both readers call stated fit words without the article more often than half the time?](article-rule/README.md) Not testable. 2 stated numbers in new places, both without the article: الوجه 14 and البهاء 9; 5 were needed. All original texts of both authors in the pinned Partial Inventory collection; paragraphs linked by earlier studies and the known tables left out of the main sample; typed texts; «الله» apart

- **Could not test.** [Where a text states the number of a word with a doubled consonant, does the number count the doubled letter once, as written?](doubled-letters/README.md) Not testable. 3 stated numbers in new places, all Bahá’u’lláh’s and all counted once (بهّاج 11, حبّ 10, وهّاب 14); none for the Báb; 5 were needed for each author. All original texts of both authors in the pinned Partial Inventory collection; typed texts; paragraphs linked by earlier studies kept apart; «الله» and «لله» apart

- **Could not test.** [With «عدّة» added as an anchor and doubled words taken from a lexicon of the whole collection, do stated numbers in new places count the doubled letter once?](doubled-letters/README.md) Not testable. No new stated number in new places; the two new stated votes are in places seen before (متكبّر 662, وهّاب 14), both counted once. All original texts of both authors in the pinned Partial Inventory collection; typed texts; paragraphs linked by earlier studies kept apart; «الله» and «لله» apart; lexicon of 4,918 stems typed with a shadda in at least half their occurrences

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

## Abjad tables as model weights

**When to revisit.** Specify how the source fixes the matrix, candidate answers and scoring rule. Predict unseen answers and compare with word matching and constant rankings.

- **Exact prediction missed.** [Does deducting eleven in the last cell improve the eleven-line reconstruction?](friday-counts/reproduce.md) The final written expression already contains the eleven. Recorded 209 cells in fourteen/table.json with and without deduction in figure 19 at line 11.

- **No reliable support.** [Do two source-derived matrices rank the right published answer to a natural-language question?](abjad-weights/README.md) Each ranked the correct answer first once in 103 questions. The Báb’s table returned answer 56 first for every question. A matrix made from the Long Healing Prayer also scored one. Ordinary word matching gave 46 unique correct first choices. Neither passed the registered randomization controls. Median correct-answer ranks were 52 and 48. Mean reciprocal ranks were .0504 and .0590 versus .5733 for word matching.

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

- **Inconclusive.** [Do written numeral shapes identify the four signs counted as eight?](one-and-he/names.md) Only the initial commentary met the doubling test. The image supports the sum. The extra pronoun and second word boundary lack confirmation.

- **Inconclusive.** [Which letters are missing beside air, water and earth in BB00029 ¶69?](letter-recipes/README.md) ق, ر and ش, by the order of the alphabet. The passage goes down the abjad order. ف stands just before and ت just after, and ص is given to fire.

- **Inconclusive.** [Does another copy of BB00029 ¶69 have ق, ر and ش for air, water and earth, as restored?](alphabet-ladder/README.md) Partial: the typed INBA 67 has «للنار القاف و للهوآء الرآء و للماء الشين وللتراب التاء», the three letters in order but one rank higher; INBA 53 and 86 have the same gap as the Partial Inventory text. BB00029 ¶¶69–70 and the whole commentary in four typed texts: the pinned Partial Inventory text and the typed Afnan transcriptions of INBA 53 (pp. 125–156), 67 (pp. 52–85) and 86 (pp. 154–193)

- **Reported only.** [Do letter dots, alternate alphabets or date-like sums reveal a pattern?](handoff-review.md) No corrected positives reported. The handoff reports 0/48 modular comparisons and 0/35 distinct-phrase comparisons clearing its screen.

- **Reported only.** [Letter values of approximate Arabic roots](handoff-review.md) No modular excess reported. A simple stemmer was used to estimate roots. Some large word-pair counts occurred in repeated prayers.

- **Reported only.** [A change of cipher near a word meaning “number” or “letter”](handoff-review.md) Initial signal weakened. The handoff reports 0/25 comparisons passed once cue windows were separated and compared with shifted positions.

- **Reported only.** [Doubled letters and the last two letters of a passage](handoff-review.md) Written endings vary. The contributor reports different ending-letter distributions across the Arabic Bayán, Aqdas and Qur’án and no modular result for doubled letters.

- **Observed.** [Is the 320-word dotless passage distinctive elsewhere?](prayer-witness/dotless.md) No other 320-token window met this restriction. BB00432 has 141 distinct forms across the restricted portion under the stated spelling convention.
