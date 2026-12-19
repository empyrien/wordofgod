# Experiment register

Before starting another test, check its source, outcome, statistical result and prior status below. The [JSON register](../public/wordofgod/test-register.json) contains the same entries. The [method ledger](methods.md) groups comparable attempts and records when to revisit each approach. See the [open questions](frontiers.md) and [reproduction instructions](Reproduce.md) to continue the work.

## Original-language and manuscript tests

### [Can original questions locate the Arabic Aqdas paragraphs linked by the editors?](aqdas-question-links/README.md)

- **20 of 65 eligible holdout questions ranked a linked paragraph first.** Among 190 Arabic paragraphs, 40 of 65 also placed a linked paragraph in the top five. English supplied editorial reference labels only.
- **Statistical significance** · Predefined mean reciprocal rank .437 versus .108 under within-block relabeling, p = .00005. Zero of 19,999 relabelings reached the observed score. Masking marked quotations gave .368 overall, and .073 for the seven affected questions.
- **Previously known?** The editorial links were already published. The project measured recovery from original word fragments. Common subjects, Arabic phrases and direct quotations can supply the match.

### [Can repeated words restore the local order of two Hidden Words?](hidden-words-order/README.md)

- **23 wins, 8 losses and 6 ties in 37 local choices.** Among decided cases, Arabic gave 10 wins in 13 and Persian gave 13 in 18. Each choice kept the outside sayings fixed.
- **Statistical significance** · Exact one-sided p = .00534, below the prespecified .00833 threshold. Shifting the start of the groups of four produced scores of 13–12, 16–11 and 14–11. The effect depends on the partition.
- **Previously known?** Local thematic groups were previously discussed. Townshend discussed Arabic 9–13. Momen documents the arrangement history and differences among Persian editions. [Townshend’s introduction](https://bahai-library.com/townshend_introduction_hidden_words)

### [Do equal abjad values restore those same local positions?](hidden-words-order/README.md)

- **8 wins, 8 losses and 21 ties.** The rule linked different words only when they had equal abjad sums and equal lengths, excluding rearrangements of the same letters.
- **Statistical significance** · Exact one-sided p = .598. The rule selected an order for 16 of 37 quartets and picked the printed order in 8 of them.
- **Previously known?** New test in this register. This result concerns the specific numerical rule and study edition.

### [Can Persian exposition identify the same-numbered neighboring Arabic Bayán gate?](bayan-gate-retrieval/README.md)

- **4 of 9 reserved gates retrieved from three candidates each.** The exact-word rule retrieved 8 of 15 development gates. In the reserved ninth unity some matching chapter numbers concern different subjects.
- **Statistical significance** · Exact local permutation p = .333. 72 of 216 relabelings retrieved at least four reserved gates. Masking exact four-word runs did not affect that outcome.
- **Previously known?** The separate Bayáns and their numbering are established. The held-out test measures matching by shared spellings after removing rubrics and chapter numbers.

### [What is the reader asked to ponder in the Fire Tablet?](fire-tablet/README.md)

- **Two verbal pairings recur in the same order in the longer Arabic text.** The Mihdí preface pairs pondering with suffering and then with reading. The two pairings return at the Pen’s pause and in the closing sentence. Three handwritten copies begin later and preserve the final pair.
- **Statistical significance** · Descriptive close reading. Four uses of the verb in 55 paragraphs. Among the 36 opening laments, the 28th alone lacks the repeated “where?” question. The test was exploratory.
- **Previously known?** Partly known. Farid Radmehr identifies three invitations to ponder. The fuller opening adds a fourth and reveals the alternating pairings. Historical priority for this specific comparison remains open. [Radmehr, p. 186](https://irfancolloquia.org/pdf/safini9_radmehr_fire.pdf#page=13)

### [Can the Báb’s letter table answer a query about the number beside a written name?](abjad-weights/README.md)

- **165 of 209 numerical entries recovered.** The name’s written-letter sum selected its unique correct column 164 times when the row was supplied. A second column tied in one case.
- **Statistical significance** · Reconstruction of a source-defined arithmetic relationship. In 999 permutations of the letter values the largest match count was four. The ten nonzero column rotations recovered at most one entry.
- **Previously known?** Abjad meaning documented in the tablet. The agreement rate is specific to this transcription. A second typed edition reproduces the 19 final-column numbers.

### [Do two source-derived matrices rank the right published answer to a natural-language question?](abjad-weights/README.md)

- **Each ranked the correct answer first once in 103 questions.** The Báb’s table returned answer 56 first for every question. A matrix made from the Long Healing Prayer also scored one. Ordinary word matching gave 46 unique correct first choices.
- **Statistical significance** · Neither passed the registered randomization controls. Median correct-answer ranks were 52 and 48. Mean reciprocal ranks were .0504 and .0590 versus .5733 for word matching.
- **Previously known?** Modern query interface proposed here. Matrix order and values come from the sources. The word bins, retrieval rule and test questions were chosen for this experiment.

### [Can four unknown words and their order be recovered from scrambled abjad values?](word-bags/README.md)

- **15 of 19 passages recovered blind from the complete volume.** With the source pages withheld the decoder recovered two. An independently scored scenario supplied the true first word and resolved all 19 in the complete volume.
- **Statistical significance** · Blinded retrieval benchmark, exact scoring. The complete volume and the withheld version gave no matches for 19 decoys. In the separate 875-entry compilation two real queries resolved unaided and one decoy was ambiguous.
- **Previously known?** Benchmark introduced here. The study constructed the numerical inputs; the answers and predictions were committed separately.

### [If words can be drawn from anywhere in the text, how much does knowing the first one help?](word-bags/README.md)

- **Thousands of possible sequences remain.** Across 19 four-value bags, the median count in INBA 49 fell from 200,640 ordered sequences to 4,704 with the correct first word.
- **Statistical significance** · Exact combinatorial count for a fixed vocabulary. The same medians in Additional Tablets were 40,656,000 and 271,440. Only orthographic and numerical constraints were applied.
- **Previously known?** Exploratory analysis of the benchmark. These counts include ungrammatical combinations and permit repeated words.

### [Do the four words of the Báb’s invocation point to the linked verse in Bahá’u’lláh’s commentary on letters?](book-pointers/README.md)

- **Zero of four positional predictions.** Absolute addresses from the invocation missed in the printed text and in a manuscript. A separate search supplied the known verse’s four word values and identified its opening at 51 places in 32 Additional Tablets entries.
- **Statistical significance** · Registered literal predictions and a known-text control. All 51 matches read the same Qur’anic opening. The four-number signature occurred zero times in the commentary.
- **Previously known?** Verse and invocation identified in the Bayán. The Báb gives the textual relationship. This project proposed the numerical operations.

### [Do five names associated with the Promised One in the Persian Bayán recur in order in the Long Healing Prayer?](five-attributes/README.md)

- **All five occur in a cyclic rotation.** The Long Healing Prayer places Sultan, ‘Álim, Qádir, ‘Ádil and Fáḍil in that order. Earlier prayers already give the first three in order and the final two as an adjacent pair.
- **Statistical significance** · Retrospective, with historical controls. Each exact name occurs once in the prayer. The passage, prayer and allowance for rotation were selected after observation.
- **Previously known?** Parts of the order attested in earlier prayer traditions. The historical controls limit the case for a specific transfer from the Báb.

### [Do the Báb’s five attributes supply five numerical word pointers?](attribute-pointers/README.md)

- **Zero matching five-word windows.** No consecutive five words in the three corpora have the proposed set of values in any order. The new INBA 61 prayer volume lacks two of the named words under the registered spelling rule.
- **Statistical significance** · Registered transfer test. 935,508 eligible five-word windows. The separate five-name ordering check in INBA 61 had no eligible page or pair of pages.
- **Previously known?** Proposed use of a source list. The five epithets are explicitly tied to Him Whom God shall make manifest in Persian Bayán III.8.

### [Can the Báb’s number instructions recover a name and a recitation count?](value-pointers/README.md)

- **Mustagháth and 700 recovered.** Persian Bayán VII.10 gives the arithmetic for Mustagháth, and VIII.14 gives 700 through the named letter dhál.
- **Statistical significance** · Masked checks of explicit prescriptions. One of 65 attested name spellings satisfies the Mustagháth condition. The letter value matches all four expressions of one prescription.
- **Previously known?** Prescriptions in the source. The study tests what the number and grammatical context jointly select in the same witness.

### [Does a shared opening address predict the first word that follows?](opening-pointers/README.md)

- **One of five predicted words matched.** The Báb’s most frequent next words supplied predictions for two addresses in Bahá’u’lláh’s Additional Tablets. The only match was a common particle.
- **Statistical significance** · Sparse comparison. Five of 20 eligible pairs had predictions. Two exact assignments give p = .50. The target-only baseline had no scoreable pairs.
- **Previously known?** Reading rule proposed here. The rule was fixed before extraction from two previously used editions.

### [Does the Báb’s model reply recur in the Kitáb-i-Badíʿ?](bayan-reply/README.md)

- **Opening word and distinctive phrases missed.** The target opens with ‘your letter’. One passage explicitly attributes the model’s Qur’ánic opening formula to successive Manifestations.
- **Statistical significance** · Advance exact-word prediction. Zero of three distinctive phrases in 87,712 normalized tokens. Print spot checks verified the opening and the related formula passages.
- **Previously known?** Model reply and Qur’ánic formula in the sources. The protocol was public before the target was opened. One occurrence explicitly quotes Persian Bayán II.16.

### [Can the Arabic Bayán distinguish two Persian verses with the same boundaries?](bayan-boundaries/README.md)

- **The shorter candidate matches.** Two Persian quotations satisfy the opening and closing cues. The corresponding Arabic gate preserves the shorter quotation.
- **Statistical significance** · Retrospective textual comparison. 33 of 35 words agree in order, or 35 of 35 with the ‘gives life’ spelling harmonized. The longer candidate agrees on 25 words in order.
- **Previously known?** Boundary cues and recitation in the sources. Both candidates and the corresponding Arabic passage are located in the editions and checked against manuscript images.

### [Does the Báb use the same forms of Majesty, Beauty and Bounty as the Long Healing Prayer?](healing-key/README.md)

- **All six names attested in one manuscript opening.** INBA 29 pp. 407–408 gives the three families with a third form between each pair. For Bounty, the prayer also uses the third form, giving the reverse of the Báb’s sequence in invocations 18, 19 and 33.
- **Statistical significance** · Manuscript comparison, retrospective. Only one of the three middle forms occurs in the 114 eligible invocation name slots. No probability of coincidence was estimated.
- **Previously known?** Name families known · priority of this comparison open. The Dawn Supplication, the Báb’s use of its divine attributes, and the prayer’s rhymes have been studied. We found no earlier study making this precise cross-text comparison.

### [Does the Báb explicitly say to replace yāʾ with alif?](ya-source/README.md)

- **No verified instruction in the sources searched.** A digital transcription of Qayyúmu’l-Asmáʾ chapter 48 reads yāʾ at a critical point. Two different manuscript images have bāʾ. The passage describes earlier knowledge of the Book.
- **Statistical significance** · Source collation. 13 overlapping text inputs, 974,933 token instances. A second search including bare yā returned nine close pairs. None contained the proposed instruction.
- **Previously known?** Bāʾ reading independently attested. Both manuscripts and a Persian paraphrase preserve bāʾ. The Báb’s separate letter-table instructions use alif and yāʾ at their abjad positions.

### [Do the Báb’s middle name forms predict words in two fresh Bahá’u’lláh passages?](healing-key/README.md)

- **Both predictions missed.** The Surah of the Sacrifice contains none of the three predicted words in either edition checked. A fresh prayer supplies al-Jamīl as the cue. Neither its predicted middle form nor its other endpoint occurs within the next 19 words.
- **Statistical significance** · Two advance lexical predictions. 0 of 2 primary predictions. No p-value assigned. Both word orders in the manuscript/transcription discrepancy give the same result.
- **Previously known?** Reading rule proposed here. Predictions and passage-selection rules were public on GitHub before the text of either target was opened.

### [Do two invocations in Bahá’u’lláh’s Long Healing Prayer change one letter across all three names?](sequence-echo/README.md)

- **One exact stanza pair.** In invocations 18 and 33, all three four-letter names keep their positions while their third letter changes from yāʾ to alif. The same pair occurs in parallel texts of the prayer.
- **Statistical significance** · Descriptive, discovered during exploration. One pair among 703 pairs of complete three-part invocations in the official text. The search allowed any common one-letter change at the same distance from the end. One in 703 is a count, not a p-value.
- **Previously known?** Rhyme and root repetition known · exact pair not previously located. Pschaida discusses recurring roots. Two of the names occur together in an earlier Shíʿí prayer. We found no earlier study specifying all three aligned changes.

### [Can the prayer’s specific threefold letter change be tried in other Additional Tablets?](sequence-echo/README.md)

- **No eligible comparison outside the prayer.** The prayer supplied 22 consecutive groups of three four-letter names under the repeated address rule. None of the other 874 entries supplied one such group.
- **Statistical significance** · Insufficient comparison material. The fixed yāʾ-to-alif rule recovered the source pair. Its use in another work remains untested under these exact entry conditions.
- **Previously known?** Follow-up specified here. The target was the other entries in the same pinned original-language collection.

### [Does the Báb’s calendar predict the order of divine names in the Long Healing Prayer?](sequence-echo/README.md)

- **No excess in calendar order.** Twelve of nineteen selected lexical families occur. Their first appearances agree with the calendar on 23 of 66 pairwise orderings in the Tasbíḥ va Tahlíl text.
- **Statistical significance** · No excess under stanza shuffling. The shuffle mean was 32.29 and the one-sided p was .928. The calendar also showed no reliable advantage over a previously documented Dawn Prayer ordering.
- **Previously known?** Calendar source known · transfer test proposed here. The Báb’s use of an earlier devotional sequence is documented. The same sequence did not predict the order of the names in this prayer by Bahá’u’lláh.

### [Can the opening epithet predict three later Arabic words in the Book of Names?](names-order/README.md)

- **Predicted a missing word.** The predicted middle word شارفا appears on manuscript p. 132 and is missing in the downloadable transcription. On p. 535 the scan supplies missing letters in the predicted middle word ذاهبا.
- **Statistical significance** · Manuscript verification. After the first example, 42 of 51 eligible first-mode openings had all three words in order. None had any of the other five orders. Two of three predictions could be read in a separate copy and both matched.
- **Previously known?** Derived forms documented · specific corrections appear unreported. Dorn’s nineteenth-century extract and Lambden’s later study exhibit the device. We found no prior notice of the two digital discrepancies in the sources consulted.

### [Does the Book of Names word order recur in Bahá’u’lláh’s Additional Tablets?](names-transfer/README.md)

- **Zero exact triples in 875 entries.** The scanner found 60 occurrences across 49 roots in INBA 29 when each triple had to fit on one transcription line. It found none in 914,029 words in the target collection.
- **Statistical significance** · Textual search. No target entry contained all three required written forms for any one root, even out of order. An order comparison therefore has no eligible cases.
- **Previously known?** Transfer hypothesis tested here. The spellings were fixed from the Báb before searching the 875 entries.

### [Do six successive chapters of the Báb’s commentary on Joseph follow a second Qur’ánic sequence?](bab-sequences/README.md)

- **Six increasing references in chapters 62–67.** The source references are Qur’án 5:73 and 6:12, 27, 44, 91 and 148. The readings were located in two manuscript copies.
- **Statistical significance** · Sensitive to how chapter order is shuffled. The discovery-range shuffle gave Holm-adjusted p = .0112. Local shuffles gave .0152 for groups of five and .0744 for groups of three.
- **Previously known?** Device and some parallels known · exact sequence not found in prior sources searched. Lawson describes ordered paraphrases in other chapters. A Persian commentary discusses wording from all six chapters and identifies several Qur’ánic sources.

### [Do successive passages within chapter 107 also follow the order of the Qur’án?](bab-sequences/README.md)

- **Six references to Qur’án 4 in order.** The six references are 4:23, 26, 30, 32, 34 and 36. Each appears in a distinct segment. The wording at 4:34 is less distinctive.
- **Statistical significance** · Yes under the segment-order test. The longest sequence across the search reached six. Nineteen of 9,999 segment shuffles tied or exceeded it, Holm-adjusted p = .004.
- **Previously known?** Legal parallels documented · ordering measured here. Published studies already discuss marriage and inheritance parallels in chapters 106–107.

### [Do the words changed by the Báb in six Qur’ánic paraphrases point to text in Bahá’u’lláh?](changed-words/README.md)

- **All six positions empty.** Nine five-word phrases differed from the source verse by one word. None of those phrases, or their nine corresponding windows in the Qur’án, occurred in the 875 Additional Tablets entries.
- **Statistical significance** · Exact normalized-phrase search. All six source pairs produced candidates. A follow-up search for the established phrase from Qur’án 2:156 returned 30 target paragraphs.
- **Previously known?** Use of these six differences as cross-author pointers tested here. A previous contributor studied changed words in Qur’ánic quotations. This test asks whether Bahá’u’lláh’s text selects the changed words in the Báb’s chapter order.

### [Does the Báb’s calendar organize the couplets of Bahá’u’lláh’s Rashḥ-i-‘Amá?](calendar-poem/README.md)

- **No positional matches.** The official Persian edition has 20 couplets, so a one-to-one alignment with 19 months fails its entry condition. A published 19-couplet transcription matched zero assigned months.
- **Statistical significance** · No. The vocabulary changed at least as much as at the three predicted boundaries in 226 of 816 possible choices. Adjusted p = .554.
- **Previously known?** Calendar and edition differences known · alignment tested here. Lambden discusses the textual variation. The positional and boundary tests were proposed here.

### [Can the Báb’s letter clues identify a person before opening the notes?](blind/README.md)

- **One historical identification, two overpredictions.** “First to believe” identified Mullá Ḥusayn once. Twice it assigned his name to a hypothetical believer or rank. No fresh personal Thá’ signature was detected.
- **Statistical significance** · Descriptive blind test. One of three identity predictions matched. They occurred in two adjacent paragraphs. The criterion for distinguishing people failed.
- **Previously known?** Identities known · predictions recorded here. The program saw the original writing. Its predictions were committed before the published explanations were opened.

### [Does “before” reveal a compound given name?](blind/README.md)

- **Name order matched ten times.** Three distinct names matched the authorized English. In two separate tablets, ‘Alí before Akbar referred to two different people.
- **Statistical significance** · Textual verification. Ten occurrences of three name forms. Some addresses repeat within one tablet.
- **Previously known?** Device attested in the Báb. The Báb writes His own name as ‘Alí before Muḥammad. A reader’s guess about the builder of Yazd failed in the Tablet of the World.

### [Who was asked to recite a prayer in the tablet to Ibn-i-Dakhíl?](blind/README.md)

- **Ḥaydar-‘Alí identified by given name only.** The manuscript confirms the name and prayer on p. 173. On p. 183 it distinguishes two men named Ḥaydar-‘Alí. Which man was asked to recite the prayer remains open.
- **Statistical significance** · Unverified prediction. The first eligible passage was selected in published date-added order, and the proposed identity was recorded before checking the passage.
- **Previously known?** Prior identification not located. The official text and inventory BH00863 document the tablet. No passage-specific confirmation of the proposed identity was found in the sources reviewed.

### [Which two letters are spoken in Persian Hidden Word 77?](hidden-word-clues.md)

- **Known name identified.** The account releases two letters of a name before a voice calls a halt. ‘Abdu’l‑Bahá identifies them as B and H of Bahá.
- **Statistical significance** · Textual identification. The interpretive Tablets supply the answer. There is no statistical test for this attribution.
- **Previously known?** Yes · published interpretation. The Research Department compilation gives the explanations in extracts 31–34.

### [Does the switch into Arabic mark a quotation?](switches/README.md)

- **Two quotations confirmed in Persian 51.** Both Arabic excerpts match Qur’án 35:15. The nine-word Arabic ending of Persian 77 has no full match in the Qur’án or the Báb’s Qayyúmu’l-Asmáʾ witness.
- **Statistical significance** · Descriptive search. Longest match for 77 was two words in the Báb and three in the Qur’án. All 4,595 segments and 6,236 verses were searched separately.
- **Previously known?** Known quotations · comparison here. Persian 51 provided two positive controls. The whole-clause comparison at the stopping point in 77 was proposed here.

### [Can the Báb’s use of an initial identify the Temple?](bab-clue/README.md)

- **Two of four initials match.** In the Arabic Súriy-i-Haykal, Bahá’u’lláh addresses four letters and names their attributes. The letters of Haykal occur at positions 1, 3, 1 and 3 in the four words.
- **Statistical significance** · Textual check. The Arabic supplies the target. Counting initials after removing the article gives H–Q–K–F for H–Y–K–L.
- **Previously known?** Yes · associations documented. The Báb’s Thá’ signature and the Temple letters have published explanations. The initial-letter prediction was tested here.

### [Can Arabic forms of address select a Persian instruction?](bilingual/README.md)

- **25 words, no connected instruction.** “Son of spirit” and “son of man” occur in both parts. Using the Arabic passage numbers as Persian word positions succeeded for 25 of 40 pointers.
- **Statistical significance** · No. Word order scored below the mean shuffle, p = .8415. The score detected the order in 16 of 20 held-out Persian prose samples.
- **Previously known?** Extraction proposed here. The forms of address occur in the originals. The use of passage numbers as word positions was our choice.

## More tests in the original Writings

### [Do eighteen sayings reflect the words of the first?](mirrors/README.md)

- **Scattered echoes in both languages.** A rule inspired by the Báb’s sun-and-mirrors image recovered 5 words in 54 Arabic positions and 26 in 72 Persian positions. No connected instruction emerged.
- **Statistical significance** · No excess of shared words. Compared with alternative passages of similar vocabulary size, adjusted p = .8480 in Arabic and .7904 in Persian.
- **Previously known?** Metaphor known · application proposed here. The Báb applies the image to the months in Persian Bayán V.3. We applied it to the words of groups of nineteen sayings.

### [Does the Báb’s Qayyúm key unlock the Arabic Hidden Words?](plaintext/README.md)

- **No sentence recovered.** We decoded all 71 final letters using the Báb’s four-letter title word as a repeating key. The result scored below all 39 ordinary Arabic prose samples.
- **Statistical significance** · No after three tests. Raw p = .0436 for the keyed reading. Holm-adjusted p = .1308.
- **Previously known?** Proposed here. Earlier notebook work inspected the plain endings. The title word is documented. The cipher rule is experimental.

### [The Báb’s circle, Cambridge B.6](geometry/circle/README.md)

- **Matched both counts.** 19 sectors, each with one sign group in the third ring.
- **Statistical significance** · Not applicable. A count on a single artifact with a written construction rule.
- **Previously known?** Yes · published prescription. MacEoin published the instructions and facsimile. The divisions were measured here. [Construction instructions](https://bahai-library.com/pdf/m/maceoin_rituals_babism_bahaism_ch-2_larger.pdf#page=50)

### [Does the same key work in the Súriy-i-Haykal?](plaintext/haykal-result.md)

- **Both predictions failed.** The fixed Qayyúm key scored below the comparison key Yúsuf and below all 39 readable Arabic reference passages.
- **Statistical significance** · No. Raw p = .9825 against shuffled endings and .8919 for the advantage over Yúsuf. Both adjusted p-values were 1.000.
- **Previously known?** Follow-up in this study. Both keys, the passage and both comparisons were recorded before extracting these letters. [Fixed protocol](plaintext/haykal-protocol.md)

### [The dowry numbers in the Persian Bayán, VI.7](persian-bayan-vi-7.md)

- **Both values recovered.** Váḥid (واحد) gives 19. For للّه, the two written lāms give a total of 65 with the final hāʾ. Expanding the doubled lām gives 95.
- **Statistical significance** · Not applicable. The Báb supplies both numbers in the Persian passage.
- **Previously known?** Yes · explicit in the Writings. Flagged in the earlier notebook and verified here against the printed page and transcription. [Printed page 201](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=205)

### [The seven allocations in the Aqdas, ¶20](audit/audit.md)

- **Matched all seven.** Arabic letter values recover every part count and share count in the Báb’s initial scale.
- **Statistical significance** · Not applicable. The passage instructs the reader to take the numbers of the letters.
- **Previously known?** Yes · explicit in the Writings. Bahá’u’lláh gives the scale and explains the total of 2,520 in Questions and Answers 5. [Questions and Answers 5](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/9#859838773)

### [19-letter openings in the Book of Names](invocations/results.json)

- **Recurring form.** 240 of 264 openings have 19 written letters. The count is 76 of 89 distinct formulas.
- **Statistical significance** · Intent undetermined. All 240 follow the same 3 + 4 + 6 + 6 template with a repeated epithet.
- **Previously known?** Historical example · total previously reported in the project notebook. The repeated epithet appears in an extract printed in 1864–65. The earlier project notebook reported 240 of 264. We reproduced the tally in INBA 29 and found no earlier publication of that total. [Lambden on the Khanykov–Dorn example](https://hurqalya.ucmerced.edu/node/4171/)

### [Names and sums in 5 × 5, 9 × 9 and 19 × 19 Arabic grids](geometry/grids.json)

- **No excess detected.** 521 opening grids yielded no equal-line square. One Aqdas diagonal spells Bahá.
- **Statistical significance** · No. All 18 adjusted p-values were 1.000 for diagonal equality, border divisibility and name hits.
- **Previously known?** Prior status unverified. This study fixed three names and four paths before scoring the Aqdas and selections from the Báb. [Reading rules tested](geometry/protocol.md)

### [The Báb’s chapter openings divisible by 171](headers-review.md)

- **Arithmetic confirmed in one witness.** Six manuscript occurrences reduce to three distinct letter strings. All begin with alif–lām–mīm.
- **Statistical significance** · No with the prefix held fixed. Exact p = .05213 for 3 of 25 distinct prefix-plus-suffix strings. Modulus chosen during exploration.
- **Previously known?** Yes · earlier notebook. EXP-05 reported this lead. The six readings were checked in the INBA 3 scan.

### [Can the detached-opening abjad rule transfer to the Kitāb al-Rūḥ?](abjad-transfer/eligibility.md)

- **Unscored at eligibility.** The source review verified zero fresh chapters with a comparable detached opening. The scorer received neither an edition file nor an opening transcription packet.
- **Statistical significance** · Unevaluated. No observed hit count, expected count, or p-value.
- **Previously known?** Transfer of an exploratory Qayyúmu’l-Asmáʾ rule. The earlier report documents the arithmetic discovery. The Kitāb al-Rūḥ record documents the prospective eligibility check. [Earlier abjad analysis](headers-review.md)

### [The fifth ring of the Báb’s circle](geometry/circle/README.md)

- **Partial reading.** Three alifs and four lāms fall in the expected places in the 19-letter invocation. Some dots are faint.
- **Statistical significance** · Not applicable. The reader knew the expected formula. An independent blind reading is open.
- **Previously known?** Yes · published prescription. MacEoin gives the formula. The manuscript was checked against it here.

### [The square inside the circle](geometry/circle/README.md)

- **Partly verified.** A 7 × 7 grid is visible. Of five sampled cells, two clearly show the 1114 motif, two are partly obscured and one is unreadable.
- **Statistical significance** · Not applicable. Visual inspection of five of 49 cells.
- **Previously known?** Motif prescribed. The tablet specifies the motif. Grid dimensions and cell legibility were checked here.

### [Five refrain counts on the Star Tablet](geometry/manuscript/README.md)

- **One stroke verified.** 12 terminal words on the near-horizontal stroke. The five published counts total 95.
- **Statistical significance** · Not applicable. One stroke independently counted on the unmarked facsimile.
- **Previously known?** Yes · published transcription. Aqiqi and Lawson give counts of 20, 17, 12, 19 and 27 for British Library Or 6887.

### [Names in six chambers of the Star Tablet](geometry/manuscript/README.md)

- **Matched counts, unequal sums.** 19 designated positions. Mirrored arm pairs have 3 and 3, then 4 and 4 positions. Their name values differ in both pairs.
- **Statistical significance** · Not applicable. Descriptive recount of published markers and arithmetic on two pairs.
- **Previously known?** Map previously published. Aqiqi and Lawson document two pentacles. A prediction for a third is open.

### [Two Arabic names in the commentary on Joseph](bab/README.md)

- **Exact numerical match.** Qayyúm (قيوم) and Yúsuf (يوسف) each sum to 156 when counting written consonants.
- **Statistical significance** · Not applicable. Exact arithmetic. Counting the doubled consonant changes the first sum.
- **Previously known?** Yes · documented allusion. Browne and Lawson discuss the relationship between the title and Joseph.

### [Ḥín in the Báb’s epistle to Muḥammad Sháh](bab/README.md)

- **Exact numerical match.** The written letters حين give 8 + 10 + 50 = 68. The edition links the word to 1268 AH.
- **Statistical significance** · Not applicable. The calculation gives 68. The historical date comes from the annotation.
- **Previously known?** Yes · edition note. The published edition identifies the word and the date.

### [Aqdas paragraph sums divisible by 9 or 19](aqdas/results.json)

- **No excess detected.** 18 of 190 paragraphs were multiples of 9 and 11 were multiples of 19. Shifted boundaries averaged 21.07 and 9.97.
- **Statistical significance** · No. Both Holm-adjusted p-values were .824. The numbered paragraph divisions are editorial.
- **Previously known?** Related test in earlier notebook. This study shifted boundaries while preserving the word order and paragraph lengths.

### [The alternate hamza rule in another work](aqdas/transfer_results.json)

- **Did not replicate.** Omitting standalone hamza gave 17 of 190 multiples of 19 in the Aqdas. The first 101 Súriy-i-Haykal paragraphs gave 7 against 5.37 expected.
- **Statistical significance** · No on follow-up. Exploratory Aqdas p = .024 before adjustment. The fixed follow-up rule gave p = .288.
- **Previously known?** Prior status unverified. This project specified the second work and rule before scoring it. [Follow-up prediction](aqdas/followup.md)

### [Final alif in the commentary on Joseph](bab/README.md)

- **Frequent ending.** 112 of 117 selected Arabic paragraphs end in alif. The mean paragraph rate among all words was 18.1%.
- **Statistical significance** · Descriptive only. Arabic grammar, cadence and the editor’s selection affect endings.
- **Previously known?** Prior status unverified. Measured here in 58 published excerpts.

## Earlier notebook searches in the originals

These entries use the notebook’s saved results. Its underlying corpus files were missing from the attachment, so the full searches could not be rerun from that notebook.

### [Uneven remainders modulo 70 in the Book of Names](audit/audit.md)

- **Sensitive to headings.** The initial signal weakened when trailing section-mode headings were removed. Alternative letter weights also changed it.
- **Statistical significance** · No after removing headings. Initial nominal p < .001 after a broad search. The cleaned test gave p = .0532.
- **Previously known?** Yes · earlier notebook. Audited here using saved outputs and code.

### [Section totals in the Qayyúmu’l-Asmáʾ](audit/audit.md)

- **Did not survive filtering.** After excluding very short segments and those containing بسم, none of 71 moduli passed the original screen.
- **Statistical significance** · No after filtering. Zero passed the notebook’s 10% false-discovery threshold, also after deduplicating.
- **Previously known?** Yes · earlier notebook. The two exclusions were applied together.

### [Equal abjad sums for distinct words in the Book of Names](audit/audit.md)

- **Small exploratory excess.** 2.4% above shuffled words. Anagram pairs were 1.660 times expected and other pairs were 0.987 times expected.
- **Statistical significance** · Only at the 10% screen. Raw p = .0099. Adjusted q = .0594, above .05. Anagrams share a sum by construction.
- **Previously known?** Yes · earlier notebook. Audited here against the notebook’s breakdown of word pairs.

### [Five names at equal letter skips](audit/audit.md)

- **No excess detected.** Three corpora, both directions and steps of 2–100, compared with shuffled whole words.
- **Statistical significance** · No. Smallest adjusted p = .960.
- **Previously known?** Yes · earlier notebook. Audited here using saved outputs and code.

### [Four references to 202 in Persian passages](audit/audit.md)

- **One of four fits.** Only one cited passage says 202 years. The other three refer to 202 thousand years, a weight or a repetition count.
- **Statistical significance** · Not applicable. The test is whether the unit and the context fit the reading.
- **Previously known?** Yes · earlier notebook. Its four proposed matches were checked against their displayed contexts.

## Additional searches from the contributor

The handoff describes 13 experiment families. These entries distinguish source checks from later analyses for which the executed notebook and full inputs were unavailable.

### [Do letter dots, alternate alphabets or date-like sums reveal a pattern?](handoff-review.md)

- **No corrected positives reported.** The handoff reports 0/48 modular comparisons and 0/35 distinct-phrase comparisons clearing its screen.
- **Statistical significance** · No, as reported. Minimum phrase q = .337. The screen used a 10% false-discovery threshold.
- **Previously known?** Contributor report · EXP-08. The later code and output tables were absent from the handoff.

### [Letter values of approximate Arabic roots](handoff-review.md)

- **No modular excess reported.** A simple stemmer was used to estimate roots. Some large word-pair counts occurred in repeated prayers.
- **Statistical significance** · No, as reported. All modular q-values were at least .23.
- **Previously known?** Contributor report · EXP-09. The root assignments and remaining differences await independent verification.

### [A change of cipher near a word meaning “number” or “letter”](handoff-review.md)

- **Initial signal weakened.** The handoff reports 0/25 comparisons passed once cue windows were separated and compared with shifted positions.
- **Statistical significance** · No after the control, as reported. One adjusted q changed from .0033 to .124.
- **Previously known?** Contributor report · EXP-10. These tests count quantities in windows. They do not recover a sequence of words.

### [Changed words in Qur’ánic echoes](quotation-review.md)

- **Four passages located.** Two passages by each author show parallels. In one case a second Qur’ánic source already contains the proposed replacement word.
- **Statistical significance** · No bias reported. The four textual comparisons are descriptive. Aggregate p ≥ .23 comes from the handoff.
- **Previously known?** Yes · four proposed parallels. EXP-11 supplied the examples. The four passages and the alternative parallel were checked here.

### [Doubled letters and the last two letters of a passage](handoff-review.md)

- **Written endings vary.** The contributor reports different ending-letter distributions across the Arabic Bayán, Aqdas and Qur’án and no modular result for doubled letters.
- **Statistical significance** · No for divisibility, as reported. Reported p ≥ .40. Written ending entropy is descriptive.
- **Previously known?** Contributor report · EXP-12. Edition-specific diacritics and different passage units limit comparisons.

## Secondary comparisons with English translations

These checks ask what a translation preserves. Their results do not measure the evidence for a code in an original text.

### [Matching remainders in the Arabic Hidden Words](paired/README.md)

- **No excess detected.** 5 of 71 passages matched modulo 19 using English A = 1 to Z = 26. Shuffled pairs averaged 2.63, with a central 95% range of 0–6.
- **Statistical significance** · No. Holm-adjusted p = .230.
- **Previously known?** Related test in earlier notebook. This project used numbered passages and shuffled pairs within length groups.

### [Mean letter values in the Arabic Hidden Words](paired/README.md)

- **No positive association.** Arabic and English mean values per letter correlated at −.043. Raw sums correlated at .902 and lengths at .948.
- **Statistical significance** · No. Holm-adjusted p = .619 for a positive association.
- **Previously known?** Related test in earlier notebook. The notebook also compared per-letter values. The statistic and sample differ.

### [Matching remainders in the Báb’s commentary on Joseph](bab/README.md)

- **No excess detected.** 3 of 47 represented chapters matched modulo 19, against 2.29 expected. Only the selected material for each chapter was counted.
- **Statistical significance** · No. One-sided shuffle p = .405.
- **Previously known?** Prior status unverified. The earlier notebook had no paired English for the Báb. This study paired the selections.

### [Seven Arabic grid hits at the same English positions](geometry/english_trace.json)

- **0 of 7 retained.** None spelled the corresponding name at the same positions in the translation.
- **Statistical significance** · Descriptive only. The seven traces were selected because they hit in Arabic.
- **Previously known?** Prior status unverified. This study traced the seven Arabic hits cell by cell.

### [The singular salutation in the Arabic Hidden Words](paired/README.md)

- **68 of 68 retained.** All passages beginning yā ibn open with “O Son of” in English. Both openings are absent in the other three.
- **Statistical significance** · Not applicable. Direct check of the 71 aligned numbered passages.
- **Previously known?** Prior status unverified. Counted here using the published editions.

### [Symbolic words compared with ordinary nouns in translation](handoff-review.md)

- **No clear advantage reported.** In the Hidden Words the correlations were .80 for symbolic vocabulary and .83 for ordinary nouns. In the Aqdas they were .55 and .33.
- **Statistical significance** · No, as reported. Reported p = .53 and .11. The correlations share source material.
- **Previously known?** Contributor report · EXP-13. The full comparison has not been independently reproduced.

## Notebook comparisons and manuscript eligibility checks

### [Do the saved passage series show lag-9, lag-19 or spectral periodicity?](handoff-review.md)

- **No tested period cleared the nominal .05 threshold.** The comparison covered three saved passage series in notebook cell 13.
- **Statistical significance** · No nominally significant permutation result. The smallest unadjusted p across the reported lag and spectral comparisons was .0619.
- **Previously known?** Previously recorded in the executed notebook. The contributor crosswalk records this under EXP-03 alongside a separate letter-skip experiment.

### [Does the haykal for the Báb’s uncle specify a calculation and its target?](manuscript-screening.md)

- **The Council could not establish the input, operation and target together.** The screen concerns INBA 58, manuscript p. 155, a copied witness. The proposed calculation was never run.
- **Statistical significance** · Eligibility screen only. No count or statistical test was performed.
- **Previously known?** Council handoff. The library identifies the object. The eligibility decision is reported by the Council.

### [Can whitespace in the Bayanic opening independently establish the verse divisions in chapter I of the Qayyúmu’l-Asmáʾ?](manuscript-screening.md)

- **The Council confirmed one of the three required comparison points.** The Bayanic opening and INBA 3 did not yield enough legible matched controls to classify the spaces. The proposed independent count of 42 remains unresolved.
- **Statistical significance** · Eligibility screen only. One confirmed control against a minimum of three. No verse count or p-value.
- **Previously known?** Council handoff. These are reported screening decisions. The public report identifies the witnesses and the evidence needed to reopen the count.

## Partial Inventory original-language comparisons

### [Does the Báb give instructions involving the first letter of a group of ten?](partial-inventory/README.md)

- **The inventory and manuscript identify an instruction in BB00421.** The normalized phrase راس كل عشرة occurs in BB00421 ¶1. The scan places part of the associated list in the margin. The intended input for a cross-author application remains unspecified.
- **Statistical significance** · Source identification. The three-word search located one original paragraph across 651 standard BB records. The query was chosen after reading the passage.
- **Previously known?** Previously catalogued. Steven Phelps’s Partial Inventory identifies the letter and the science-of-letters question. INBA 67, manuscript p. 203, preserves the instruction. [Partial Inventory entry](https://bahai-library.com/inventory/BB00421/)

### [Does the literal Book of Names triple appear in the expanded BH corpus?](partial-inventory/comparisons.md)

- **Zero consecutive triples in all six orders.** The Book of Names control gave 119 in the predicted order. Only the Kitáb-i-Badíʿ contained all three required spellings for any root anywhere in one record.
- **Statistical significance** · Literal transfer with a positive control. 4,516,307 normalized target tokens. Three eligible root sets in one record. All alternative orders also gave zero.
- **Previously known?** Extension of a previously tested rule. The earlier 875-entry collection supplied no eligible sets. The collections overlap. [Earlier rule](names-transfer/protocol.md)

### [Where do the closest pairs in the Kitáb-i-Badíʿ come from?](partial-inventory/comparisons.md)

- **A quotation of the Báb includes the two adjacent pairs.** BH00004 ¶127 introduces the Báb’s address to the mirrors. Its next paragraph aligns with BB00365 ¶¶1–3.
- **Statistical significance** · Retrospective attribution check. The longest exact consecutive block spans 92 normalized words. The two records contain overlapping text.
- **Previously known?** The quotation is explicitly introduced. The project recorded its location and normalized alignment as a control for cross-author comparisons.

### [Can the three yāʾ changes be tested beyond the Long Healing Prayer in the expanded BH corpus?](partial-inventory/comparisons.md)

- **No eligible starting triple outside BH00870.** Five other records supplied 14 four-letter triplets. Each failed the starting-letter condition in at least one name.
- **Statistical significance** · Eligibility count. The prayer yielded one known pair from four starts. No eligible start appeared in the other 11,658 nonempty records.
- **Previously known?** Extension of a previously tested rule. The positive control corresponds to original PI paragraphs 19 and 34. [Earlier rule](sequence-echo/transfer-protocol.md)

### [Does PI record BB00009 provide testable chapter openings for the 171 comparison?](partial-inventory/comparisons.md)

- **Forty candidate locations require collation.** The 620 paragraphs include 309 standalone opening formulas. In 40 instances the next token begins with الم and continues. The positions have now been seen.
- **Statistical significance** · Eligibility screen only. No verified set of fresh chapter boundaries. The divisibility statistic and p-value remain unscored.
- **Previously known?** Follow-up to the December 6 eligibility check. The pinned transcription now permits source review. Chapter boundaries, independence and prior exposure still need verification. [Original decision](abjad-transfer/eligibility.md)

## Groups of ten and decimal letters

### [Does the first of each ten favor readable letter sequences or the four traditional elemental classes?](groups-of-ten/README.md)

- **Neither prediction passed in any of the three openings.** The commentary and both original Hidden Words supplied 160 selected letters each. All planted signals were recovered.
- **Statistical significance** · Six prespecified one-sided comparisons. Smallest unadjusted reference tail .2172. All six Holm-adjusted tails were 1.000.
- **Previously known?** New transfer test of a previously translated instruction. The texts were familiar and the protocol was published before the extraction. [Opening protocol](groups-of-ten/protocol.md)

### [Does the same ten-letter rule work at the four-elements paragraph in the commentary?](groups-of-ten/README.md)

- **The interior passage also gave an ordinary result.** BH00020 ¶73 gives a start anchored by subject matter. A total of 42 out of 160 positions matched the proposed classes.
- **Statistical significance** · Two descriptive follow-up comparisons. Reference tails .2066 for language and .4361 for elements.
- **Previously known?** Exploratory follow-up. The opening results and the subject of the target paragraph were already known. [Follow-up definition](groups-of-ten/follow-up.md)

### [Do other original paragraphs repeat the Báb’s four instructions about tens?](groups-of-ten/README.md)

- **Two Báb paragraphs matched the specified Arabic wording.** BB00421 ¶1 has all four cues. BB00175 ¶15 has a related expression about the head of each ten. No BH paragraph matched any cue.
- **Statistical significance** · Catalogue search without an inferential test. 651 nonempty BB and 11,659 nonempty BH records. The queries allow an initial conjunction and two spellings of ten.
- **Previously known?** Previously catalogued texts. The pointers and restricted phrase coverage are recorded for future comparisons. Paraphrases are outside the search.

### [What happens when the Báb’s pairings are applied to the four decimal levels in BH00020 ¶46?](groups-of-ten/README.md)

- **Both products equal 1,000 for the four named letters.** The values of alif, yāʾ, qāf and ghayn are 1, 10, 100 and 1,000. Their Eastern elemental classes follow fire, air, water and earth.
- **Statistical significance** · Arithmetic identity identified during source review. Both properties follow from the decimal sequence and conventional alphabet. No p-value or decipherment claim.
- **Previously known?** The letter sequence and elemental classification are already documented. Bahá’u’lláh gives the example directly. Earlier authors discuss the letter classes and the Báb’s instruction. No priority claim for this comparison. [Translation, section XLVII](https://hurqalya.ucmerced.edu/node/451/)

## Fourteen stages of alif and the recovery of names

### [Do the same fifteen forms account for 32 alifs and for 31 alifs with 17 points?](fourteen/README.md)

- **Omitting 1 is the only single deletion meeting both counts.** Use ordinary decimal spellings of all nonempty sums of 1, 10, 100 and 1,000, with each place used once at most. Count 1 as a stroke and 0 as a dot.
- **Statistical significance** · Conditional arithmetic reconstruction. Four deletions preserve 17 zeros and four leave 31 ones. Only one does both. Order cannot be inferred.
- **Previously known?** The fifteen terms and 32 ones are published. MacEoin describes those terms on p. 86. BB00016 and BB00067 supply the exclusion and counts used here.

### [Does the continuation of the prayer on alif give a point total of 17?](fourteen/README.md)

- **No explicit point total to score.** The passage names fourteen stages and 31 alifs. Counting implied dots cannot verify a prediction of an explicit number.
- **Statistical significance** · Unscored. No equation of a point count with a number in the continuation reviewed. The edition leaves some prayer boundaries uncertain.
- **Previously known?** Partly exposed source. The opening, some later material and the value in BB00067 were known when the prediction was recorded. [Procedure](fourteen/prayer-check.md)

### [Do lists in the prayer have the fourteen members described in its opening?](fourteen/README.md)

- **Fourteen attributes, fourteen parallel forms and fourteen people.** The second count includes two occurrences of a word with a doubled consonant. A strict six-letter screen finds twelve. The people have seven distinct given names.
- **Statistical significance** · Exploratory search. Across 107,012 paragraphs the strict adjacent pair had zero hits. The extended rule found the motivating passage alone.
- **Previously known?** The list lengths were seen before the search. The seven names of the Fourteen Pure Ones are discussed in earlier scholarship. No novelty claim for the convention. [Procedure](fourteen/lists-plan.md)

### [Does the direction to judge by seven fix a reading after multiplication?](fourteen/README.md)

- **The operation and output remain ambiguous.** A single subtraction, repeated removal of sevens and prior addition give different results. Historical examples assign remainders different functions.
- **Statistical significance** · Source comparison. On the decimal example the possible outputs include 993, 6 and 5. No textual rule selecting a word was established.
- **Previously known?** Related historical procedures are known. The Báb gives the pairing in BB00421. Other procedures illustrate possibilities without verifying this application.

### [Does the four-place construction reproduce the nine digit totals and the named sum?](fourteen/table.md)

- **The nine sums with the first two lines give 662.** The limit with the article is 2,041. Adding alif and lám to 662 gives 693, equal to the fourteen distinct disconnected letters.
- **Statistical significance** · Retrospective reconstruction. Removing the article from the ceiling gives 652. Every limit from 2,022 through 2,199 gives the same included forms.
- **Previously known?** Printed totals and instructions. The scans on pp. 409–410 and the Tablet of Letters supply the numerical targets. The construction differs from one printed cell in the later Ocean of Lights grid.

### [Are the differences in the nineteen temples isolated to numerals?](fourteen/table.md)

- **The seventh column has a sustained difference of twenty.** From row 7 to 19 the number fits 60 times the row plus 20 in twelve cases. The word fits in twelve. Both fit in eleven.
- **Statistical significance** · Post hoc comparison of every column. The reconstructed baseline reproduces 133 of 209 printed numbers. In 56 cells the number and name agree with each other while differing from the product.
- **Previously known?** Printed data and previously evaluated names. A scan preserves the offset. A propagated calculation error is possible. The two electronic editions may share a source.

### [Do the fourteen stages work as seven pairs of word addresses?](fourteen/transfer.md)

- **No verified reading across 721 eligible BH records.** Only the six joins between the pairs were scored. In no extraction were all six joins attested, compared with 267 intact prose controls.
- **Statistical significance** · Overall unadjusted tail .0317, all Holm-adjusted values 1. 160 of 5,040 joint orders scored at least as high. One overall comparison and 721 individual comparisons were specified.
- **Previously known?** Test fixed before extraction. The Báb gives the stages. Treating them as word positions was a project hypothesis. [Procedure](fourteen/protocol.md)

### [Are the exact fourteen addresses better than nearby positions?](fourteen/transfer.md)

- **Nearby positions often scored as well.** An offset of one word beat the original even when all distances were preserved.
- **Statistical significance** · Exploratory position comparison. 2,400 of 6,561 configurations equaled or exceeded the original on 719 eligible records.
- **Previously known?** Follow-up after initial scores. The four independent shifts preserve short-range structure. No shifted reading was selected as a message. [Procedure](fourteen/nearby.md)

### [Can a supplied numerical value and a common ending identify a missing name in the Long Healing Prayer?](fourteen/transfer.md)

- **Seven correct unique names and one spelling mismatch in 37 lines.** With either constraint alone no unique correct answer was recovered. The two constraints together left 25 ambiguities and four empty sets.
- **Statistical significance** · Conditional benchmark using known values. Six of the seven successes are outside the motivating line. The Báb’s normalized vocabulary contains 29 of 37 middle spellings.
- **Previously known?** Retrospective with known answers. The value is supplied from the word being recovered. This measures the ability to resolve ambiguity given that information. [Procedure](fourteen/rhyme-plan.md)

### [Do the seven source values replace the missing number in the prayer and other texts?](fourteen/transfer.md)

- **Only the motivating example was uniquely correct.** In 37 prayer lines there were four wrong unique answers. The other 14 distinct triples yielded no correct candidate under the seven-value rule.
- **Statistical significance** · Exploratory followed by a separate sample. Only one of the 14 other triples had a shared ending. Adjacent pair checks in either direction also failed there.
- **Previously known?** The discovery line was already visible. The separate comparison was specified after the Long Healing Prayer benchmark. Some triples are ordinary forms of address. [Procedure](fourteen/other-prayers.md)

### [Can the first name’s initial predict the middle value when coupled with a shared ending?](fourteen/transfer.md)

- **One retrospective recovery and no further matches.** Qāf and the ending of Qayyúm and ʿAllúm identify Daymúm in the BB vocabulary. The Báb explicitly connects Daymúm with qāf.
- **Statistical significance** · Exploratory after both samples were seen. Only the discovery line has the numerical equality among 37 prayer lines and 14 other triples. The inputs are overlapping and selected.
- **Previously known?** The names occur in earlier devotional material. BB00067 supplies the association. The rule using the previous initial was devised after observing the answer.

## Multiple constraints on names, numbers and initials

### [Does Bahá’u’lláh explain the arithmetic of the nineteen temples?](constraints/commentary.md)

- **The last name falls eleven short of the multiple, corresponding to the eleven lines.** BH00132 describes the original values and relates the nineteen stages to nineteen years. It mentions discrepancies in names without identifying the column-seven difference of twenty.
- **Statistical significance** · Textual and arithmetic comparison. Nineteen times 108 gives 2,052. The name with its article gives 2,041. The word هو contributes eleven.
- **Previously known?** Explanation in a catalogued commentary. Paragraphs 31, 35 and 37 are read from the PI transcription. A second witness to the closing paragraphs remains needed. [Procedure](constraints/follow-up.md)

### [Can the numerical blocks of 669 and 152 be resolved by neighboring words?](constraints/README.md)

- **61 of 79 agreements for 669, five of 274 for 152.** Removing editorial explanations changed the available neighbors. The BH reference recovered the established phrase for 669 in 38 of 53 distinct contexts.
- **Statistical significance** · Recognition of published readings. Reversing the blocks gave zero agreements. With the BB reference there were eleven agreements for 669 and 24 for 152.
- **Previously known?** Both numerical conventions are documented. Masumian discusses the conventions. The first uncorrected run retained bracketed explanations and is preserved separately. [Procedure](constraints/follow-up.md)

### [Do the digits and the neighboring words together predict bracketed readings?](constraints/README.md)

- **1,064 agreements, six disagreements and 331 abstentions.** Of the agreements, 1,049 give one of three common forms. Eight of 36 distinct numeral and reading pairs were recovered at least once.
- **Statistical significance** · Computer masking with a prediction digest saved before scoring. Of 42 less exposed cases, eleven matched two distinct names, one was wrong and 30 gave no answer. No independence assumption.
- **Previously known?** Editorial answers already supplied in the source. The procedure withheld the bracketed readings. Earlier searches had exposed examples and frequent numerical conventions. [Procedure](constraints/follow-up.md)

### [Does allowing the sum of two words improve the total number of recoveries?](constraints/README.md)

- **Two new matches for 333 were offset by two lost matches.** The number of agreements stayed at 1,064. Disagreements rose from six to eight. Choosing the most frequent editorial answer gave 1,107 agreements and 294 disagreements.
- **Statistical significance** · Exploratory sensitivity comparison. A two-word sum added one distinct successfully recovered code and reading pair. Neighbors alone gave 138 unique agreements and 44 disagreements.
- **Previously known?** Rule prompted by two observed misses. This comparison uses the same numerical cases and reference vocabulary as the masked test. [Procedure](constraints/alternatives.md)

### [Can the full set of constraints propose a name for an unexpanded number?](constraints/README.md)

- **No proposals passed the full rule in 1,909 locations.** The BH records had 73 unique local fits and BB had eight. Only twelve locations had an address marker.
- **Statistical significance** · Eligibility and candidate counts. The test required a single stable spelling, a title and supporting use in a separate record. Numerals include dates and annotations.
- **Previously known?** New application to familiar catalogue records. The failure applies to these filters and vocabulary. The number of genuine substitutions in the sample is unknown. [Procedure](constraints/transfer-plan.md)

### [Do the same title and number predict a name in the Báb’s correspondence?](constraints/README.md)

- **Three predictions, one qualified editorial corroboration and two unresolved.** The family letter has 92. A note identifies Muḥammad but prints 91. We found no independent copy spelling out the predicted word in place.
- **Statistical significance** · Exploratory rule fixed before the longer passages were reviewed. Only three of twelve marked locations matched the learned pairs. The title and value 92 alone permitted two words.
- **Previously known?** Prediction based on the previously scored expansions. This follow-up dropped the right neighbor after seeing the first result. The note may use the same arithmetic. [Procedure](constraints/return.md)

### [Can forms of address resolve a name written in shortened decimal values?](constraints/letters.md)

- **Five spellings for 1454 reduce to Mahdí alone.** The full spelling of the letter values, 104540, leaves one answer among 68,988 word types. A word following the exact preceding term was unavailable.
- **Statistical significance** · Reconstruction after seeing the expansion. The broader address list contains 3,304 types. The 30 spellings following the exact preceding term exclude the right answer.
- **Previously known?** The expansion and Reference Library spelling were already known. The shorter representation keeps the first digit of each letter value. The comparison asks what information that loses. [Procedure](constraints/partials.md)

### [Do unexplained digits touching a word complete that word?](constraints/letters.md)

- **The only unique candidate depended on a footnote number.** Of 95 cases, 91 had no match and three had several. The Reference Library edition identifies 45 in BH00115 as a note marker.
- **Statistical significance** · Source check after a fixed completion search. No additional completion verified in 94 BH locations and one BB location.
- **Previously known?** Test motivated by known numerical endings. The name examples with supplied endings are excluded from the unexpanded search. [Procedure](constraints/partials.md)

### [Do initials of consecutive invocations spell an object named nearby?](constraints/letters.md)

- **No match in 79 eligible sequences.** The Báb associates letters of stone and pen with divine names. Reversing the operation gave no local referent in 33 BB and 46 BH sequences.
- **Statistical significance** · Exploratory test on familiar material. The rule compared each maximal run with up to ten words on either side. The motivating examples have different syntax.
- **Previously known?** Devotional use is given in the original texts. Applying the operation in reverse to these repeated forms of address was a project hypothesis. [Procedure](constraints/initials-plan.md)

### [Does the word for sickness formed by the fourth invocation recur in the closing petitions?](constraints/letters.md)

- **No occurrence of سقم in the specified close.** The three initials spell sickness. Five of 37 triples produce BB spellings in written order. Two alternative orders give six each.
- **Statistical significance** · Post hoc observation followed by a specified textual prediction. Requiring initial qāf and the shared ending leaves 25 BB spellings. None occurs after standalone yā in that vocabulary.
- **Previously known?** Meaning noticed after inspecting the initials. The procedure for checking the close was recorded before reviewing it for this question. The prayer was already familiar. [Procedure](constraints/illness-plan.md)

## Reading order in marked letters, anagrams and stages

### [Does the Báb give an answer composed of the letters of its question?](order/anagram.md)

- **All fifteen letters agree exactly in multiplicity.** BB00506 ¶11 reproduces the same written letters in a different order. Berlin folio 137v preserves the example.
- **Statistical significance** · Source reconstruction using whitespace only. The letters permit 13,621,608,000 arrangements. Even knowing the answer leaves 96 possible position maps.
- **Previously known?** A worked example of jafr given in the source. The Book of Names describes the conservation condition and also the multiplicity of methods. [Procedure](order/protocol.md)

### [Do the Báb’s compatible maps reproduce any Aqdas answer opening?](order/anagram.md)

- **None of the 96 maps matched in 81 eligible pairs.** No complete question has the length of its complete answer. The three pairs with equal letter counts in their openings repeat the same wording.
- **Statistical significance** · Fixed positional test and descriptive comparison. The first-occurrence map got 88 of 1,215 positions right, random-order mean 87.54 and reference tail .4774. Eight word-bounded matches of length 15 all repeat text.
- **Previously known?** New application of a published example. The particular maps were constructed from the example. The Báb does not prescribe one of them as universal. [Procedure](order/protocol.md)

### [Are there disjoint local anagrams like the Báb’s example in the BH originals?](order/anagram.md)

- **All 397 changed-order matches shared a complete word.** There were no strict candidates among 17,632,841 spans. A planted control recovered all 96 maps.
- **Statistical significance** · Exploratory census. The spans contain 15 to 30 letters in at least three whole words and lie at most 20 intervening words apart within one paragraph.
- **Previously known?** Search motivated by the Báb’s reply. The explicit source required restoring a word boundary. The corpus search does not split run-together words. [Procedure](order/adjacent.md)

### [What can the answer’s count tell us about its first word?](order/anagram.md)

- **Two BB candidates and one BH candidate after all clues.** Using the available letters, length four, value 456 and initial yāʾ leaves يموت and يومت in other BB records and only يموت in BH.
- **Statistical significance** · Retrospective ambiguity count. With the available letters alone there are 1,809 BB and 1,573 BH spellings.
- **Previously known?** The known answer supplies the extra information. A different reference vocabulary changes which spellings survive. No prediction of a historical date was made. [Procedure](order/adjacent.md)

### [Can explicitly marked letters in the Báb’s prayers reconstruct an ordered phrase?](order/README.md)

- **Nineteen named letters recover the opening of the Persian Bayán.** The first letter named after a day or letter marker in BB00070 ¶¶2–38 gives بسم الله الامنع الاقدس in physical order.
- **Statistical significance** · Exact reconstruction. Identical letters still permit 11,520 orders of the individual prayers given the phrase alone.
- **Previously known?** The title and the opening formula are known. This measures recovery in the particular transcription. The opening count and one heading are irregular. [Procedure](order/protocol.md)

### [Do the same day or letter markers give an opening formula in Bahá’u’lláh’s records?](order/README.md)

- **Four records had at least three cues and none had the opening.** The longest sequence contained only four letters. Neither long pattern matched even its first two letters.
- **Statistical significance** · Marker coverage in 11,659 nonempty records. 141 records contained at least one marker. The test took the first match per paragraph.
- **Previously known?** New comparison with the Báb’s prayers. The subsequent vocative search uses a distinct marker and allows multiple cues per paragraph. [Procedure](order/protocol.md)

### [Which external list predicts the order of theological terms?](order/stages.md)

- **The BB00064 order exactly matched two of five distinct partial lists.** The alternate seven-stage order matched one. The six-name order matched none. Both winning passages matter to the result.
- **Statistical significance** · Eight of 5,040 permutations did as well, Holm-adjusted tail .00476. Removing BH00634 or BH00610 gives unadjusted tails .124 and .086 respectively. Permutations compare alternative orders of the same terms.
- **Previously known?** Traditional stages of creation. Earlier Islamic sources contain variant orders. A shared teaching can account for this alignment. [Procedure](order/protocol.md)

### [Can a partial list predict the omitted term and its position?](order/stages.md)

- **Both predictions of Will and the additional prediction of قدر matched.** BH00634 ¶¶2 and 11 have بمشیّة at positions 20 and 33. Paragraph 11 has قدر at 37. The conjunctions matched too.
- **Statistical significance** · A follow-up based on six visible terms in one tablet. The first program missed the prefixed form. A separate five-stage variant appears in forward and reverse order in two other records.
- **Previously known?** Known sequence and published passage. The specific positions were committed before the longer context was opened. The second occurrence introduces an earlier saying. [Procedure](order/seventh.md)

### [Do the Báb’s epithet initials and actual words transfer to the four Temple letters?](order/README.md)

- **Two initials and one exact epithet matched.** The four letters occur at positions 1, 3, 1 and 3 within the four Temple words. Only the first is an exact match to BB00504.
- **Statistical significance** · Targeted comparison with a familiar work. Neither the four initial positions nor the full list of labels worked as predicted.
- **Previously known?** The authorized English edition already explains these letter positions. The Arabic addresses spell out each named letter. Earlier projects used this text. [Procedure](order/temple-plan.md)

### [Can the Temple title sort four words or recover them from numbers?](order/README.md)

- **One order for four supplied words, 1,083 candidates from their values with exact letter positions.** With 79,698 BB spellings the four unordered totals alone permit 873,610,272 ordered tuples. Requiring each title letter somewhere leaves 2,716,777.
- **Statistical significance** · Exact counts using known inputs. The smaller vocative vocabulary gives a unique wrong answer. In 19 further trials supplied first letters uniquely sorted 13 groups.
- **Previously known?** The values came from the known answer. This calculation distinguishes selecting the words from putting known words in order. [Procedure](order/letters-plan.md)

### [Do the four other letter addresses identify a person commemorated by Bahá’u’lláh?](order/README.md)

- **They spell Mírzá Mihdí’s name in order.** The only other eligible quartet in the search is in BH03402. Its four letters occur at positions 1, 1, 3 and 4. The repeated address and the name prediction held. The complete written name and the additional initials prediction missed.
- **Statistical significance** · One follow-up checked against an Arabic manuscript and an external identification. Mím, Há’, Dál and Yá’ appear in this order in INBA 23 pp. 195–196 and in the continuous Reference Library text. Three orders remain without the explicit labels.
- **Previously known?** Shoghi Effendi already identified the person commemorated. The prediction used the visible letter names and positions before the surrounding paragraphs and catalogue were reviewed. It does not identify the final recipient. [Procedure](order/mahdi-plan.md)

### [Does the subject help predict exact Arabic glosses of letters?](semantics/README.md)

- **3 of 34 with a subject clue and 8 without.** The Báb’s three household names were correct in order. One long prayer accounts for six comparison hits. Only one fresh Bahá’u’lláh reading qualified.
- **Statistical significance** · Five selected readings with dependent words. Equal weight per reading gives 20.0% versus 18.0%. The top-three counts were 5/34 versus 14/34.
- **Previously known?** The names are discussed in Todd Lawson’s study of the commentary. The first predictions were public before unmasking. The forecasters differed and published readings may be familiar. [Protocol](semantics/protocol.md)

### [Can a local object pick out the associated predicate in the praise sequence BB00445?](semantics/README.md)

- **Neither the actual nor displaced subjects recovered a word.** Two forecasters each saw 14 real subjects and 14 displaced ones with the same letter and suffix constraints.
- **Statistical significance** · One sequence with a shared grammatical form. 0/28 versus 0/28. Omitting the uncertain label leaves 0/27 in both arms.
- **Previously known?** The passage is catalogued in the Partial Inventory. A floor effect limits the comparison. The forecasts often assumed the named letter was the initial. [Protocol](semantics/protocol.md)

### [With more word-form information, does the subject improve two new letter sequences?](semantics/README.md)

- **Both forecasters recovered 2/9 words.** The same two words were correct in a prayer and the two words assigned to Rá’ were reversed. Three further guesses occurred later in BB00344, outside the required slots.
- **Statistical significance** · Two additional Báb sequences after inspecting the first results. 4/9 within three choices on both sides. In BB00247 both frequency rules got 2/6.
- **Previously known?** The three direct glosses in BB00344 are also in Stephen Lambden’s study. Later occurrences of predicted words earn no credit. The shared grammar alone gave the same scores. [Protocol](semantics/retry.md)

### [Can preceding images identify the exact words in a new series?](imagery/README.md)

- **8 of 621 words in the first screen and 245 of 897 in the tighter follow-up.** Seven of the first eight words were already visible. In 11 fresh selected passages only one of 41 words matched.
- **Statistical significance** · Within-author clue displacement, 9,999 permutations. First p = .4153. Follow-up p = .4662, with 246 hits for plain frequency.
- **Previously known?** Prompted by the Báb’s explanation of the tree, link and fire in BB00344. The first screen can cross clauses. A second grammar filter and an independent set of records reduce that problem. [Protocol](imagery/protocol.md)

### [Does giving more weight to related theological subjects improve reconstruction of word order?](imagery/README.md)

- **75 of 207 versus 74 without weighting, then 206 of 299 versus 212.** Given the correct words scrambled, the theological model gained two exact orders and lost eight in the follow-up.
- **Statistical significance** · Within-author clue displacement, 9,999 permutations. First p = .6693. Follow-up p = .9183.
- **Previously known?** Prompted by the Báb’s explanation of the tree, link and fire in BB00344. Vocabulary classes approximate the theological subject. The method cannot establish a uniquely intended reading. [Protocol](imagery/second.md)

### [Do different words with the same abjad totals as the preceding images predict the sequence?](imagery/README.md)

- **7 of 897 slots against 6.08 expected under displaced clues.** The constrained method supplied 407 guesses. Empty slots count as misses. Exact copies of the image term after article removal were excluded.
- **Statistical significance** · Within-author clue displacement, 9,999 permutations. Follow-up p = .4046. No full set recovered.
- **Previously known?** Prompted by the Báb’s explanation of the tree, link and fire in BB00344. Only visible image values entered this forecast. The first screen gave three exploratory matches. [Protocol](imagery/second.md)

### [Can ordinary pair frequencies restore a three-word order absent as a complete set in the training lists?](imagery/README.md)

- **66 of 131 orders recovered, including 46 with a unique maximum.** A check restricted to paragraph endings recovered 36 of 64 with 27 unique correct maxima.
- **Statistical significance** · Descriptive held-out subgroup, with deterministic tie-breaking. The subject-weighted comparison recovered 63 of the same 131. No complete new set was recovered by the imagery rule.
- **Previously known?** Prompted by the Báb’s explanation of the tree, link and fire in BB00344. A conditional benchmark for conventional Arabic composition. All three words were supplied out of order. [Protocol](imagery/second.md)

## Reading nonconsecutive words in their original order

### [Does a shared pattern in five blocks of 19 retrieve fragments in other works?](fragments/README.md)

- **Neither shared pattern beat shifted starts reliably.** Five ordered words per 95, with gaps of at least ten positions. The two planted keys recovered 1,750 control fragments.
- **Statistical significance** · 9,999 independent sets of shifts at record level. Arabic p = .5649 across 258 records. Persian p = .4686 across 92.
- **Previously known?** Experimental spacing chosen for this project. These two learned keys apply only to the specified normalized openings. [Method](fragments/protocol.md)

### [Can positions learned in one opening predict the next 25 words farther into the same work?](fragments/README.md)

- **No reliable advantage on 115 unaltered continuations.** Each work had its own rule fixed on words 1 through 475. Validation began at word 571.
- **Statistical significance** · 9,999 independent sets of shifts at record level. Arabic p = .2006 across 91 works. Persian p = .9453 across 24.
- **Previously known?** Follow-up to the shared position test. The two studies share source records. The second reserves later stretches for scoring. [Method](fragments/continuation.md)

### [Can the procedure recover concealed continuations without matching known sentences?](fragments/README.md)

- **94 of 115 planted 25-word continuations recovered exactly.** Among 30 controls without any five-word overlap in the training paragraphs, 20 were recovered exactly.
- **Statistical significance** · Blinded positive control with separate keys. Overlap subset checked later. 81 of 91 Arabic and 13 of 24 Persian copies. Both planted shift comparisons gave p = .0001.
- **Previously known?** Artificial control constructed for this study. The allowed pattern family was supplied in advance. This measures recovery on deliberately altered copies. [Method](fragments/continuation.md)

## Using the current word to choose the next word

### [Does the full abjad value supply the next distance?](word-steps/README.md)

- **17 of 700 BH and 16 of 205 BB openings reached 25 words.** 412 BH and 133 BB paths yielded at least five words. Each step remained within the same record.
- **Statistical significance** · Mean nonadjacent pair score against shuffled gaps. BH p = .4914 and BB p = .8929. Limited coverage for long readings.
- **Previously known?** Proposed in this project. The literal step uses the written sum without reduction or wrapping. [Source and method](word-steps/protocol.md)

### [Do positive remainders by 4, 7, 19 or 106 retrieve connected language?](word-steps/README.md)

- **No comparison passed the family threshold.** The first word supplies the first distance. Zero means the full divisor.
- **Statistical significance** · 28 comparisons including the other initial rules and strongest individual works. The smallest p among these four rules was .0099 against a threshold of .00179. Gap shuffling has a known bias.
- **Previously known?** Inspired by numerical operations in the Báb’s texts. Interpreting the resulting number as a distance in words is experimental. [Source and method](word-steps/protocol.md)

### [Does using the last digit of the current word identify the next one?](word-steps/README.md)

- **Both apparent gains occurred even in text with scrambled word order.** The rule beat shuffled gaps twice, but it did not beat alternatives that preserve one-word steps.
- **Statistical significance** · Stricter remapping, 999 alternatives. BH shorter p = .305 and longer p = .827. Positive differences in 99 of 99 scrambled runs per sample.
- **Previously known?** The Báb’s sermon mentions units and tens. The rule and zero convention are experimental. Check marginal word frequencies before reusing this comparison. [Source and method](word-steps/replication.md)

### [Does selecting the start and divisor predict a later stretch of the same work?](word-steps/README.md)

- **No corrected advantage in 80 BH and 68 BB interiors.** After choosing among 76 paths the program advanced beyond every candidate prefix before scoring the next 13 selections.
- **Statistical significance** · Gap reshuffling with family correction. BH p = .0118 and BB p = .2240 with threshold .00179.
- **Previously known?** Follow-up to the repeating-position study. The choice used values reduced by four, seven, ten or nineteen. [Source and method](word-steps/protocol.md)

### [Can we recover a secret starting position and abjad rule in altered copies?](word-steps/README.md)

- **65 of 148 entire planted fragments and 145 of 148 divisors recovered.** The final 13 positions matched in 68 copies. Paths can converge after a different start.
- **Statistical significance** · Blinded calibration on altered copies. 139 Arabic and nine Persian controls. One complete Persian recovery.
- **Previously known?** Positive control created for this test. A calibration within a known rule family. The program was not given any target sentence. [Source and method](word-steps/protocol.md)

### [How well does 693 identify the Báb’s four-word mnemonic?](word-steps/sources.md)

- **138 matching totals narrowed to nine BB occurrences without repeated letters.** Eight show the familiar phrase and one interchanges two letters. The corresponding BH screen has 338 totals and no repeat-free match.
- **Statistical significance** · Descriptive search with known word and letter counts. 269 sets of fourteen distinct Eastern abjad letters total 693.
- **Previously known?** Traditional mnemonic, explicit parallels in the Báb’s Writings. Corpus counts are retrospective. The name with the same value has a different letter set. [Source and method](word-steps/sources.md)

## Names, total values and permitted letters

### [Do the sampled names predict the sum of a nonadjacent fragment with no repeated letters?](name-fragments/README.md)

- **No four-word matches and 25 three-word matches in 7,549 windows.** For each eligible name, select words in order with gaps from the next 19 in the same paragraph.
- **Statistical significance** · 9,999 alternative assignments, equal weight by name. Four words p = 1 and three words p = .782. The four-word alternatives also yielded no hits.
- **Previously known?** Inspired by the traditional fourteen-letter mnemonic. The 73 sample labels have 69 numerical values. The search window was an experimental choice. [Method](name-fragments/protocol.md)

### [Do the Báb’s candidate letter sets identify a new group of words following a name?](name-fragments/README.md)

- **Seven matches to a set and none passing both the novelty and pair checks.** Three reused or reordered the original group. The other four lacked two positive pair scores.
- **Statistical significance** · 9,999 alternative assignments. Matching set p = .2576. The final screen was empty on both sides.
- **Previously known?** Follow-up to the name and sum test. Inventories came from a corpus search. The Báb did not explicitly assign each set to the sampled name. [Method](name-fragments/protocol.md)

### [How much does a three-letter clue improve recovery of a fragment in a wider passage?](name-fragments/README.md)

- **55 of 120 planted triples recovered by sum and 106 with distinctness and three correct letters.** Requiring no repeats alone recovered 94. Three correct letters left 16 background matches, the full set two.
- **Statistical significance** · Two blind calibrations on separate inventory identifiers. Sets drawn from the Báb’s texts recovered 21 of 120 in the wider trial.
- **Previously known?** Artificial controls with 19 and 95 available words. Target-derived clues measure sensitivity. They are not historical evidence. [Method](name-fragments/wide.md)

### [Do the nineteen letters of the six names in the Báb’s commentary recur as a complete group?](name-fragments/README.md)

- **Two exact windows in BB and none in BH.** Allowing articles separately gave four BB occurrences, all in the same order.
- **Statistical significance** · Descriptive census of normalized paragraphs. The nineteen written letters sum to 800 before adding articles.
- **Previously known?** The six names and nineteen initials were previously documented. The comparison allowing definite articles was added after the exact test. [Method](name-fragments/reproduce.md)

## A value, three initials and a reading location

### [Do a name value and three initials from another text identify nearby words?](three-sources/README.md)

- **29 of 3,222 near windows and 34 comparison windows matched.** Only one near and one far window also passed both word-pair checks. No ordered initials matched the strict numerical rules.
- **Statistical significance** · One-sided sign tests by inventory number, threshold .0125. Letters p = .7844 and both pairs p = .75.
- **Previously known?** Builds on the earlier name study. The initial rule is experimental. Three records supporting the Arabic example repeat one quotation. [Method](three-sources/protocol.md)

### [Does the same method work at later mentions outside the first search windows?](three-sources/README.md)

- **26 near and 19 far matches in 1,180 later pairs.** The previously selected Arabic fragment did not recur in nine later pairs for its name.
- **Statistical significance** · One-sided sign tests by inventory number, threshold .025. Letters p = .1943 and both pairs p = 1, with zero near and two far windows passing the latter.
- **Previously known?** Second study after seeing the first matches. New spans can belong to previously studied documents. [Method](three-sources/later.md)

### [Do the first three column initials and the final name value fit the linked tablet?](three-sources/README.md)

- **No selection met both requirements for 2,041 or 2,052.** One selection gave 2,041 and 43 contained the three letters. None met both.
- **Statistical significance** · Exhaustive enumeration in the target paragraph and two preceding paragraphs. One relaxed match at 2,052 repeats letters and misses the initials.
- **Previously known?** The column and numerical interpretation appear in Bahá’u’lláh’s commentary. The scattered-word prediction is experimental. [Method](three-sources/protocol.md)

### [Do six names totaling 800 and the initials of the circle predict words after the opening formula?](three-sources/README.md)

- **Zero near and one far window matched in only six pairs.** The formula itself was excluded. The additional pair check yielded no matches.
- **Statistical significance** · Exact one-sided record sign tests. Both p values were 1. Only one record contributed any difference.
- **Previously known?** Previous six-name census. The proposed location and letter constraint require further evidence. [Method](three-sources/protocol.md)

### [Does the commentary contain four separated words forming the fourteen letters worth 693?](three-sources/README.md)

- **None of the 8,535 selections of fourteen distinct standard letters gave the sum.** The three proposed initials and full set had no qualifying selection to distinguish.
- **Statistical significance** · Complete search within 79 fixed blocks. No inferential claim.
- **Previously known?** The mnemonic and numerical equivalence predate this project. The source for the first three letters already contains the mnemonic. [Method](three-sources/protocol.md)

### [Do source initials help recover planted fragments when both clues are correct?](three-sources/README.md)

- **33 of 37 planted triples recovered with the letters and 28 without them.** The method chose all 37 altered copies with the letters, recovered exact positions in nine and allowed matches in six clean copies.
- **Statistical significance** · Blinded positive controls. Donor selection required agreement with both clues.
- **Previously known?** Extends the earlier synthetic trial. This measures conditional recovery only. [Method](three-sources/protocol.md)

### [What if the inserted words were chosen for the name value without requiring the source letters?](three-sources/README.md)

- **Six of 120 older triples recovered under the fixed source clues.** Of 83 cases with a sourced clue, seven targets contained the required letters.
- **Statistical significance** · Retrospective calibration. The total and distinctness recovered 94 of 120 and three correct letters taken from each answer recovered 106.
- **Previously known?** Previously scored artificial cases. These insertions had no intended link to the additional source. [Method](three-sources/recheck.md)

## Letter prayers, distance and word choice

### [Do the named letters in the nineteen prayer openings survive a manuscript check?](prayer-witness/README.md)

- **All nineteen markers are legible in sequence.** The headings include an uncertain numeral, but the markers form the same nineteen-letter invocation.
- **Statistical significance** · Direct reading. The transcription and its source copy are dependent.
- **Previously known?** Earlier inventory reading. The check locates the letters in INBA 1, images 70–78. [Source and method](order/README.md)

### [Can prayer bodies identify their letters after removing the opening?](nineteen/other.md)

- **Neither primary measure met the .025 threshold.** Five of thirteen repeated-label prayers had a nearest neighbor with their own label.
- **Statistical significance** · Local label permutation. Joint similarity p = .04730 and own-letter share p = .64518.
- **Previously known?** Explicit labels known. The masked comparison concerns a single collection. [Source and method](nineteen/protocol.md)

### [Does the apparent remainder signal identify the order of another collection?](nineteen/other.md)

- **Neither prescribed invocation transferred to nineteen epistles.** The exploratory component in the first work gave p = .00312. Sixteen of eighteen matched pairs shared alif or lám.
- **Statistical significance** · Threshold .025 on each comparison. Local p = .46184 and .24408. Alphabet p = .4349 and .1312.
- **Previously known?** Exploratory follow-up. Neither assignment is explicit in the Kitáb al-Váḥid. [Source and method](nineteen/challenge.md)

### [Do identical words or equal remainders recur more often at distance 19?](nineteen/other.md)

- **The pooled results gave no consistent advantage.** BB00116 had a large local peak in repeated words.
- **Statistical significance** · Descriptive comparison with 18 and 20. For unequal words, 206 Bahá’u’lláh records had positive differences and 205 negative.
- **Previously known?** Previously studied distance methods. The three comparison texts provide a small reference sample. [Source and method](nineteen/protocol.md)

### [Does abjad improve assignment of two words to two blanks?](choice/README.md)

- **A small gain in probability estimates met the advance criterion.** The net gain in accuracy was three pairs in 14,226, with half credit for ties.
- **Statistical significance** · 95% interval for the saving, .000913 to .003037 bits per pair. The mean saving was .001930 bits and Eastern abjad ranked third of 200 mappings.
- **Previously known?** Project experiment. This tests a choice between supplied alternatives. [Source and method](choice/protocol.md)

### [Does the paired word result isolate modular arithmetic?](choice/README.md)

- **The interval for equality and remainder features alone includes zero.** With richer spelling controls the probability gain remained but the gain in accuracy disappeared.
- **Statistical significance** · Post-result comparisons. The modular and equality features saved .000848 bits, interval −.000052 to .001800.
- **Previously known?** Sensitivity analysis. Author transfer also gave an interval containing zero. [Source and method](choice/README.md)

### [Is the 320-word dotless passage distinctive elsewhere?](prayer-witness/dotless.md)

- **No other 320-token window met this restriction.** BB00432 has 141 distinct forms across the restricted portion under the stated spelling convention.
- **Statistical significance** · Descriptive scan. The 3,805,591 overlapping comparison windows are dependent.
- **Previously known?** Previously described. A Persian source describes the prayer and exceptions. The public scans differ in wording. [Source and method](prayer-witness/dotless.md)

## Nineteen pairs and the Long Healing Prayer

### [Where else do nineteen rows of nineteen words have two changing positions?](nineteen/README.md)

- **Only BB00116 met the single-paragraph rule.** Across breaks, the rule also found the Red prayer and the Long Healing Prayer.
- **Statistical significance** · Fixed search following discovery in BB00116. Three records in 12,309, with no matches above 19 through size 40.
- **Previously known?** Priority open for this comparison. The manuscript shows running prose. The regular pairs are interrupted by a longer one. [Source and method](nineteen/square-plan.md)

### [Can the past verb give the exact future verb in each pair?](nineteen/README.md)

- **The mechanical spelling change recovered 13 of 19.** It gave six of seven and seven of twelve forms in the two runs.
- **Statistical significance** · Retrospective check. All nineteen answers had been seen.
- **Previously known?** Ordinary Arabic verbal morphology. Additional morphological choices remain. [Source and method](nineteen/witness.md)

### [Do the two forms of Muqtadir match counts in the Long Healing Prayer?](nineteen/README.md)

- **744 and 775 in the Reference Library Arabic under a specific convention.** The article adds 31, equal to the introduction and short coda combined.
- **Statistical significance** · One post hoc nested comparison. No discovery p-value is justified. The Báb refers to recitation of two verses.
- **Previously known?** Nineteen-word verses previously reported. Pschaida documented the regular verses. Priority for the numerical comparison is open. [Source and method](nineteen/healing-editions.md)

### [Do both Long Healing Prayer counts hold across copies and word divisions?](nineteen/healing-editions.md)

- **Both counts change.** One longer printed form gives 763 and 794. Two manuscripts have 36 and 40 full responses.
- **Statistical significance** · Direct comparison. Joining the standalone conjunctions gives 666 and 697 in the Reference Library edition.
- **Previously known?** Different versions already known. The comparison plan followed discovery of the counts. [Source and method](nineteen/healing-plan.md)

## Two positions, the alphabet and the paired Friday prayers

### [Can the Red prayer’s two letter positions detect another ordered sequence?](nineteen/lights.md)

- **The primary rule located the Green prayer.** Each position supplies 27 correct initials in each prayer. The mismatches differ.
- **Statistical significance** · Fixed comparison with overlapping windows. Ten qualifying windows in Green, none in 8,173 Bahá’u’lláh windows.
- **Previously known?** Alphabet known. The wider search also found recurring word forms in the summary of the Book of Names. [Source and method](nineteen/double-plan.md)

### [Can the opening formula locate the sequence in Yellow and White?](nineteen/lights.md)

- **Both opening predictions missed.** The two prayers have a longer opening.
- **Statistical significance** · Exact text check. Neither matched the required start.
- **Previously known?** Derived from Red and Green. A subsequent ending rule works on all four prayers. [Source and method](nineteen/colors-plan.md)

### [Does a word before a common marker reproduce the abjad alphabet elsewhere?](nineteen/lights.md)

- **No external record reached 26 letters under the rule.** The four development prayers supplied 109 of 112. The best outside result was BB00681 at 23.
- **Statistical significance** · Fixed score threshold. The two nineteen-letter formulas also fell short. No Bahá’u’lláh record gave enough merged endings.
- **Previously known?** Exploratory search. The single-word scan gave 1,115,331 alphabet comparisons outside the four prayers across both authors. [Source and method](nineteen/anchor-plan.md)

### [Can the five departures in BB00681 predict the later named letters?](nineteen/lights.md)

- **All five named letters matched the recorded predictions.** The explicit series gives all 28 letters in Eastern abjad order.
- **Statistical significance** · One sequence with dependent answers. The five checks were selected from the weaker attribute sequence.
- **Previously known?** Known alphabet and catalogue opening. The answers confirm an order within one prayer. [Source and method](nineteen/affirmation-plan.md)

### [Do affirmation titles imply forward order and negation titles reverse order?](nineteen/lights.md)

- **None of fourteen met the specified order and threshold.** One negation prayer gives all 28 letters in forward abjad order.
- **Statistical significance** · At least 26 letters required. Missing markers can shift later entries. BB00127 uses a different alphabet order.
- **Previously known?** Project hypothesis. This result is specific to the stated name list and paragraph extraction. [Source and method](nineteen/affirmation-plan.md)

### [Does the attribute before a relative pronoun predict the letter after dhát?](nineteen/friday.md)

- **55 correct predictions and 39 abstentions in six further Báb records.** All attempts came from two related day texts. One Bahá’u’lláh paragraph qualified but gave no prediction.
- **Statistical significance** · Related texts, no independent probability. Using the marker ḥarf instead gave 1 of 54 and 0 of 5 attempts across the two authors.
- **Previously known?** Derived from named prayers. The first pass retained one marker per paragraph. [Source and method](nineteen/attributes-plan.md)

### [Do letter and attribute exchange places in the companion Friday prayer?](nineteen/friday.md)

- **26 of 28 initials agreed after reversing the positions.** The named alphabet proceeds forward in both prayers. The overlapping excerpt gave nine of nine.
- **Statistical significance** · Reached both initial thresholds. Excluding visible examples gave 25 of 27 and 8 of 8.
- **Previously known?** Prayers previously catalogued. The order comparison uses the Arabic headings. Its priority is open. [Source and method](nineteen/mirror-plan.md)

### [Does the day prayer supply the complete Arabic attribute on the eve?](nineteen/friday.md)

- **17 of 28 complete forms and 8 of 9 in a related excerpt.** The longer comparison missed its 24-word threshold. The shorter met its eight-word threshold.
- **Statistical significance** · Related readings. The excerpt overlaps the full prayer. Excluding examples gave 16 of 27 and 7 of 8.
- **Previously known?** Derived from the day wording. Initial agreement permits different words. [Source and method](nineteen/mirror-plan.md)

### [Does the apparently missing ‘ayn petition occur between sīn and fāʾ?](nineteen/friday.md)

- **Both the expected letter and attribute appear.** The manuscript and PI paragraph 17 agree. The original calculation took only one marker per paragraph.
- **Statistical significance** · Direct image check. Segmenting again at the invocation gives all 28 rows.
- **Previously known?** Extraction issue. The row was already present in the transcription. [Source and method](nineteen/mirror-plan.md)

## Six prayer headings, alphabetic visitations and word predictions

### [Do the third prayer’s petitions reproduce all six headings in BB00038?](letter-streams/six.md)

- **Nineteen paired initials spell the six names in order.** A second reading of Princeton 194v–195r agreed on all 38 initials. The six headings provide the word breaks.
- **Statistical significance** · Documentary comparison after a search. This is one example with repeated subjects. The two halves are dependent.
- **Previously known?** The names and their nineteen letters were known. The correspondence to the six headings was noticed after the search. Priority and the origin of the headings remain open.

### [Do 38 written verbs yield two complete alternating readings?](letter-streams/six.md)

- **One complete reading and one missing ʿayn.** There are 37 written verbs. One attribute follows اللهم directly. Both expected paired transitions appear, with uncertainty in one spelling. One predicted elative differs.
- **Statistical significance** · Exact count missed. The 19 odd positions succeed and the 18 even positions miss the thirteenth letter.
- **Previously known?** Image forecast. The PI paragraph supplied an initial sequence with four singletons. The prediction was recorded before reading the copy.

### [Can a marker in one passage spell dispersed words elsewhere in the same work beyond the example used to design the search?](letter-streams/README.md)

- **No additional record matched.** All 19 overlapping hits belong to BB00038. Of 11,661 BH records, 6,112 had a usable stream and none matched.
- **Statistical significance** · Exhaustive within the stated conditions. At least three complete words, fourteen letters and seven distinct characters. Contributing word positions had to be disjoint.
- **Previously known?** Method derived from the six prayers. The expected result in BB00038 serves as a positive control. Other grammatical relations remain open.

### [Do stable markers yield long readings attested as consecutive words in a reference text?](letter-streams/README.md)

- **No match in 3,504 reserved BH records.** The development search found alphabets, invocations and familiar phrases. The sole development BH record with hits was BH01570.
- **Statistical significance** · Overlapping starts in three searches. The reserve had 1,404,600 direct starts and 1,044,149 starts under each run rule. Unattested sentences are outside this search.
- **Previously known?** Known textual sequences. Repeating a letter or naming it outright can produce the same match many times.

### [Can alphabetic rhymes distinguish the visitations without a repeated greeting?](letter-streams/visits.md)

- **Three known records pass and no fourth reaches the cutoff.** BB00166, BB00185 and BH01570 score 12 or 13 of the first 13 positions tested, then 12 of 12. The next highest early score is seven.
- **Statistical significance** · Discovery and recovery of controls. None of 12,309 other records qualified for the later-word predictions.
- **Previously known?** Letters are explicit in titles and texts. The rule was developed from these three texts. The comparison establishes their exceptional coverage within the collection.

### [Do corresponding alphabetic sections predict identical terminal words?](letter-streams/visits.md)

- **One of 56 exact endings after editorial alignment.** The literal split in the Báb texts mostly returns the final response. The only precise match after realignment is المستغاث.
- **Statistical significance** · No matching terminal pair. Seven and four terminal words respectively occurred somewhere inside the corresponding sections.
- **Previously known?** Shared rhyme expected. Shared epithets occur with different partners. Vocabulary is constrained by the ending.

### [Do the two copies of BH01570 have the same transition from qāf to wāw?](letter-streams/visits.md)

- **Four whole rhyme sections and part of qāf differ.** INBA 73 p. 60 goes directly from صاحب يوم الطلاق to ثم عليك يا رافع العلو. Majlis 210461 pp. 177–178 includes kāf, lām, mīm and nūn.
- **Statistical significance** · Direct image comparison. The corresponding interval has 103 tokens in the digital text.
- **Previously known?** Two catalogued copies. The difference does not establish which form is earlier.

### [Can an address predict the final two letters of a different word in the next phrase?](parallel-composition/README.md)

- **11 of 93 against 2.25 expected.** The 11 matches use ten distinct pairs. Four other addresses repeat in full.
- **Statistical significance** · Exact one-sided p = .00000106. The comparison permutes addresses within opening formulas. Its threshold was .01 with at least five distinct pairs.
- **Previously known?** Rhyme is familiar. The result concerns spelling in specified openings. Related records and conventional phrases may contribute.

### [Does knowing the address improve prediction of the complete later word?](parallel-composition/README.md)

- **15 correct against 12 for the formula alone.** The two methods had shared coverage on 65 reserved examples.
- **Statistical significance** · Paired p = .345. On disagreements the address won 14 and lost 11.
- **Previously known?** A secondary comparison. The previously uniform six Javád examples did not predict the reserved Javád target.

### [Does the same address echo reach backward into the preceding invocation?](parallel-composition/README.md)

- **None of four comparisons passed.** In 792 reserved records there were 22 ending matches against 14.50 expected.
- **Statistical significance** · Ending p = .02895 against .0025 required. Exact match, initial pair and abjad equality also missed their thresholds.
- **Previously known?** Companion comparison. This sample definition differs from the test of the next phrase.

### [Does blessing number n predict the opening of salutation n in BB00678?](bab-structure/README.md)

- **Nine of fourteen later words matched.** Each prediction used the first blessing list. Another prediction matched after one substitution from MKI 4515.
- **Statistical significance** · Stated descriptive minimum met. All other cyclic shifts of the fourteen guesses scored zero. The familiar month order scored one.
- **Previously known?** Devotional lists and word formation are familiar. First five examples were visible. Linguistic judgment entered the construction of the Arabic forms.

### [Does the BB00057 gap require both الملك with dāl and العلاء with sīn?](bab-structure/README.md)

- **The dāl pairing is present but the second noun differs.** The two available readings have المن before the final sīn.
- **Statistical significance** · Partial confirmation. The dāl missing in the digital text can be supplied from the written opening.
- **Previously known?** Recorded forecast against images. This supports a missing petition, with a limit to the calendar analogy.

### [Can the outer words of the two short lines in the Book of Five Modes predict what stands between them?](panj-forms/README.md)

- **Both predicted middle forms appear in print.** المشتمخ and المبتهج are visible on pp. 370–371. The printed text could be the source of the digital one.
- **Statistical significance** · Two selected cases. In the 80-line continuation, the simple pattern predicted both later forms in 55 of 73 eligible digital examples.
- **Previously known?** Ordinary Arabic derivation. The line selection was made before opening the scans. The result addresses differences in wording.

### [Do the next sections repeat sixteen endings under each of two suggested formulas?](panj-forms/README.md)

- **Neither series appeared.** There were no matching introductory formulas at the beginning of the specified paragraphs. The conditional comparison has no aligned rows.
- **Statistical significance** · Both location predictions failed. Each proposed run scored zero of sixteen predicted positions.
- **Previously known?** Prompted by a passage on derivation. The two adjacent lists of 60 and 59 also do not support the proposed reading at position 52 of the latter.

## Orders of divine attributes and the stages of creation

### [Does the new ولله series in BB00296 continue in the calendar order?](paired-invocations/README.md)

- **None of fifteen later positions matched.** The next selected word was الامر. Five later positions were present, and the other ten were missing.
- **Statistical significance** · Exact forecast missed. The other three proposed orders also scored zero.
- **Previously known?** Familiar four-name opening. The repeated formula gave no reliable evidence for the rest of the calendar.

### [How far does each of four orders of attributes run without interruption?](paired-invocations/README.md)

- **Nineteen positions in the Báb and four in Bahá’u’lláh.** After removing four sources, BB00011 and BB00096 still have complete calendar runs. The seven-position cutoff missed shorter quotations.
- **Statistical significance** · Maximum across texts and four orders. Randomizing the positions of the four lists jointly gave p = .0001 for each BB sample and .4189 for BH.
- **Previously known?** The devotional calendar is established. The comparison measures liturgical order and cannot establish additional meaning.

### [Do the first seven names identify the later words of the alternate blessing list?](paired-invocations/README.md)

- **Eight of 35 attributes in three visitations.** Seven were exact written forms with the article. Standard calendar order scored zero at those positions.
- **Statistical significance** · Below the required 75 percent. A separate 44 calendar continuations gave 67 of 462 positions. Missing positions counted as failures.
- **Previously known?** Alternative list from BB00678. Shared prefixes often have different continuations and sometimes end early.

### [Do eight noun and modifier pairs transfer to two other prayers after Will?](paired-invocations/README.md)

- **Three of sixteen complete pairs.** The first three pairs matched in BB00435. The specified من wording missed the entire list in BB00451.
- **Statistical significance** · Exact word comparison. Changing the grammar to a conjunction uncovered related lists afterward. The original score is unchanged.
- **Previously known?** Form based on BB00395. The fourteen prayers form one related cycle.

### [Does the earlier divine attribute in BB00395 read قدرك before the later قدرتك?](paired-invocations/witnesses.md)

- **Princeton and Collection 3 support both forms.** The corresponding adjectives have masculine and feminine endings. The first reading in INBA remains less clear.
- **Statistical significance** · Direct manuscript comparison. The prediction combines the sequence of creation stages with ordinary grammatical agreement.
- **Previously known?** Both contributing lists were already known. The forecast addresses an ambiguous digital form. Priority has not been established.

### [Does the decree appear between measure and permission in both copies of the Káẓim prayer?](paired-invocations/witnesses.md)

- **One of the two copies includes it.** Collection 3 p. 77 has قضائك while INBA 58 p. 109 proceeds directly to اذنك. Neither inserts بداء.
- **Statistical significance** · The prediction for both failed. A difference of reading alone cannot determine which came first.
- **Previously known?** Order predicted from the seven stages. The sources require separate records of the variant.

### [Does the sequence of seven stages return to Knowledge and Power outside the fourteen prayers?](paired-invocations/README.md)

- **The only further match overlaps extensively with a development prayer.** BB00261 shares 577 aligned words with BB00257 after excluding the entire selected paragraph in both. The two BH examples return to Persian prose.
- **Statistical significance** · No independent confirmation. The search covered 637 further BB records and 11,661 BH records. Two examples within the cycle suggested the test.
- **Previously known?** The two lists were familiar separately. The proposed combination remains confined to related sources. Two inventory numbers do not establish independence.

## Related texts and the order of the Qayyúmu’l-Asmá’

### [How often do inventory records share enough consecutive wording to compromise a test split?](text-families/README.md)

- **283 links among 12,312 records under the main rule.** At least fifteen uncommon seven-word strings must cover 30% of the smaller set. The other two rules give 183 and 58 links.
- **Statistical significance** · A descriptive screen with known controls. All three positive controls linked. One anthology can connect otherwise distinct works.
- **Previously known?** Parallel texts and collections are familiar. The project supplies group labels and direct edges for future split checks.

### [Does withholding related records erase the earlier address ending result?](text-families/README.md)

- **10 of 92 endings remain correct after removing one test row.** BH03587 and BH10972 connect through BH00022 despite sharing no seven-word string directly.
- **Statistical significance** · Conditional upper tail .00000422 with 2.045 expected. The original test had 11 of 93 correct. The two stricter thresholds remove no rows.
- **Previously known?** Recheck of a previously measured rhyme effect. The same data were reused. This gives no independent evidence about new words.

### [Which long passages occur in records with both catalogue prefixes?](text-families/README.md)

- **105 stretches across 62 pairs, with ten short differences flanked by matches.** The longest exact match is a 145-word quotation in the Book of Wonder. Cross-prefix matches span 24 BB and 30 BH records.
- **Statistical significance** · No inferential test. The 21-word minimum, coordinate pairs and all qualifying gaps are retained. Quotations and prayers contribute.
- **Previously known?** The quoted passages are already accessible. The comparison identifies variants to check against source images.

### [Can a quotation resolve readings in three selected source comparisons?](text-families/witnesses.md)

- **Evidence for the separate word حيث and two contrasting prayer prepositions.** The fish gloss failed. A printed version has من الحد حيث but the earlier pronoun differs. INBA 86 and 92 preserve near-identical prayers.
- **Statistical significance** · Selected comparisons with mixed outcomes. Readings were predicted before the images, after both digital versions were seen. Uncertain handwriting remains unscored.
- **Previously known?** Existing editions supply these readings. The records BB00577 and BH08307 should be grouped. Their catalogue differences alone do not settle authorship.

### [Does the apparent jump from chapter 4 to 18 reverse at the expected location?](text-families/order.md)

- **The standard file repeats image 34 at 14 and supplies the missing passage at 239.** Matching the original and rescan recovered the text from the additional leaves. The prediction of absence from the first file also failed.
- **Statistical significance** · Direct documentary comparison. Four of six proposed repetitions at offset twenty held. All three predicted exceptions differed.
- **Previously known?** The Afnan Library already supplies both scans and the typescript. The project relates all 232 logical pages to scan images and inventory anchors.

### [Does Qur’ánic sequence place the long address only at the end of chapter 53?](text-families/endings.md)

- **Princeton and Bayanic both give it in chapters 50 and 53.** INBA 3 gives it in 53. In BB00002 the two passages differ by one letter in 465 after normalization and removal of spaces.
- **Statistical significance** · The prediction required both placements. Both photographed witnesses contradict the exclusion of chapter 50. Their ancestry is unresolved.
- **Previously known?** Both digital readings predate the test. No priority or intentional doubling can be inferred from this comparison.

### [Does a closing paraphrase anticipate the next chapter five more times?](text-families/endings.md)

- **Zero of five word pairs came one chapter early.** The ordinary order fits four clear readings and one with cramped lettering. The paraphrase at 53 also ends 54 in two copies.
- **Statistical significance** · A fixed four-line comparison with the unshifted order. A second reader checked the manuscript boundaries without the target list. The earlier appearance is a repetition.
- **Previously known?** The words are known from other versions. This test concerned the location of existing language.

## Scriptural echoes, literary devices and parallel readings

### [Can changes learned from other Qur’ánic verses restore an interior word?](quotation-windows/README.md)

- **7 of 72 changes correct against 63 source matches.** Six spelling differences and one conjunction. The relevant change of verb is outside the mask.
- **Statistical significance** · Corrected one-sided probability 1. Restricting group, source word and surah gives two wins and six losses.
- **Previously known?** Reworked allusions are known. The test measured transfer to new source positions.

### [Do four source words predict how the following word changes?](quotation-windows/README.md)

- **4 of 97 changes correct against 58 source matches.** All four changes are orthographic.
- **Statistical significance** · Corrected one-sided probability 1. Two wins and ten losses after removing repeated groups, source words and surahs.
- **Previously known?** Scriptural quotation is familiar. The project tested the following word separately.

### [Does the longest unique word in skipped verses occur between two quotations?](quotation-windows/README.md)

- **One eligible test and no hit.** Neither control matched either.
- **Statistical significance** · All rotations tie. Only BH00095 paragraph 23 qualified.
- **Previously known?** Ordered echoes occur elsewhere. Sparse coverage prevents a broader conclusion.

### [Do naturally ordered symbol streams contain complete permutation tables or Latin squares?](reordered-sets/README.md)

- **No such tables in 572,432 streams.** Tested all orders on three and four symbols and Latin squares from four to nineteen.
- **Statistical significance** · Exact screening only. The compiled search passed synthetic controls.
- **Previously known?** The mathematical objects are familiar. The test used markers in both authors.

### [Do ordered pairs cycle systematically through all combinations?](reordered-sets/README.md)

- **One complete circuit after ثم بما.** Twelve edges in BB00003 connect four initials.
- **Statistical significance** · 1.666 circuits expected in discovery under within-stream shuffles. 49,362,824 starts. The reserve had no eligible starts for this marker.
- **Previously known?** Euler circuits are known. The marker and start were found by scanning the texts.

### [Are words of entirely dotted and entirely undotted letters unusually likely to alternate?](dotted-verse/README.md)

- **Maxima of 21 letters in each corpus.** One sequence lists letter names. The other depends on final yā.
- **Statistical significance** · At least 51 of 99 shuffled maxima equal or exceed each observed value. The spelling convention affects both maxima.
- **Previously known?** Bahá’u’lláh names khayfāʾ. This screen measures normalized letters.

### [Does alternation of dotted and undotted letters yield extended new language?](dotted-verse/README.md)

- **All six 36-letter continuous BH maxima are the same invocation.** Nine repeats of ای رب account for this result.
- **Statistical significance** · Minimum adjusted fraction .08. Both shuffles break the repeated invocation.
- **Previously known?** Raqṭāʾ is a traditional device. The study checked word joins and alternate spellings.

### [Are extended palindromes exceptional at word boundaries?](dotted-verse/README.md)

- **Maxima of eleven letters in BB and nine in BH.** The BB phrase repeats a noun with a prefix.
- **Statistical significance** · At least 71 of 99 controls reach the observed maximum. Reversals require two words and four distinct letters.
- **Previously known?** The device is named in BH00564. The screen preserves paragraph boundaries.

### [Can two three-word boundaries restore a missing phrase of unknown width?](parallel-gaps/README.md)

- **2,585 exact hits across 87,652 artificial gaps.** There were 5,350 proposals from other record groups. Every success has a literal parallel.
- **Statistical significance** · Descriptive restoration benchmark. 1,063 hits were at least three words. Shared passages limit independence.
- **Previously known?** Textual parallels are familiar. The project also supplied exact length to the one-sided rivals.

### [Do parallel texts supply readings at printed ellipses?](parallel-gaps/README.md)

- **Two short readings supported, one long miss and one unresolved.** Images support جان and منك اقدمه. A repeated declaration is absent.
- **Statistical significance** · Selected image checks only. Four of 44 proposals inspected. No accuracy estimate for the rest.
- **Previously known?** The readings are present in extant witnesses. The comparisons identify source locations for inventory gaps.

## Two alphabets, an unnamed epithet and a quotation in the Seven Valleys

### [Does choosing the alphabet for each prayer restore the entire missing attribute?](second-alphabet/README.md)

- **2 of 8 confirmed, tied by a single alphabet.** Seven readings support the initial and one is disputed. Neither predicate matched.
- **Statistical significance** · Six and a lead over all controls required. Immediate neighbors gave one and abjad alone gave zero.
- **Previously known?** Alphabetic prayers are familiar. Ten forecasts were saved before the page checks.

### [Does lām-alif have a separate petition between hā and yā?](second-alphabet/README.md)

- **Present in Miscellaneous B, variable in INBA 6007C.** BB00180 shows an earlier lām, a later lā and the corresponding attribute.
- **Statistical significance** · Two strict label predictions failed before this check. One prayer lacks the middle petition and one has a doubtful lām.
- **Previously known?** The longer alphabet is historical. The study compares four endings.

### [Can the difference of five identify the unnamed shadow of the Merciful?](shadow-words/README.md)

- **الرجيم was predicted and is already explained in print.** One of the two single substitutions is attested in the comparison vocabulary.
- **Statistical significance** · One stated riddle. Eleven forms meet the numerical condition alone.
- **Previously known?** Published by Rádmihr. The verse and familiar epithet also give semantic clues.

### [Does Bahá’u’lláh explicitly link the two epithets by the same operation?](shadow-words/README.md)

- **One nearby pair, no transformation.** BH03895 closes a warning with divine epithets.
- **Statistical significance** · All 12,312 records searched. Same paragraph within forty words under selected prefixes.
- **Previously known?** Both expressions are traditional. One passage survives in two reproductions.

### [Do the two rarest eligible words from a broken verse reappear in order after eight words?](unfinished-verses/README.md)

- **2 of 2,261 BH pairs, both quotations.** No isolated success remained.
- **Statistical significance** · All three paired tests tie. Thirty-three trials remained after controlling for prior exposure, dependence and length.
- **Previously known?** Quotation and commentary are familiar. The comparison predicted a delayed ordered pair.

### [Where is the passage quoted near the start of the Seven Valleys?](unfinished-verses/README.md)

- **A close parallel in Letter III of the Fifteen Letters.** Both online transcriptions have the prose and the same three Qur’ánic fragments.
- **Statistical significance** · Documentary lead only. The genealogy of the transcriptions and their manuscript readings remain open.
- **Previously known?** Attribution to Gílání already published. Lambden had distinguished a different work of similar title.

### [Does the later series from Joseph predict Arabic in the Valley of Search?](unfinished-verses/README.md)

- **No exact four-word matches.** The transition to Love evokes the scent of Joseph in Persian.
- **Statistical significance** · Six selected source segments. The theme was familiar before scoring.
- **Previously known?** Joseph imagery is known. No Arabic sequence was recovered.

### [Do four images in reverse order persist after the quotation across two further witnesses?](unfinished-verses/README.md)

- **INBA 33 supports the sequence, Princeton 19 lacks the middle lights.** INBA 35 skips this section. The edition includes the four terms.
- **Statistical significance** · Selected after seeing the parallel. Only BH00047 contains all four selected word families within forty words.
- **Previously known?** The quoted verse reversal was known. The continuation is a candidate literary echo.

## Four copies of the Seven Valleys, the Fifteen Letters and linked clauses

### [Does the NLI preamble include the whole quotation and the lights of the Essence?](third-letter/README.md)

- **The passage is absent.** A different explanation, ending in Q 6:103, appears in the margin.
- **Statistical significance** · One new page comparison. The British Library check remains pending.
- **Previously known?** Two opening forms were already known. No date can be assigned to the marginal note from the image alone.

### [Can the address at the opening predict the sparrow at the end?](third-letter/README.md)

- **Both short copies also contain the sparrow.** All four have five instructions after a first farewell.
- **Statistical significance** · Two of four predictions of presence or absence succeeded. Always keeping the bird gets all four. The exact second imperative in INBA 33 is less clear.
- **Previously known?** The printed ending is known. The four manuscripts may be related.

### [Does a short opening predict spelled names of the sparrow’s five letters?](third-letter/README.md)

- **One of two predictions correct.** NLI and Princeton both use single-letter labels.
- **Statistical significance** · Single letters everywhere give two of two. The two INBA copies supplied the proposed contrast.
- **Previously known?** Letter interpretation is explicit. Only INBA 35 spells out all five labels among the four checked.

### [Do the doctrinal and legal cautions recur across the four copies?](third-letter/README.md)

- **Both occur in all four.** The phrase about ascent and descent differs in NLI 32.
- **Statistical significance** · Eight of eight phrase checks and three of four neighboring controls. One short reading omits the ascent at f. 72r.
- **Previously known?** The warnings are published. No generalized removal can be inferred.

### [Can the three variant readings and continuation identify the Arabic version of Letter III?](third-letter/sources.md)

- **The Sulaymān print agrees at three loci and in all four subsequent images.** An equivalent passage appears in Persian Letter II.
- **Statistical significance** · Common descent remains possible. The version ascribed to ‘Alī al-Muttaqī is unresolved.
- **Previously known?** The first Arabic web text supplied the variants. No dated exemplar has been identified.

### [Does adding one to the Persian letter number identify the Arabic passage?](third-letter/sources.md)

- **One success in eleven after the first three.** The wraparound also fails. Two Persian pages are missing.
- **Statistical significance** · Unshifted order gives zero of eleven. Only the two specified verse locations in order qualify.
- **Previously known?** The initial three pairs were exposed. The revised correspondence table is retrospective.

### [Can two verse references carried over from the Fifteen Letters predict a third?](third-letter/sources.md)

- **Zero of 170 outside the Seven Valleys.** The only qualifying triple in a broader search also belongs to the known passage.
- **Statistical significance** · 125 proposals in fifteen BB records and 45 in twenty-two BH records. A following alternative gives 36 hits, all continuing Q 24:35.
- **Previously known?** One quotation was already identified. The control includes six shared three-word sequences entirely between quotations.

### [Can the next link in a chain of clauses predict a word in another group?](word-chains/README.md)

- **Three of eleven, two of eight retained.** Copying the word two positions back gives exactly the same successes.
- **Statistical significance** · Adjusted paired sign probability 1. Eight successes and superiority to all controls required.
- **Previously known?** Repeating verbs and names are familiar. The short control was checked after scoring.

### [Do three matching pairs in reverse order predict a fourth?](word-chains/README.md)

- **Zero of ten proposals.** Seven distinct group and word rows remain. The forward control scores two.
- **Statistical significance** · Adjusted paired sign probability 1. The distinct set alone cannot meet the eight-hit threshold.
- **Previously known?** Flexible reversals often reflect periodicity. The six longer descriptive paths in reserve all come from one list.

### [Does the printed Book of Five Modes preserve the alternating run of thirteen and twelve?](word-chains/README.md)

- **The page shows fifteen and fourteen.** An independent count and an online text agree with the page.
- **Statistical significance** · Single passage with possible textual dependence. The proposed count of thirteen depends on the transcription.
- **Previously known?** The inventory informed the forecast. No inference about a sum of nineteen survives this check.

## Numerical readings, letter points and an explicit comparison of two names

### [Can a known sum restore the points of an intact name?](letter-points/README.md)

- **132 of 162 ambiguous shapes had a unique reading.** The agreeing names contain the right solution by selection. Three more names needed no choice.
- **Statistical significance** · A constrained benchmark. Each of ten nonzero row rotations returned zero exact readings.
- **Previously known?** Eastern abjad and the printed table are known. The enumerator tests uniqueness under fixed groups of letters.

### [Do unique repairs in the inconsistent cells match the other transcription?](letter-points/README.md)

- **Neither of two proposals agrees.** 37 cells have no solution, two give ties and three are ineligible. One proposed reading is also inconsistent with Princeton 2.
- **Statistical significance** · No independent restoration. An incorrect single answer also occurs in the rotations.
- **Previously known?** The two transcriptions may share an exemplar. The physical copies leave the points at 3.2 ambiguous.

### [Does the shift of twenty persist in the Princeton grid?](letter-points/witnesses.md)

- **Nine clear matches and four tentative ones.** At 15.7 the predicted 920 accompanies the name. The printed numeral is 930.
- **Statistical significance** · One additional grid. The exact onset remains uncertain. The minus-four control has two possible misses.
- **Previously known?** The series was identified in the printed table. Repeated addition could propagate an initial change.

### [Do the names continue around a separate figure in the predicted order?](letter-points/witnesses.md)

- **No matching image identified.** Two incomplete grids give no access to a full column. The nearby stars are catalogued separately.
- **Statistical significance** · No word sequence scored. The two column forecasts remain open.
- **Previously known?** The appendix describes photographs. The rectangle does not establish a reading order through a pentagram.

### [Can two ways of totaling nineteen recover the last letter of the Point?](two-counts/README.md)

- **The forecast tāʾ appears in Princeton 2.** The letters also agree with the published Cambridge transcription. The inventory ends in rāʾ.
- **Statistical significance** · Two of 28 endings satisfy both sums. The final mīm also works. The spelling of the word favors tāʾ.
- **Previously known?** An existing reading. The counts differ by multiples of nine because of decimal carries.

### [Do two reduced counts predict the other written totals?](two-counts/README.md)

- **304 succeeds and 454 misses.** The two commentary passages instead give 304 and 328. The explicit three differences in BH00060 require full values.
- **Statistical significance** · One of two masked full totals. The digit sum 13 does not distinguish 454 from 328.
- **Previously known?** MacEoin discussed the seven. Some excerpts were previously known. The expanded spelling in BB00247 also failed.

### [Are the four words paired with the seven letters explicitly the basmala?](two-counts/nine.md)

- **No exclusive identification.** The formula has the right order. Four words of creation occur with seven letters in the same commentary.
- **Statistical significance** · 27 word or ordinal flags and 239 letter flags. The devotional formulas offer a further meaning of four words.
- **Previously known?** MacEoin left the four words open. Different sets fit the stated number.

### [Does the Báb ever name the nine between two cognate forms?](two-counts/nine.md)

- **The inventory explicitly compares العالم and العليم.** BB00003 paragraph 5376 names nine in the same context as 28 letters and the One.
- **Statistical significance** · A documentary lead. The first screen reached the paragraph through a different pair. A page witness remains necessary.
- **Previously known?** The forms and the nine in another pair were known. This identifies one explicit comparison in the transcription.

### [Does the explanation transfer to a new document with one of four forms?](two-counts/nine.md)

- **No additional explicit explanation.** Of fourteen candidate pair analyses with changed stems, three were exposed, ten had false numeral matches and one concerned a period.
- **Statistical significance** · Descriptive concordance. The equal-value controls include a genuine year near unrelated words.
- **Previously known?** The prayer changes a letter in a different position. No explicit instruction to substitute letters emerged.

### [Can the exact six-word promise locate its source in the Báb’s texts?](two-counts/readings.md)

- **No exact BB match.** The shorter ending has eighteen BB and twelve BH occurrences. All four new BH quotation flags refer to nine.
- **Statistical significance** · Repeated quotations. The known Arabic Bayán parallel has an article in this transcription.
- **Previously known?** The promise and its source were documented. The count is sensitive to articles and pronoun placement.

### [Which witnesses use the definite article in Arabic Bayán VI.15?](two-counts/readings.md)

- **One of two article forecasts succeeds.** Both INBA copies have the article. The later Bayanic check agrees with the shorter quoted form.
- **Statistical significance** · Independent reading of the key word. Some preceding letters remain uncertain. The history of the copies is unresolved.
- **Previously known?** The passage is already published. A difference in wording cannot identify a specific exemplar.

## The Book of Names across two lists and three collections

### [Where does the Báb compare two names with nine?](last-gate/nine.md)

- **A numbered witness places the passage at XV.12.** The prayers and reference to eleven years accompany the pair. The Princeton XIX.18 extract instead ends with the rooms of paradise.
- **Statistical significance** · Documentary comparison. E 1–10 and 106–117 separate the two openings. The first noun and closing phrase have variant readings.
- **Previously known?** Browne already listed the names by gate. The comparison corrects the working location. The numbered text has no extraction rule.

### [Does the 361-verse series locate openings in the long Book of Names?](last-gate/README.md)

- **119 names and 85 triplets match their addresses.** Among 176 headings, 77 match both features. Thirteen names match one gate later, all in unit VI.
- **Statistical significance** · Descriptive controls. All 18 whole-unit shifts give zero matches. Transposition gives six name matches.
- **Previously known?** The short series is catalogued as a summary. The works are related. Neither derivation from these particular copies nor priority is established.

### [Does the one-place displacement identify a lost section boundary?](last-gate/README.md)

- **A gap within paragraph 2339.** Both numbers skip one across Princeton images 284–285. Bayanic D 7 shows gate VI.2 with the predicted epithet and D 140–141 shows VI.19.
- **Statistical significance** · Two readers checked separate features. The predicted complete section in PI failed. The Princeton heading has no final gate number.
- **Previously known?** The witnesses are catalogued. Priority for this join is open.. The available images have a gap. The physical volume has not been examined.

### [Is the projected expansion of nineteen prayers written out in five-word clauses?](last-gate/extracts.md)

- **No written square found.** One other nineteen-clause run, with ten exact pairs in place. The best alternative rotation has two. A five-clause run changes the verb.
- **Statistical significance** · Fixed screen. No additional exact list with unrestricted first three words.
- **Previously known?** A passage explicitly counts nineteen. Versions differ in their written counts.

### [Which parts of the Book of Names appear together in the Princeton prayer extract?](last-gate/extracts.md)

- **Six source locations in nine paragraphs.** Two tied gate scores in paragraph six resolve into matches on opposite sides of a proposed join. Its exact boundary remains unclear.
- **Statistical significance** · Direct parallel passages. The continuation forecast failed in the three targeted paragraphs and both neighbors.
- **Previously known?** The catalogue already lists excerpts. The mapped sources need not have been assembled by the author.

### [Does a verse named by purpose recover a fixed six-word lead-in and its triplet?](last-gate/extracts.md)

- **Zero of four complete predictions.** Two of four openings have the expected final three words. The verse on beauty appears at I.9 instead of I.4.
- **Statistical significance** · Related verses. Only two of five target names appeared outside the two main works.
- **Previously known?** Names and repeated formulas are known. The exclusive identification of the cited book is open.

### [Does a second rare anchor in a distant passage predict the next six words?](last-gate/extracts.md)

- **Three of 34 against four for a shorter prompt.** Two BB and one BH successes. A match in the Tablet of Joseph is equally predictable from the final three prompt words.
- **Statistical significance** · No overall gain. Three rules for selecting the second anchor without seeing it scored zero. The design selects for jumps.
- **Previously known?** Shared passages are known. At most one test per record pair. The two anchors do not supply a way to choose the source.

## The eleven stages, the prayer of al-ʿAdīla and the reading of two names

### [Can we identify the unnamed prayer from death to resurrection?](one-and-he/README.md)

- **Al-ʿAdīla named with the same eleven ranks.** Berlin 3655 f. 151v names the prayer with both boundaries and the roots and branches. Folio 117v gives the opening assertion.
- **Statistical significance** · Textual evidence. Two texts in one volume and a parallel direction in INBA 29.
- **Previously known?** The prayer and texts are known. The identification is strongly supported. Priority is open.

### [Is the reference an eleven-word span from death through resurrection?](one-and-he/stages.md)

- **No exact eleven.** One passage in the Epistle of Justice has eleven transitions. The named prayer appears before a three-word span.
- **Statistical significance** · Exact count. Four forward spans in BB, none in BH. Zero inclusive elevens.
- **Previously known?** The number occurs in the instruction. The count changes with the unit.

### [Does the order of al-ʿAdīla give the remaining eight gate headings?](one-and-he/stages.md)

- **Zero of eight at the predicted numbers.** An omitted topic shifts seven consecutive subjects one place earlier. The other two books also follow this order.
- **Statistical significance** · Related sources. Twelve assertions in the prayer. Ten predicates of truth followed by two assertions in a single verse.
- **Previously known?** The eschatological topics are known. No direct chronology follows from the order.

### [Do the eleven topics repeat together in other passages?](one-and-he/stages.md)

- **No full ordered transfer.** The closest BH window contains eight of twelve distinct terms. At most six align in sequence.
- **Statistical significance** · Short windows. Eleven BB and fourteen BH windows reached six subjects. The corresponding gates can exceed the length limit.
- **Previously known?** Shared vocabulary is expected. The lexicon permits ordinary nouns and verbs.

### [What accompanies the second occurrence of eleven years and all good?](one-and-he/README.md)

- **Death at the beginning and resurrection at the end.** The second passage is in III.11 in three scans. Two copies place words in the running text that are marginal in Princeton. The exact first preposition missed.
- **Statistical significance** · Collation. The same phrase screen retrieved both III.11 and XV.12 in the Book of Names.
- **Previously known?** Known work and public manuscript images. Separate hands need not have independent exemplars.

### [Can the balance followed by reckoning date the passage to the transition from year six to seven?](one-and-he/README.md)

- **No independent local date.** One of 35 broad pairs has year vocabulary. The annual wording in the answer to Azghandí is uncertain in the image.
- **Statistical significance** · Selected comparison. An existing date for a different extract cannot date III.11.
- **Previously known?** Browne discussed year six. The starting anniversary and counting unit are unsettled.

### [Does the number eleven address a particular gate of the Book of Names?](one-and-he/stages.md)

- **Ten available eleventh headings.** The instruction about the prayer comes under IX.19. The parallel promise comes under III.11. XV.11 is absent from the available headings.
- **Statistical significance** · Partial coverage. Six of 31 number flags lie outside editorial headings.
- **Previously known?** The number also has an immediate meaning in the text. No demonstrated rule for resolving an address.

### [Does another passage explain the nine between وحيد and واحد as an exchange of yāʾ and alif?](one-and-he/names.md)

- **Both names and nine, with two bāʾ readings.** Four overlapping windows in BB00016 paragraph 11. The manuscript spelling is unresolved. Substitution alone fails to give the word.
- **Statistical significance** · Widened search. Seventeen target pairs in BB and six in BH. No explicit independent yāʾ prescription identified.
- **Previously known?** The numerical pair is already published. Do not emend the source on numerical grounds.

### [Do hāʾ outside and wāw inside occur together with eleven elsewhere?](one-and-he/names.md)

- **Two matching paragraphs.** Images confirm the prayer reference and the Persian statement about 28 letters and eleven degrees.
- **Statistical significance** · Overlapping windows. Four BB hits among 107 pairs. None of 15 BH pairs or alternate letters passed.
- **Previously known?** The values of the letters are known. Spelling can conceal further examples.

### [Do written numeral shapes identify the four signs counted as eight?](one-and-he/names.md)

- **Only the initial commentary met the doubling test.** The image supports the sum. The extra pronoun and second word boundary lack confirmation.
- **Statistical significance** · No new explicit identification. Eighteen BB and five BH paragraphs passed the broader writing query.
- **Previously known?** The author explains the calculation. The candidate expression remains an interpretation.

### [Are the eleven days followed by ordered words for days five, six and nine?](one-and-he/recitations.md)

- **No consecutive days two through eleven.** The printed page confirms the division between six and five, with hāʾ and bāʾ.
- **Statistical significance** · Direct reading. No numbered series for the three target positions.
- **Previously known?** The published prayer contains the division. Machine extraction introduced apparent variants.

### [Which of the two six-part prayers appears in Bahá’u’lláh’s Prayer for the Dead?](one-and-he/recitations.md)

- **All six from the Persian Bayán.** The final three differ from those of the Arabic Bayán. The newborn formulas differ at positions three and four.
- **Statistical significance** · Known comparison. One complete BH match for the six and none for either five.
- **Previously known?** Note 11 to the Kitáb-i-Aqdas and MacEoin. The two Bayáns failed the prediction of identical lists.

### [Can six shared endings in BB00411 recover the remaining seven in the Súriy-i-ʿIbád?](one-and-he/recitations.md)

- **Zero of seven.** The common opening departs from both forms in the Bayáns. The restored intervening three words also miss.
- **Statistical significance** · Derived test. No correct continuation under either spacing rule.
- **Previously known?** Devotional formulas recur frequently. No reliable extension from the shared sequence.

### [Is the absence of gate V.3 a jump in both sets of folio numbers?](one-and-he/reproduce.md)

- **Five page faces without body text.** Consecutive numbering on eight images. A and F do not reach the required gate.
- **Statistical significance** · Direct image check. No skipped numbers or intervening gate with the expected name.
- **Previously known?** The digital inventory already notes the blank pages. The cause remains unknown.

## The wall, the tenfold directions and the list for ʿArafa

### [Does the isolated word for striking in the Friday instruction identify one entire chapter?](friday-counts/arithmetic.md)

- **Q 112 alone totals 1,002.** The unprefixed word gives the named chapter. Keeping the conjunction or adding the opening invocation removes the match.
- **Statistical significance** · Positive control. One of 114 chapters and three of 333,667 contiguous verse intervals under each spelling rule.
- **Previously known?** Explicit in the Báb’s text. The arithmetic checks the stated reading. It is not a blind discovery.

### [Do the terminal verse beginnings independently select the wall?](friday-counts/arithmetic.md)

- **The last two first words sum to 268.** This is the sole match to a tested word value in 35 adjacent pairs. Relaxing adjacency gives seven pairs for 268.
- **Statistical significance** · Retrospective. The same final pair is already conventional in the other devotional lists.
- **Previously known?** The two names are explicit in the Friday letter. Their occurrence as verse openings was noticed after reading the ending.

### [Do the recitations plus fourteen predict the written form of Q 55.78?](friday-counts/arithmetic.md)

- **The proposed sum fails the witness check.** The 2,050 total requires expanded spelling with yāʾ and drops intervening clauses. INBA reads wāw.
- **Statistical significance** · Exact comparison. The pinned verse gives 2,048 and two other verses give 2,050.
- **Previously known?** The citation and variant readings are known. The proposed sum was exploratory.

### [Can the three final positions in the Prayer of the Tens be identified?](friday-counts/arithmetic.md)

- **The three named instructions follow fourteen.** The dawn label also corresponds to section 17 of a separate prayer. The value of its label does not transfer to the same ending in the prayer.
- **Statistical significance** · Textual verification. Seventeen recitation directions through Q 112. A further instruction occurs after a different petition.
- **Previously known?** The Báb supplies the three names. The calendar and the Dawn Prayer are a known connection.

### [Do seventeen tenfold instructions account for thirty-four declarations in the second prayer?](friday-counts/README.md)

- **The margin restores a direction and the full list has 37 declarations.** The readable directions cover fifteen pairs, a group of three and a group of four. An additional direction after Q 20.8 could pair the 36 verse locations.
- **Statistical significance** · Manuscript and text comparison. Independent review supports seven, nine and one readable directions on pp. 27–29. The eighteenth is hypothetical.
- **Previously known?** The prayer is catalogued. The exact relationship to the Friday instruction needs another copy.

### [Does the personal pronoun rule select the actual verses in the prayer for Niʿma?](friday-counts/README.md)

- **All three proposed omissions occur.** The list includes Q 10.90, 37.35 and 47.19, and both formulas in Q 3.18.
- **Statistical significance** · Exact list comparison. 37 declarations in 36 verses after one spelling adjustment. Four predicted changes of person occur.
- **Previously known?** Several conventional lists exist. The tested subset of 34 was proposed from the formula count.

### [Does the ʿArafa prayer in Iqbāl preserve Q 40.65 and yield 34?](friday-counts/README.md)

- **Both checked versions skip Q 40.65.** The first and last frame of the longer contraction also agree with Biḥār. Q 40.62 has the predicted pronoun in Iqbāl.
- **Statistical significance** · Exact comparison. 33 identifiable formulas in the series. One digital edition has three damaged forms.
- **Previously known?** Attribution and recitations are published. The proposed restoration is unattested in these sources.

### [Can the next Qurʾānic declaration supply the next two words in a different writing?](friday-counts/sermons.md)

- **All successes are in the same ordered litany.** Four of five in BB00041 and zero of ten elsewhere. No BH pair met the unique source condition.
- **Statistical significance** · Dependent trials. 4/15 after deduplication. Copying gave zero, the modal pair and the previous pair one each. The ordinary list order explains all hits.
- **Previously known?** Qurʾānic order is known. No gain shown beyond an explicit sequence.

### [Do two sermons account for the missing words in the Friday directions?](friday-counts/sermons.md)

- **Two longer Moses passages and two wall continuations confirmed.** The seven short BH quotations stop at the Mount. The literal three-word Ghadīr forecast missed. Nearness is a rival reading of the clue.
- **Statistical significance** · Quotation reuse. Two of two for the specified four connecting words in the Báb’s digital texts. Zero eligible BH tests for the longer form.
- **Previously known?** The sermon parallels are cited in the Seven Proofs edition. The brief reading in Friday remains ambiguous.

### [Does deducting eleven in the last cell improve the eleven-line reconstruction?](friday-counts/reproduce.md)

- **The final written expression already contains the eleven.** All eleven base values agree with the existing study. The newly specified deduction loses the last cell.
- **Statistical significance** · Replication. 132/209 numbers matched, against 133/209 with plain products.
- **Previously known?** Already examined by the project. An apparent new test was recognized as a replication and excluded from independent evidence.

## Three passages in the commentary on Joseph

### [Does another copy give recitation directions after Q 20.8 and 20.98 in the prayer for Niʿma?](verse-spans/witnesses.md)

- **Two directions outstanding.** The Cambridge catalogue gives the opening. It does not give the words at either join.
- **Statistical significance** · Unscored. No independent interior reading obtained.
- **Previously known?** Earlier marginal direction. The earlier Bayanic witness motivated this check.

### [Can ordered Qurʾānic matches choose two missing words better than local, near or reversed readings?](verse-spans/results.md)

- **No unique ordered success.** QA 66–88 gave 8 of 32, QA 89–111 gave 7 of 57 and BH gave 29 of 49. Near matches equalled or exceeded the ordered rule.
- **Statistical significance** · No reliable advantage. All nine adjusted sign-test probabilities equal 1.
- **Previously known?** New prediction task. The underlying use of scripture is well known.

### [Do ordered references beyond Joseph continue into the following 40 verses?](verse-spans/results.md)

- **10 of 17 then 3 of 14.** The QA 66 and later Q 18 forecasts both succeeded. The second block weakened. BH had only one consecutive qualifying pair and no successful continuation.
- **Statistical significance** · Descriptive. The two comparison windows scored 0 and 0 in the first test, 1 and 2 in the second.
- **Previously known?** Partly known. Lawson describes QA 80–91. Lambden identifies the story in QA 76.

### [Do at least two of five fixed eight-word continuations in QA 96 recur at the same anchors in QA 101?](verse-spans/results.md)

- **Only one full continuation.** Only the passage at Q 8.72 agrees throughout. The extra words precede familiar Qurʾānic wording.
- **Statistical significance** · Minimum missed. Matching prefix lengths 4, 4, 0, 2 and 8.
- **Previously known?** Prompted by the mapped traces. The five common verse references were visible before the test.

### [Do QA 96 and 97 both include the second part of Q 12.96 in the photographed copies?](verse-spans/witnesses.md)

- **All three split the verse.** The inventory gives the whole verse in 96. The photographs stop at the recovery of sight and give the speech in 97.
- **Statistical significance** · Direct readings. Three copies, possible shared ancestry.
- **Previously known?** Textual comparison. The same position also carries a divider in an unrelated Qurʾān manuscript.

### [Where else do the clauses of QA 101 that distinguish it from QA 96 appear?](verse-spans/README.md)

- **Five returns to QA 17.** The six-word comparison covers 318 words in 101, including 65 shared with 17. The corresponding passages survive in the copies with variants.
- **Statistical significance** · Exploratory. One backward jump in 32 spans. Shortening or lengthening the phrase changes coverage.
- **Previously known?** Priority unresolved. The general practice of scriptural rewriting is well studied.

### [Do two counterparts advance without exception over at least eight alternating stretches?](verse-spans/controls.md)

- **No strict six-word example.** A short expression returns to an earlier place in 96. The comparable BB and BH searches found no other qualifying case.
- **Statistical significance** · Strict order missed. 126 QA triples, 2,313 other BB and 260 BH candidates.
- **Previously known?** Follow-up to the pair search. The ten stretches were identified before testing the stricter requirement.

### [Does removing phrases with common four-word parts preserve the ten stretches?](verse-spans/controls.md)

- **245 words remain in order.** The stricter collection-wide check preserves the ten stretches. It removes the observed exception. No other eligible triple reaches the threshold.
- **Statistical significance** · Selected after inspection. One flag among 8 QA, 60 other BB and 55 BH candidates. No independent probability assigned.
- **Previously known?** New sensitivity check. Familiar paraphrase and differences among related copies remain competing explanations.

## Two forms of the address from prison and parallel answers on assistance

### [Is BH08663 a single copied address through the closing prayer, despite a sharp change of typing?](parallel-tablets/README.md)

- **One invocation and a collation note.** INBA 27 pp. 80–81 give the sequence continuously, with the Qurʾān and the Bayán reading where the royal text speaks of books. The precise spelling after the word for sweetness remains open.
- **Statistical significance** · Manuscript check. A second reader checked the boundaries and central words without the proposed readings.
- **Previously known?** Available in transcription. The previously catalogued text supplied the prediction. The relationship of the two forms remains open.

### [Does the earlier printed recension of the Czar tablet already give the generic reference to books?](parallel-tablets/README.md)

- **Both royal recensions give books.** In the 1996 reprint the Gospel leads directly to the decree. The printed text has the royal alternatives and the Shah passage has the short transition.
- **Statistical significance** · Selected textual contrast. The reprint of the earlier recension agrees at these places with the current texts. No manuscript genealogy inferred.
- **Previously known?** Known edition history. The 2002 Research Department memorandum identifies the earlier recension in the reprint.

### [Does a screen of thirteen royal addresses find another audience change like the one in BH08663?](parallel-tablets/controls.md)

- **One other extensive parallel.** The second case involves two explicitly introduced answers on assistance and a related short text. The identity of its listener is unknown.
- **Statistical significance** · Selected on a known case. Twenty chains in the thirteen addresses reached 120 letters. Two passed all criteria, including the original example.
- **Previously known?** Research comparison. The Shah tablet itself mentions multiple answers.

### [Do other inventory records supply the wording of the later parts of BH08663 as a composite?](parallel-tablets/controls.md)

- **No further extended source found.** Only the Czar tablet gave an ordered chain longer than 32 letters in the search from paragraph 3. Other short parallels include a formula of thanksgiving.
- **Statistical significance** · Exploratory coverage. Eighteen other units matched at least one window of 24 continuous normalized letters.
- **Previously known?** Prior wording available. The catalogue, digital transcription and royal text preceded this comparison.

### [Is the appointment at the mosque in the prologue part of the same quotation as the staff and the hand?](parallel-tablets/controls.md)

- **A separate message with a new invocation.** The appointment matches BH06776. The form in the prologue joins Sunday and Monday while the separately published text offers alternatives.
- **Statistical significance** · Documentary control. Two records contain the diagnostic phrase about the Youth coming to them. The earlier comparison passages do not.
- **Previously known?** Previously documented. The Leiden List and Cole’s translation already distinguish the appointment and supply the alternative senses.

### [Does Sarráj recover the whole long interval in BH01931 or its longest additional string?](parallel-tablets/persian.md)

- **Neither is exact.** Sarráj gives 10 of 17 complete intervals against zero for the Shah. Two spelling differences break both exact forecasts at interval 13.
- **Statistical significance** · Selected parallel. 260 of 261 target letters align in that interval. The lengths and anchors were already known.
- **Previously known?** New comparison of available answers. The quotation is introduced explicitly in Sarráj.

### [Does any of three manuscript copies of BH01931 identify the text explicitly as an extract or refer to Sarráj?](parallel-tablets/persian.md)

- **No such indication found.** The end is near the predicted point. INBA 38 omits a clause present in both longer quotations and in the other copies.
- **Statistical significance** · Direct inspection. A second reader located the shorter join in INBA 38. Genealogical independence remains unknown.
- **Previously known?** Unresolved provenance. The three sources were previously catalogued.

### [Can repeated endings explain the ten runs in chapter 101 by simple copying skips?](parallel-tablets/skips.md)

- **One qualified location, outside the five parallels with 17.** Words 161 and 318 complete identical three-word phrases. The exact proposed join yields no twelve-word match to the opposite chapter.
- **Statistical significance** · Descriptive comparison. At least one qualifying cut in 241 of 532 overlapping placements. No new independent early page confirmed.
- **Previously known?** New mechanical forecast. The runs and three copies were already exposed. The next distinct complete witness is reserved.

## The seal, the family in Qazvín and the wording of the Arabic Bayán

### [Can a third quotation identify the audience of the call from prison or of the answer about assistance?](attestations/controls.md)

- **No additional named source.** BH08663 supplies all eight distinguishing phrases. BH01931 and Sarráj share the other form. A Traveller’s Narrative gives the expected royal text.
- **Statistical significance** · Descriptive search. The broader question screen returned 58 loci in 49 of 23,220 originals.
- **Previously known?** New comparison of known forms. No additional date or recipient confirmed for the two texts.

### [What follows the Arabic promise to ‘Alí when quoted in the Tablet of the Thousand Verses?](attestations/README.md)

- **A seal in the name of Muḥammad-‘Alí.** The whole Arabic opening of BH09762 matches through 198 normalized letters. Two copies of the report give the seal and a new invocation at the point where the other text continues in Persian.
- **Statistical significance** · Selected parallel and image check. Seven of 111 pairs passed the coverage test. The two copies transmit the same report.
- **Previously known?** Earlier accounts of the dispute. Priority for this exact cross-reference is unknown. The signatory and composer can differ.

### [Does the named seal independently establish the composer of BH09762?](attestations/README.md)

- **Authorship remains open.** The unreviewed published record gives no seal. A retrospective account attributes two Qazvín tablets in the son’s name to his father but gives no incipits for them.
- **Statistical significance** · Witness unavailable. The crucial British Library Or 15710 f. 250a image could not be verified.
- **Previously known?** Conflicting historical accounts. The prediction of an attribution to the claimant on the BH side lacks independent support.

### [Can the name of the poet’s father be recovered from the accounts of Qazvín?](attestations/family.md)

- **The predicted relationship is explicit.** The biography in volume VIII names ‘Abdu’lláh as son of Áqá ‘Alí Zargar of Qazvín and gives the pen name Bahháj. Volume VI has a different form of the pen name.
- **Statistical significance** · Documentary check. The three history volumes are by the same author. The specific promise remains unattested there.
- **Previously known?** Previously recorded genealogy. Identifies a family in the accounts. Connecting an individual letter to it requires separate evidence.

### [Is BH03626 the other quoted letter to ‘Alí or the promised book?](attestations/controls.md)

- **Neither forecast supported.** The neighbouring letter from prison supplies neither opening phrase and no explicit fulfilment of this promise. No second complete letter emerged from the wider comparison.
- **Statistical significance** · Exact test with one edit per phrase. Zero of two required phrases. One unrelated record shares the first 40 letters of the original address.
- **Previously known?** New test of known neighbours. The recipient label alone is insufficient.

### [Do both prayers and the warning against copying transfer together to the other sources?](attestations/controls.md)

- **The warning does not travel with the prayer in the copies checked.** AB00024 names the addressee of both texts. Only BH09144 names him in the recipient field. The Persian direction is missing from the matching passages in AB00005 and INBA 81.
- **Statistical significance** · Quotation and copy check. Three retained pairs involve the two prayers.
- **Previously known?** Prior quotation. No determination of who supplied the warning.

### [Are the strongest parallels to the Báb in the third collection embedded in an older tradition?](attestations/controls.md)

- **All three compared texts introduce a quotation.** The words about destiny have an antecedent attributed to ‘Alí. Word order varies within the Báb’s own citations.
- **Statistical significance** · Positive control. Three of three compared BB records, with two dependent AB texts.
- **Previously known?** Known tradition. Direct borrowing between these authors is undetermined.

### [Are AB00014 and AB00021 independent evidence for the two Bayán readings?](attestations/bayan.md)

- **One commentary is embedded in the other record.** The common material starts at paragraph 38 and reaches the end of both records. A printed edition already describes the join.
- **Statistical significance** · Ordered coverage. 11,511 of 12,611 letters, against 828 in reverse block order and 52 in the preceding section.
- **Previously known?** Previously documented. BMT p. 157 discusses the join. INBA 56 runs through the boundary without a heading.

### [Does the commentary predict a second negative at Arabic Bayán II.7 and a yā at IX.6?](attestations/bayan.md)

- **Neither forecast holds in the copies checked.** Both copies lack the second negative and appear to have tā at the second point. They do support the nearby verb meaning “you know”.
- **Statistical significance** · Direct image checks. One of three proposed changes is supported. The subsequent pronoun spacing was left unscored.
- **Previously known?** Known quotation and a new collation. The two negatives give materially different possible readings. No emendation adopted.

## The two copying directions, the travellers and the order of names

### [Can the six anniversaries in the Book of Names be tied to specific nights and witnesses?](copy-orders/road.md)

- **Two copies agree on the sequence of places.** The pilgrimage, Isfahan and the two mountain prisons fit the proposed order. The sources do not supply a dated list of those present.
- **Statistical significance** · Historical comparison. The count at the mountain includes its slope. The two people permitted to stay overnight are a different group.
- **Previously known?** Existing chronology. Saiedi proposed the date. The two mountain names have published numerical explanations.

### [Do the endings of X.4 and X.5 connect two addresses with instructions for copying?](copy-orders/README.md)

- **The second refers back to the first.** INBA 29 shows the succession and conditional copying. Some numerical readings are uncertain. BB00314 gives a practical parallel.
- **Statistical significance** · Descriptive screen. Five counted vocatives across 12,312 originals, all in BB00003. Two paragraphs matched all three transmission word groups.
- **Previously known?** Published text. The direction to copy is in the text. No census of copies or second witness to these endings.

### [Can two numerical addresses be matched to a known pair of people?](copy-orders/travellers.md)

- **A shared journey gives a possible pair.** Muḥammad-Taqí Bídábádí and Muḥammad-‘Alí Nahrí travelled in the same party. The second name reverses the first prediction.
- **Statistical significance** · Exploratory link. Among 1,980 ordered strings there are four fits for 602 and seven for 202.
- **Previously known?** Known travellers. The Persian history names both. Neither commission is attributed to them there.

### [Can page numbers alone place the six F.18 delivery notes in INBA 29?](copy-orders/rubrics.md)

- **No full match.** Five later directions have F.16 counterparts in the same order under different headings. The IX.15 prediction fails in the Persian direction too.
- **Statistical significance** · Fixed locations. 0 of 6 in the page windows. The proportional locator missed its check by 19.54 pages.
- **Previously known?** Published catalogues. Browne and Nicholson give the two lists.

### [Is Bídábádí the friend in the short answer to Nahrí?](copy-orders/travellers.md)

- **No positive identification.** The short prayer has no such name. A separate prayer associates Maḥmúd with Nahrí. A third witness remains unchecked.
- **Statistical significance** · Manuscript comparison. BB00564 and BB00145 checked against INBA 91, the Báb’s index and Princeton 4 where available.
- **Previously known?** Names in published descriptions. The longer prayer cannot identify the friend in the shorter answer.

### [Do adjacent names predict the direction of adjacent Qurʾānic words?](copy-orders/roots.md)

- **15 forward pairs and 11 reversed outside unit X.** The strongest comparison keeps neighbourhoods intact and finds no reliable directional advantage.
- **Statistical significance** · Exact unit reversal p = .216. Independent and common shuffles give .00380 and .00346. Neither passes .01 divided by six. The sole triple is a familiar description of a messenger.
- **Previously known?** New ordering test. The motivating example has a Qurʾānic and exegetical precedent.

### [Do the source verses predict additional wording in the longer gates?](copy-orders/roots.md)

- **No hits at the available targets.** Five complete comparisons, one partial and one discovery case were searchable. Three positions were unavailable.
- **Statistical significance** · Fixed text comparison. Removing spaces and later checking four alternative spellings did not recover any target.
- **Previously known?** New test of source language. Other occurrences across both authors are tabulated.

## The index, directions to other texts and the reading of a circle

### [Does a direction in the Báb’s index give a name by the next Qurʾānic word?](index-table/README.md)

- **A real direction with a disputed answer.** Princeton and Berlin support “after” and Naṣr. The prediction Fatḥ fits part of one genealogy. Published sources disagree about the person.
- **Statistical significance** · Documentary comparison. Three exact instances have three different continuations. The proposed name requires choosing one and interpreting part of it.
- **Previously known?** Published in 1905. Nicolas, printed p. 189 n. 129 and Note B, gives the Arabic and Q 110.1.

### [Who is named in the chapter before the surah of unity?](index-table/README.md)

- **The previous chapter supplies Abū Lahab.** Two related letters explicitly use the predicted example. They are not independent answer keys. The positive counterpart Zayd was absent.
- **Statistical significance** · Contextual comparison. One designation in Q 111.1. The withheld half refers to believers collectively.
- **Previously known?** Published passages. Compare the letter to the Sultan, the reply to Mullá Ṣádiq and the Persian Bayán.

### [Do more references give exact instructions to look up a word relative to a Qurʾānic phrase?](index-table/results.md)

- **No new exact instruction in the narrow screen.** A marker and a nearby book name occur with temporal expressions and common formulas.
- **Statistical significance** · Descriptive search across 12,312 documents. None of eight strict cases in uncorrected text. The damaged control returns only after restoration.
- **Previously known?** Known control. The wider search gave directions to whole passages and to a diagram.

### [Can the seven gaps of the electronic index be restored in two other witnesses?](index-table/readings.md)

- **Three of six lexical predictions and the structural check agreed.** Two lexical successes were known quotations. Only one of the remaining four matched.
- **Statistical significance** · Manuscript collation. Age and chronology did not supply the exact missing words.
- **Previously known?** Attested text. Princeton 4 and Berlin 3655.

### [Do the eleven prayer titles determine the order of a collected manuscript?](index-table/readings.md)

- **All eleven candidates in INBA 91 occur in a different sequence.** The other catalogued groups have both forward and reverse pairs.
- **Statistical significance** · Order check. 28 forward and 27 reverse pairs in INBA 91.
- **Previously known?** Inventory crosswalk. Candidate identities may rely on editorial labels.

### [What is copied inside the Princeton 3 interval for the work between the shrines?](index-table/leaves.md)

- **Three excerpts occur in descending order of their source positions.** The final gate precedes the Friday and dawn prayers. Other works intervene. One predicted opening word appears absent.
- **Statistical significance** · Manuscript alignment. Both outside boundaries failed. Separate internal markers located the three selections.
- **Previously known?** Catalogued collection. Princeton 3 and 4. Priority for the detailed comparison is undetermined.

### [Does the earlier inscription mentioned in a Persian letter match a first field in the Báb’s instructions?](index-table/circle.md)

- **The Throne Verse comes first and names second.** BH11677 records a replacement. Persian Bayán VI.10 specifies the earlier verse and the position of the names. More than one construction fits.
- **Statistical significance** · Title and position check. Six paragraphs matched the title probe. A separate seven-circle prescription also fits. The prayer at the centre remains unidentified.
- **Previously known?** Published prescriptions. MacEoin describes the Báb’s arrangements. The three later letters require manuscript verification.

### [Do the nineteen joined words of BB00632 correspond to nineteen physical sectors?](index-table/circle.md)

- **No circular grid in the cited Harvard collection.** A Cambridge print instead groups clauses of different lengths in its outer fields.
- **Statistical significance** · Physical check. Harvard has fourteen images. The PI source assignment is uncertain.
- **Previously known?** Known pictures. Rouhi collection and Browne’s illustrated example.

### [Can a second copy settle the number of copies and the addressees in X.4 and X.5?](index-table/ends.md)

- **Clear copying instructions with unresolved addresses.** A new reader recovered the backward reference and conditional command. The number and both addresses remain uncertain.
- **Statistical significance** · Second manuscript. The digital and original scans are the same witness.
- **Previously known?** Prior text. Book of Names, Internet Archive pp. 240–246 and INBA 29.

### [Do nineteen verse boundaries transfer between two Cambridge illustrations?](index-table/circle.md)

- **The second diagram has a different arrangement.** The second object appears to have five bands. The first name pair and the split around the word for throne cannot be securely read in that reproduction.
- **Statistical significance** · No independent boundary score. Nineteen endpoints were fixed from the first illustration.
- **Previously known?** Both published. MacEoin, figures 4 and 5, pp. 22–23.

## The four corners, the five lists and the name in the verb

### [Do four opening clauses occupy the corners in counterclockwise order?](bell/README.md)

- **The two settings exchange the lower pair.** The Sifídvash picture appears to fit the order of subjects. INBA 36 reads in rows and disagrees in the last two positions. Some individual words are uncertain.
- **Statistical significance** · Position test. Both have four blocks. No secure exact four-corner pass.
- **Previously known?** Layout previously described. MacEoin p. 21 and the INBA 36 typescript p. 179 identify the layout.

### [Do the two Arabic sources behind older Bell translations put the maidens before the nightingale?](bell/README.md)

- **Both preserve the predicted order.** Reading down columns of INBA 36 produces this order. Reading rows gives the modern order. Neither proves the origin of the edition.
- **Statistical significance** · Source check. Two cited publications, selected from known translations.
- **Previously known?** Already in print. Adʿiyih p. 141, Ayyám-i-Tisʿih pp. 100–101 and Nasáʼim p. 99.

### [Do seven rows of four responses or a common division govern both circular settings?](bell/README.md)

- **The circular text ends in different places.** The INBA join falls within address 9. The other lower block begins at address 21. The invocation is not in the middle of INBA.
- **Statistical significance** · Physical boundary check. Five circular lines versus two with a block of parallel writing.
- **Previously known?** Known partial setting. The INBA 36 typescript marks the join. The manuscript images show the different settings.

### [Can the four circular prayers in INBA 41 identify the prescribed two outer inscriptions?](bell/prayers.md)

- **Each has just one line around the centre.** The prayer continues across the change of direction. The two names of lines in other letters cannot be assigned.
- **Statistical significance** · Documentary control. Zero of four meets the necessary layout condition.
- **Previously known?** Known circular pages. Afnan catalogue and typescript. The relationship of the letter to the actual enclosures is unproved.

### [Does BH08851 keep its circle and exact inner wording in another volume?](bell/prayers.md)

- **The other prayer runs in ordinary lines.** The first long line in the middle of one setting includes an extra address missing from the other.
- **Statistical significance** · Separate manuscript reading. The circular stamp on INBA 23 is not the prayer.
- **Previously known?** Both copies catalogued. Phelps lists both under BH08851.

### [Do the two and ten váḥids in the Báb’s verse section account for all five groups?](bell/counts.md)

- **Five series of 38 in the printed text.** Exact formula counts give 181 in PI. Five documented variants raise it to 186. The print and another online edition give 190, including one interlinear item in print.
- **Statistical significance** · Explicit count. 38 in each of five lists. Independent readers checked lists three through five on the same pages.
- **Previously known?** Stated by the Báb. Book of Five Modes, printed pp. 327–332. Ocean of Lights already includes the longer text.

### [Can another series predict the two distinct intervening names in list three?](bell/counts.md)

- **Both predicted endings are present at positions 32 and 33.** The repeated openings and the four differences in length are separate from their exact spelling. Two other positions among repeated words differ across editions.
- **Statistical significance** · Selected collation. Two distinctive endings in sequence. The spelling at 7 remains disputed.
- **Previously known?** Extant reading. Printed p. 329 line 7 and the Ocean of Lights text already give both words.

### [Does a run from al-qidam to al-mustaqdim give the value of the opening name?](bell/counts.md)

- **Neither count fits the written series.** None of seven eligible spans has either target. The doubled name appears at 15 in the second list.
- **Statistical significance** · Fixed counts. No span of 144 or 175.
- **Previously known?** Explicit textual instruction. BB00005 ¶1162 could concern repetition in recitation.

### [Does the Báb’s identification of a name through a verb predict a further three names?](bell/names.md)

- **The extension occurs only in the prayer that suggested it.** A first-person verb and two terms for eternity do not supply an independent six-name sequence.
- **Statistical significance** · No test of a preferred order available. All 720 permutations have zero external contexts at 160 letters.
- **Previously known?** The opening is published. BB00328 ¶2 and the explanation in BB00005 ¶1162.

### [Do the weekday prayers share a 38-word formula and an opening of 19 pairs?](bell/names.md)

- **All seven days begin at the same word but lengths vary.** The name of each day is fifth. The common opening has 28 apparent pairs, one with a missing second vocative.
- **Statistical significance** · Boundary check. Four of seven give 38 raw words. The declared splits do not regularize all seven.
- **Previously known?** Weekly cycle catalogued. Afnán, printed p. 461, and Phelps. The Leiden copy remains unverified.

### [Does reversing a time expression predict the seven following words in the first Tablet of the Hair?](bell/names.md)

- **The time phrase itself differs.** One of seven words matches in position. Both reversal rules miss every position. No comparable pair in the ten other tablets.
- **Statistical significance** · Fixed continuation. One of seven in the only candidate.
- **Previously known?** Published sequence. BH07147 ¶¶2–3, printed collection p. 68.

### [Is a fourth future declaration present in the manuscript of the verses for a child?](bell/names.md)

- **The manuscript also has the short reading.** A prediction about the next two couplets failed first. The later alternation test found two consecutive past statements in INBA 29.
- **Statistical significance** · Direct collation. Sixteen past and fifteen future statements in PI. No additional clause at the predicted place in the scan.
- **Previously known?** Manuscript reading. BB00003 ¶¶5315–5316. Another independent copy would be needed to resolve the transmission.

## Seven days, sixteen headings and the change of speaker

### [Can the short weekday prayers or the seven action stages identify the longer prayers without headings?](weekday/days.md)

- **Both assignments fail.** The correct alignment gives two points with the short prayer and one with the sermon. The sole unique day in the second test depends on a different sense of the same spelling.
- **Statistical significance** · Two exact permutation tests. 3,912 and 3,216 of 5,040 tie or beat the calendar. Both adjusted probabilities equal 1.
- **Previously known?** Cycles known. Afnán describes the two sets. This checks the specific proposed alignment.

### [Do the four weekday praises after Saturday follow the proposed four Qurʾānic openings?](weekday/days.md)

- **None matches exactly.** One resemblance appears on the wrong day with a different alif spelling. Even the Saturday control differs in spelling.
- **Statistical significance** · Fixed strings. 0 of 4 on the specified days. No points for related imagery.
- **Previously known?** Source language known. The Qurʾānic parallels are literary controls.

### [Do the days after the three letters of ʿAlí carry the four letters of Muḥammad?](weekday/days.md)

- **All four letters in place.** Princeton 30 shows the four letters in sequence. A one-day shift recovers five of the six additional stage terms. One term differs.
- **Statistical significance** · Conditional reading. 4 of 4 letters after a three-letter prompt. The name is given soon afterward.
- **Previously known?** Explicit in the text. Book of Names V.2. This is a control for a recoverable name.

### [Do two manuscripts bring the seven letter terms into the order of the seven weekdays?](weekday/letters-results.md)

- **The last two terms are still reversed.** The book precedes the term in the letter list and follows it in the weekday list. The arithmetic instructions remain partly difficult.
- **Statistical significance** · Direct comparison. Three of seven terms coincide by position in PI.
- **Previously known?** Text known. Lambden identifies both manuscripts.

### [Does láhút fill the exceptional position in a second complete series of seven domains?](weekday/letters-results.md)

- **No complete instance.** The short prayer of Bahá’u’lláh has neither the three predicted intervening words nor an explicit day ordering.
- **Statistical significance** · All mappings checked. At most two same-direction stage associations under any of 5,040 assignments. Five were required in each of two documents.
- **Previously known?** Vocabulary known. The shared terms occur in ordinary sequences of praise.

### [Do the headings in the Báb’s letter use all ordered pairs of four expressions?](weekday/README.md)

- **Sixteen combinations in print.** The print and Princeton 13 supply the damaged heading. The final six change order across witnesses. The five middle lists do not total the predicted 64.
- **Statistical significance** · Descriptive comparison. PI retains 15 exact types in the long record. No unrelated record reaches seven in 1,800 words.
- **Previously known?** Priority unresolved. The calligraphic document was described by MacEoin. Its headings appear in earlier editions.

### [Is the shorter entry an independent confirmation of the longer letter?](weekday/README.md)

- **The publication continues the same letter.** BB00245 stops at the end of printed page 5. The next page continues the same third group and gives both predicted headings.
- **Statistical significance** · Documentary check. 1,370 of 2,509 letters outside the two series in long exact runs. Only 8 of 12 proposed nouns match in place.
- **Previously known?** Published source. The H-Bahai reprint provides the complete sequence. Treat the two inventory records as dependent.

### [Does replacing both third-person references by the first person recover the fourth station?](weekday/voices.md)

- **The fourth statement changes form.** The label is correct. The speaker describes turning toward Him. The same profession does not follow the second three-form passage.
- **Statistical significance** · Fixed forecast. Three expected forms in two passages. No fourth simple form in either window.
- **Previously known?** Traditional saying known. Gems of Divine Mysteries quotes the saying. The reading of BH01401 still needs a manuscript check.

### [Does alternating grammatical person predict a further pair of testimony clauses?](weekday/voices.md)

- **One more opening pair works but the continuation fails.** The Sūriy-i-Ḥusayn changes to calling. The reply reverses three prepositions after an additional one. A second text with the same three prepositions concerns recitation.
- **Statistical significance** · Exploratory screen. One four-way set among 708 overlapping two-person windows, in a text already used to design the search. Two isolated word matches of eight in the transfer.
- **Previously known?** Some examples published. Sūriy-i-Qalam is in Days of Remembrance. Priority for the comparison is unresolved.

### [Does the familiar saying restore the Báb’s last word at the same three pronoun pairs?](weekday/voices.md)

- **A different word completes the sentence.** Chapter 79 continues with the proof of God. The manuscript preserves the boundary over a line break.
- **Statistical significance** · Exact check. Five of six checked positions match in the Báb’s wording. The last fails.
- **Previously known?** Known saying. The conventional ending occurs in Bahá’u’lláh’s works.

## The two ring passages, five gates and the order of quotations

### [Which complete products of word forms recur locally without a prescribed vocabulary?](products/earlier.md)

- **Strongest in a known list.** The largest product combines twenty forms with three neighbours. No complete off-diagonal set exceeded three members.
- **Statistical significance** · Descriptive census. 549 overlapping results in 55 records, two spelling rules and 6,155,977 words.
- **Previously known?** List known. The earlier Five Modes count already includes this series.

### [Do two sets of sixteen praises imply a complete nineteen in the next recitations?](products/earlier.md)

- **The proposed substitution fails.** Both competing terms occur together. The series with nineteen has a different order.
- **Statistical significance** · Exact comparison. 16, 16, 18, 19 and 17 paired terms in PI. Manuscript counts differ.
- **Previously known?** Passage known. Book of Names VIII.17 and two page witnesses.

### [Is a missing realm supplied nearby or in the prayer quoted immediately before it?](products/earlier.md)

- **Neither location supplies it.** The Kitáb-i-Badíʿ has four of five. The two scans also lack the predicted addition.
- **Statistical significance** · Fixed wording and neighbourhood. No matching addition within 40 words. No matching four-pair model within 500 words on either side of the prayer.
- **Previously known?** Related vocabulary known. A fresh comparison against the Báb’s prayer for the First.

### [Can the mirrors before the tree be predicted from a second argument?](products/route.md)

- **One quotation matches exactly.** The first is exact after normalization. The second differs in one spelling. The later profession fails.
- **Statistical significance** · Quotation comparison. 21 words match. Both passages fall inside 450 words.
- **Previously known?** Published quotations. The references in the Epistle and the surrounding text were partly exposed.

### [Does the order of thirteen shared passages extend to the other passages in the same two records?](products/route.md)

- **The extension fails.** The thirteen agree but the other material often moves. The earlier tablet also breaks order.
- **Statistical significance** · All order reversals counted. 114 of 946 pairs reversed. After masking, 64 of 406 reversed. Four of eleven exact openings in their predicted intervals.
- **Previously known?** Selection history uncertain. The same document family can explain recurrence.

### [Can the three paragraphs ending in the ring be located in a longer visitation?](products/README.md)

- **All three occur in order.** The First visitation gives a longer middle passage and looks back to an earlier revelation after the ring comparison.
- **Statistical significance** · Predeclared location threshold after finding the third paragraph. 200 of 266 and 103 of 122 distinct twelve-letter strings. Best rivals 12 and 8.
- **Previously known?** Source comparison unconfirmed in earlier literature. The excerpt and the longer visitation were already available.

### [Can the two separately introduced ring sayings be located without their shared ring phrase?](products/readings.md)

- **Two distinct longer contexts.** An independent comparison selects the First for one and the Last for the other. The literal forecast of the ending fails.
- **Statistical significance** · Edit distance to the nearest longer sources. The two early pieces need 4 edits in 151 letters against 83 elsewhere. The other address needs 4 in 54 against 26.
- **Previously known?** Parallel quotations known. No conclusion about editing, priority or the theological authority of a variant.

### [Do two consecutive visits give complementary counts at each gate?](products/five.md)

- **Five pairs of twenty.** One ascent and one descent end at five gates. The other pair of visits lacks the numbered instructions.
- **Statistical significance** · Explicit counts checked on images. 15 plus 85 gives 100 for gate recitations. No instruction to add them. The nineteenth gate forecast fails.
- **Previously known?** Five-door limit known. Both Bayáns VI.13. No earlier explicit discussion of the paired sums located.

### [Does the general visitation prescribe nineteen repetitions at each of the five gates?](products/five.md)

- **Nineteen across the five.** The assigned words are five invocation pairs. The third text gives four repetitions at each of four gates and three at the fifth.
- **Statistical significance** · Direct count. Zero of five predicted counts and zero of five predicted acclamations.
- **Previously known?** Related letter published. The letter to Báqir has five nineteens in another setting.

### [Does the four-four-four-four-three division independently predict the five invocations elsewhere?](products/five.md)

- **No second qualifying sequence.** The five pairs recur without these counts. The recognized repetition sequence returns the starting example only.
- **Statistical significance** · Spelled-number screen. One matching run, no other rotations. Fourteen BB records contain the five exact pairs within 420 letters.
- **Previously known?** Names known. Distinct from ordinary strings of nineteen and from weekday order.

### [Do the two highest names described in the Book of Five Modes lead the corresponding series in BB00016?](two-names/README.md)

- **The first closing epithets in rows 279 and 140 rank first and second.** Their difference of ten matches the two nouns in rows 51 and 163 under one spelling convention. A zero-valued hamza adds row 338.
- **Statistical significance** · Descriptive ranking across 361 entries. The rank cue is explicit in the Persian passage. The noun comparison followed exposure.
- **Previously known?** The passage and list were known. The cross-comparison has not been established as original.

### [Does a numerical gap between preceding names select the next two words in Bahá’u’lláh’s Writings?](two-names/README.md)

- **Zero exact pairs in 473 windows with cues.** Unmarked windows scored zero of 2,418 and a separate sequence continuation scored zero of 299.
- **Statistical significance** · Fixed transfer test. Even widening the gap search to the next 35 words gave no exact pair.
- **Previously known?** New test in this project. Noun position and order taken from the Báb’s list.

### [Can table order recover two words from their unordered abjad values?](two-names/README.md)

- **331 of 1,300 when values differed and none of six equal pairs.** A frequency rule scored 336 in the unequal group. The numbers came from the hidden words.
- **Statistical significance** · No demonstrated advantage. Three recurring expressions accounted for 271 matches.
- **Previously known?** Familiar phrases. This is an assisted reconstruction.

### [Does ordering a familiar noun pair by the Báb’s list predict the exact continuation on a separate reserve?](two-names/README.md)

- **Two of 178 exact, two reversed.** The ordinary continuation baseline matched 16. The automatic rule missed all five of its overlapping cases.
- **Statistical significance** · Descriptive comparison. The two successful phrases already occur in training texts.
- **Previously known?** Phrases previously attested. The first forecast failed. Identical lead-ins produced opposing orders for nearness and holiness.

## Changed words, two texts and forty-two verses in the commentary on Joseph

### [How much of the commentary on Joseph repeats the Qur’án word for word?](changed-word-reading/README.md)

- **1,873 runs covering 11.4% of the words.** Of the runs of four or more equal words, 1,683 match the Qur’án exactly, 171 differ in one word and 19 in two. They hold 11,178 of 97,999 words.
- **Statistical significance** · Descriptive census. All 111 chapters of INBA 3 were aligned with all 6,236 verses under a spelling rule fixed on 57 chapters.
- **Previously known?** Practice known; full concordance compiled here. Lawson describes the commentary’s reworking of the Qur’án. The earlier chapter map used only anchors unique to one verse.

### [Do the Báb’s single changed words, read in manuscript order, form a statement in 54 unread chapters?](changed-word-reading/README.md)

- **28 words, no more connected than shuffles.** Three of 27 neighbouring pairs stand side by side somewhere in the Qur’án or the commentary. Shuffled orders average 4.0. Three model readers did not pick the true order from five unlabelled lists.
- **Statistical significance** · p = .86 against a threshold of .01 fixed in advance. 9,999 shuffles. All 99 one-word changes gave 29 of 98 pairs against a mean of 30.2, p = .71.
- **Previously known?** Rule proposed in Frontier 5. The rule, spelling and scores were fixed on 57 chapters before the other 54 were aligned. A test with people who read Arabic remains open.

### [Does Bahá’u’lláh reuse any of the 55 Qur’ánic phrases that the commentary on Joseph changes by one word?](changed-word-reading/README.md)

- **None of 55 in 11,661 texts.** His texts contain four of the Qur’ánic originals and no changed phrase. The Báb’s Kitáb al-Rúḥ repeats one changed phrase, so the search does find reuse.
- **Statistical significance** · Exact five-word search. The 10,908 texts of ‘Abdu’l-Bahá also contain none of the 55. The second text has the same changed word at 54 of the 55 places.
- **Previously known?** Extends the six-parallel test. The earlier test covered six parallels and 875 entries.

### [Where do Bahá’u’lláh’s writings repeat the commentary on Joseph word for word?](changed-word-reading/README.md)

- **24 long runs in ten texts, from eight chapters.** Runs of ten or more words with a non-Qur’ánic word form come from chapters 4, 24, 28, 29, 54, 57, 58 and 93. The Lawḥ-i-Sarráj holds seven runs and the Kitáb-i-Badí‘ four.
- **Statistical significance** · Descriptive census. 158 runs of seven or more non-Qur’ánic words stand in 111 of 11,661 texts. Most of the short ones are formulas of praise.
- **Previously known?** Links from chapters 4, 28, 57 and 58 partly listed before. The text-families comparison had found exact stretches of 21 words or more. The passages from chapters 24, 29, 30, 54 and 93 are added here.

### [Which verse do the two Tablets catalogued as commentaries on a verse of the Qayyúmu’l-Asmá’ explain?](changed-word-reading/README.md)

- **Chapter 4, typed verses 37 and 38, in both.** Paragraph 2 of BH00135 shares runs of 21, 27 and 28 words with those verses in INBA 3. AB00017 quotes the same verses phrase by phrase.
- **Statistical significance** · Longest runs shared with any chapter. No other chapter shares seven consecutive words with BH00135.
- **Previously known?** BH00135 already matched to the second text; chapter reference and AB00017 added here. The catalogue lists both Tablets without the chapter. The match rests on one typed transcription.

### [Do two texts of the commentary on Joseph have the same changed Qur’ánic words?](changed-word-reading/README.md)

- **Same word at 54 of 55 places.** The other place differs from the Qur’án in both texts. INBA 3 also has the Qur’án’s plain wording at 55 runs where the second text differs by a word or more.
- **Statistical significance** · Descriptive collation. In all, 93.5% of the words of INBA 3 stand at the same place in the second text.
- **Previously known?** Differences at single places and large doublings known. The second text is BB00002, whose base manuscript is not stated.

### [Does the typed transcription of INBA 3 have what the scribe wrote where two texts disagree?](changed-word-reading/README.md)

- **As typed at 45 of 56 places.** At three places the typist restored the Qur’án’s wording where the scribe wrote a changed word. Four groups of detached letters also need correcting.
- **Statistical significance** · Two blind model readers per place. The two readers chose the same answer at 55 of 56 places. The places were chosen for disagreement, so this is not an error rate.
- **Previously known?** Chapter 4 differences known. Adding the corrections leaves the 28 held-out words and their score unchanged.

### [Do Bahá’u’lláh’s and ‘Abdu’l-Bahá’s quotations of the commentary on Joseph follow INBA 3 or another text?](changed-word-reading/README.md)

- **Second text agrees at 11 of 16 differences.** Thirty quoting passages were collated. Twenty have no difference from INBA 3. Photographs confirm the typed wording of INBA 3 at 14 of the 16 places.
- **Statistical significance** · Few and dependent places; no test. The second text agrees with INBA 3 at four places and with neither at one.
- **Previously known?** First difference noted in chapter 4. Princeton 41 and the Bayanic scan have not been read at these places.

### [Do the chapter openings divisible by 171 survive a second text and a check of the photographs?](changed-word-reading/README.md)

- **Three strings in each.** The strings are المق, الميص and المعرا in every version. In the second text chapter 17 drops out.
- **Statistical significance** · p = .052 to .057 for strings with alif–lām–mīm and a suffix. Among all distinct strings, 3 of 52, 3 of 56 and 3 of 53, p = .012 to .015. The versions share most of their letters.
- **Previously known?** Repeats an earlier count. Only the 24 openings on which the two texts differ were read in the photographs.

### [Do the manuscript’s verse marks give each chapter of the commentary on Joseph its stated forty-two verses?](forty-two-verses/README.md)

- **Two of six sampled chapters.** Chapters 12, 29, 30, 32, 67 and 70 have 42, 44, 42, 33, 46 and 41 marked units. One mark in chapter 30 is probably a vowel sign, which would leave 41.
- **Statistical significance** · All six were required. In the typed transcription 26 of 111 chapters have forty-two units. Every heading states forty-two.
- **Previously known?** Heading known; chapter 1 count tried before. The marks may omit verses, so this does not show that the stated number is wrong.

### [How closely do the typed verse marks follow the marks in the manuscript?](forty-two-verses/README.md)

- **339 of 352 places.** All 13 differences are typed marks that a second reader also did not find in the ink. Seven are inside the text, three follow the invocation and three close a chapter.
- **Statistical significance** · 96.3% agreement. The two readers agreed at 36 of 36 control places.
- **Previously known?** Single places compared before. Two model readers. No person has checked the readings.

## Which copy of the commentary on Joseph the quotations follow

### [Do the quotations of the commentary on Joseph side with a second text when agreements with INBA 3 are counted too?](quotation-copies/README.md)

- **Nine places against three.** The quotation and the second text agree against INBA 3 at nine places. The quotation and INBA 3 agree against the second text at three.
- **Statistical significance** · Both fixed conditions met, with few places. The first class had to be twice the second and larger in over half of the chapters. It is larger in three of five.
- **Previously known?** Earlier count left out agreements with INBA 3. Agreement against one copy can come from a slip in that copy and does not show kinship.

### [Do Princeton 41 and the Bayanic scan have the quotation’s wording at the eleven places where the second text does?](quotation-copies/README.md)

- **Eleven of eleven in both.** INBA 3 stands alone at every one of these places in chapters 4, 28, 30, 54, 57 and 58.
- **Statistical significance** · Predicted in writing before the photographs were read. Two blind readers for each copy chose the same wording at all 19 places shown.
- **Previously known?** Predicted in Frontier 5. The Bayanic copy looks recent and may not be independent. No person has checked the readings.

### [Is every wording found only in the quotation absent from the two photographed copies?](quotation-copies/README.md)

- **One of four is present in both.** In chapter 57 both copies have رمزا, as the Kitáb-i-Badí‘ quotes it. INBA 3 and the second text have زمرا.
- **Statistical significance** · All four had to be absent. The other three, لنفس, ما فوق and فسوف, are in neither copy.
- **Previously known?** None known. The two words differ only in the place of one dot.

### [Do both photographed copies share with the second text wordings that the quotations lack?](quotation-copies/README.md)

- **One place, where two were needed.** Both have شيء in chapter 58 where the quotation and INBA 3 have بشيء. In chapter 4 the copies split at one place, and neither has the second text’s word at another.
- **Statistical significance** · Rejection rule not met. One of three eligible places. A fourth place in chapter 4 is similar but was noticed afterwards.
- **Previously known?** None known. Three places are too few to accept a common family.

### [Does Princeton 41 differ from the quotations at no more than half as many places as INBA 3?](quotation-copies/README.md)

- **Eleven places against fourteen.** Princeton 41 has five wordings of its own in the quoted passages, in chapters 4, 24, 28 and 29.
- **Statistical significance** · At most seven were allowed. After two corrections from the photographs and the passage edges, 12 against 15. The second text differs at nine.
- **Previously known?** None known. Both transcribers misread the same word once, so their agreement is not proof.

## Chapter openings and the number 171 in two manuscripts

### [Do new openings in the Báb’s other works that begin with alif–lām–mīm add up to multiples of 171 more often than chance?](letter-openings/README.md)

- **One new string, where ten were needed.** In 650 texts, 612 invocations are followed by 19 different groups of detached letters. Nine also open chapters of the commentary on Joseph. A wider search of every paragraph by both authors added none.
- **Statistical significance** · No test possible on this collection. The minimum of ten new strings was fixed in advance. Two readers agreed on all 81 words sorted.
- **Previously known?** Closes the transfer test planned on 6 December. The search used typed texts. The groups were not checked against manuscripts.

### [Is any of the ten new openings in the Báb’s other works a multiple of 171?](letter-openings/README.md)

- **None of ten, with 0.05 expected.** The sample is so small that a miss was almost certain either way.
- **Statistical significance** · No, p = 1. Exact null with each length kept and letters drawn from the pool. Second test of two. The first could not be run.
- **Previously known?** Follows the earlier count in INBA 3. None of all 19 groups is a multiple of 171. That was noticed afterwards.

### [Do two blind readers of INBA 3 find the typed letters at 80 or more of the 87 openings not read before?](letter-openings/README.md)

- **Seventy-seven of 87.** Both gave other letters at seven and differed at three. A second look, not blind, traced four of the seven to a form of final mīm and left 83 typed openings standing.
- **Statistical significance** · Prediction missed as counted. At least 80 was fixed in advance. Corrections accepted in chapters 21, 81 and 95, with chapter 28 open.
- **Previously known?** Completes a reading of 24 openings in an earlier study. All readers were the same language model. No person has checked them.

### [How many openings of INBA 3 are multiples of 171 when all 111 are read in the photographs?](letter-openings/README.md)

- **Two strings, not three.** Chapter 21 has الميس (141) where the typed texts have الميص (171). المق and المعرا remain.
- **Statistical significance** · No, p = .19 for strings with alif–lām–mīm and more letters. 2 of 25 where both readers agree, against 3 of 25 and p = .052 as typed. Among all strings 2 of 54, p = .083.
- **Previously known?** Corrects the earlier count. A correction of an exploratory count and not a new test.

### [Does Princeton 41 have all three of the openings that are multiples of 171?](letter-openings/README.md)

- **Two of three.** It has المق in chapters 16, 27 and 65 and الميص in 21. It has المعر (341) in chapters 17 and 105, without the final alif. Only المق is in both manuscripts.
- **Statistical significance** · Fixed condition not met. Two readers agreed at all 12 places, six of them fillers. A chance of about one half for at least one multiple among 25 such strings.
- **Previously known?** New manuscript for an earlier lead. Read online by two language-model readers. Three places were checked by the author of the study.

## The recipient’s name in the letters, values and opening words of a text

### [Is the recipient’s name spelled by the first letters of successive paragraphs?](recipient-names/README.md)

- **No text.** In 6,869 texts. Chance gives a score of 1.1. Planted names are detected in as few as two texts.
- **Statistical significance** · No, p = 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.
- **Previously known?** New comparison with catalogued recipients. An earlier search of letter streams could not see short names.. Typed texts and catalogue recipients. The stopping rule was changed after a control failed and before this test was scored.

### [Is the recipient’s name spelled by the last letters of successive paragraphs?](recipient-names/README.md)

- **Two texts.** In 6,869 texts. Score 15.6 against 5.4 by chance.
- **Statistical significance** · No, p = .13, adjusted .89. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.
- **Previously known?** New comparison with catalogued recipients. An earlier search of letter streams could not see short names.. Typed texts and catalogue recipients. The stopping rule was changed after a control failed and before this test was scored.

### [Is the recipient’s name spelled by the first letters of successive words?](recipient-names/README.md)

- **54 texts, no more than by chance.** In 6,869 texts. Score 222.8 against 218.6 by chance. Fourteen planted texts would have been enough.
- **Statistical significance** · No, p = .43, adjusted 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.
- **Previously known?** New comparison with catalogued recipients. An earlier search of letter streams could not see short names.. Typed texts and catalogue recipients. The stopping rule was changed after a control failed and before this test was scored.

### [Is the recipient’s name spelled by the last letters of successive words?](recipient-names/README.md)

- **83 texts, no reliable excess.** In 6,869 texts. Score 294.6 against 268.3 by chance. Fourteen planted texts would have been enough.
- **Statistical significance** · No, p = .18, adjusted 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.
- **Previously known?** New comparison with catalogued recipients. An earlier search of letter streams could not see short names.. Typed texts and catalogue recipients. The stopping rule was changed after a control failed and before this test was scored.

### [Is the recipient’s name spelled by the word initials that start at the first word of the text or of its second paragraph?](recipient-names/README.md)

- **No text.** In 6,869 texts. Chance gives a score of 0.4.
- **Statistical significance** · No, p = 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.
- **Previously known?** New comparison with catalogued recipients. An earlier search of letter streams could not see short names.. Typed texts and catalogue recipients. The stopping rule was changed after a control failed and before this test was scored.

### [Does a word in Bahá’u’lláh’s opening have the same number value as the recipient’s name?](recipient-names/README.md)

- **41 texts, fewer than by chance.** Score 162.5 against 177.9 by chance, in 5,763 texts with a short opening.
- **Statistical significance** · No, p = .71, adjusted 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.
- **Previously known?** An earlier test compared the addressed word with the invocation and found nothing.. Typed texts and catalogue recipients. The stopping rule was changed after a control failed and before this test was scored.

### [Does a word in the Báb’s opening have the same number value as the recipient’s name?](recipient-names/README.md)

- **Three texts, all of them play on the recipient’s root.** Score 24.4 against 11.8 by chance. «الأجود» to Javád twice and «أدين» to Dayyán.
- **Statistical significance** · No, p = .07, adjusted .55. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.
- **Previously known?** An earlier test compared the addressed word with the invocation and found nothing.. Typed texts and catalogue recipients. The stopping rule was changed after a control failed and before this test was scored.

### [Do two of the recipient’s names stand together, six letters or more, in any of four letter streams?](recipient-names/README.md)

- **No text.** None in the first or last letters of words or paragraphs of 6,869 texts.
- **Statistical significance** · No, p = 1. One of eight tests with Holm correction. 9,999 deals of recipients among texts of the same author, language, length group and sex.
- **Previously known?** New comparison with catalogued recipients. Typed texts and catalogue recipients. The stopping rule was changed after a control failed and before this test was scored.

### [Is the recipient’s name spelled by letters written apart or named?](recipient-names/README.md)

- **Two texts with the corrected detector, one before.** This was planned as a control and failed. Only 477 of 6,869 texts have three or more such letters. The known case BH03402 has no catalogued recipient.
- **Statistical significance** · No, p = .12, and p = .61 before the correction. 9,999 deals of recipients. The detector was corrected once, on the known case.
- **Previously known?** BH03402 was already known to spell Mihdí. A failed control, reported with the change it led to.

### [Do openings by Bahá’u’lláh use a word from the root of the recipient’s name?](recipient-names/README.md)

- **425 of 5,185 texts, score 331.6 against 218.6.** Examples are «الهادي» to Hádí and «الصادق» to Ṣádiq. On invocations without ‘Alí and Amín, 33 of 3,454 texts remain. The common formula with «العلي» shows no excess.
- **Statistical significance** · Yes, adjusted p = .0002. One of two tests with Holm correction. 9,999 deals of names among recipients, one vote for each. Rule fixed after three examples had been seen, which were left out.
- **Previously known?** Play on names is familiar. The count with a control is new.. A visible habit and not a cipher. Photographs confirm six of seven openings looked up. BH10653 has no such opening in INBA 38.

### [Do openings by the Báb use a word from the root of the recipient’s name?](recipient-names/README.md)

- **26 of 158 texts, score 55.9 against 16.6.** Some matches are address lines that name the person. The invocations that remain concern about four people, chiefly ‘Aẓím and ‘Abdu’l-Karím.
- **Statistical significance** · Yes, adjusted p = .0002. One of two tests with Holm correction. 9,999 deals of names among recipients, one vote for each. Rule fixed after three examples had been seen, which were left out.
- **Previously known?** Play on names is familiar. The count with a control is new.. The rule passed, but the catalogue may have inferred recipients from openings, and one person can be listed several times. A lead.

## Reading the recipient’s name from the call in a tablet

### [Does the first call by name in a tablet of Bahá’u’lláh give the catalogue’s recipient?](recipient-clues/README.md)

- **671 of 847 held-out predictions exact (79.2%), 806 share a name (95.2%).** The rule predicts for 847 of 3,336 held-out tablets (25.4%). Of 30 misses read, 21 give one name of the catalogue’s two or a title, such as «یا رضا» for Muḥammad-Riḍá.
- **Statistical significance** · Yes, p = .0001 for exact and partial. 10,000 deals of the catalogue’s names among the tablets with a prediction give 2.4% exact and 9.4% partial. Rule and predicted ranges fixed on the even-numbered half.
- **Previously known?** Calling the recipient by name is familiar. The held-out count against the catalogue is new. Typed texts and catalogue recipients of the Partial Inventory collection, read with a fixed script by Claude Opus 5.5. Not checked by a person.

### [When the call gives two names, as in «یا علی قبل حیدر», is the prediction exact more often?](recipient-clues/README.md)

- **128 of 139 exact (92.1%).** 4.2% of the held-out tablets. 136 of 139 share a name. Of these, the codes with قبل or بعد: 109 of 116 exact.
- **Statistical significance** · Yes, p = .0001. The same 10,000 deals give 7.1% exact and 58.3% partial. Subset fixed in advance.
- **Previously known?** The code «X قبل Y» was read in research/name-code/README/. Typed texts and catalogue recipients of the Partial Inventory collection, read with a fixed script by Claude Opus 5.5. Not checked by a person.

### [Does the attributed tablet that greets the most of the same people have the same Recipient?](recipient-clues/README.md)

- **14 of 172 held-out tablets (8.1%), against 1.3% by chance.** Real but too weak to use. With four or more shared names none of 54 has the same Recipient. No column was added to the predictions.
- **Statistical significance** · p = .0001, but below the one in four fixed in advance. 10,000 deals of the nearest tablets’ Recipients among the targets. Development half 16 of 173 (9.2%).
- **Previously known?** Borrows the greeting lists of research/name-code/README/. Typed texts and catalogue recipients of the Partial Inventory collection, read with a fixed script by Claude Opus 5.5. Not checked by a person.

### [How often does the rule name someone where the catalogue’s Recipient field is empty?](recipient-clues/README.md)

- **127 of 2,539 silent tablets (5.0%), against 25.4% in the held-out half.** Only 8.2% of the silent tablets call anyone with «یا» or «ای», against 36.4%. About nine of the 127 predictions are plainly not a person, such as «ای جمال جود».
- **Statistical significance** · Not tested. Descriptive. The rule applied unchanged. Its precision on these tablets is not measured.
- **Previously known?** Lower coverage was predicted. Typed texts and catalogue recipients of the Partial Inventory collection, read with a fixed script by Claude Opus 5.5. Not checked by a person.

### [Do the scribal headings in the manuscripts name the person predicted for a silent tablet?](recipient-clues/README.md)

- **3 of 22 headings name someone: 1 hit, 2 misses.** Ḥasan agrees. A visitation prayer for three people and a copy sent to Muḥammad-Javád disagree with «هادی» and «جمال», which are not a person. BH10417 reads «سمیع» where «اسمعیل» was predicted, not settled. At 12 controls 6 of 6 named headings agree with the catalogue.
- **Statistical significance** · Too small to judge. The protocol asked for four named headings. Predictions written down before any page was opened. A name counts only where two blind readers agree. The scoring script was written after the readings.
- **Previously known?** New comparison. research/name-code/README/ found named headings before three of eleven texts. INBA volumes photographed by the Afnan Library, read by two model readers (Claude Opus 5.5). No person has read the pages.

## The Báb’s daily register and the Book of Five Modes

### [Is the figure that the Báb’s register gives for a day named in that day’s text?](day-register/README.md)

- **Only Fáṭimah is most frequent in her own group.** Seven predictions, score 0.79 against 0.50 by chance. The book says “that Letter” instead.
- **Statistical significance** · No, p = .18, adjusted .71. One of five tests with Holm correction. 99,999 deals of the predictions among the twelve groups.
- **Previously known?** New comparison. MacEoin describes the register.. Book of Five Modes, BB00005 and printed edition. Register read from photographs by two blind model readers.

### [Do the texts of days 11, 12 and 14 name the Imáms that the order of the register implies?](day-register/README.md)

- **None of three.** Score 0.21 against 0.17 by chance.
- **Statistical significance** · No, p = .31, adjusted .92. One of five tests with Holm correction. 99,999 deals of the predictions among the twelve groups.
- **Previously known?** New comparison. Book of Five Modes, BB00005 and printed edition. Register read from photographs by two blind model readers.

### [Is the recipient in the register named more often in that day’s text?](day-register/README.md)

- **Two of six are most frequent in their own group.** Score 1.23 against 0.50 by chance. Two of eight recipients were left out because the readers did not confirm the word.
- **Statistical significance** · No, p = .013, adjusted .063. One of five tests with Holm correction. 99,999 deals of the predictions among the twelve groups.
- **Previously known?** Lambden’s working list already names most recipients. Book of Five Modes, BB00005 and printed edition. Register read from photographs by two blind model readers.

### [Do first letters of words spell the day’s figure or recipient in that day’s text?](day-register/README.md)

- **None in its own group.** Planted names, one for each day, were found in 100 of 100 trials.
- **Statistical significance** · No, p = 1. One of five tests with Holm correction. 99,999 deals of the predictions among the twelve groups.
- **Previously known?** New comparison. The earlier recipient study left this book out.. Book of Five Modes, BB00005 and printed edition. Register read from photographs by two blind model readers.

### [Do last letters of words spell the day’s figure or recipient in that day’s text?](day-register/README.md)

- **None in its own group.** Planted names, one for each day, were found in 100 of 100 trials.
- **Statistical significance** · No, p = 1. One of five tests with Holm correction. 99,999 deals of the predictions among the twelve groups.
- **Previously known?** New comparison. The earlier recipient study left this book out.. Book of Five Modes, BB00005 and printed edition. Register read from photographs by two blind model readers.

### [Is the stone that the register names for days 1, 3 and 4 most frequent in that day’s text?](day-register/README.md)

- **No reliable excess.** Score 0.43 against 0.33 by chance. The count includes a common formula with the word for ruby. Among the fines themselves, only day 3 has the stone named for it alone.
- **Statistical significance** · No, p = .27. All 504 deals among nine groups. A sixth test, fixed after the first five and after days 5 to 7 had been seen.
- **Previously known?** New comparison. Book of Five Modes, BB00005 and printed edition. Register read from photographs by two blind model readers.

### [Does the Book of Five Modes repeat the register’s rule for each day?](day-register/README.md)

- **Yes on days 5 to 7 in every detail, with differences on days 1 to 4.** The figure is called “that Letter” and is to be mentioned five times each night and day. Days 5, 6 and 7 have the same stones and numbers as the register. Day 3 has another number and day 4 another stone.
- **Statistical significance** · Not tested. Noticed after the tests. Descriptive. Twelve groups read for the rule and the fine.
- **Previously known?** No earlier comparison found in the sources checked. Book of Five Modes, BB00005 and printed edition. Register read from photographs by two blind model readers.

### [Does a separate letter by the Báb give the same recipients as the register and index?](day-register/README.md)

- **Yes for seven days, with one divine name that differs.** BB00334, to ‘Abdu’l-Karím of Qazvín, pairs names with recipients for days 3 to 9. It has «الجليل» where the register has «الأجمل» for ‘Aẓím.
- **Statistical significance** · Not tested. Noticed after the tests. Descriptive. The register could not be read for the recipients of days 3 and 7, where the index was used.
- **Previously known?** Lambden’s list has most of the recipients. No earlier use of this letter found in the sources checked. Book of Five Modes, BB00005 and printed edition. Register read from photographs by two blind model readers. The letter was read as a typed text only.

### [Who is addressed in the text of day 17, which the lists leave without a recipient?](day-register/README.md)

- **Dayyán, in the commentary.** BB00005 ¶1533 says «یا اسم الدیان». Bahá’u’lláh quotes the sentence in three works as revealed for Asadu’lláh Dayyán. He also quotes two addresses from day 3 as spoken to him.
- **Statistical significance** · Not tested. Descriptive. Every address «ان یا …» in the book was listed.
- **Previously known?** The quotations are well known. No list checked connects them with day 17.. Book of Five Modes, BB00005 and printed edition. Register read from photographs by two blind model readers. Print checked on p. 436.

### [Who is the “namesake of that Letter” in the text of day 11?](day-register/README.md)

- **A Ḥusayn, if the register is followed.** BB00005 ¶980 gives no name. The Persian piece of the same day names Ḥusayn son of ‘Alí as the light it speaks of. The register says the text went to «حسین وهابی».
- **Statistical significance** · Not tested. A single case read afterwards. Descriptive
- **Previously known?** No earlier explanation found in the sources checked. Book of Five Modes, BB00005 and printed edition. Register read from photographs by two blind model readers. Print checked on p. 294.

### [Does the divine name of a day have the same number value as its recipient’s name?](day-register/README.md)

- **None of nine days.** Each day’s name was compared with and without the article and in its simple form.
- **Statistical significance** · No. Descriptive count of nine days. Looked up after the tests.
- **Previously known?** Lambden’s working list reports the idea. The equality of Dayyán and Asad, 65, joins two names of one man.. Book of Five Modes, BB00005 and printed edition. Register read from photographs by two blind model readers.

## The missing days of the Book of Five Modes and the rule of two oceans

### [Does any other text by the Báb open with the name of a day missing from the Book of Five Modes?](missing-days/README.md)

- **One candidate, for day 10.** No text opens with the names of days 8, 13, 15 or 16, apart from one section of a visitation. Fifteen texts have the name of day 10, and only BB00654 has the length of a piece.
- **Statistical significance** · Not tested. Search of 651 texts and fourteen typed volumes. The fixed phrases of the five modes find 41 of 59 known pieces.
- **Previously known?** New search. The edition’s editor reports that he had no copy of these days.. Typed texts of the Partial Inventory collection. A text catalogued without its opening name could have been missed.

### [Is BB00654 the missing commentary of day 10?](missing-days/README.md)

- **It is unlike the known commentaries.** Its score of 0.083 on the commentary measure is below all twelve known commentaries, the lowest of which has 0.101. The planned rule had no power for commentaries, as was found afterwards.
- **Statistical significance** · No, p = .61 as planned. p = .29 on the commentary score alone, chosen afterwards. Cosine likeness of letter groups, against 261 other texts. Holm correction over three candidates. All twelve known commentaries exceed 95% of other texts.
- **Previously known?** New comparison. Typed texts of the Partial Inventory collection. The text repeats the words of one surah, which may lower its score. It is not excluded.

### [Are the letters BB00243 and BB00264 pieces of day 10?](missing-days/README.md)

- **Neither passes.** Both open with the divine name of day 10.
- **Statistical significance** · No, adjusted p = .65 and .22. Cosine likeness of letter groups, best of four modes, against 261 other texts. Holm correction over three candidates.
- **Previously known?** New comparison. Typed texts of the Partial Inventory collection. 

### [Do the three candidates have the rule about “that Letter”?](missing-days/README.md)

- **None of the three.** Four of the twelve known commentaries have it, and 18 of 261 other texts use the words.
- **Statistical significance** · Not tested. Absence was not to count against a candidate. Descriptive count fixed in the protocol.
- **Previously known?** The rule was described in the study of the register. Typed texts of the Partial Inventory collection. 

### [Does the Báb state a general rule for reading a sacred text?](missing-days/README.md)

- **Yes, in BB00654 and other late texts.** Words about God in the “ocean of names” are read in the “ocean of creation” as words about the Manifestation of the age. He works this out on the first surah for each age and says that the meaning of all books is like this.
- **Statistical significance** · Not tested. Noticed after the tests. Descriptive. 67 uses of the ocean of names and 35 of the ocean of creation in 651 texts. Nine places give both readings.
- **Previously known?** The teaching is well known. No earlier discussion of this text was found in one web search.. BB00654 is a typed text without a photograph. BB00027 ¶¶45 and 48 were checked in a scan. An open rule of interpretation and not a cipher.

### [Does Bahá’u’lláh use the pair of the two oceans?](missing-days/README.md)

- **No.** He has the ocean of names 32 times in 31 texts and the ocean of creation never.
- **Statistical significance** · Not tested. Descriptive. Exact words in 11,661 texts.
- **Previously known?** New count. Typed texts of the Partial Inventory collection. Other wording for the same idea was not searched.

### [Which texts by the Báb put David before Moses, as Bahá’u’lláh was asked about?](missing-days/README.md)

- **Eight texts.** BH00018 ¶28 reports the question and answers it. BB00118 and BB00680 give 500 years from David to Moses and 500 from Moses to Jesus. BB00005 has the other order in two places.
- **Statistical significance** · Not tested. Noticed after the tests. Descriptive. Every paragraph that names both within 160 letters was read.
- **Previously known?** ‘Abdu’l-Bahá explained that there were two Davids. Neither he nor Bahá’u’lláh names the text of the Báb.. Typed texts. The print of BB00005 ¶1054 was checked.

### [Is the Isfahan date that the catalogue gives to BB00654 right?](missing-days/README.md)

- **Probably not. It looks later.** It has all five late expressions that were counted. The only other text with all five is the Book of Five Modes of 1850.
- **Statistical significance** · Not tested. Descriptive count of five expressions in 651 texts by catalogue period. Chosen after reading the text.
- **Previously known?** New observation. Typed texts of the Partial Inventory collection. No dated manuscript was seen.

## The rule of two oceans and Bahá’u’lláh’s explanations

### [Does the Báb’s rule of two oceans predict the meanings that Bahá’u’lláh gives to words better than a plain reading does?](two-oceans/README.md)

- **No. Each alone is right in three places.** In 95 places the rule and the plain reading are each right 35 times. They differ only for words about God and the Last Day.
- **Statistical significance** · No, p = .66, adjusted .66. One-sided sign test, one of two with Holm correction. Both were needed for a hit.
- **Previously known?** First test of a rule proposed in the study of the missing days. Typed texts of the Partial Inventory collection. Terms and explanations split and coded by blind model readers, two for each list.

### [Does the rule of two oceans match the meanings better than explanations dealt out at random?](two-oceans/README.md)

- **Yes, but a plain reading does equally well.** 35 of 95 places against 11.2 by chance. The matches come from believers, unbelievers, the path and worship, where both readings predict the same.
- **Statistical significance** · Yes, p = .00001, adjusted .00002. It does not support the rule. 99,999 deals. One of two tests with Holm correction. The weakness was recorded before the explanations were coded.
- **Previously known?** First test of a rule proposed in the study of the missing days. Typed texts of the Partial Inventory collection. Terms and explanations split and coded by blind model readers, two for each list.

### [Does Bahá’u’lláh explain words about God as the Manifestation more often than other words?](two-oceans/README.md)

- **3 of 41 places against 16 of 271.** The upper bound for the first share is 18%. Counting “his appearance” as well gives 7 of 41 against 20 of 271, p = .047, noticed afterwards and not corrected.
- **Statistical significance** · No, p = .47. One-sided Fisher test, fixed before the explanations were coded and outside the passing rule. Power .98 if the rule were right in 30% of places.
- **Previously known?** First test of a rule proposed in the study of the missing days. Typed texts of the Partial Inventory collection. Terms and explanations split and coded by blind model readers, two for each list.

### [Does the rule of two oceans predict how Bahá’u’lláh explains verses of the Qur’an?](two-oceans/README.md)

- **No. The rule alone is right in 4 places, the plain reading alone in 7.** Words about God are explained as the Manifestation in 3 of 17 places, other words in 7 of 38. One of the four successes was a wrong split.
- **Statistical significance** · No, p = .89 and .66, adjusted 1 and 1. Sign test and Fisher test with Holm correction, on 78 explanations in 23 texts. Power .54 if the rule were right in half of the places.
- **Previously known?** New sample, fixed after the first result. Typed texts of the Partial Inventory collection. Terms and explanations split and coded by blind model readers, two for each list.

### [Can the rule be tested on the formulas «مقصود از» and «المقصود من» alone?](two-oceans/README.md)

- **No. 15 places where 20 were needed.** Of 134 terms on which two readers agreed, 119 are outside the rule. A second sample was then fixed and pooled.
- **Statistical significance** · Not tested. 500 places in 372 texts, with 136 explanations. Threshold set in the protocol.
- **Previously known?** New sample. Typed texts of the Partial Inventory collection. Terms and explanations split and coded by blind model readers, two for each list.

### [Do the two authors explain the words “Guide us to the straight path” in the same way?](two-oceans/README.md)

- **No.** For the Báb the path is what God has revealed in the Book of the age. In the Seven Valleys it is the love of God’s Essence and freedom from self, quoted from Khwája ‘Abdu’lláh.
- **Statistical significance** · Not tested. A single case noticed afterwards. Descriptive. BB00654 ¶¶10 and 12, BH00047 ¶39.
- **Previously known?** The passage in the Seven Valleys is well known. No earlier comparison with BB00654 was looked for.. Typed texts of the Partial Inventory collection.

## The Báb’s letter meanings as a key to Bahá’u’lláh’s

### [Are the meanings that Bahá’u’lláh gives to letters in the Báb’s list of letter meanings more often than by chance?](letter-meanings/README.md)

- **1 of 26, where chance gives five.** The one match is Alif for the oneness of God. Counting what either reader found gives 7 of 41 against 8.8 expected.
- **Statistical significance** · No, p = .999, adjusted 1. Exact one-sided test. Chance draws words with the same first letter from his phrases “X of God”. One of two with Holm correction. Power .96 if the key were right half the time, .37 at 30%.
- **Previously known?** A larger and different test than the masked forecasts of letter meanings in research/semantics/README/. It uses a table made from the Báb’s texts and every passage found by a fixed search.. Typed texts of the Partial Inventory collection. Letters and meanings written down by blind model readers, two for each passage.

### [Does the Báb’s list give Bahá’u’lláh’s letter meanings more often than the older Shí‘í explanations of the alphabet do?](letter-meanings/README.md)

- **Neither gives any of the 26.** Both lists were cut to the same number of words for each letter.
- **Statistical significance** · No, p = 1, adjusted 1. One-sided sign test. One of two with Holm correction. Both were needed for a hit.
- **Previously known?** The traditional explanations are in Ma‘ání al-Akhbár, ch. 24, and al-Káfí. Typed texts of the Partial Inventory collection. Letters and meanings written down by blind model readers, two for each passage.

### [Does the Báb give a letter the same meaning from one text to another?](letter-meanings/README.md)

- **Seldom. 84 of 318 meanings return in a second text.** Alif has 56 meanings and Há’ 30. He writes that a letter “has many stations”. Bahá’u’lláh explains الم three times in one commentary, each time differently.
- **Statistical significance** · More than by chance, p = .0001. For the 178 meanings that do not begin with their letter 28 against 20, p = .04. Both noticed afterwards and not corrected. 9,999 deals of the meanings inside each text.
- **Previously known?** Found after the main test. Typed texts of the Partial Inventory collection. Letters and meanings written down by blind model readers, two for each passage.

### [Does either author read a name from the order of detached letters?](letter-meanings/README.md)

- **Yes. Bahá’u’lláh reads ‘Alí before Muḥammad from الم.** Lám is the letter of guardianship and Mím the letter of prophethood, and Lám stands first. He applies this to the name of the Báb. The Báb reads the same letters as Muḥammad, ‘Alí and Fáṭimah.
- **Statistical significance** · Not tested. A stated reading noticed afterwards. Lám comes first in all eight chapters that open with both letters, so the order cannot be tested on the Qur’an. Descriptive. BH00020 ¶¶40–41 and BB00008 ¶6.
- **Previously known?** Printed in Má’idiy-i-Ásmání 4, p. 68. No earlier discussion was found in one web search.. Typed text compared with the print and with INBA 36, p. 227, by one model reader who knew the passage.

## Names spelled by called letters

### [Do letters that Bahá’u’lláh calls one after another in a tablet spell a name in order?](name-code/README.md)

- **Three of the three untouched texts that could spell one.** Ḥasan, Ṣádiq and Báqir. In the third, one letter stands inside a quotation. Seven other texts have letters that cannot spell a name of the table.
- **Statistical significance** · Yes, p = .0046. Without the doubtful text p = .028. The same letters in every order. The rule was fixed after two cases had been noticed, and these two and BH03402 were left out.
- **Previously known?** BH03402 was known to this project. No earlier list was found in one web search. Typed texts of the Partial Inventory collection, read with a fixed script.

### [How many tablets spell a person’s name by called letters?](name-code/README.md)

- **Ten of 11,661. Eight spell a whole name and two most of one.** Báqir three times, Mihdí twice, Ḥasan, Ṣádiq, Muḥammad, and in part ‘Andalíb and Muḥammad. Where the catalogue names a recipient, the name agrees in all but the doubtful case.
- **Statistical significance** · Not tested. A wider search made after the test. Descriptive. Four of the rows were checked in manuscripts.
- **Previously known?** BH03402 was known. The same device spells the opening formula in the Báb’s BB00057 and BB00070 and the word Haykal in BH00007. Typed texts, with four tablets copied from photographs by model readers who did not know the purpose.

### [Who is the unnamed recipient of BH00254, whose letters spell Mihdí?](name-code/README.md)

- **Very probably the Mihdí of BH00365.** Both tablets greet Maḥmúd, Muḥammad-Riḍá and Muḥammad-Ṣádiq in this order. The catalogue gives BH00365 to Mírzá Mihdí Khán of Fatḥ-Ábád, and BH00254 greets the friends in Fatḥ-Ábád.
- **Statistical significance** · Not tested. No other text by Bahá’u’lláh in the collection greets these three, in any order. Descriptive, noticed afterwards.
- **Previously known?** The catalogue leaves the recipient empty. Typed texts of the Partial Inventory collection, read with a fixed script.

### [Is a name written with نبيل found in plain writing in the same text, with محمد in its place?](name-code/README.md)

- **3 of 30, with 1.9 expected.** The development half had 6 of 36 against 3.7.
- **Statistical significance** · No, p = .30, adjusted 1. One of four with Holm correction. Exact upper tail, with chance from the 200 texts most similar in plain names and length. Power .41 at the rate found for names written in full.
- **Previously known?** New count. One example was read in an earlier study, research/blind/README/. That نبيل stands for محمد is well known. Typed texts of the Partial Inventory collection, read with a fixed script.

### [Is a name written with a letter found in plain writing in the same text, with a name that begins with that letter?](name-code/README.md)

- **3 of 21, with 2.0 expected.** The development half had 7 of 26 against 2.5, which did not return.
- **Statistical significance** · No, p = .33, adjusted 1. One of four with Holm correction. Exact upper tail, with chance from the 200 texts most similar in plain names and length. Power .22 at the same rate.
- **Previously known?** New count. One example was read in an earlier study, research/blind/README/. Typed texts of the Partial Inventory collection, read with a fixed script.

### [Is a name written as one letter before another found in plain writing in the same text?](name-code/README.md)

- **2 of 33, with 3.0 expected.** The development half had 6 of 35 against 2.6, mostly from Ḥá before Sín.
- **Statistical significance** · No, p = .85, adjusted 1. One of four with Holm correction. Exact upper tail, with chance from the 200 texts most similar in plain names and length. Power .30 at the same rate.
- **Previously known?** New count. One example was read in an earlier study, research/blind/README/. Typed texts of the Partial Inventory collection, read with a fixed script.

### [Does “A before B” give the order in which the same text writes the name plainly?](name-code/README.md)

- **42 of 51 texts, with 40.2 expected.** Most pairs, such as Muḥammad-‘Alí, are far more common in one order, so chance already gives the coded one.
- **Statistical significance** · No, p = .33, adjusted 1. One of four with Holm correction. Only texts with one of the two orders were counted.
- **Previously known?** New count. One example was read in an earlier study, research/blind/README/. Typed texts of the Partial Inventory collection, read with a fixed script.

### [Does the name that the scribe writes above a tablet agree with the coded name inside it?](name-code/README.md)

- **Three named, three agree, none contradicts.** Muḥammad-‘Alí twice and Háshim once. One other heading repeats the code and seven places have no name. The third name stands in a sentence that introduces the tablet, so there are two headings in the strict sense.
- **Statistical significance** · Too few for a test. The protocol asked for three headings. Predictions written down first. Two blind readers agree on every name.
- **Previously known?** New comparison. INBA 35, 41 and 51, photographs of the Afnan Library, copied by two model readers. Two places checked again.

### [Do the authors explain the code themselves?](name-code/README.md)

- **Yes, in at least three places by Bahá’u’lláh and one by the Báb.** BH06472 speaks of a name that matches the number of Nabíl. BH00365 and BH11650 call a namesake of Bahá’u’lláh by the first two letters of Ḥusayn and of ‘Alí. In BB00614 the Báb writes to one whose name equals Waḥíd.
- **Statistical significance** · Not tested. Descriptive, found by searching afterwards.
- **Previously known?** The values of Nabíl and Waḥíd are well known. Typed texts of the Partial Inventory collection, read with a fixed script.

## The Báb’s number riddles

### [Do four key words in the Báb’s passage on gold pick out substances that blind readers propose?](number-riddles/README.md)

- **One of four has a match. Copper, مس, is 100 like مليك and second in both lists.** The keys for the other three fit no name in either list.
- **Statistical significance** · No, p = .11 for all four together. Copper alone p = .054, adjusted .22. The keys were compared with 332 other words that follow “the name” in the Báb’s texts. Score is 1 divided by the rank of the first match.
- **Previously known?** I saw the reading of copper before the test. No published solution was found, but Saiedi’s book was not available. Lists by two model readers who were not told that numbers were involved. Key words checked in a photograph of the printed edition.

### [Does the same test succeed when the faulty typed passage is corrected from the photograph?](number-riddles/README.md)

- **Copper is first in both lists. The other three again fit nothing.** The corrected text says that the second unnamed thing is an oil.
- **Statistical significance** · No by the rule fixed in advance. Copper p = .027, adjusted .11, doubled for the second look .22. All four together p = .031, uncorrected for the second look. Two new readers, same keys, score and comparison.
- **Previously known?** Second round of the test above. Lists by two model readers who were not told that numbers were involved. Key words checked in a photograph of the printed edition.

### [Is the oil whose name equals الكشيف the oil of wax, شمع?](number-riddles/README.md)

- **Neither of two new readers named wax.** شمع and كشيف are both 410. This was noticed after the first round and the correction of the text.
- **Statistical significance** · No support beyond the equal number. The second round was the test of this reading.
- **Previously known?** New reading, not supported. Lists by two model readers who were not told that numbers were involved. Key words checked in a photograph of the printed edition.

### [Where the person behind a number riddle of the Báb is known from elsewhere, does the number agree?](number-riddles/README.md)

- **Yes for himself, Dayyán and, if the question is his, ‘Aẓím. For Yaḥyá only in the spelling يحي. No for Áminah.** الرب and علي محمد are 202. لله and ديان are 65. عظيم and شيخ علي are 1020. وحيد and يحي are 28, while يحيى is 38. Áminah should be 275 and is 96.
- **Statistical significance** · Not tested. Most answers were known beforehand. Descriptive. The key is usually counted without the article.
- **Previously known?** That ‘Aẓím equals Shaykh ‘Alí is in print, credited to Lambden. The others are known or follow from the recipient. Typed texts of the Partial Inventory collection, read with a fixed script. Four passages checked in photographs of INBA 29.

### [Can the number alone identify the person in the Báb’s riddles with no known answer?](number-riddles/README.md)

- **No. Most keys fit between 30 and 116 ordered pairs of common names.** For القيوم the only single name is Yúsuf, and the Persian Bayán itself gives that equality. The bearer is still a guess.
- **Statistical significance** · Not tested. Count over 201 single names and their 40,200 ordered pairs. Compound and family names are not covered.
- **Previously known?** New count. Typed texts of the Partial Inventory collection, read with a fixed script.

### [Is the one “whose name equals the name of thy Lord, the Exalted, the Great” in the Book of Names ‘Aẓím?](number-riddles/README.md)

- **Probably. Five of 14 texts to him alone open with «العلي العظيم», against 6 of 266 to others.** Only the second divine name, عظيم, gives the number of شيخ علي.
- **Statistical significance** · Noticed afterwards. Fisher p = .00006, not corrected, and the openings are not independent. One-sided Fisher test on the first 30 words of texts with a recipient.
- **Previously known?** The equality of the two names is in print. No earlier link to this passage was found. Typed texts of the Partial Inventory collection, read with a fixed script. Passage checked in INBA 29, page 617.

### [Does the Báb’s hint about the elixir and the name شهيد work out?](number-riddles/README.md)

- **Yes if the letter’s name باء, 3, is taken away. 322 less 3 is 319.** With the letter’s value, 2, or with the article on the other word it does not.
- **Statistical significance** · Noticed afterwards, with several ways to count. Descriptive.
- **Previously known?** New observation. Typed texts of the Partial Inventory collection, read with a fixed script.

## Letters as amounts of the four elements

### [Do the letters of a four-letter name take fire, air, water and earth in order in passages outside the recipe that gave the rule?](letter-recipes/README.md)

- **No passage met the conditions fixed in advance.** Of 155 passages none names a four-letter word and gives elements to two of its letters in the same paragraph. The word is named elsewhere, or has two or three letters.
- **Statistical significance** · Not scored. Exact combination of the chances for each passage was planned, with Holm correction over three tests.
- **Previously known?** The rule comes from BB00003 ¶¶228–229. The order of the elements is conventional. Typed texts of the Partial Inventory collection, read by two model readers for each half who were not told the rule.

### [Does the place of a letter in the word predict its element better than the older fixed table does?](letter-recipes/README.md)

- **No passage met the same conditions.** The words noticed afterwards are listed in a separate row.
- **Statistical significance** · Not scored. One-sided sign test over passages was planned.
- **Previously known?** The fixed table follows the abjad order in fours. Typed texts of the Partial Inventory collection, read by two model readers for each half who were not told the rule.

### [Do amounts of the elements in Bahá’u’lláh’s texts equal the letter values of a divine name?](letter-recipes/README.md)

- **None of 69 passages gives amounts for a mixture.** In BH00212 ¶23 each element has two parts, such as heat and dryness. These are qualities.
- **Statistical significance** · Not scored. Comparison with all orders of the amounts was planned.
- **Previously known?** New question. Typed texts of the Partial Inventory collection, read by two model readers for each half who were not told the rule.

### [Does a manuscript have “the number of Ḥá’” where the typed recipe for الرحيم has “the number of water”?](letter-recipes/README.md)

- **Two related copies have الحآء. The older copy is blotted there and the readers rank ه first.** The prediction was written down before any photograph of the page was looked for. A line about water was also expected in the third section and is not there.
- **Statistical significance** · One word, no p-value. The two copies that agree count as one witness. Two readers for each picture, not told what was expected. Neither is certain of any of the three words.
- **Previously known?** New reading of BB00003 ¶215. Photographs of two Bayanic scans and Princeton Third Series 30.

### [How does the Báb turn a divine name into amounts of the four elements?](letter-recipes/README.md)

- **The letters in order are fire, air, water and earth, and each letter’s value is the amount.** For واحد he gives 6, 1, 8 and 4. For رحيم he gives ر to fire, ي to water and م to earth, in sections of one gate.
- **Statistical significance** · Stated by the author. Descriptive.
- **Previously known?** Known text. No earlier account of the rule was looked for. Typed text, with the words for the letters checked in photographs.

### [Does the Báb give the letters of other words to the elements in the same order?](letter-recipes/README.md)

- **Yes in all three words noticed, محمد, انا and كن.** ح is air in محمد and water in واحد. م is fire in محمد and earth in رحيم. The Alif of انا is both fire and water. A fixed table cannot give this.
- **Statistical significance** · Noticed afterwards. The order of the elements is conventional, so agreement is weak evidence. Descriptive. Elsewhere he assigns elements by size of number, by the alphabet or by divine name.
- **Previously known?** New collection of cases. Typed texts of the Partial Inventory collection, read by two model readers for each half who were not told the rule.

### [Which letters are missing beside air, water and earth in BB00029 ¶69?](letter-recipes/README.md)

- **ق, ر and ش, by the order of the alphabet.** The passage goes down the abjad order. ف stands just before and ت just after, and ص is given to fire.
- **Statistical significance** · Restoration, not yet checked in a manuscript. Descriptive.
- **Previously known?** New restoration. Typed text of the Partial Inventory collection.

### [Does the Báb’s usage elsewhere decide between الحق and المحيي for water in BB00421 ¶1?](letter-recipes/README.md)

- **It favours المحيي, which goes with water in BB00065 ¶22 and BB00022 ¶61.** BB00010 ¶141 has المحيي with air, so the usage is not fixed.
- **Statistical significance** · Noticed afterwards. Descriptive.
- **Previously known?** The two readings were known from the study of groups of ten. Typed texts of the Partial Inventory collection, read by two model readers for each half who were not told the rule.

## The order of letters and the order of rank

### [When the Báb explains the letters of a word as God, Muḥammad, ‘Alí and others, do the letters follow the order of rank?](letter-rank/README.md)

- **Four usable words where the protocol asked for five.** Seven pairs of letters are in the order of rank and one is reversed, in كن.
- **Statistical significance** · Not scored. The limit would have been missed in any case (p = .049, adjusted .097). Exact count over all orders of the ranks within each word, with Holm correction over two tests.
- **Previously known?** New question, raised by Bahá’u’lláh’s reading of الم. Typed texts of the Partial Inventory collection, read by two model readers who were not told the authors or the question.

### [Do the letters follow the order of rank when Bahá’u’lláh explains them?](letter-rank/README.md)

- **One usable word where the protocol asked for five.** The word is الم in BH00020, the commentary that raised the question. Two pairs are in order and one is reversed.
- **Statistical significance** · Not scored. The same exact count.
- **Previously known?** New question, raised by Bahá’u’lláh’s reading of الم. Typed texts of the Partial Inventory collection, read by two model readers who were not told the authors or the question.

### [Does either author read persons from the order of letters in another place than الم?](letter-rank/README.md)

- **Yes. In BB00657 ¶21 the Báb gives ك to ‘Alí and ن to Muḥammad, and the reverse “in the arc of descent”.** He does not say that the order gives a name. The sentence depends on reading «فالكاف» for the typed «بالكاف».
- **Statistical significance** · Noticed while reading. No p-value. Descriptive. Two further readers, not told what had been noticed, both preferred this reading and gave the other as well.
- **Previously known?** Known text. The literature was not searched. One typed text. No manuscript was seen.

### [Do the authors tie the order of letters to an arc of descent or ascent?](letter-rank/README.md)

- **The Báb does, for كن and for لا and الّا الله. No such place was found in Bahá’u’lláh’s texts.** The Báb mentions the arcs at 16 places in 9 texts, four of them with letters named beside.
- **Statistical significance** · Noticed afterwards. A word that can be read both ways gives no fixed order. Descriptive search for the usual words.
- **Previously known?** The two arcs are an older idea. Typed texts of the Partial Inventory collection.

## Places named by a letter

### [Do the letters in “the land of Ṭá’” and similar phrases begin the name of a town in the recipient’s surname?](place-letters/README.md)

- **More often than chance. 18 of 72 recipients, 12.0 expected.** A surname tells where a family came from, so many misses are expected. Without Ṣád the result falls to p = .096.
- **Statistical significance** · p = .017, adjusted .017. 99,999 random deals of the towns among the same recipients, one-sided, with Holm correction over two tests.
- **Previously known?** New question. The Reference Library’s notes to the Aqdas already say that Bahá’u’lláh often uses a place’s initial letter. Typed texts and catalogue of the Partial Inventory collection.

### [Do these letters fit a town written out in the same text by Bahá’u’lláh?](place-letters/README.md)

- **More often than chance. 41 of 885, 26.7 expected.** A wrong rule, the last letter of the name, gives 22 where 18.9 are expected. Groups of two or more letters carry most of the result.
- **Statistical significance** · p = .0015, adjusted .0029. 99,999 random deals of the towns among texts of similar length, one-sided, with Holm correction over two tests.
- **Previously known?** New question. The Reference Library’s notes to the Aqdas already say that Bahá’u’lláh often uses a place’s initial letter. Typed texts and catalogue of the Partial Inventory collection.

### [Do the Báb and Bahá’u’lláh use the same letter for the Báb’s home?](place-letters/README.md)

- **Usually not. The Báb writes the land of Fá’, Bahá’u’lláh usually the land of Shín.** The Báb has Fá’ in five texts and Shín in none. Bahá’u’lláh keeps Fá’ in BH02858 and BH00327, which speak of the Báb’s life.
- **Statistical significance** · Noticed while reading. No p-value. Descriptive reading of all places.
- **Previously known?** No earlier discussion found in two web searches. Printed Persian reference works were not checked. Typed texts and catalogue of the Partial Inventory collection.

### [What does Bahá’u’lláh mean by “The Ṭá’ is in turmoil, and from the land of Fá’ My Herald has appeared”?](place-letters/README.md)

- **He explains it himself in BH00843 ¶9, with “the land of Shín” where the verse has Fá’.** The turmoil is linked there with the coming of Badí‘. In BH00173, of 1881, the turmoil of Ṭá’ is said not to have happened yet.
- **Statistical significance** · Noticed while reading. No p-value. Search for the rare word ولج in both authors’ texts.
- **Previously known?** No earlier discussion found in two web searches. Printed Persian reference works were not checked. Typed texts of the Partial Inventory collection. The key lines were read in photographs of INBA 18 and INBA 34.

### [Does the rule of initial letters hold for the Báb’s place letters?](place-letters/README.md)

- **Six of 28 texts have an independent answer, too few for a test.** Read in context, Ṣád is Iṣfahán in three texts and Fá’ is Shíráz or Fárs in three.
- **Statistical significance** · Not scored. None. The protocol ruled a test out because of the small number.
- **Previously known?** New question. The Reference Library’s notes to the Aqdas already say that Bahá’u’lláh often uses a place’s initial letter. Typed texts and catalogue of the Partial Inventory collection.

## Sentences that believers asked about

### [When Bahá’u’lláh explains a sentence, is the key term of his answer in the first or last letters of its words?](asked-sentences/README.md)

- **Two of 39 fit, 0.7 expected.** Both are three-letter words in the long paragraph around the sentence. None is in a sentence itself. The test finds a reading planted in a tenth of the sentences 95 times in 100, and 64 with the second reader’s copies.
- **Statistical significance** · No, p = .16, adjusted .31. Second reader p = .52. Key terms dealt out again 9,999 times among 39 sentences, one-sided, with Holm correction over three tests.
- **Previously known?** New question, proposed in the study of place letters. Typed texts of the Partial Inventory collection, split by two model readers who were not told the tests.

### [Does the key term of his answer equal a word or a run of words in the sentence by abjad value?](asked-sentences/README.md)

- **None of 39 fits, 0.5 expected.** A reading planted in a tenth of the sentences is found 97 times in 100, and 79 with the second reader’s copies. One planted in a twentieth is not found.
- **Statistical significance** · No, p = 1 for both readers. Key terms dealt out again 9,999 times among 39 sentences, one-sided, with Holm correction over three tests.
- **Previously known?** New question, proposed in the study of place letters. Typed texts of the Partial Inventory collection, split by two model readers who were not told the tests.

### [Do words of his answer stand in the text that the sentence comes from?](asked-sentences/README.md)

- **More often than in texts of similar length. 36% of the words against 21%, in 27 cases.** A stricter comparison made afterwards gives 31% against 24%, p = .014. Verses of the Aqdas show no excess. Shared subject matter is enough to explain it.
- **Statistical significance** · p = .0009, adjusted .0027. Rank among the fifty nearest texts by the same author, 9,999 random draws, with Holm correction over three tests.
- **Previously known?** New question, proposed in the study of place letters. Typed texts of the Partial Inventory collection, split by two model readers who were not told the tests.

### [How often does Bahá’u’lláh explain a sentence by letters or numbers when he is asked about it?](asked-sentences/README.md)

- **Three of 39 by both readers, at most five with doubtful and longer answers.** In all five the passage asked about names its letters or numbers. This was noticed afterwards.
- **Statistical significance** · Descriptive. The upper 95% bound for three of 39 is 19%. Coded by two readers, kappa .82 for what counts as a case.
- **Previously known?** New question, proposed in the study of place letters. Typed texts of the Partial Inventory collection, split by two model readers who were not told the tests.

### [Why does the Persian Bayán call the eighth Imám the tenth successor?](asked-sentences/README.md)

- **Bahá’u’lláh explains it in BH00164 ¶15. The Primal Will is counted first and Fáṭimah third.** Counting from ‘Alí he is eighth, and from the eternal Essence eleventh. All three are called true, and the next paragraph sets such matters aside.
- **Statistical significance** · Noticed while reading. No p-value. Descriptive reading of one typed text.
- **Previously known?** Known text. The literature was not searched. Typed texts of the Partial Inventory collection, split by two model readers who were not told the tests.

## The Báb’s answers about sentences

### [Does the Báb explain a sentence by letters more often than Bahá’u’lláh, when the sentence names no letter or number?](bab-answers/README.md)

- **One of 24 against one of 31.** The count takes the kind of the first explanation. The Báb’s case is Qur’an 36:82, where he takes the six from هو and reads the Há’ that is left as God’s command.
- **Statistical significance** · No, p = 1. Fisher’s exact test, two-sided, with Holm correction over four tests.
- **Previously known?** Planned in the study of sentences that Bahá’u’lláh was asked about. Typed texts of the Partial Inventory collection, split by two model readers who were not told the tests.

### [Is the key term of the Báb’s answer in the first or last letters of the sentence’s words?](bab-answers/README.md)

- **None of 26 fits, 0.4 expected.** The test is weak. A reading planted in a tenth of the sentences is found 29 times in 100, and 45 with the second reader’s copies.
- **Statistical significance** · No, p = 1. Second reader p = .50. Key terms dealt out again 9,999 times, one-sided, with Holm correction over four tests.
- **Previously known?** Planned in the study of sentences that Bahá’u’lláh was asked about. Typed texts of the Partial Inventory collection, split by two model readers who were not told the tests.

### [Does the key term of the Báb’s answer equal a word or a run of words in the sentence by abjad value?](bab-answers/README.md)

- **One of 26 fits, 0.9 expected.** A reading planted in a tenth of the sentences is found 76 times in 100, and 40 with the second reader’s copies.
- **Statistical significance** · No, p = .63, adjusted 1. Second reader p = .71. Key terms dealt out again 9,999 times, one-sided, with Holm correction over four tests.
- **Previously known?** Planned in the study of sentences that Bahá’u’lláh was asked about. Typed texts of the Partial Inventory collection, split by two model readers who were not told the tests.

### [Do words of the Báb’s answer stand in the text that the sentence comes from?](bab-answers/README.md)

- **More often than in texts of similar length, but no more than words of his other answers.** 40% of the words against 19%, in 12 cases. Dealing the answers among the sources, as a stricter comparison made afterwards, gives 40% against 37%, p = .30.
- **Statistical significance** · Planned test p = .0002, adjusted .0008. Not upheld by the stricter comparison. Rank among the fifty nearest texts by the same author, 9,999 random draws, with Holm correction over four tests.
- **Previously known?** Planned in the study of sentences that Bahá’u’lláh was asked about. Typed texts of the Partial Inventory collection, split by two model readers who were not told the tests.

### [Does the Báb draw letters only out of passages that name a letter or number, as was noticed for Bahá’u’lláh?](bab-answers/README.md)

- **No. In 5 of 25 answers he reads letters of a passage that names none.** In four of them a plain explanation comes first. One of the five continues an answer of Imam ‘Alí. The steps differ each time.
- **Statistical significance** · Descriptive. One clear case was enough by the protocol. Counted where both readers of the second round agree. They agreed on 45 of 47 items.
- **Previously known?** Planned in the study of sentences that Bahá’u’lláh was asked about. Typed texts of the Partial Inventory collection, judged by two model readers who were not told the author.

### [Do the two authors differ in how often the longer answer reads the letters of a sentence that names none?](bab-answers/README.md)

- **5 of 25 for the Báb, 2 of 31 for Bahá’u’lláh.** Both of Bahá’u’lláh’s concern verses on inheritance that name letters beside the sentence. The question was asked after part of the material had been seen.
- **Statistical significance** · No, p = .22. Fisher’s exact test, two-sided, not corrected.
- **Previously known?** Noticed after the planned tests. Typed texts of the Partial Inventory collection, judged by two model readers who were not told the author.

### [If a final ه that points to God is read as the letter Há’, as the Báb does, does it fit Bahá’u’lláh’s own explanations?](bab-answers/README.md)

- **None of 21 sentences with such an ending or with هو.** None of his answers takes up the letter. The words were listed by machine, and not all of them point to God.
- **Statistical significance** · Exploratory. Not scored. Count over the 39 sentences with known answers.
- **Previously known?** Rule taken from BB00657 ¶8 and BB00105 ¶12. Typed texts of the Partial Inventory collection, split by two model readers who were not told the tests.

### [Do the verses on the coming one that the Báb quotes from Akhláṭí give the name ‘Alí-Muḥammad?](bab-answers/README.md)

- **مح joined to مد gives Muḥammad. The step for ‘Alí gives 121 and not 110.** The Báb says in BB00090 ¶18 that هو multiplied by itself shows ‘Alí. Three typed copies and one photograph were compared. “After Rá’ and Ghayn” is 1200.
- **Statistical significance** · Noticed on the way. No p-value. Reading of BB00015 ¶103, BB00003 ¶5286 and BB00079 ¶42, with INBA 29, pp. 586–587.
- **Previously known?** The verses are translated in Terry’s English of Nicolas’s French, without a solution. The literature was searched only briefly. Read by the investigator, a language model.

## What the authors say is hidden in words

### [Where do the two authors say that something is hidden in words, and how do they say it is found?](hidden-claims/README.md)

- **142 statements by Bahá’u’lláh in 128 texts and 31 by the Báb in 11.** Most of Bahá’u’lláh’s speak of God’s words in general. Where a way is given it is mostly God’s gift, insight or reflection. Twenty-one of the Báb’s stand in the commentary on Joseph, largely as a rhymed refrain.
- **Statistical significance** · Descriptive. Counted where both readers agree. They agreed on 95% of 282 places, kappa .91.
- **Previously known?** Suggested by the two studies of the authors’ answers about sentences. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author or the tests.

### [Does the Báb say more often than Bahá’u’lláh that the hidden thing is found by letters or numbers?](hidden-claims/README.md)

- **4 of 28 statements, against 2 of 122.** With one vote for each text it is 4 of 11 against 2 of 112, p = .0005, checked afterwards. The Báb’s cases come from a few long works, so the kind of work may explain the difference.
- **Statistical significance** · Yes, p = .011, adjusted .034. Fisher’s exact test, two-sided, with Holm correction over three tests.
- **Previously known?** Suggested by the two studies of the authors’ answers about sentences. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author or the tests.

### [Where a text says that it holds something hidden, do the first letters of the words around the statement form readable language?](hidden-claims/README.md)

- **Mean rank .44 among comparison passages, where .50 is chance.** Thirteen texts. The test is weak. A phrase of 12 letters planted in 7 of them would be found 49 times in 100.
- **Statistical significance** · No, p = .76. Best run of 12 letters under a letter-triple model, forward and backward, against 40 passages of equal length by the same author, with Holm correction over three tests.
- **Previously known?** Suggested by the two studies of the authors’ answers about sentences. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author or the tests.

### [Where a text says that it holds something hidden, do the last letters of the words around the statement form readable language?](hidden-claims/README.md)

- **Mean rank .59 among comparison passages, where .50 is chance.** Thirteen texts. The power was measured for first letters only, where it is low.
- **Statistical significance** · No, p = .14, adjusted .29. Best run of 12 letters under a letter-triple model, forward and backward, against 40 passages of equal length by the same author, with Holm correction over three tests.
- **Previously known?** Suggested by the two studies of the authors’ answers about sentences. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author or the tests.

### [What does the Báb say about who can bring out the hidden meanings of the Bayán, and how?](hidden-claims/README.md)

- **Only the Promised One and those whom he teaches.** Persian Bayán II.2 also lets others explain the book in one way only, by referring its “letters” to the Promised One and his Letters or to the gates of fire. Bahá’u’lláh cites the first point in BH00004 ¶364. The rule names persons and uses no letters or numbers.
- **Statistical significance** · Noticed on the way. No p-value. Reading of BB00001 ¶¶146–148, compared with a second typed text.
- **Previously known?** The chapter itself is known. Its use here as a limit on letter keys is the investigator’s reading. Read by the investigator, a language model.

### [What is hidden in the Báb’s number of eight Váḥids of mirrors for Quddús?](hidden-claims/README.md)

- **Bahá’u’lláh says that knowledge is hidden there and does not say what.** BH00006 ¶209 quotes BB00020 ¶14. The context uses the 152 mirrors to show that “mirror” is no unique title. That 152 is also a later way of writing Bahá was noticed afterwards and is not evidence. Of the numbers 1 to 19, eight and nine would both fit the name.
- **Statistical significance** · Noticed on the way. No p-value. Reading in context. The figure 152 is in 268 of Bahá’u’lláh’s texts and in none of the Báb’s.
- **Previously known?** God Passes By is said to cite the phrase, which was not checked in the book. The literature was searched only briefly. Read by the investigator, a language model.

## Instructions to take letters out of a text

### [Do the authors tell a reader to take, count or move letters, and from what?](letter-instructions/README.md)

- **51 instructions, 49 by the Báb in 26 texts and 2 by Bahá’u’lláh in one.** The commonest kind works on one word that the Báb names, and in 31 of his 49 the result is stated. The search catches 12 of 46 paragraphs cited by three earlier studies, or a neighbour of them, so it misses much.
- **Statistical significance** · Descriptive. Counted where both readers agree. They agreed on 98.5% of 263 places, kappa .95.
- **Previously known?** Suggested by the study of what is said to be hidden. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author or the tests.

### [Is an instruction about letters found in more of the Báb’s texts than of Bahá’u’lláh’s?](letter-instructions/README.md)

- **26 of 83 texts in the sample, against 1 of 34.** The Báb wrote more works about letters, and texts enter the sample by the words they use. The result concerns the device and no intention.
- **Statistical significance** · Yes, p = .0005. Fisher’s exact test, two-sided. The only test scored in this study, so no correction applies.
- **Previously known?** Suggested by the study of what is said to be hidden. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author or the tests.

### [Does a general rule that the authors state for taking letters out of a text recover Bahá’u’lláh’s known answers?](letter-instructions/README.md)

- **No rule qualified, so the trial on 39 sentences was not run.** Both readers found one general rule for a text, BB00003 ¶1733. It tells the reader to see the First Unity mirrored in all letters and numbers of the Bayán, and has no step that yields words. BB00175 ¶15 and BB00421 ¶1 do not say how numbers become words.
- **Statistical significance** · Not scored. A rule had to be coded as general and drawn from a passage by both readers, and be usable without a choice of the investigator’s.
- **Previously known?** BB00175 and BB00421 were studied before. The use of BB00003 ¶1733 is new to this project. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author or the tests.

### [Do the sums that the Báb states come out when the steps are carried out?](letter-instructions/README.md)

- **21 of 22 steps.** Among them are 2001 and 2032 against 19 times اللهم, the 693 of the Qur’an’s opening letters and المتكبر, and 11 from the digits of محمد and حسين. The exception is 7 × 4 × 8 in BB00061 ¶13, which is 224 where the typed text says 228.
- **Statistical significance** · Descriptive. Standard abjad. The investigator chose how to read each step, knowing the result. Obscure instructions were left out.
- **Previously known?** Some of these equalities are traditional. Worked out and read by the investigator, a language model.

### [Does the Báb’s stated number correct the word «طرب» in the typed text of BB00289 ¶7?](letter-instructions/README.md)

- **Yes. «ضرب» is 1002, the number of the sura of Unity, and the manuscript has it.** The word comes from Qur’an 57:13, where بسور is 268 as is الله رب. The typed «طرب» would be 211. INBA 98, image 177, has «ضرب», and the figure 1002 stands over the name of the sura.
- **Statistical significance** · Exact prediction, made before the photograph was opened. No p-value. Two model readers who were not told the question read ض, at 75 and 80%. One copy, in a small image.
- **Previously known?** Not known from a source. The literature was not searched beyond one query. Predicted by the investigator, a language model, and read by two model readers.

### [Whose death is asked about in BB00506 ¶11, and what date does the number 698 give?](letter-instructions/README.md)

- **Probably Ḥájí Mírzá Áqásí. Counted in days, the question falls about 3 September 1847.** The separated letters ا ق اس ی spell اقاسی. He is reported to have died on 1 August 1849. Any number up to about 1,900 would give a possible date, so this is a prediction and no confirmation.
- **Statistical significance** · Noticed afterwards. No p-value. 698 days before 1 August 1849. The unit is not stated in the text.
- **Previously known?** The anagram and the count of 698 are in an earlier study here, which left name and date open. Worked out and read by the investigator, a language model.

## Which words carry a figure?

### [Do figures in the Báb’s running text give the number of the words beside them?](counted-words/README.md)

- **2 of 66 places, where chance gives 0.6.** The rule counted the article. Read one by one, several figures fit a word without it or farther away.
- **Statistical significance** · No, p = .10, adjusted .21. Figures dealt again 9,999 times among places of the same author with the same number of digits. One-sided, with Holm’s correction over three tests.
- **Previously known?** Suggested by the study of instructions to count letters. An earlier study asked whether figures replace names. Typed texts of the Partial Inventory collection, compared by script.

### [Do figures in Bahá’u’lláh’s running text give the number of the words beside them?](counted-words/README.md)

- **4 of 425 places, where chance gives 1.5.** All four are accidents when read. Most of his figures are dates or stand in place of a name.
- **Statistical significance** · No, p = .050, adjusted .15. Figures dealt again 9,999 times among places of the same author with the same number of digits. One-sided, with Holm’s correction over three tests.
- **Previously known?** Suggested by the study of instructions to count letters. An earlier study asked whether figures replace names. Typed texts of the Partial Inventory collection, compared by script.

### [Would changing the dots of one letter bring typed words into agreement with the figure beside them?](counted-words/README.md)

- **2 of 485 places, where chance gives 4.5.** A figure in running text is no general check on typed words.
- **Statistical significance** · No, p = .95. Figures dealt again 9,999 times among places of the same author with the same number of digits. One-sided, with Holm’s correction over three tests.
- **Previously known?** Suggested by the study of instructions to count letters. An earlier study asked whether figures replace names. Typed texts of the Partial Inventory collection, compared by script.

### [When the Báb states the number of a named word, does he count the article?](counted-words/README.md)

- **In 8 of 9 words with «ال» the figure fits without it, and in none with it.** 16 statements were found by reading and 13 agree. Elsewhere he counts the article for a purpose, as in 693 for المتكبر. The planned comparison repeated without the article has 5 hits for the Báb, where chance gives 0.9.
- **Statistical significance** · Noticed afterwards. p = .0007 for the repeat, which confirms nothing. Selected by one reader who knew the numbers.
- **Previously known?** The numbers for القدر, محمد, جعفر and فاطمة were discussed in an earlier study here. Worked out and read by the investigator, a language model.

### [Does the source of BB00436 ¶3 have 360, the number of رفيع, where the typed text has 1360?](counted-words/README.md)

- **Neither of two copies has the 1. Whether the figure is 360 is open.** Six blind model readers saw no 1. Princeton 3, f. 141v, has 36, with the same sign as the 6 in its date 1263. In the Qismatí facsimile the figure stands over the word, and its last dot may be a zero or the dot of ف.
- **Statistical significance** · Prediction written down before the photographs were opened. Not confirmed in full. Two readers for each of three sets of details. None gave 6 as a first choice, and the 6 rests on the date.
- **Previously known?** Not known from a source. The literature was not searched. Predicted by the investigator, a language model, and read by six model readers.

### [Can a second list of the nineteen temples confirm names corrected by their numbers?](counted-words/README.md)

- **One case could be checked, and it agrees: «عقد», 174, for the typed «عفد».** BB00108 is the poorer text. 32 of its 59 names have the number, against 50 in BB00005. The typed numbers of rows 11 to 19 run backwards in the first line, which hid 28 agreements.
- **Statistical significance** · Descriptive. One case. One changed dot that gives the number. Alignment of rows 11 to 19 corrected after the first run.
- **Previously known?** The table was studied before in one edition. BB00108 had not been compared. Typed texts of the Partial Inventory collection, compared by script.

## How Bahá’u’lláh reads the Báb’s words when he quotes them

### [Does the Báb’s own rule for explaining the Bayán predict whom Bahá’u’lláh takes his words to be about, better than their plain sense does?](bab-quoted/README.md)

- **Better at 28 places and worse at 19, of 81.** The rule refers praise to the Promised One and blame to his deniers. Where all readers agree it is right at 37 of 62 places, the plain sense at 35, and the fixed answer “the Manifestation” at 35.
- **Statistical significance** · No, p = .060, adjusted .12. Sign-flip test, one-sided, 99,999 draws, with Holm’s correction over three tests.
- **Previously known?** Suggested by the study of what the authors say is hidden, which found the rule. Typed texts of the Partial Inventory collection, judged by model readers, two on each side, who were not told the question.

### [Is the same rule specific, or would it do as well with the applications dealt at random?](bab-quoted/README.md)

- **Right at 48.3 of 81 places, where chance gives 35.4.** The rule and the plain sense agree at many of these places, so this does not favour the rule over a plain reading. Tested among the places where they differ it gives p = .034, checked afterwards.
- **Statistical significance** · Yes, p = .00002, adjusted .00006, but not sufficient by the protocol. Applications dealt again 99,999 times among the same places, with Holm’s correction over three tests.
- **Previously known?** Suggested by the study of what the authors say is hidden, which found the rule. Typed texts of the Partial Inventory collection, judged by model readers, two on each side, who were not told the question.

### [Does Bahá’u’lláh apply the Báb’s words to himself or his opponents more often than the Qur’an’s?](bab-quoted/README.md)

- **70% of 89 places against 54% of 36.** Only ten texts have usable quotations of both kinds.
- **Statistical significance** · No, p = .51. Labels dealt again within each text 99,999 times, two-sided, with Holm’s correction over three tests.
- **Previously known?** Suggested by the study of what the authors say is hidden, which found the rule. Typed texts of the Partial Inventory collection, judged by model readers, two on each side, who were not told the question.

### [How does Bahá’u’lláh get from the Báb’s words to what he applies them to?](bab-quoted/README.md)

- **Letters or numbers in one of 84 places, by both readers.** He mostly applies the words as they stand. The one case is the nineteen temples in BH00132 ¶31, studied before.
- **Statistical significance** · Descriptive. The readers agreed on 79% of the means, kappa .35, which is poor.
- **Previously known?** Suggested by the study of what the authors say is hidden, which found the rule. Typed texts of the Partial Inventory collection, judged by model readers, two on each side, who were not told the question.

### [Which sentence of the Báb’s does Bahá’u’lláh repeat in many texts?](bab-quoted/README.md)

- **“He shall not be pointed to by My allusion”, from BB00078 ¶11, in 54 texts.** It goes on “nor by what is mentioned in the Bayán”. Three other sentences looked up stand in six to nine texts. It counts against a key whose answer is his name or coming.
- **Statistical significance** · Noticed afterwards. No p-value. Exact wording, in two forms. Only the sentences brought up by longer quotations were looked up.
- **Previously known?** The sentence is well known. Its use here as a limit on keys is the investigator’s. Read by the investigator, a language model.

### [Does a key stated by the Báb fit a reading that Bahá’u’lláh makes of the Báb’s text?](bab-quoted/README.md)

- **Yes, for the name Joseph in BH00367 ¶14.** He finds his own coming in “Joseph, O most great Gate”, from chapter 30. The Báb says in chapter 5 that by Joseph God intended Ḥusayn son of ‘Alí, and Bahá’u’lláh’s given name is Ḥusayn-‘Alí. He does not cite the key, and may mean only that he was once Joseph. It opens the Báb’s text and not his own.
- **Statistical significance** · Noticed on the way. No p-value. Reading of two passages.
- **Previously known?** The key in chapter 5 is known. The literature on the joint use was not searched. Read by the investigator, a language model.

### [Does Bahá’u’lláh explain the sun that the Báb tells believers to address on Fridays as the Báb does?](bab-quoted/README.md)

- **Yes. “By the sun he meant nothing but My Beauty”, BH02236 ¶1.** The Báb says in both Bayáns that the practice prepares them to speak so before the true Sun on the Day of Resurrection. It is an open symbol.
- **Statistical significance** · Noticed on the way. No p-value. Reading of BH02236 ¶¶1–3, BB00020 ¶143 and BB00001 ¶¶1335–1336.
- **Previously known?** The practice is known. The literature was not searched. Read by the investigator, a language model.

### [Is the Lawḥ-i-Sarráj’s «العرش البهآء», “the Throne of Bahá”, the wording of the commentary on Joseph, chapter 93?](bab-quoted/README.md)

- **INBA 3 and both typed texts have «الغرس», “the planted tree”.** The words differ only in their dots. Where the quotation’s wording comes from is open.
- **Statistical significance** · Descriptive. One copy. Two model readers transcribed the line without being told what was in question, each at 82%.
- **Previously known?** Not in the earlier list of differences between the quotations and INBA 3. Photograph of INBA 3, PDF p. 194, read by two model readers and the investigator.

## Whom the authors call Joseph

### [Does the Báb’s key “Joseph means Ḥusayn” explain Bahá’u’lláh’s use of the name better than the story of the prophet does?](joseph-name/README.md)

- **Better at 1 of 68 places and worse at 28.** Both readers see a part of the story beside the name at 65 of the 68. A place could favour the key only without one, so the test mainly shows that he hardly ever uses the name without the story.
- **Statistical significance** · No, p = 1. One-sided sign-flip test, 99,999 draws. Figures by both readers, without BH00367 ¶14, which suggested the question.
- **Previously known?** Suggested by the study of the Báb’s words as Bahá’u’lláh quotes them. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author, the question or the key.

### [Is the name Joseph tied to the Manifestation more than the names Moses, Abraham, Noah and Jesus are?](joseph-name/README.md)

- **8 comparison figures, where the protocol asked for 10.** 24 of the 40 places drawn for Noah have the word for wailing, or no name, and 38 of the 40 for Abraham are people of that name.
- **Statistical significance** · Not scored. The threshold was fixed before reading. A new sample needs names checked for other senses first.
- **Previously known?** Suggested by the study of the Báb’s words as Bahá’u’lláh quotes them. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author, the question or the key.

### [Does Bahá’u’lláh say anywhere besides BH00367 that Joseph means Ḥusayn, or explain one name by the other?](joseph-name/README.md)

- **In no text, where at least three were predicted.** Two passages come near. In BH00032 ¶15 he is “this Joseph” and “this Ḥusayn” in one prayer, and in BH00358 ¶¶9–10 the dying Ḥusayn speaks of Joseph’s shirt. The protocol did not say how to count these.
- **Statistical significance** · Prediction missed. No p-value. All 69 figures were read by the investigator, and every Ḥusayn within 300 words of them. Counted as widely as possible, the threshold would be reached.
- **Previously known?** Suggested by the study of the Báb’s words as Bahá’u’lláh quotes them. Read by the investigator, a language model, with the codes of two model readers.

### [Does the Imam Ḥusayn stand near Joseph more often than near Nimrod and Pharaoh, who mark other persecuted prophets?](joseph-name/README.md)

- **In 5 of 55 texts, against 3 of 93.** A lead and no support. Ḥusayn is also Bahá’u’lláh’s own name, which gives another reason for it to appear.
- **Statistical significance** · No, p = .13. Fisher’s exact test, one-sided, within 300 words. Fixed after the Joseph side had been seen and before the other side was.
- **Previously known?** Found while checking this study. Counted by a script in the typed texts of the Partial Inventory collection.

### [Whom does Bahá’u’lláh call Joseph?](joseph-name/README.md)

- **The Manifestation in 36 of 61 places, other people in 11, and things such as faith in 10.** Among the people are Quddús, whose own name he adds in BH00457 ¶2, and a martyr of Isfahan in seven texts. BH01007 ¶5 has “that Joseph of Shíráz”, probably the Báb.
- **Statistical significance** · Descriptive, counted afterwards. Places where both readers name the same referent. Kappa .88 for the referent.
- **Previously known?** Suggested by the study of the Báb’s words as Bahá’u’lláh quotes them. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author, the question or the key.

### [What does the Báb say the name Joseph means?](joseph-name/README.md)

- **Ḥusayn son of ‘Alí, “Our exalted Word”, and the Qá’im by the number 156.** BB00002 ¶74 and ¶114 and BB00170 ¶9. All eleven paragraphs where he uses the name for the Imam Ḥusayn are in the commentary on Joseph.
- **Statistical significance** · Descriptive. The two sentences of the commentary were checked in photographs of INBA 3, PDF pp. 239 and 19, by the investigator and not blind.
- **Previously known?** Suggested by the study of the Báb’s words as Bahá’u’lláh quotes them. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author, the question or the key.

### [Does Bahá’u’lláh comment elsewhere on the Báb’s verse “Joseph, O most great Gate, turn away from this tree”?](joseph-name/README.md)

- **Yes, in BH00135 ¶9, where the prophecy lies in the tree.** He takes the tree for “the other one”, who denied the Hour, and does not say who Joseph is. The quotation has «المغرسة», “planted”, where INBA 3 and BH00367 have «المخرجة», “brought out”.
- **Statistical significance** · Descriptive, noticed afterwards. One typed text of BH00135. INBA 3 was read in the photograph, PDF p. 62.
- **Previously known?** That BH00135 explains chapter 4 was found earlier. This comment on chapter 30 was not in the list of quotations. Found and read by the investigator, a language model.

## The parable of the two men

### [Could letters or number values of the Báb’s parable of the two men give the terms of Bahá’u’lláh’s answer?](two-men/README.md)

- **One of four terms fits, and 707 of 1,096 other passages do as well or better.** The terms were بهاء, واو, ستة and الف. Only الف fits, in the first letters read backwards.
- **Statistical significance** · No, p = .65, adjusted .65. First and last letters in both directions and the number of each word, against passages of 94 words in the same book. Holm’s correction over two tests. The start of the passage was corrected by one word after the first run, which gave p = .66.
- **Previously known?** Suggested by the study of the name Joseph. Computed by a script in the typed texts of the Partial Inventory collection.

### [Is the letter Wáw as a meaningful “six” a key of both authors?](two-men/README.md)

- **In 5 of Bahá’u’lláh’s 7 texts that give it a meaning, and in 4 of the Báb’s 28.** Both predictions were met as worded, but the wording was too loose. The Báb’s four are hours, stages, names and a six like John’s. The riddle of the alif between two Wáws is in six texts of Bahá’u’lláh’s and in none of the Báb’s.
- **Statistical significance** · Not shown to be a shared key. The authors differ, p = .006, adjusted .013. All 234 places that name the letter. Fisher’s exact test on texts, one-sided, Holm’s correction over two tests. Most of Bahá’u’lláh’s places were known beforehand. Kappa .62 for the six.
- **Previously known?** The riddle is by Shaykh Aḥmad. Its explanation by Bahá’u’lláh was recorded in an earlier study here. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author, the question or the riddle.

### [Do Bahá’u’lláh and ‘Abdu’l-Bahá explain the parable alike, though only one uses the riddle of the Wáw?](two-men/README.md)

- **Yes at three of five points: the two forerunners, the two Hours, and water that is also fire.** None of four readers sees a letter taken out of the words of the parable. ‘Abdu’l-Bahá nicknames the denier “the Lowing”, a name the Báb uses for a man of Valyán.
- **Statistical significance** · Descriptive. No p-value. Two blind readers for each explanation. A point agrees if three of four name the same person or thing.
- **Previously known?** Suggested by the study of the name Joseph. Typed texts of the Partial Inventory collection, read by four model readers who were not told who wrote the explanations.

### [Did the Báb explain his own parable of the two men?](two-men/README.md)

- **Very probably, in BB00102 ¶10 and BB00145 ¶17.** The outward sense is “the tree of unbelief and its shadow”, the inner sense two who “called to Your Cause without right”. No letters are used. He condemns both souls, while the parable praises one of two, so he may mean the pair of deniers it also mentions.
- **Statistical significance** · Found by chance. Descriptive. Two blind readers chose this verse among six for both letters, 65 to 78% sure. The word «نفسين» is not in the Qur’an.
- **Previously known?** Not known from a source. The literature was not searched. Found by the investigator, a language model. The verse was chosen by two model readers without sources.

### [Does INBA 91 have “the two souls” in the Báb’s two answers?](two-men/README.md)

- **Clear in BB00145 ¶17. In BB00102 ¶10 only as a correction in the margin.** The word in the line is faulty. Both blind readers think that the marginal word corrects it. One prefers «النفسين» and the other leaves it open.
- **Statistical significance** · Descriptive. PDF pp. 117 and 162. The first was read by two blind model readers, the second only by the investigator, who knew the text.
- **Previously known?** Not known from a source. Photographs published by the Afnan Library.

## Words of the Báb’s known only from Bahá’u’lláh

### [Are words that Bahá’u’lláh ascribes to the Báb missing from the Báb’s texts more often than his quotations of the Qur’an are from the Qur’an?](lost-words/README.md)

- **39% not found against 3%. The test passes, but paraphrase explains most of it.** Most of the Báb’s misses are Persian. The one miss of the Qur’an is a Persian translation.
- **Statistical significance** · p = .0001 as planned. It does not show that works are missing. 454 and 479 places, of which 260 and 120 were drawn after an exact search. Kinds dealt again among texts, 9,999 times. In Arabic only and without speeches it is 8 of 27 against 0 of 22, p = .005, after the fact.
- **Previously known?** The question was left open by the study of matching quotations. Typed texts of the Partial Inventory collection, read by model readers, two for each place, who were not told the question.

### [Do the sayings that match no text word for word have a source in the Báb’s texts?](lost-words/README.md)

- **41 of 46 sayings, 17 of them in the same words or a close translation.** Both readers accepted 65 of 79 proposed passages and 1 of 105 decoys. Four sayings have no source, and one was accepted by one reader only.
- **Statistical significance** · Descriptive, after the result of the planned test. Two agents proposed the sources and two fresh readers judged them among decoys. Their codes agree in 93.5% of passages.
- **Previously known?** Single sources were known. The list was not found in a source. The grouping into sayings is the investigator’s, a language model.

### [Does Bahá’u’lláh also give the Báb words that are no quotation?](lost-words/README.md)

- **16 of 116 stretches are speeches in the present.** He lets the Báb reproach the people of the Bayán from the next world.
- **Statistical significance** · Descriptive. Two blind readers agree on all 116.
- **Previously known?** Not searched in the literature. Typed texts of the Partial Inventory collection, read by model readers, two for each place, who were not told the question.

### [Which Arabic pieces ascribed to the Báb keep a fixed wording and have no source in the collection?](lost-words/README.md)

- **Six short pieces, in two to nine texts each.** They speak of the nine, of rejecting the highest on earth, of a tiding, of the mirrors (two) and of meeting God in the year nine.
- **Statistical significance** · Descriptive. Not shown to be from lost works. Two sentences with a known source were found by the same script, with scores of .9 and 1.0. Five of the six stand mostly in four related works. The typed Book of Names has less than half of the catalogued words.
- **Previously known?** The pieces are known from Bahá’u’lláh’s works. The one on the year nine was looked for here before and not found. Computed by a script in typed texts. Translations by the investigator, a language model.

### [Is “mirror of my generosity” a name that the Báb gave to Siyyid Javád-i-Karbilá’í?](lost-words/README.md)

- **Yes. BB00107 ¶12 calls him the mirror of that Name.** Bahá’u’lláh names him as the recipient of the sentence in BH00005 ¶234 and BH00006 ¶70. The play is on Javád and júd.
- **Statistical significance** · Descriptive. It predicts that the sentence stands in a letter to him from Chihríq. One passage by the Báb and two by Bahá’u’lláh. The catalogue names the recipient of BB00107.
- **Previously known?** The recipient was known from Bahá’u’lláh. The link with BB00107 was not found in a source. Two short web searches only. Noticed by the investigator, a language model, after the test.

## Acrostics in all texts

### [Do the first or last letters of words, read in order, spell a hidden text anywhere in the texts of the Báb or Bahá’u’lláh?](acrostics/README.md)

- **No. What passes is formulas repeated many times.** The best stretches spell «انكانك…» and the like. A planted phrase of 25 letters is found 88 times in 100, of 16 letters 47 times.
- **Statistical significance** · No message. Many stretches pass the bound, and so do control letters, because the bound fails in repeated formulas. Those that beat the best control are formulas or alphabets. 12,309 texts, both directions, as they stand and under two keys. Text model against stream model, best stretch with a bound of N·e^−t, 14 groups. Controls: second and last but one letters.
- **Previously known?** Earlier searches looked only for names, attested phrases or thirteen chosen places. Computed by scripts in the typed texts of the Partial Inventory collection.

### [Do the first or last letters of paragraphs or couplets, read in order, spell a hidden text?](acrostics/README.md)

- **No. One Persian-looking string in a poem, BH01380, is what chance gives among 3,720 streams.** Couplets 45 to 28 of BH01380 read backward give «كهستندصبرالتربكوبن». Two blind readers found one and two words in it, as in controls, and three words in three of four real pieces.
- **Statistical significance** · No. For BH01380, p = .0002 against shuffles of its own couplets after the fact, but 4 streams of 3,720 reach p = .001 where chance gives 3.7, adjusted p = 1. Best stretch with a bound and controls, then 1,999 random orders of each text of 10 to 400 paragraphs. A phrase of 16 letters is found 94 times in 100.
- **Previously known?** First test of paragraph acrostics in all texts. Computed by scripts in the typed texts of the Partial Inventory collection.

### [Does the Báb’s “first of each ten letters”, or the first of each nineteen, give a readable stretch in any text?](acrostics/README.md)

- **No. The only pass repeats a formula, «ماللهاعلم…» in BB00266.** A planted phrase of 30 letters is found 83 times in 100, of 20 letters 40 times.
- **Statistical significance** · No message. Counted through the whole text and again from each paragraph, both directions, plain and under two keys. Controls: the sixth of each ten and the tenth of each nineteen.
- **Previously known?** Extends the groups-of-ten test from three openings to all texts. Computed by scripts in the typed texts of the Partial Inventory collection.

### [Do the first letters of the words before or after a recurring word spell a hidden text?](acrostics/README.md)

- **No. What passes is the Báb’s alphabets after words such as «ذات» and «ينسب», and repeated formulas.** The alphabets were found without being looked for. They score below the best control in these groups.
- **Statistical significance** · No message. Every word that occurs at least 12 times in a text is a marker once. 3.1 million starting places in each direction group.
- **Previously known?** Extends the marker search of the letter streams from attested phrases to any readable language. Computed by scripts in the typed texts of the Partial Inventory collection.

### [Do the reversed abjad alphabet or the Báb’s word قيوم as a repeating key turn any first or last letters into readable text?](acrostics/README.md)

- **No. What passes under the keys is the same formulas and alphabets, shifted.** Four starting places of the key were tried in every stream. The alphabetical verses of BH01570 pass for paragraph endings.
- **Statistical significance** · No message. Same streams, bound and controls as the plain reading, with five decodings counted in N.
- **Previously known?** Extends the test of the same keys on the endings of the Arabic Hidden Words and the Súriy-i-Haykal to all texts. Computed by scripts in the typed texts of the Partial Inventory collection.

### [Do short acrostics in the first or last letters of paragraphs occur in many texts, so that the order of paragraphs fits language better than random orders?](acrostics/README.md)

- **No. The real order fits worse than random orders in all eight tests.** Neighbouring paragraphs often begin with the same word. Control letters behave alike. Planted words in 5% of Bahá’u’lláh’s texts were found 10 times in 10, in 2% never. For the Báb it was 6 in 10 at 10%.
- **Statistical significance** · No, p = 1 in all eight, Holm’s correction. 546 texts of the Báb and 5,454 of Bahá’u’lláh with at least five paragraphs, paragraph 1 left out. Sum of mean log probability per letter, against 1,999 orders of paragraphs within texts.
- **Previously known?** First test of this kind. Computed by scripts in the typed texts of the Partial Inventory collection.

## Verse acrostics in the commentary on Joseph

### [Do the first letters of the rhymed verses of the commentary on Joseph, read through the whole book, spell a hidden text?](verse-acrostics/README.md)

- **No. The order of verses fits Arabic no better than random orders within each chapter.** The best stretch is nine letters in chapter 2, «متيفيالاع» read backward. A planted phrase of 16 letters is found 92 times in 100, of 12 letters 68 times.
- **Statistical significance** · No. p = .10, adjusted .31 over three families; with a leading و or ف taken off, p = .59. 4,269 verses by the typed asterisks. Best stretch over both directions and three readings (plain, reversed abjad, قيوم key), against 999 random orders of verses within chapters. Controls: second letters.
- **Previously known?** The acrostic study named rhymed clauses as a unit the typed texts do not mark. Computed by scripts in the typed transcription of INBA 3 and the Partial Inventory collection.

### [Does any single chapter of the commentary on Joseph have a readable stretch in the first letters of its verses?](verse-acrostics/README.md)

- **No. One chapter of 111 at p ≤ .01, where chance gives 1.1.** Chapter 2 has p = .0003 with 9,999 orders, adjusted .10 over 333 chapter tests. Control letters give as many low chapters. A planted phrase of 12 letters puts its chapter at p ≤ .01 in 91 of 100.
- **Statistical significance** · No message. Each chapter against 999 random orders of its own verses, count of chapters at p ≤ .01 against the binomial, Holm over 333 chapter tests
- **Previously known?** The acrostic study named rhymed clauses as a unit the typed texts do not mark. Computed by scripts in the typed transcription of INBA 3 and the Partial Inventory collection.

### [Do the last letters of the verses of the commentary on Joseph spell a hidden text?](verse-acrostics/README.md)

- **Not testable. 4,254 of 4,269 verses end in alif, the rhyme.** The stream is the rhyme letter repeated; its best stretch is one letter.
- **Statistical significance** · The test has no power here and should not be counted as a null. As for the first letters; p = .97
- **Previously known?** The acrostic study named rhymed clauses as a unit the typed texts do not mark. Computed by scripts in the typed transcription of INBA 3 and the Partial Inventory collection.

## Acrostics in the lines and pages of manuscripts

### [Do the first or last letters of manuscript lines, read down the page, spell a hidden text in eleven volumes?](line-acrostics/README.md)

- **No. None of 22 streams of 61,087 lines passes.** The lowest are five and six letters long, in INBA 67 and 82 under the قيوم key. A planted phrase of 25 letters is found 88 times in 100, and 65 with one letter in twenty wrong.
- **Statistical significance** · No. Lowest p = .025, adjusted 1 over 44 streams. Best stretch over two directions and three readings (plain, reversed abjad, قيوم key). The larger of two p-values: against the same words with lines broken elsewhere, and against other orders of the same letters. 1,999 random versions each, 19,999 for p ≤ .005, Holm over 44 streams. Controls: the neighbouring letters
- **Previously known?** The acrostic study named the lines of a manuscript page as a unit the typed texts of the collection do not mark. Computed by scripts in eleven typed volumes of the Afnan Library and the Partial Inventory collection.

### [Do the first or last letters of manuscript pages spell a hidden text in the same eleven volumes?](line-acrostics/README.md)

- **No. None of 22 streams of 3,379 pages passes.** The best stretch is «وعلممنيظ», eight letters in INBA 69 read backward with the abjad reversed. A planted phrase of 20 letters is found 90 times in 100.
- **Statistical significance** · No. Lowest p = .007, adjusted .31 over 44 streams. Best stretch over two directions and three readings (plain, reversed abjad, قيوم key). The larger of two p-values: against the same words with lines broken elsewhere, and against other orders of the same letters. 1,999 random versions each, 19,999 for p ≤ .005, Holm over 44 streams. Controls: the neighbouring letters
- **Previously known?** The acrostic study named the lines of a manuscript page as a unit the typed texts of the collection do not mark. Computed by scripts in eleven typed volumes of the Afnan Library and the Partial Inventory collection.

### [Do the lines of the Afnan Library’s typed volumes follow the lines of the manuscripts?](line-acrostics/README.md)

- **Yes, with slips. Both readers confirm 165 of 180 first letters and 169 of 180 last letters.** Most misses in INBA 3 stand at chapter headings, which the typist puts on lines of their own. On one page each of seven other volumes 102 of 107 written lines begin, and 102 end, with the typed word.
- **Statistical significance** · Descriptive. Eight pages drawn at random, 180 typed and 176 written lines, aligned in order
- **Previously known?** The typed volumes are published by the Afnan Library. Their line breaks had not been checked here. Two blind model readers of photographs of INBA 3 and 29; one page each of seven other volumes compared by the investigator, not blind.

## Names in the lines of poems and the paragraphs of tablets

### [Do the first letters of the lines or half-lines of poems and other texts in short lines spell a name?](name-acrostics/README.md)

- **No. One name in 73 texts and three in 21 half-line streams, all of four letters.** A name planted in each of three line texts is found 93 times in 100. One name of four letters in a single text would usually be missed (11 in 100), one of eight letters found (93).
- **Statistical significance** · No. p = .36 for lines and .10 for half-lines, adjusted .90 and .39. Sum of −ln of the exact chance of each hit, against 9,999 random orders of each text’s own units, Holm over five tests. Controls: the same names with their letters scrambled
- **Previously known?** The acrostic study would usually miss a name; the recipient study looked only for a text’s own recipient, forward. Computed by scripts in the Partial Inventory collection.

### [Do the first or last letters of paragraphs spell any of 281 names at the beginning or end of a text?](name-acrostics/README.md)

- **No. 19 and 36 hits, as many as in random orders of the same paragraphs.** No hit is longer than five letters. The least likely is «ايران» in the last letters of BH01675. No single text passes.
- **Statistical significance** · No. p = .30 and .49, adjusted .90 each. Sum of −ln of the exact chance of each hit, against 9,999 random orders of each text’s own units, Holm over five tests. Controls: the same names with their letters scrambled
- **Previously known?** The recipient study read paragraph initials forward for the recipient’s name only. Computed by scripts in the Partial Inventory collection.

### [Does the recipient’s own name stand in the first or last letters of paragraphs at the beginning or end of a text, downward or upward?](name-acrostics/README.md)

- **No. Two texts, with امين and علي.** BH00114 to Ḥájí Amín and BH00028 to Varqá (‘Alí-Muḥammad).
- **Statistical significance** · No. p = .023, adjusted .11 over five tests. Sum of −ln of the exact chance of each hit, against 9,999 deals of the recipients among texts of the same author, language, length group and sex
- **Previously known?** Extends tests 1 and 2 of the recipient study by the upward direction; the forward part overlaps with them. Computed by scripts in the Partial Inventory collection.

### [Where does Bahá’u’lláh’s pen name Darvísh stand in his poems?](name-acrostics/README.md)

- **In the last couplet or the one before it in eight of 18 poems, and nowhere else in them.** BH01838, BH02406, BH02479, BH02846, BH02867, BH03242, BH03843 and BH05338. This is an open signature.
- **Statistical significance** · Descriptive. Count made after the endings had been seen
- **Previously known?** The pen name and the custom of signing in the last couplet are well known. Noticed by the investigator in the endings of the poems after the tests.

## Years in the words of dated texts, and “after a while”

### [Do the opening line or the first 20 words of a dated text add up to the year in which it was written?](year-words/README.md)

- **No. 3 opening lines and 234 runs, against 1.2 and 216.1 by chance.** The opening lines are ordinary invocations. «هو الأقدس الأعظم الأبهى», worth 1298 and seen beforehand, was left out; it opens 2% of the texts of 1298 and more in 1293 and 1296. A pass needed 5 opening lines or about 40 texts.
- **Statistical significance** · No. p = .10 and .07, adjusted .60 and .51; neither count is largest at the true year. Different pairs of phrase and month whose sum is the year. Chance: months dealt again among the years of the same block of about four years, 9,999 times; second control: years moved by −10 to +10. Holm over seven tests
- **Previously known?** An earlier contributor reported a chronogram scan for seven target values without the run; no test against each text’s date. Computed by scripts in the Partial Inventory collection, with the catalogue’s dates.

### [Do the last 20 words, later short lines, or the words after «سنة», «تاريخ», «عام» or «سال» add up to the year of the text?](year-words/README.md)

- **No. 213 runs, 1 short line and 11 phrases after a date word, against 219.9, 2.2 and 7.3.** Every hit was read and none is a chronogram. The short line is «في رمضان سنة» before the figures 1296. Three hits after a date word run across the dropped figure into the next line, such as «عرض ديگر», 1304, in two letters of 1304.
- **Statistical significance** · No. p = .72, .90 and .10, adjusted 1, 1 and .60. Different pairs of phrase and month whose sum is the year. Chance: months dealt again among the years of the same block of about four years, 9,999 times; second control: years moved by −10 to +10. Holm over seven tests
- **Previously known?** An earlier contributor reported a chronogram scan for seven target values without the run; no test against each text’s date. Computed by scripts in the Partial Inventory collection, with the catalogue’s dates.

### [Does a single word of the opening line or the last 20 words have the value of the year less 1200, as حين is 68 for 1268?](year-words/README.md)

- **No. 162 hits against 155.1 by chance.** The count at the true year is not the largest of years moved by −10 to +10 (181 at −10). A pass needed about 31 more hits.
- **Statistical significance** · No. p = .24, adjusted .73. Different pairs of phrase and month whose sum is the year. Chance: months dealt again among the years of the same block of about four years, 9,999 times; second control: years moved by −10 to +10. Holm over seven tests
- **Previously known?** The Báb’s حين, 68 for 1268, was recorded in the epistle to Muḥammad Sháh; it had not been tried as a general dating rule. Computed by scripts in the Partial Inventory collection, with the catalogue’s dates.

### [Are 1260, 1269 and 1280 more often the sum of an opening line or short line than numbers near them?](year-words/README.md)

- **No. 14 phrases, 0, 12 and 2, against 10.8 for triples within 30 of them.** 1269 has 12 phrases, more than any number from 1239 to 1299 (mean 3.6). Noticed afterwards: they are invocations and prose with no mention of a year, two of them one formula spaced in two ways.
- **Statistical significance** · No. p = .18, adjusted .71. Distinct opening lines and short lines of all texts, 9,312; 9,999 triples with each year replaced by a number within 30 of it
- **Previously known?** An earlier contributor reported a chronogram scan for seven target values without the run; no test against each text’s date. Computed by scripts in the Partial Inventory collection, with the catalogue’s dates.

### [Where do the Báb and Bahá’u’lláh say that “after a while”, «بعد حين», is a year?](year-words/README.md)

- **Once. In BH06517 ¶8 Bahá’u’lláh says that the Báb quoted Qur’an 38:88 in several places, and that “after a while is the year nine”.** Of 38 places outside the Báb’s litany “at every while, before a while and after a while”, the Báb’s 22 are plain time (16) or a time foretold without a number (6), five of them Qur’an 38:88, three as Shaykh Aḥmad’s answer. Bahá’u’lláh names the year and not the number; حين is 68, and 1269 follows 1268. The readers differ on BH11432, which has the Báb’s words to ‘Aẓím.
- **Statistical significance** · Descriptive. The readers agree on 37 of 38 places, kappa .95. Every place with بعد beside حين, 169 after repeats; 131 in the litany set aside before reading
- **Previously known?** The year nine of the Bayán and the Qur’an 38:88 are well known; the places in this collection had not been listed. Two blind model readers of 38 places, without the author’s name or the question.

## Numbers stated for words with the article

### [Where a number near «عدد» equals a nearby word with «ال» in one form only, does it fit the form without the article more often than chance?](article-rule/README.md)

- **Not testable. 4 votes for the Báb in new places, all without the article, and none for Bahá’u’lláh; 5 were needed.** Two readers found one of the Báb’s four votes stated: الوجه, 14. The chance control gives the shorter form a share of .93, because small numbers stand in many windows, so a count of coincidences could hardly decide the question.
- **Statistical significance** · Not computed; fewer than 5 votes for each author. Binomial against the share for each form found with values moved by ±1 to ±15; Holm over two authors
- **Previously known?** Noticed afterwards in the study of counted words: eight of nine stated figures fit without «ال». Computed by scripts in the Partial Inventory collection. Two blind model readers classed every vote.

### [With «حساب» and «اسم» added as anchors, do numbers that both readers call stated fit words without the article more often than half the time?](article-rule/README.md)

- **Not testable. 2 stated numbers in new places, both without the article: الوجه 14 and البهاء 9; 5 were needed.** The second stage found two new votes. The other was the Persian «نه», “not”, read as nine. In places cited before, البهي 17 and Bahá’u’lláh’s الهو 11 are also stated without the article. No stated number fits with it.
- **Statistical significance** · Not computed; 2 of 5 needed. Binomial against one half, one-sided, if at least 5 stated votes
- **Previously known?** Stage 1 of this study, too small to test. Computed by scripts in the Partial Inventory collection. Two blind model readers classed every vote.

### [Where the Báb names the alif and lám of the article near a word of counting, does he count them?](article-rule/README.md)

- **He names the article whenever he counts it: in BB00005 ¶¶1421 and 1424 and BB00001 ¶1277. In BB00005 ¶1151 he fixes a number “without your counting the alif and the lám”.** Without the article البهاج is 11, and ¶1150 speaks of “eleven degrees”; that link was made afterwards. Bahá’u’lláh has no such statement in the collection. ¶1151 had not been cited by an earlier study.
- **Statistical significance** · Descriptive; 5 places in 4 texts. A search for «الالف واللام» and similar phrases within 160 letters of a word of counting
- **Previously known?** Noticed afterwards in this study, in BB00005 ¶1151. Found by a search written after the run. Readings are the investigator’s.

## Short quotations of the Báb in Bahá’u’lláh’s texts

### [Stage 1: where Bahá’u’lláh explains a short quotation whose words name no letter or number, is a step by letters or numbers given at no more than one place?](short-quotes/README.md)

- **Holds: 0 of 10 such places.** Both readers took 116 of the 150 matches for the writer’s own wording, and only 18 for quotations.
- **Statistical significance** · Prediction held; fixed threshold, no p-value. Sum over places of the share of two readers giving L, at most 1, fixed before reading
- **Previously known?** Suggested by the study of the name Joseph, which found a short quotation the ten-word search had missed; the prediction comes from the studies of asked sentences and of the Báb’s answers. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author, the question or what was counted.

### [Stage 1: are letter or number steps more frequent where the quoted words name a letter or number?](short-quotes/README.md)

- **Not decided: none of the 8 marked places is an explained quotation; 3 were needed.** Marked places were fixed by script before reading.
- **Statistical significance** · Not computed. One-sided Fisher test, planned only with at least three marked explained quotations
- **Previously known?** Suggested by the study of the name Joseph, which found a short quotation the ten-word search had missed; the prediction comes from the studies of asked sentences and of the Báb’s answers. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author, the question or what was counted.

### [Stage 2: where Bahá’u’lláh explains a short quotation of the Báb introduced by his title, and its words name no letter or number, is a step by letters or numbers given at no more than one place?](short-quotes/README.md)

- **Holds: 0 of 37 such places.** 45 of 98 title-cued matches are quotations by both readers. Of 51 explained short quotations in both stages, 49 apply the words as they stand and 2 give a word another sense.
- **Statistical significance** · Prediction held; fixed threshold, no p-value. A rule used at one unmarked place in twenty would still pass about 44 times in 100. Sum over places of the share of two readers giving L, at most 1, fixed before stage 2 was drawn
- **Previously known?** Suggested by the study of the name Joseph, which found a short quotation the ten-word search had missed; the prediction comes from the studies of asked sentences and of the Báb’s answers; stage 2 was added after stage 1 was scored. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author, the question or what was counted.

### [Stage 2: are letter or number steps more frequent where the quoted words name a letter or number?](short-quotes/README.md)

- **0 of 4 marked against 0 of 37 unmarked.** No step by letters at any place, marked or not, so the comparison cannot show a difference.
- **Statistical significance** · No, p = 1, adjusted 1. One-sided Fisher test; Holm over the tests with a p-value
- **Previously known?** Suggested by the study of the name Joseph, which found a short quotation the ten-word search had missed; the prediction comes from the studies of asked sentences and of the Báb’s answers. Typed texts of the Partial Inventory collection, judged by model readers, two for each place, who were not told the author, the question or what was counted.

## The Báb’s words that name a letter or number, as Bahá’u’lláh takes them up

### [Where Bahá’u’lláh explains a quotation of the Báb whose words name a letter, a number or a count, is a step by letters or numbers more frequent than at the 47 unmarked explained quotations of the short-quotation study? (L from either reader)](marked-quotes/README.md)

- **Not supported: 0 of 7 marked against 0 of 47 unmarked.** «حرف» is a person or a single word, «بعدد» an idiom, and the one plain number, nine, is read as a year. Two of the seven are a Sufi saying, not the Báb’s.
- **Statistical significance** · One-sided Fisher p = 1, Holm-adjusted 1 over two tests. Rules out a rate much above a third (95% bound .35). One-sided Fisher test, fixed before reading, with at least five explained places required
- **Previously known?** Proposed by the study of short quotations, which had too few marked places to compare; the prediction comes from the studies of asked sentences and of the Báb’s answers. Typed texts of the Partial Inventory collection, judged by two model readers for each place, who were not told the author, the question or that the places were chosen for letters and numbers.

### [The same comparison with L from both readers](marked-quotes/README.md)

- **Not supported: 0 of 7 marked against 0 of 47 unmarked.** Pooled with the four marked places of the short-quotation study, 0 of 11.
- **Statistical significance** · One-sided Fisher p = 1, Holm-adjusted 1. One-sided Fisher test, fixed before reading
- **Previously known?** Proposed by the study of short quotations, which had too few marked places to compare; the prediction comes from the studies of asked sentences and of the Báb’s answers. Typed texts of the Partial Inventory collection, judged by two model readers for each place, who were not told the author, the question or that the places were chosen for letters and numbers.

## Whose words Bahá’u’lláh takes apart by letters

### [Do Bahá’u’lláh’s letter passages share a run of five or more words with a text of the Báb more often than other windows of the same length in the same texts?](letter-objects/README.md)

- **Not supported: 36 of 538 touch a match, 32.3 expected.** Most shared runs are formulas. One phrase about the Há’ and the Alif, in three texts, is quoted by the Báb from an earlier author, apparently Siyyid Káẓim (not checked against an edition).
- **Statistical significance** · One-sided p = .26, Holm-adjusted .26 over two tests. Poisson-binomial draws (100,000) from the share of windows of the same length in the same text, outside the frame, that touch a match; fixed before counting
- **Previously known?** Proposed by the study of marked quotations: start from Bahá’u’lláh’s own letter steps and ask whose words he takes apart. Typed texts of the Partial Inventory collection; test 1 by machine, test 2 judged by two model readers for each place, who were not told the author, the question or that the Báb was of interest.

### [Are words of the Báb a third or more of the words that Bahá’u’lláh takes apart by letters?](letter-objects/README.md)

- **Cannot decide: 2 of 14 agreed steps (share .14, one-sided 95% upper bound .39). Six are the Kāf and Nūn of the Qur’an’s “Be”, three the writer’s own words, one Shaykh Aḥmad’s Wáw, one a place name, one disputed.** Both steps on the Báb’s words read letters he himself used as numbers: the inheritance shares of the Bayán (Ṭá is nine) and “it will not reach the Kāf”, the twentieth year, in the commentary on the Seven Proofs. Neither brings out a word.
- **Statistical significance** · One-sided binomial p = .11 for a share below a third, Holm-adjusted .21. Too few steps; reading the rest of the frame (about 75 steps) would decide. Clopper–Pearson bound against a third, with at least 10 agreed steps required, fixed before reading
- **Previously known?** Proposed by the study of marked quotations: start from Bahá’u’lláh’s own letter steps and ask whose words he takes apart. Typed texts of the Partial Inventory collection; test 1 by machine, test 2 judged by two model readers for each place, who were not told the author, the question or that the Báb was of interest.

## Whose words Bahá’u’lláh takes apart by letters: the whole frame

### [Are words of the Báb a third or more of the words that Bahá’u’lláh takes apart by letters?](letter-objects/README.md)

- **Not a usual object: 6 of 86 agreed steps (share .07, one-sided 95% upper bound .13). The other 446 alone give 4 of 72 (upper bound .12). Qur’an 34, the writer’s own words 26, Shaykh Aḥmad or Siyyid Káẓim 5, names 5, readers disagree 8.** All six steps on the Báb’s words read letters or names as numbers he set himself: the inheritance shares of the Bayán (three places, including Kitáb-i-Aqdas ¶21), “the Kāf” as the twentieth year, and the nineteen temples of divine names ending in al-Mustaghíth (two places). None brings out a word. BH00388 ¶3 itself ascribes the phrase on the Há’ and the Alif to al-Káẓim. Counting a step when either reader finds one gives 7 of 114 (.06).
- **Statistical significance** · One-sided binomial p = 6 × 10⁻⁹ for a share below a third, Holm-adjusted 1 × 10⁻⁸ over two tests. Clopper–Pearson bound against a third, with at least 10 agreed steps required, fixed before reading; pooled over both parts as the second protocol specified
- **Previously known?** Completes the sample of 100 in the same study, which could not decide (2 of 14, upper bound .39); second protocol written after that result and before the other 446 passages were drawn. Typed texts of the Partial Inventory collection; each place judged by two model readers (Claude Opus 5.5), who were not told the author, the question or that the Báb was of interest; eight new readers for the second part.

## The three derived names of the Book of Names, read in the photographs

### [Are the five unread exceptions to the names-order rule in INBA 29 in the manuscript or only in the typing?](names-photographs/README.md)

- **Two are not in the manuscript, two are, one cannot be read.** P. 208: the typing has ارسلا for the manuscript’s راسلا. P. 178: the scribe splits ساخرا at a line end and the typing follows. Pp. 352 and 543: both readers give لهاما لاهما الهما and مدادا مادا مديدا. P. 68: the facsimile repeats pp. 59–60 where pp. 67–68 should be.
- **Statistical significance** · Counts only; a chance match to the exact predicted words is not a live alternative. Both readers had to agree on all three words. With the earlier collation, four of the nine typed exceptions are not in the manuscript and four are.
- **Previously known?** Follows the names-order collation of pp. 132, 170, 383 and 535; protocol and sample hashed before any photograph was rendered. Afnan Library typed transcription and facsimile of INBA 29; each place read from the photographs by two model readers (Claude Opus 5.5) who were not told the typed text, the rule or the purpose.

### [Do the typed triplets of the names-order rule stand in the photographs of INBA 29, or could an editor have regularized them?](names-photographs/README.md)

- **Seven of eight resolved typed hits stand; one is written in the short form.** At p. 490 the manuscript has سابا where the typing has ساببا, the short spelling of the same participle of a doubled root. Pp. 451 and 465 unresolved. Place 4 was found on p. 301 only in a second round, because the typed page marker reads ٢٠١.
- **Statistical significance** · One-sided 95% upper bound .47 on the share of typed hits that the manuscript lacks (1 of 8; .52 on the 7 resolved in the planned round). Ten controls drawn with a fixed seed from 42 typed hits; Clopper–Pearson bound; a reader who sees the epithet may expect a regular form, which weakens this check
- **Previously known?** Prompted by the note at the head of the typed file that it was keyed from an editor’s corrected words without the manuscript. Afnan Library typed transcription and facsimile of INBA 29; each place read from the photographs by two model readers (Claude Opus 5.5) who were not told the typed text, the rule or the purpose.

### [Do new blind readers repeat the earlier collation of four exceptions in INBA 29?](names-photographs/README.md)

- **Agree at two, disagree at two, so the protocol’s stop rule applied.** Pp. 132 and 535 agree. At p. 170 the earlier reading فطا against فطارا, and at p. 383 ذ against ز. In a later round two new readers saw the dot of ذ at p. 383 and disagreed with each other at p. 170.
- **Statistical significance** · Reader reliability; no readings of this study are used to correct the typed text. Two or more disagreements of four were fixed in advance as the stop rule
- **Previously known?** Replicates the names-order collation. Afnan Library typed transcription and facsimile of INBA 29; each place read from the photographs by two model readers (Claude Opus 5.5) who were not told the typed text, the rule or the purpose.

### [Does the scribe of INBA 29 write the short middle word at the other two gates with a doubled root?](names-photographs/README.md)

- **Not borne out: neither place resolved, and no reader saw the short form.** P. 108: both readers see a fifth letter in the middle word, the long form, but one marks it unreadable. P. 549: both unsure of the middle word.
- **Statistical significance** · Two places; no test of significance was planned. Hit needed both readers to give ضارا or ظالا
- **Previously known?** Noticed afterwards at pp. 490 and 543; prediction written and hashed before pp. 108 and 549 were rendered. Afnan Library typed transcription and facsimile of INBA 29; each place read from the photographs by two model readers (Claude Opus 5.5) who were not told the typed text, the rule or the purpose.

## Whose words Bahá’u’lláh counts by number

### [Do Bahá’u’lláh’s number passages share a run of five or more words with a text of the Báb more often than other windows of the same length in the same texts?](number-objects/README.md)

- **Not shown: 15 of 165 touch a match, 9.9 expected.** Four of the five agreed number steps that touch a match quote the Báb on his own numbers; the fifth is the House of Justice “to the number of Bahá” in the Aqdas.
- **Statistical significance** · One-sided p = .054, Holm-adjusted .054 over two tests. Poisson-binomial draws (100,000) from the share of windows of the same length in the same text, outside the frame, that touch a match; matcher of the letter-objects study unchanged
- **Previously known?** Proposed by the letter-objects study as a frame for number values without named letters, with the prediction that it would find numbers the Báb set himself; protocol hashed before any passage was drawn. Typed texts of the Partial Inventory collection; matched by machine against the Báb’s texts.

### [Are words of the Báb a third or more of the words whose number value Bahá’u’lláh works with, where he writes «عدد»?](number-objects/README.md)

- **Not a usual object: 11 of 65 agreed steps (share .17, one-sided 95% upper bound .27). The writer’s own words 46 (23 of them nine, the number of Bahá), Qur’an 2, names 2, cannot tell 1, readers disagree 3.** All eleven steps on the Báb’s words are numbers he set himself: al-Mustagháth as 2001, the Váḥid as 19, the nine between al-Qá’im and al-Qayyúm, «عدد الغريس» (also in BB00003), and the end of his temples at al-Mustaghíth. The prediction held at 11 of 11. Six come from the Kitáb-i-Badí‘. Coding four more places as the Báb’s, as the investigator would, gives 15 of 66, upper bound .33, still below a third.
- **Statistical significance** · One-sided binomial p = .0025 for a share below a third, Holm-adjusted .005 over two tests. Clopper–Pearson bound against a third, with at least 10 agreed steps required, fixed before reading; kappa .99 on step and .89 on source
- **Previously known?** Proposed by the letter-objects study as a frame for number values without named letters, with the prediction that it would find numbers the Báb set himself; protocol hashed before any passage was drawn. Typed texts of the Partial Inventory collection; each place judged by two model readers (Claude Opus 5.5), who were not told the author, the question or that the Báb was of interest.

## Typed restorations of the Qur’án where both texts of the commentary on Joseph agree

### [Does the INBA 3 manuscript depart from the Qur’án at runs where both typed texts of the commentary have the Qur’án’s wording?](restored-runs/README.md)

- **None found: 36 of 36 sampled runs read as the Qur’án by both readers; prediction of 0 or 1 held.** Rate 0 of 36, 95% interval 0–9.7%, at most about 156 of 1,604 runs. The typed census of changed words is not shown to be incomplete here, but a rate of a few per cent is not excluded. Noticed afterwards: the anchor words given to readers lacked detached conjunctions because of the study’s own word splitter, not the typist.
- **Statistical significance** · Single pre-registered estimate; no multiple-test correction needed. Clopper–Pearson exact interval; departure counted only where both readers agree and the investigator confirms on the image
- **Previously known?** Left open in the Limits of the changed-word reading, which found three typed restorations of the Qur’án only where the two typed texts disagree; protocol written before the sample was drawn. Afnan Library photographs of INBA 3; each place transcribed blind by two model readers (Claude Opus 5.5), not shown the run, the Qur’án or which places were controls; controls and two sampled places checked by the investigator on the image.

### [Do blind model readers report a scribe’s changed word inside a familiar Qur’ánic run rather than the remembered wording?](restored-runs/README.md)

- **Yes at 3 of 3: «الحق», «ذكر الله» and «المعلومات», each by both readers and confirmed on the image.** The same verse, Qur’án 20:14, was read with «الله» by both readers in chapter 53, where the ink has it, so the readers did not simply report one wording for the verse.
- **Statistical significance** · Sensitivity check; not a hypothesis test. Count of controls detected by both readers against the threshold of two fixed in advance
- **Previously known?** Control fixed in the same protocol: the audit is void if both readers report fewer than two of the three known changed words. Afnan Library photographs of INBA 3; each place transcribed blind by two model readers (Claude Opus 5.5), not shown the run, the Qur’án or which places were controls; controls and two sampled places checked by the investigator on the image.

## Typed restorations of the Qur’án where the two texts of the commentary on Joseph disagree

### [Does the INBA 3 manuscript depart from the Qur’án at runs where its typed text has the Qur’án’s wording and the second typed text does not?](disputed-runs/README.md)

- **Yes at 6 of 41: the scribe departs from the Qur’án and the typist restored it, each time as the second text has it; 26 as typed, 7 readers differ only by a lone verse mark, 2 not found; prediction of 1 to 6 held.** 6 of 32 resolved (95% interval 7–36%); 6 of 39 with lone verse marks set aside, a rule made afterwards. With the 14 read before, 10 of 53 resolved disagreements hide the scribe’s wording, against 0 of 36 agreements (one-sided Fisher p = .004, noticed afterwards). The departures add «كان», drop «الله» or «دون», reverse «عليم حكيم» and shorten «إنّني». Readers were given whole pages rather than the three bands the protocol named, because of a crop error.
- **Statistical significance** · Single pre-registered count; the comparison with agreeing runs is post hoc and uncorrected. Clopper–Pearson exact interval; departure counted only where both readers agree and the investigator confirms on the image
- **Previously known?** Left open by the changed-word reading, which read 14 of the 56 disagreements, and named as the place to look first by the study of agreeing runs; protocol written before the kit was built. Afnan Library photographs of INBA 3; each place transcribed blind by two model readers (Claude Opus 5.5), not shown the run, the Qur’án, the second text or which places were controls; every shared departure checked by the investigator on the image.

### [Do blind model readers given whole pages report known departures inside familiar Qur’ánic runs, and leave known typed wording alone?](disputed-runs/README.md)

- **Yes: 4 of 4 positive controls reported by both readers; no departure at either negative control, one of which one reader did not find.** The control departures rest on the earlier manuscript check and were not looked at again.
- **Statistical significance** · Sensitivity check; not a hypothesis test. Count of controls against the thresholds fixed in advance
- **Previously known?** Reliability rule fixed in the same protocol: void unless both readers report at least three of four known departures and neither negative control draws one. Afnan Library photographs of INBA 3; each place transcribed blind by two model readers (Claude Opus 5.5), not shown the run, the Qur’án, the second text or which places were controls; every shared departure checked by the investigator on the image.

### [Does correcting the typed text of INBA 3 at the six newly read places change the spans that the frozen changed-word rule accepts?](disputed-runs/README.md)

- **No: 56 qualifying spans with or without the six new corrections; none added or lost, so the held-out sequence and its score are unchanged.** The six departures are insertions, omissions, a reversal and a change of form inside a word, which the one-substitution rule does not take.
- **Statistical significance** · Deterministic rerun; no test statistic. Count of qualifying spans before and after correction
- **Previously known?** Rerun fixed in the same protocol; the changed-word reading had already rerun its rule with six corrections (55 to 56 spans). Scripts of the changed-word reading imported unchanged; corrections from the photographs as confirmed in this study and the earlier one.

## The Báb’s changed words in looser Qur’ánic paraphrase

### [Do the words the Báb puts into Qur’ánic sentences when he changes two or more words, read in manuscript order, join into Arabic across places?](loose-paraphrase/README.md)

- **No: 13 of 47 joins attested against 13.8 for shuffled places (p = .73); substituted words alone 3 of 35 against 5.5 (p = .97).** Only joins between places are scored, because words inside one paraphrase are adjacent by construction; a first draft that scored every pair gave p = .0001 for the replaced Qur’ánic words as well and was replaced on the development data before freezing. Power on Arabic prose of the Aqdas cut into the same places: .82 for a passage through the whole sequence, .04 for a 16-place stretch.
- **Statistical significance** · Two pre-registered sequences at .025 each (Bonferroni). One-sided permutation test, 9,999 shuffles of whole places, seed 4662
- **Previously known?** Left open by the changed-word reading as looser paraphrase; aligner tuned on the 57 development chapters, protocol and script hashes fixed before the 54 held-out chapters were aligned. Typed INBA 3 corrected at twelve places from the photographs; Qur’án in ʿUthmání spelling reduced to the same consonantal form; word lists read blind by two model readers (Claude Opus 5.5) with no tools or labels.

### [Do blind readers find the true order of the looser changed words more connected than shuffles of the same places?](loose-paraphrase/README.md)

- **No: one reader found no list more connected, the other narrowly preferred a shuffle; the one command both found, «فأتوا بشهدآئكم», is a single place rewording Qur’án 2:23.** Both readers report fixed phrases within single places and nothing connecting across places. Model readers, not people.
- **Statistical significance** · Pre-registered: a hit needed both readers to name the true order. Forced choice among five lists, two readers
- **Previously known?** Left open by the changed-word reading as looser paraphrase; aligner tuned on the 57 development chapters, protocol and script hashes fixed before the 54 held-out chapters were aligned. Typed INBA 3 corrected at twelve places from the photographs; Qur’án in ʿUthmání spelling reduced to the same consonantal form; word lists read blind by two model readers (Claude Opus 5.5) with no tools or labels.

## Doubled letters in stated numbers

### [Where a text states the number of a word with a doubled consonant, does the number count the doubled letter once, as written?](doubled-letters/README.md)

- **Not testable. 3 stated numbers in new places, all Bahá’u’lláh’s and all counted once (بهّاج 11, حبّ 10, وهّاب 14); none for the Báb; 5 were needed for each author.** Stage 1 used windows round «عدد», «حساب» and «اسم» and words typed with a shadda. 11 votes; readers agreed on 9. In the الله group the known للّه 95 is stated without naming the doubling, and Bahá’u’lláh’s figure 66 stands for الله in 128 places.
- **Statistical significance** · Not computed; fewer than 5 stated votes for each author. Binomial against one half, one-sided, if at least 5 stated votes; Holm over two authors
- **Previously known?** Two known places where the Báb names the choice: للّه 95 in the Persian Bayán VI.7 and 65 “if the doubled Lám is not counted” in BB00043 ¶4. Computed by scripts in the Partial Inventory collection. Two blind model readers classed every vote.

### [With «عدّة» added as an anchor and doubled words taken from a lexicon of the whole collection, do stated numbers in new places count the doubled letter once?](doubled-letters/README.md)

- **Not testable. No new stated number in new places; the two new stated votes are in places seen before (متكبّر 662, وهّاب 14), both counted once.** 18 votes, 7 new; readers agreed on 6 of 7. The Báb’s “glorify seventy times” beside سبّح and the alms counts beside كلّ were read as other.
- **Statistical significance** · Not computed; 3 of 5 needed for Bahá’u’lláh, 0 for the Báb. As stage 1
- **Previously known?** Stage 1 of this study, too small to test; two stated numbers missed by it were seen in BB00090 ¶18. Computed by scripts in the Partial Inventory collection. Two blind model readers classed every vote.

### [Across every stated number known to the project for a word with a doubled consonant, which count fits?](doubled-letters/README.md)

- **25 of 26 places fit the single count, as written; the exception is للّه 95, where writing drops a letter rather than doubling one; 2 known disagreements fit neither.** Examples: محمّد 92, عليّ 110, ربّ 202, حقّ 108, حيّ 18, ديّان 65, متكبّر 662, وهّاب and جوّاد 14, «الله ربّ» 268. That 95 is the lām of “for” added to الله as written was noticed afterwards.
- **Statistical significance** · Descriptive; most places were seen before the question was asked. Each expression valued with doubled letters counted once and twice
- **Previously known?** Collected for other questions by the counted-words, letter-instructions, article-rule and number-riddles studies; two places noticed afterwards in BB00090 ¶18. Census by script of numbers collected by earlier studies, with the search votes; readings of the extra places are the investigator’s.

### [Where an author names a doubled or repeated letter, does he set a rule for counting it?](doubled-letters/README.md)

- **222 places found; both readers class 217 as not about counting. Five are the Báb’s; only BB00043 ¶4 decides a count (once). Bahá’u’lláh never discusses it.** BB00045 ¶23 drops letters repeated between sura openings; BB00032 ¶¶27, 29 give meanings to the two written lāms of الله; BB00090 ¶19, “the alif and the repeated yā’”, is unresolved.
- **Statistical significance** · Descriptive. Search for «تشديد», «مشدّد», «شدّة» after a letter name, and «مضاعف» or «مكرّر» within three words of one; two blind readers
- **Previously known?** BB00043 ¶4 and the Persian Bayán VI.7. Computed by scripts in the Partial Inventory collection. Two blind model readers classed every vote.

## The three disputed runs of the commentary on Joseph that were not found or placed

### [Does the INBA 3 manuscript depart from the Qur’án at the three disputed runs that the earlier reading could not find or place?](disputed-runs/chapter-57/README.md)

- **No: all three as typed, as predicted; total of the parent study 10 departures in 56 resolved places (95% interval 9–30%).** Noticed afterwards: the two chapter-57 places are not real disagreements, since BB00002 ¶1300 has the same verse and the collation had matched ¶1279, the chapter’s opening, which ends in the same words. Without them, 10 of 54 resolved disagreements (95% interval 9–31%) against 0 of 36 agreements (one-sided Fisher p = .004, post hoc). Chapter 63 is a real difference of verse order in the second text; the ink follows the typed text.
- **Statistical significance** · Three pre-registered readings; the comparison with agreeing runs is post hoc and uncorrected. Clopper–Pearson exact interval; departure counted only where both readers agree and the investigator confirms on the image
- **Previously known?** Left open by the study of disputed runs (D44 and D33 not found on written page 112, D63 not placed); protocol written before written page 114 was opened, and an addendum for chapter 63 before page 125 was opened. Afnan Library photographs of INBA 3; each place transcribed blind by two model readers (Claude Opus 5.5), not shown the run, the Qur’án, the second text or which places were controls; every reading checked by the investigator on the image.

### [Do blind model readers given six crops per page report a known omission and leave known typed wording alone?](disputed-runs/chapter-57/README.md)

- **Yes in both rounds: all four readers report the missing «الله» at chapter 56; no counted departure at chapter 84.** Both second-round readers read «قد نزلنا» at chapter 84 where the typed text and the Qur’án have «أنزلنا»; the ink runs «قدانزلنا» and can be read either way, and the folding fixed in the parent study does not count a leading alif.
- **Statistical significance** · Sensitivity check; not a hypothesis test. Count of controls against the thresholds fixed in advance
- **Previously known?** Reliability rule fixed in the same protocol: void unless both readers report the known omission at the positive control and neither negative control draws a shared departure. Afnan Library photographs of INBA 3; each place transcribed blind by two model readers (Claude Opus 5.5), not shown the run, the Qur’án, the second text or which places were controls; every reading checked by the investigator on the image.

## Who is “that Letter” on days 11, 12 and 14 of the Book of Five Modes

### [Can blind readers name the figure that the register gives for days 3 to 9 from the passages on “that Letter”?](day-letters/README.md)

- **No: 1 of 12 control readings named the register’s figure; the protocol required 9.** Readers counted the book’s ordinals (“the fourth Letter” on day 4, “the fifth Letter” on days 5 and 6) along the list of the Fourteen, and took images of Karbalá on day 9 for Ḥusayn. The ordinals follow the day, not the list.
- **Statistical significance** · Reliability rule fixed in advance, not met. Count of control readings; two readers per day
- **Previously known?** Left open by the day-register study (“Who are the Letters of days 11, 12 and 14?”); its count of the Imáms’ names had found no support. Protocol and one addendum written before any packet was read.. Four Claude Opus 5.5 subagents, two per packet, not told the day, the register, the order or which packets were controls; quoted evidence checked against the packets.

### [Who is “that Letter” on days 11, 12 and 14, if the order of the Fourteen goes on (Músá, ‘Alí al-Riḍá, ‘Alí al-Hádí)?](day-letters/README.md)

- **Unresolved on all three days: day 11 Ḥusayn by both readers, day 12 cannot tell by both, day 14 cannot tell and ‘Alí.** The day-11 agreement rests on the same Karbalá images that misled both readers on day 9, and the reliability rule failed, so it settles nothing. Read afterwards: ¶1367 of day 14 speaks of the ‘Alid reality in the Furqán, which would fit ‘Alí al-Hádí but is generic.
- **Statistical significance** · No day resolved; prediction O neither supported nor contradicted; prediction H (Ḥusayn for day 11) not supported. Both readers naming the same figure, with the reliability rule met
- **Previously known?** Left open by the day-register study (“Who are the Letters of days 11, 12 and 14?”); its count of the Imáms’ names had found no support. Protocol and one addendum written before any packet was read.. Four Claude Opus 5.5 subagents, two per packet, not told the day, the register, the order or which packets were controls; quoted evidence checked against the packets.

## The printed Kitáb-i-Badí‘ at the places where Bahá’u’lláh quotes the Báb’s numbers

### [Does the printed Kitáb-i-Badí‘ have «اجبناك», as typed, in the Báb’s promise to ‘Aẓím at ¶224?](badi-print/README.md)

- **No: both readers read «أجبنا», without the kāf.** The print has the jím of Bahá’u’lláh’s quotations (BH00004 ¶224, BH00005 ¶206, BH00008 ¶36 as typed), not the «احببناك» of the typed Book of Five Modes ¶855, but drops the pronoun. Its footnote cites the printed Book of Five Modes, p. 255.
- **Statistical significance** · Prediction fixed in advance; two readers per place; no test of significance. Both readers giving the same letters for the target word
- **Previously known?** Left open by the number-objects study (“Its manuscript would settle «الغريس» or «الغرس» at ¶346”) and the lost-words study («اجبناك» against «احببناك»). Protocol hashed after four pages of the edition had been seen, none holding a target.. Eight Claude Opus 5.5 subagents, two per place, given page strips and start and end phrases only; not told the targets, the typed text or the question.

### [How does the printed Kitáb-i-Badí‘ spell the years of the Qur’an, «عدد غريس», at ¶346?](badi-print/README.md)

- **«غریس» with yá’, as typed (1270), followed by the editors’ figure [۱۲۶۰].** Noticed afterwards: the Báb equates the two figures, “1260, which is the year 1270 from the Call” (BB00001 ¶202), and writes «عدد الغريس» with yá’ at 9 of 10 places in his typed texts. 1270 is the span from the Call; 1260 is the Hijra year in which it ends.
- **Statistical significance** · No direction fixed in advance; descriptive. Both readers giving the same letters for the target word
- **Previously known?** Left open by the number-objects study (“Its manuscript would settle «الغريس» or «الغرس» at ¶346”) and the lost-words study («اجبناك» against «احببناك»). Protocol hashed after four pages of the edition had been seen, none holding a target.. Eight Claude Opus 5.5 subagents, two per place, given page strips and start and end phrases only; not told the targets, the typed text or the question.

### [Does the printed Kitáb-i-Badí‘ have the typed words at the other four number steps on the Báb’s words (¶224 «تسعة», ¶532 «واحد», ¶608 «المستغاث» and «واحد»)?](badi-print/README.md)

- **Yes at 4 of 4.** Over 919 letters of typed text around the six places, the print and the typed text differ only at the two targets above and at three spellings («به این» for «باين», «به عدد» for «بعدد», «بیان است» for «بيانست»), and the print omits a closing «انتهى». The two readers agreed letter for letter.
- **Statistical significance** · Prediction fixed in advance; no test of significance. Both readers giving the same letters for the target word
- **Previously known?** Left open by the number-objects study (“Its manuscript would settle «الغريس» or «الغرس» at ¶346”) and the lost-words study («اجبناك» against «احببناك»). Protocol hashed after four pages of the edition had been seen, none holding a target.. Eight Claude Opus 5.5 subagents, two per place, given page strips and start and end phrases only; not told the targets, the typed text or the question.

## The letters for the four elements in BB00029 ¶69, in four typed texts

### [Does another copy of BB00029 ¶69 have ق, ر and ش for air, water and earth, as restored?](alphabet-ladder/README.md)

- **Partial: the typed INBA 67 has «للنار القاف و للهوآء الرآء و للماء الشين وللتراب التاء», the three letters in order but one rank higher; INBA 53 and 86 have the same gap as the Partial Inventory text.** In INBA 67 Ṣád has no rank and Thá’ serves both mineral and plant; the restoration alone gives an unbroken abjad from Alif to Ẓá’. Whether the INBA 67 letters are the scribe’s or the typist’s needs the photographs of INBA 67, pp. 73–74.
- **Statistical significance** · Prediction fixed in advance by an earlier session; outcome seen before this protocol was written; no test of significance. Letter given to each rank, by script, in four typed texts
- **Previously known?** Restoration recorded by the letter-recipes study on 13 December 2026 (“The missing letters must be ق, ر and ش”), from the Partial Inventory text alone. Protocol written and hashed after the investigator had seen the ladder lines of the three typed volumes, and before the whole texts were compared.. Script extraction from typed texts, checked by eye by the investigator (Claude Opus 5.5); no manuscript image read.

### [Which typed volume does the Partial Inventory text of BB00029 follow?](alphabet-ladder/README.md)

- **INBA 53: 93.4% of words matching, against 92.5% for INBA 86 and 89.0% for INBA 67, as the protocol expected.** INBA 67 is the furthest of the four from each of the others (87.4% with INBA 53 and 86), so it is a separate line of the typed text. Noticed afterwards: the Partial Inventory text has «في مقام ابجد» at the head of the ladder, where all three typed volumes have «في مقام الحد».
- **Statistical significance** · Direction fixed in advance; descriptive. Matching words in a word-by-word alignment, as a share of the shorter text
- **Previously known?** Restoration recorded by the letter-recipes study on 13 December 2026 (“The missing letters must be ق, ر and ش”), from the Partial Inventory text alone. Protocol written and hashed after the investigator had seen the ladder lines of the three typed volumes, and before the whole texts were compared.. Script extraction from typed texts, checked by eye by the investigator (Claude Opus 5.5); no manuscript image read.

## Rhyme at paragraph ends across the five modes of the Book of Five Modes

### [Do the verses section of each day rhyme more than the other four sections (share of adjacent paragraphs ending in the same letter)?](five-modes-rhyme/README.md)

- **Yes: the verses rank first in 11 of 12 days, mean rank 1.25 of 5, one-sided p = .00002.** The exception is day 11, whose first section is mostly the 96 lines «قل ما شاء الله من ذلك …». Same order by the last two letters (mean rank 1.17).
- **Statistical significance** · Within-day permutation of the five values, 100,000 shuffles; Bonferroni over two planned tests, α = .025. Mean within-day rank of R, the share of adjacent paragraph pairs whose last letters agree
- **Previously known?** Frontier 2 proposed comparing rhyme across the modes within each group. Protocol written and hashed after the headings and section openings of BB00005 had been seen and before any paragraph ending was counted; one addendum repaired the segmentation of day 1 before any ending was printed.. Script measurement by the investigator (Claude Opus 5.5); no manuscript or print read.

### [Does the Persian section of each day rhyme least?](five-modes-rhyme/README.md)

- **Miss: mean rank 3.71 of 5, one-sided p = .044, above the corrected limit of .025; the four modes after the verses are close together.** Persian is lowest in 4 days, the fourth mode in 5. Noticed afterwards: each mode has its own usual last letter (verses ن 12/12 days, prayers ك 11/12, homilies ه 10/12, fourth mode ه 9/12, Persian د 9/12), so a stream of last letters first marks the mode.
- **Statistical significance** · Within-day permutation of the five values, 100,000 shuffles; Bonferroni over two planned tests, α = .025. Mean within-day rank of R
- **Previously known?** Frontier 2 proposed comparing rhyme across the modes within each group. Protocol written and hashed after the headings and section openings of BB00005 had been seen and before any paragraph ending was counted; one addendum repaired the segmentation of day 1 before any ending was printed.. Script measurement by the investigator (Claude Opus 5.5); no manuscript or print read.

## Do the endings of the Five Modes carry over to the Book of Names?

### [Do the first three sections of each name in the Book of Names end most often in the letters the Five Modes gives its first three modes (ن verses, ك prayers, ه homilies)?](names-modes-rhyme/README.md)

- **Yes: 106 of 168 sections in positions 1–3 have the predicted modal letter, against about 49 by chance, one-sided p < .0001; ن 56/56, ك 24/56, ه 26/56.** Noticed afterwards: the second section ends in alif more often than in ك, mostly in the refrain «انك كنت على كل شيء قديرا»; the fourth section, not predicted, ends most often in ه, as the fourth mode does in the Five Modes.
- **Statistical significance** · Shuffle of the four sections' endings among positions within each name, 100,000 shuffles; Bonferroni over three planned tests, α = .0167. Number of sections in positions 1–3 whose most common last letter is the predicted one
- **Previously known?** Five-modes-rhyme noticed afterwards that each mode of BB00005 has its own usual last letter, and named this comparison as its next step. Protocol written and hashed after the unit and section markers of BB00003 had been listed and before any ending was counted; one addendum repaired the section markers before any ending was printed. While fixing the markers the openings of the sections in seven names were seen, so the order verses, prayers, homilies was known before the test.. Script measurement by the investigator (Claude Opus 5.5); no manuscript read.

### [Does the position of a section in the Book of Names carry a usual last letter, whatever the letter?](names-modes-rhyme/README.md)

- **Yes: mean share of sections with their position's most common letter .53, one-sided p < .0001.** The informative positions are 2 and 3; the verses' ن is close to certain for anyone who knows the genre.
- **Statistical significance** · Shuffle of the four sections' endings among positions within each name, 100,000 shuffles; Bonferroni over three planned tests, α = .0167. Mean over the four positions of the share of sections whose modal letter is that position's most common one
- **Previously known?** Five-modes-rhyme noticed afterwards that each mode of BB00005 has its own usual last letter, and named this comparison as its next step. Protocol written and hashed after the unit and section markers of BB00003 had been listed and before any ending was counted; one addendum repaired the section markers before any ending was printed. While fixing the markers the openings of the sections in seven names were seen, so the order verses, prayers, homilies was known before the test.. Script measurement by the investigator (Claude Opus 5.5); no manuscript read.

### [Does the first section of each name rhyme most (share of adjacent paragraphs ending in the same letter)?](names-modes-rhyme/README.md)

- **Yes: mean rank 1.67 of 4, one-sided p = .00007.** The first section was already known from its openings to be verses, so this replicates the five-modes result on a second work rather than predicting a mode.
- **Statistical significance** · Shuffle of the four sections' endings among positions within each name, 100,000 shuffles; Bonferroni over three planned tests, α = .0167. Mean within-name rank of R
- **Previously known?** Five-modes-rhyme noticed afterwards that each mode of BB00005 has its own usual last letter, and named this comparison as its next step. Protocol written and hashed after the unit and section markers of BB00003 had been listed and before any ending was counted; one addendum repaired the section markers before any ending was printed. While fixing the markers the openings of the sections in seven names were seen, so the order verses, prayers, homilies was known before the test.. Script measurement by the investigator (Claude Opus 5.5); no manuscript read.

## Do Bahá’u’lláh’s prayers and tablets end in the letters of the Báb’s modes?

### [Do Bahá’u’lláh’s Arabic texts that open as prayers end their paragraphs most often in ك, more than his tablets do?](baha-modes-rhyme/README.md)

- **Yes: 217 of 307 prayers (71%) against 190 of 3,083 tablets (6%); difference .645, one-sided p = .00005.** Mostly grammar: a prayer addresses God in the second person. His prayers also often close on the epithets «الحكيم» and «الكريم».
- **Statistical significance** · Permutation of the labels prayer and tablet within four groups of retained paragraph count, 20,000 permutations, seed 20261216; Bonferroni over three planned tests, α = .0167. Share of prayers with ك among their most common last letters minus the same share among tablets
- **Previously known?** Names-modes-rhyme found the Five Modes letters (verses ن, prayers ك, homilies ه) in the sections of the Book of Names and named this comparison in Bahá’u’lláh as its next step. Protocol written and hashed before any ending was computed; one addendum, after a classification run without endings and before any ending was printed, extended the heading words and added فسبحانك. Earlier stream tests had read his paragraph endings, but none sorted them by kind of text.. Script measurement by the investigator (Claude Opus 5.5); classification of 30 random texts checked by reading their openings; no manuscript read.

### [Do Bahá’u’lláh’s Arabic tablets (texts not opening as prayer or praise) end their paragraphs most often in ن, more than his prayers do?](baha-modes-rhyme/README.md)

- **Yes: 1,521 of 3,083 tablets (49%) against 50 of 307 prayers (16%); difference .331, one-sided p = .00005.** Noticed afterwards: the ن is mostly the plural ending of «العالمين», «الارضين», «العارفين»; his second letter in both kinds is م, from epithets such as «الحكيم», «الكريم», «العظيم».
- **Statistical significance** · Permutation of the labels prayer and tablet within four groups of retained paragraph count, 20,000 permutations, seed 20261216; Bonferroni over three planned tests, α = .0167. Share of tablets with ن among their most common last letters minus the same share among prayers
- **Previously known?** Names-modes-rhyme found the Five Modes letters (verses ن, prayers ك, homilies ه) in the sections of the Book of Names and named this comparison in Bahá’u’lláh as its next step. Protocol written and hashed before any ending was computed; one addendum, after a classification run without endings and before any ending was printed, extended the heading words and added فسبحانك. Earlier stream tests had read his paragraph endings, but none sorted them by kind of text.. Script measurement by the investigator (Claude Opus 5.5); classification of 30 random texts checked by reading their openings; no manuscript read.

### [Do Bahá’u’lláh’s Arabic tablets rhyme more than his prayers (share of adjacent paragraphs ending in the same letter)?](baha-modes-rhyme/README.md)

- **No: mean R .317 against .283; difference .034, one-sided p = .095.** His texts opening «الحمد لله» rhyme least, mean R .14. The editor’s end mark «انتهى» closes 50 paragraphs in 28 of those texts.
- **Statistical significance** · Permutation of the labels prayer and tablet within four groups of retained paragraph count, 20,000 permutations, seed 20261216; Bonferroni over three planned tests, α = .0167. Mean R of tablets minus mean R of prayers
- **Previously known?** Names-modes-rhyme found the Five Modes letters (verses ن, prayers ك, homilies ه) in the sections of the Book of Names and named this comparison in Bahá’u’lláh as its next step. Protocol written and hashed before any ending was computed; one addendum, after a classification run without endings and before any ending was printed, extended the heading words and added فسبحانك. Earlier stream tests had read his paragraph endings, but none sorted them by kind of text.. Script measurement by the investigator (Claude Opus 5.5); classification of 30 random texts checked by reading their openings; no manuscript read.

### [Control: do the Báb’s Arabic texts, classified by the same opening rule, end prayers in ك and tablets in ن, and do his tablets rhyme more?](baha-modes-rhyme/README.md)

- **ك in prayers: yes, 60 of 122 (49%) against 39 of 294 (13%), p = .00005. ن in tablets: yes, 162 of 294 (55%) against 26 of 122 (21%), p = .00005. Rhyme: no, R .307 against .338, p = .64.** The Báb’s prayers close on alif refrains such as «قديرا» and «عزيزا» (28% of prayers), where Bahá’u’lláh’s close on epithets in م. His tablets here include visitations and commentaries, not only verses, which may be why they did not rhyme more.
- **Statistical significance** · Permutation of the labels prayer and tablet within four groups of retained paragraph count, 20,000 permutations, seed 20261216; Bonferroni over three planned tests, α = .0167. The same three differences as the tests on Bahá’u’lláh
- **Previously known?** Names-modes-rhyme found the Five Modes letters (verses ن, prayers ك, homilies ه) in the sections of the Book of Names and named this comparison in Bahá’u’lláh as its next step. Protocol written and hashed before any ending was computed; one addendum, after a classification run without endings and before any ending was printed, extended the heading words and added فسبحانك. Earlier stream tests had read his paragraph endings, but none sorted them by kind of text.. Script measurement by the investigator (Claude Opus 5.5); classification of 30 random texts checked by reading their openings; no manuscript read.

## Do Bahá’u’lláh’s Persian prayers and tablets end in letters of their own?

### [Do Bahá’u’lláh’s Persian texts that open as prayers end their paragraphs in ك, ي, or less in د, than his Persian tablets?](persian-modes-rhyme/README.md)

- **Not testable: only 2 of 11 Persian prayers have three or more paragraphs. ك 0 of 2 against 14 of 290 tablets, p = 1; ي 0 of 2 against 27 of 290, p = 1; د in tablets 150 of 290 against 1 of 2, p = .73.** Noticed afterwards: د is the most common last letter of 52% of his Persian tablets, against 12% of his Arabic ones, from the Persian verb («است», «بود», «شد»); Arabic epithets such as «العالمين» and «الحكيم» close many of his Persian paragraphs too.
- **Statistical significance** · Permutation of the labels prayer and tablet within four groups of retained paragraph count, 20,000 permutations, seed 20261216; Bonferroni over six planned tests, α = .0083. Share of prayers (tests 1–2) or tablets (test 3) with the letter among their most common last letters minus the same share in the other kind
- **Previously known?** Baha-modes-rhyme found that Bahá’u’lláh’s Arabic prayers end in ك and his tablets in ن, and named his Persian as untested. Protocol written and hashed before any Persian or mixed ending was computed; one addendum, after a classification run without endings, added praise openings beginning «حمد» and the headings «بنام …», «بسمه …», «هوالله» before an inline search for a prayer opening.. Script measurement by the investigator (Claude Opus 5.5); openings of all 71 texts classified as prayers and 20 random tablets read after the tests; no manuscript read.

### [Do Bahá’u’lláh’s mixed Arabic and Persian texts that open as prayers end their paragraphs most often in ك, more than his mixed tablets do?](persian-modes-rhyme/README.md)

- **Yes: 8 of 47 prayers (17%) against 82 of 2,325 tablets (4%); difference .135, one-sided p = .00025.** The prayers in mixed texts open in Arabic («سبحانك», «لك الحمد»). After the tests about 18 of the 60 were found to be tablets, where «الهي» meant “divine” after a heading; with these out and the end mark «انتهى» dropped, 8 of 30 against 82 of 2,331, p = .00005. The ك is much weaker than in his Arabic prayers (71%).
- **Statistical significance** · Permutation of the labels prayer and tablet within four groups of retained paragraph count, 20,000 permutations, seed 20261216; Bonferroni over six planned tests, α = .0083. Share of prayers with ك among their most common last letters minus the same share among tablets
- **Previously known?** Baha-modes-rhyme found that Bahá’u’lláh’s Arabic prayers end in ك and his tablets in ن, and named his Persian as untested. Protocol written and hashed before any Persian or mixed ending was computed; one addendum, after a classification run without endings, added praise openings beginning «حمد» and the headings «بنام …», «بسمه …», «هوالله» before an inline search for a prayer opening.. Script measurement by the investigator (Claude Opus 5.5); openings of all 71 texts classified as prayers and 20 random tablets read after the tests; no manuscript read.

### [Do Bahá’u’lláh’s mixed Arabic and Persian prayers end their paragraphs in ي (the Persian second person) more than his mixed tablets do?](persian-modes-rhyme/README.md)

- **No: 8 of 47 prayers (17%) against 256 of 2,325 tablets (11%); difference .060, one-sided p = .19.** Much of the ي in these texts is the editor’s end mark «انتهى», the commonest last word of every kind. With it dropped, p = .77.
- **Statistical significance** · Permutation of the labels prayer and tablet within four groups of retained paragraph count, 20,000 permutations, seed 20261216; Bonferroni over six planned tests, α = .0083. Share of prayers with ي among their most common last letters minus the same share among tablets
- **Previously known?** Baha-modes-rhyme found that Bahá’u’lláh’s Arabic prayers end in ك and his tablets in ن, and named his Persian as untested. Protocol written and hashed before any Persian or mixed ending was computed; one addendum, after a classification run without endings, added praise openings beginning «حمد» and the headings «بنام …», «بسمه …», «هوالله» before an inline search for a prayer opening.. Script measurement by the investigator (Claude Opus 5.5); openings of all 71 texts classified as prayers and 20 random tablets read after the tests; no manuscript read.

### [Do Bahá’u’lláh’s mixed Arabic and Persian tablets end their paragraphs in د (the Persian verb) more than his mixed prayers do?](persian-modes-rhyme/README.md)

- **No: 1,024 of 2,325 tablets (44%) against 17 of 47 prayers (36%); difference .079, one-sided p = .21.** د is the first letter of every kind in his Persian and mixed texts, prayers and praise included, so it marks the language and not the kind. With the corrected opening rule, p = .088.
- **Statistical significance** · Permutation of the labels prayer and tablet within four groups of retained paragraph count, 20,000 permutations, seed 20261216; Bonferroni over six planned tests, α = .0083. Share of tablets with د among their most common last letters minus the same share among prayers
- **Previously known?** Baha-modes-rhyme found that Bahá’u’lláh’s Arabic prayers end in ك and his tablets in ن, and named his Persian as untested. Protocol written and hashed before any Persian or mixed ending was computed; one addendum, after a classification run without endings, added praise openings beginning «حمد» and the headings «بنام …», «بسمه …», «هوالله» before an inline search for a prayer opening.. Script measurement by the investigator (Claude Opus 5.5); openings of all 71 texts classified as prayers and 20 random tablets read after the tests; no manuscript read.
