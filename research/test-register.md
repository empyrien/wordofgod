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

## Equal numbers, the square of eleven and the next word

### [Can 49 equal-valued noun pairs from the 361 rows supply a second word?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/evidence.md)

- **Zero of 418 BB and zero of 568 BH reserve continuations.** The most common training continuations scored 123 and 138 respectively.
- **Statistical significance** · Fixed comparison. Reverse predictions also had no reserve hits.
- **Previously known?** New check on known entries. The motivating pair at ten was excluded.

### [Do newly encountered joined words share values more often under historical abjad?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/evidence.md)

- **Neither inventory met the two-reserve criterion.** Unordered pairs were counted once, excluding automatic equalities.
- **Statistical significance** · Both reserves had to reach .005. BH 28 of 15,876, p = .0752. BB 13 of 8,604, p = .4448. Each used 9,999 shuffled alphabets.
- **Previously known?** New comparison. Explicit number lists help explain the higher BB training score.

### [Which distinct groups of three or four joined words share a value?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/evidence.md)

- **All equal BB lists draw on the same four words worth 14.** Three unordered triples and one quadruple occur in BB. None in 28,187 triples or 7,488 quadruples in BH.
- **Statistical significance** · Exploratory positive control. BB p = .0004 and .0003 against shuffled keys. These lists overlap and the group was selected after viewing pairs.
- **Previously known?** Known numerical association. BB00031, BB00090 and BB00657 discuss the group. Rádmihr explains the arithmetic.

### [Does the four-word group worth 14 recur within 25 tokens in Bahá’u’lláh’s Writings?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/evidence.md)

- **No complete BH group.** Four BB paragraphs contain all four. BH00291 paragraph 28 has three and lacks جواد.
- **Statistical significance** · Descriptive search. A 25-token window within one paragraph, allowing an optional conjunction and article. No synonym substitutions.
- **Previously known?** New transfer check. The four forms came from the Báb’s explicit comparisons.

### [Do the two successive rises of fourteen in BB00090 continue or transfer?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/evidence.md)

- **The fourth word gives 154 against 184 predicted.** No unbroken BH article triple among 14,192 has the two rises. BH11278 requires skipping two names.
- **Statistical significance** · Exploratory check. The extra match in BB00040 is in the eighth testimony. Removing that record and the initial example leaves zero of 8,515 BB triples.
- **Previously known?** The first difference is explicit. Bahá’u’lláh gives three readings of the first gap. Treating the seated hamza as one gives fourteen.

### [Do three consecutive calls have two increments of fourteen or two of zero?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/evidence.md)

- **Neither rule matched.** There were 261 distinct BB triples and ten BH triples of the form يا X يا Y يا Z.
- **Statistical significance** · Exploratory check. The shuffled medians were also zero. The BH sample is small.
- **Previously known?** New placement test. The steps came from the explicit name lists.

### [Can the square of هو and the reference to a repeated yāʾ identify one expression?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/README.md)

- **The published reading يا علي gives 121 and fits the letter counts.** يا سمي also has one alif, two yāʾs and the same total. The antecedent of the letter clue is uncertain.
- **Statistical significance** · Enumeration after reading the commentary. There are 21 five-letter strings in the 28-letter alphabet that meet both counts, start with يا and sum to 121.
- **Previously known?** Published explanation. Farídu’d-Dín Rádmihr gives يا علي in his commentary, p. 43. The adjacent letter test is exploratory.

### [Does يا سمي worth 121 identify the namesake as ‘Alí alone?](https://github.com/empyrien/wordofgod/blob/b7950d296910d69a566120f63d7e48e7fcd40b2f/research/equal-names/README.md)

- **No independent confirmation in six occurrences.** Five records include a repeated address. One catalogue entry names Ḥusayn-‘Alí among the recipients.
- **Statistical significance** · Small targeted check. The full name was required. Titles alone and neighboring recipients did not score.
- **Previously known?** New prediction on a selected spelling. The phrase was known before the six contexts were opened.

## Selecting letters, equal values and the written ending before a prayer formula

These trials use the pinned original-language inventory. The specific scores concern known texts and local word choices. They do not identify additional teachings.

### [Does the difficult clause in BB00342 end with the proposed wording starting وزن?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md)

- **The first word failed in both scanned readings.** The Bayanic copy has رمز خفي وحكم جلي. The digital readings differ.
- **Statistical significance** · Textual comparison. No numerical test.
- **Previously known?** New restoration attempt. Princeton MS 7 and Bayanic collection 3 are the relevant checks.

### [Does BB00342 direct a reader to take the first, last and middle of ‘Alí-Muḥammad?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md)

- **Two copies support the middle position, two transcripts repeat the last.** Of 367 seven-letter forms in the prior name pool only علي محمد supplies عدم. Three odd-length forms do.
- **Statistical significance** · Constrained enumeration. The starting name and the act of joining remain inferred.
- **Previously known?** New comparison of readings. The middle call for a second copy followed inspection of Princeton.

### [Do the same three positions in the two seven-letter names give absence and Ḥín?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md)

- **Only 1, 7, 4 gives both outputs among the 210 ordered choices.** Either target alone has two orders. Three seven-letter name pairs yield حين, and deleting س from حسين does too.
- **Statistical significance** · Descriptive only. Both words were recognized before enumeration. No probability of discovery follows.
- **Previously known?** Known numerical reading, proposed derivation. Twelve Table Talks chapter 10 explains Ḥín and the date. The transfer from the Báb’s three letters is a conjecture.

### [Are عدم and حين unusually common around seven-letter signals?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md)

- **Zero and one hits, or zero and three in the expanded screen.** The first comparison had 237 signals and 5,846 window tokens. Including the extra written forms gave 242 and 6,004.
- **Statistical significance** · No excess by the rate comparison. The wider expectation was 0.631 and 5.987. Removing two motivating works left zero and two hits.
- **Previously known?** New test on known words. The correction preserved the original screen and documented token joins.

### [Does less than a moment in BH05909 specifically confirm the seven-letter extraction?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md)

- **The phrase is outside the window and occurs in 26 other BH records.** It follows the signal by 75 intervening tokens. Five of 7,418 comparably sized BH records also have the expression.
- **Statistical significance** · Exploratory. The expression was visible before the length control.
- **Previously known?** New check of a known phrase. The literal name ‘Alí-Nabíl also changes the first projected output.

### [Is Ḥusayn-‘Alí glossed by Ḥín or 68 in BH00121 ¶19?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md)

- **Neither specified marker occurs.** The name paragraph continues with رسمت. A wider screen identified 215 potential explanatory passages and no specified spelling or numerical link in them.
- **Statistical significance** · Single fixed check and keyword screen. No claim of exhaustive semantic coverage.
- **Previously known?** New forecast from partial wording. An independent numerical explanation in BH00048 does not supply the derivation.

### [Does a second explanation of the two sevens give ‘Alí-Muḥammad then Ḥusayn-‘Alí?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md)

- **The two names occur in order, with a conjunction in one edition.** Má’idiy-i-Ásmání 2 p. 75 agrees exactly. The pinned AB02359 ¶6 and Selections 4 p. 193 insert و in the second.
- **Statistical significance** · Single passage. One partial name and the double seven were visible before the call. Neither 68 nor the three positions are given.
- **Previously known?** Known names, new edition comparison. This is an explanation of Qur’an 15:87 by ‘Abdu’l-Bahá.

### [Does AB03527 ¶4 resolve the seven letters of the Greatest Name as بهاء الله?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/letters.md)

- **The spelling is not supplied.** The passage mentions the number but does not expand the name or prescribe omission of hamza.
- **Statistical significance** · No scorable identification. An independent explicit expansion would be necessary.
- **Previously known?** New prediction. The count alone also admits alternatives.

### [Does reversing triangle and square in BB00032 specify Muḥammad-‘Alí?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md)

- **Both name orders appear later in the same answer.** Of 182 four-plus-three forms, the total 202 leaves two. The exact reverse is an extra assumption.
- **Statistical significance** · Textual comparison. The tentative attribution may derive from the same sentence.
- **Previously known?** New call on an earlier interpretive problem. The earlier weekday study supplied the forward example. Compare INBA 69 and 14.

### [Do explicit shape directions predict the actual ordered name within three paragraphs?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md)

- **No exact local confirmation in six additional masked cases.** Among eight directions two had already motivated the test. The full screen included 42 shape pairs.
- **Statistical significance** · No formal significance test. Exact paired names or separate identifications were required. A missing explanation does not refute an identity.
- **Previously known?** Replication and masked comparison. The earlier weekday study and parallel branch had already examined related examples. Saiedi discusses the imagery.

### [Can the order of heykal and hayʾa decide when shape order is ambiguous?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md)

- **No explicit word expansion at the one discriminating location.** BH00335 ¶11 reverses the relation. The other three examples do not distinguish the two new readings. The commentary sample had no directional pair.
- **Statistical significance** · No independent criterion. The known reading of BH00076 as Ḥusayn-‘Alí also conflicts with a universal Muḥammad-‘Alí expansion.
- **Previously known?** New contrast on known readings. The Sūriy-i-Aṣḥáb study gives the latter example.

### [Does another passage fill the same syntactic position as the triangle-before-square title?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md)

- **Zero alternatives for 34 spans with three flanking words, 43 across six queries with two.** BB00003 ¶3096 has a parallel in BH01816 ¶1 with عليا قبل محمد. That shorter frame also has 17 other alternatives.
- **Statistical significance** · Sensitivity result only. The longer comparison gave no matches. Narrowing to a testimony was designed afterwards.
- **Previously known?** Known interpretation, new contextual check. Compare Bayanic D 378 and INBA 36 p. 103.

### [Does changing the predicate of the testimony to مظهر امره preserve the exact predicted subject?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md)

- **Zero of three mechanical matches gave عليا قبل محمد.** Two are close copies where the span runs into another predicate. The original predicate had six hits including the triangle and two alternative names.
- **Statistical significance** · Exact transfer. No independence assumption.
- **Previously known?** New predicate check. The earlier مظهر نفسه case motivated the rule.

### [Do eight letters in BB00666 ¶5 specify باب الباب?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md)

- **No named local link.** There were 29 eight-letter markers in the two-author screen. The actual title was seen elsewhere and another eight-letter form occurs in this work’s opening.
- **Statistical significance** · Bounded search. Neither an explicit equation nor an unambiguous refutation.
- **Previously known?** New local forecast. The catalogue description of the first believer had already been seen.

### [Does thāʾ and the fruit support the identification suggested by the shape clue?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md)

- **The two markers coincide in one paragraph per author in the narrow screen.** BH09581 is already linked to this symbolism in published commentary. BB00204 has attribution questions. BH00181 has indirect corroboration only.
- **Statistical significance** · Targeted witness checks. A survey of broader spellings and whole works gives more candidates.
- **Previously known?** Known symbolism. See Rafatí and the note on the Báb’s use of thāʾ. The exact two-name test still failed.

### [What follows ‘Alí before in the sixteenth epistle, BB00339 ¶7?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/geometry.md)

- **The committed choice محمد is present in the inventory and printed p. 40.** Two other epistles use three before four in testimony. The printed ninth differs from the inventory at المثمر.
- **Statistical significance** · One exact word from a known fragment. The full prefix occurs only once in the BB data. The same prefix takes two different answers in BH.
- **Previously known?** New narrow forecast. The printed collection and formula are known. Only the one completion was withheld.

### [Do the soft and extended alifs and two points in BB00006 give يا باب?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md)

- **No explicit resolution in the next three paragraphs.** The rival يا هو also lacks a local explanation. Both examples of يا باب in the BB search continue with الله.
- **Statistical significance** · Bounded address search. The assumed soft-alif conversion is unverified.
- **Previously known?** New reading. Other passages already put an alif between two bāʾs.

### [Can the central alif and two bāʾs resolve the written word باب?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md)

- **The Arabic Bayán gives the prefixed word, and BB00657 explicitly writes باب.** BH08535 gives the counted letters and an editorial heading. Neither an address nor an identification with the Báb follows automatically.
- **Statistical significance** · Textual controls. A cave comparison lacks independent support for a final-digit rule.
- **Previously known?** Known device, new checks. The Arabic Bayán and BB00657 are the positive comparisons.

### [Does a letter stand for the position of a different letter inside a named word?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md)

- **No second strict opportunity after BB00204.** Only removing the article makes ج as 3 select ر in ثمر. In eleven broader cases six were out of range, three unscored and two misses.
- **Statistical significance** · No independent replication. The alternative between-two-letters screen recovered the starting example and one miss with a named target.
- **Previously known?** New positional reading. The manuscript already spells the three letters. The voice of this passage merits caution.

### [Is the Báb’s raising of eleven applied explicitly to both Muḥammad and Ḥasan?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md)

- **Neither further promotion was demonstrated.** BB00067 gives reductions. The expected 110 and 100 promotions were not identified there or in the other bounded screens.
- **Statistical significance** · Two textual predictions. Five four-letter components in the earlier list lead to ‘Alí under the assumed operation.
- **Previously known?** Known procedure, new extrapolation. BB00047 ¶52 explicitly raises eleven in a different discussion.

### [Which two words accompany the written numbers 11 and 110 in BB00012 ¶92?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md)

- **Both هو and علي were correctly anticipated.** The passage mentions the point and zero. The witnesses differ on the preceding letter and the rule does not explicitly supply a universal multiplication.
- **Statistical significance** · One forecast from the supplied digits. Typed and handwritten readings were kept separate.
- **Previously known?** New check in a known text. Compare INBA 60, INBA 98 and Princeton MS 14.

### [Is the first of two numerals in BB00022 ¶12 equal to 111?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md)

- **The two witnesses appear to differ by one.** INBA 53 supports 111 then 11 and INBA 14 appears to read 110 then 11.
- **Statistical significance** · Manuscript check. No correction to a single preferred value.
- **Previously known?** New collation. The forecast was based on the surrounding 92 and 8.

### [Can a lower analogue of ظهور at 121 enfold هو?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/checks.md)

- **None of 53 scorable four-letter types at 121 has that centre.** Only ظهور among twelve at 1111 has the centre. The four visible readings are retained and the three concealed remain unresolved.
- **Statistical significance** · Exhaustive within the chosen vocabulary. The AB comparison had zero of 37 at 121.
- **Previously known?** Earlier 1111 identity, new lower analogue. The earlier fourteen-stage study connects ظهور and باب ظاهر.

### [Can a four-token context choose Muḥammad or Nabíl in the same testimony?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/alternatives.md)

- **5/11 for right words, right values or left words.** The training majority gave 4 and the best fixed test answer 7. Neither of the projected three-letter cues covered a position.
- **Statistical significance** · Holm-adjusted upper tails 1. Each had 210 of 330 assignments at least as good. Eleven record-level calls were saved before scoring.
- **Previously known?** New test of known equivalents. The aggregate labels and eight training records had been seen.

### [Can identical length, totals and all thirteen surrounding words leave an ambiguity?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/alternatives.md)

- **Two attested names fit a 41-letter span of value 3962.** BH00029 takes محمد. BH04148 and BH03456 take نبيل. The two latter letters share 101 initial tokens after removing paragraph breaks.
- **Statistical significance** · Explicit counterexample. No deterministic choice from just those inputs can recover both.
- **Previously known?** Known name equivalence, new limiting example. Compare Asrár-i-Áthár 5, INBA 36 and INBA 71.

### [Do more context-matched alternatives preserve value than under shuffled letter weights?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/alternatives.md)

- **30 of 17,403 BB and 5 of 1,337 BH after removing the known change.** Each remaining letter difference votes once. The Báb and Bahá’u’lláh share two of those changes.
- **Statistical significance** · Adjusted upper tails .1809 and .0762. 9,999 draws per control. Use the larger full or decade-blocked tail and Holm over BB and BH. Neither passes .05.
- **Previously known?** New matched comparison. The motivating Muhammad and Nabil difference was excluded. The two- and six-token widths were diagnostics.

### [Do the other five-column pairs in the 361 names predict the exact missing word?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/alternatives.md)

- **Zero of 60 against 35 for the training mode.** All new calls were in 20 frames across 56 records. Even conditional on a change the score was 0/54 against 29.
- **Statistical significance** · Fixed reserve score. One-word flanks and the two known pairs each scored zero. Those diagnostics overlap.
- **Previously known?** New test on earlier table. The four actual predictions never occurred in the reserve.

### [Do different names in like contexts preserve all five values in another row of the Báb’s table?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/alternatives.md)

- **No new match in 265 differences with two-token flanks, or 1,820 with one.** The prior two pairs and four-token findings were excluded. This screen had low sensitivity.
- **Statistical significance** · Very low expected counts. Random-key means .078 and .054 on the primary width. A zero count is unsurprising.
- **Previously known?** Follow-up to the 17 and 70 comparison. Equal profile entries are often consequences of the same templates, not independent coincidences.

### [Do the cue endings ام and ان choose the next word after انك انت المقتدر العزيز?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/cadence.md)

- **34/39 exact compared with 28 for the strongest fixed answer.** Six العلّام and 28 المنّان were anticipated. Four المستعان and one الوهّاب missed. There were 338 possible positions before filtering.
- **Statistical significance** · Adjusted upper tail 0.000000613. 1 in 3,262,623 before Holm across two leads. Identical inputs collapsed to 9/11 against 5. The rule using endings and frequency alone gave identical answers.
- **Previously known?** Rhymed prose is established. The narrow calls were saved in 756626f. Reused formulas and prior exploration limit generalization.

### [Can the same 172 pair follow two other words starting with the article?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/cadence.md)

- **Only 2/15 against 4 for the most common word.** There were 1,575 possible two-article positions before filtering. Four similar BB trials all missed.
- **Statistical significance** · Adjusted upper tail .867. The exact upper tail conditioned on the two leading words was 1.
- **Previously known?** New transfer test. The two initial examples shared المقتدر العزيز.

### [Can the cue ending predict all three words after انك انت without seeing the lead?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/cadence.md)

- **668/2,401 complete triples, below the fixed baseline of 684.** The one-letter rule gave 673 and training the two-letter predictor on the Báb alone gave 15. Unseen cues gave 62/401 versus 75.
- **Statistical significance** · Descriptive held-out result. Compared with the most frequent triple there were 47 gains and 63 losses. First per work scored 489/1,528 against 500.
- **Previously known?** New extension. The complete call list was committed by hash with the two word choices.

### [Does the choice at 172 transfer to انه هو المقتدر العزيز?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/cadence.md)

- **27/30 first calls against 26 for the best constant answer.** All positions gave 28/31. The choice for 13 distinct inputs was right ten times. No prediction differed from the nonnumerical BH rhyme control.
- **Statistical significance** · Adjusted upper tail .0222. Raw 3/406 and Holm across three new tests. A one-word gain on an imbalanced comparison.
- **Previously known?** New pronoun transfer. Predictions fixed in 74048a8 after the second-person test was known.

### [Can اد and اب select the other paired closing words at value 45?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/cadence.md)

- **3/4 in the direct address and 0/4 in the third person.** The best constant scored 3 in each. Only الوهاب succeeded, never الجواد.
- **Statistical significance** · Holm-adjusted .50 and 1. These comparisons share the three-test correction with the third-person 172 rule.
- **Previously known?** Known table pair, new endings. The two epithets occur in rows 31 and 34 of the 361-name table.

### [Can a whole-document duplication screen account for the 172 result?](https://github.com/empyrien/wordofgod/blob/16d28864b8dcd502f72e73839e498d526fb5a8c0/research/order-clues/cadence.md)

- **The only pair above 60% in 82 records was the known name-choice pair.** The two scored sets were disjoint. Neither score changed after checking full text or distinct masks and grouping above 60% or 80% of the shorter set of five-word strings.
- **Statistical significance** · Post-score dependence check. This cannot exclude shared models or shorter embedded copies.
- **Previously known?** New sensitivity check. The motivation was the overlap of BH03456 and BH04148.

## Unknown language, repeated clauses and manuscript evidence

These tests distinguish readable proposals, ordinary literary patterns and recoveries in other copies. None has produced a verified new passage of guidance.

### [Can three ranks of al-Aʿraf supply a fourth title order?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/four-ranks.md)

- **The proposed order is present in the longest of three readings.** That page has five titles. The others have four and three. The shorter readings cannot by themselves establish the order.
- **Statistical significance** · Single selected chapter. The proposal preceded checking the first rank for this question. The collection had earlier exposures.
- **Previously known?** Known four-rank structure. Priority for this particular arrangement remains open. The two pair reversals are one observation.

### [Does the missing interval in the first rank have four words?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/four-ranks.md)

- **The observed interval is fifteen.** The intervals in ranks II, III and IV had suggested four. A raised word affects the final stretch.
- **Statistical significance** · Direct measurement. All three copies contradict the proposed interval.
- **Previously known?** New comparison in this project. The numerical and lexical calls were recorded together.

### [Does the pair-reversal test extend to other chapters?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/araf-survey.md)

- **Only the motivating chapter generated the forecast.** There were 176 headings, 78 eligible with strict divisions and 84 with looser boundaries.
- **Statistical significance** · Coverage only. The nested four-word comparison is part of the five-word example. No fresh chapter qualifies.
- **Previously known?** Transfer check. Earlier manuscript results were known.

### [Do the other two instances under Bahá’u’lláh have a textual source for their title order?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/five-quotation.md)

- **Both are identified as quotations of the Báb.** The wording matches BB00080 ¶20. The second clause appears in a margin in one manuscript.
- **Statistical significance** · Textual alignment. Two quotations do not establish two new compositions following an independent rule.
- **Previously known?** The tablets credit the Báb. The location and readings were checked against the named sources.

### [Will a displaced verb identify another absent word?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/araf-survey.md)

- **No independent proposal in 1,872 bare and 2,228 suffixed candidate triples.** The original missing عند was recovered. The suffixed control found BH02622.
- **Statistical significance** · Insufficient coverage. The two matching families were already known.
- **Previously known?** New offset comparison. One-word and one-letter departures and the reverse orientation were included.

### [Does the lower strip of the published facsimile identify a particular succession of praises?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/praise-columns.md)

- **Two readers counted 21 regular starts without a secure transcription.** Another edge position is plausible. The alternative 11 and 10 grouping was suggested after the count.
- **Statistical significance** · Image comparison. The repeated formula and two distinctive pairs could not be established.
- **Previously known?** Longitudinal and transverse columns previously described. The Persian introduction describes the page. Reproductions of it do not establish independent counts.

### [Do two Princeton copies preserve the same nineteen invocations?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/praise-columns.md)

- **Nine plus ten and eleven plus eight use different members.** Two further terms in the margin of Princeton 13 give twenty-one. Their placement is uncertain.
- **Statistical significance** · Direct collation. The same total can occur with different words. It does not establish quantitative design.
- **Previously known?** Local source comparison. Copy relationships and historical priority remain open.

### [Does the written name of Tháʾ match the length of the preceding refrain?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/tha.md)

- **The digital reading gives 533 letters followed by 33.** The same spelling gives 533 and the named letter 500. The letter and counts were visible before the hypothesis.
- **Statistical significance** · Exploratory arithmetic. The paler manuscript spellings and hamza convention matter. Changing the comparison pool changes the apparent rarity.
- **Previously known?** Abjad and letter symbolism established. No priority or deliberate coding claim is made.

### [Does the adjusted value of the next two words agree with another named letter?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/added-words.md)

- **One of 3,470 sites, the motivating example.** The raw value supplied no exact site. More flexible placement finds other values.
- **Statistical significance** · Within-stream upper tail .56073. Within-book label reassignment leaves the motivating example invariant.
- **Previously known?** New comparison on exposed wording. The motivating expression was already known.

### [Do 18-word step-seven readings carry a sustained thought?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/diagonal.md)

- **Zero of twenty diagonals passed the two-reader continuity test.** The source comparisons also fell short. Each of the twelve historical and twelve composed examples passed.
- **Statistical significance** · Masked descriptive result. The criterion is demanding for parallel images. It cannot rule out other kinds of sense.
- **Previously known?** New reading control. Both readers are sessions of the same model.

### [Can a local repair wrongly delete a word when two pieces merely traded places?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/whole-order.md)

- **146 needless deletions in 1,200 neighbor-exchange trials.** 138 removed one of the exchanged pieces. Letting a swap compete reduced needless deletions to 90.
- **Statistical significance** · Paired diagnostic. The lengths reuse 600 records. They do not give 1,200 independent families.
- **Previously known?** New artificial stress test. These edits are entirely experimental.

### [Can readers notice a mixed clause when the vocabulary remains natural?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/matched-language.md)

- **Both readers crossed all 24 engineered joins.** Only 17 of 24 were accepted as connected fragments or clauses. Fully scrambled controls crossed zero of 16.
- **Statistical significance** · Masked controls. These are correlated AI judgments on selected examples.
- **Previously known?** New masked trial. The documentary examples come from two known works.

### [Will letter similarity detect the original word pairing across a split?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/matched-language.md)

- **73 wins and 51 losses for the Báb, 20 and 17 for Bahá’u’lláh.** The fixed alert missed most engineered joins and also flagged intact pairs.
- **Statistical significance** · Adjusted one-sided tails .0589 and .7428. Correction covers the two collections. The first result weakens further after excluding shared text.
- **Previously known?** Transfer from 24 demonstrations. 191 other families were tested.

### [Can indirect evidence recover pairings when all four direct links are masked?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/unseen-joins.md)

- **59 wins to 33 losses and 148 to 69.** Eight and three ties respectively. Half credit gives 63 and 68 percent.
- **Statistical significance** · Adjusted one-sided tails .00878 and 0.0000000866. The 106 cases without any of the four links even before masking gave 55 wins to 40 losses, unadjusted .0753.
- **Previously known?** New calibration. Recognizing ordinary associations does not verify previously unknown statements.

### [Can alternating two changing columns of eight repeated lines produce connected new language?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/two-streams.md)

- **Six leading readings all classified as lists.** There were 244 readings in 73 Báb families and 18 in six Bahá’u’lláh families. Of 60 four-route controls with inserted prose, 50 placed it first.
- **Statistical significance** · No adjusted primary result below .05. Bahá’u’lláh gave .0403 for words and .5186 for paired blocks before fourfold correction. Individual parity tests had too coarse a resolution.
- **Previously known?** New open selection. Masked sessions saw ordinary excerpts, alternatives and earlier prayers. No unprompted new passage was verified.

### [Do plausible rearrangements pass the same fragment threshold as ordinary excerpts?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/two-streams.md)

- **Seven of eight original passages passed, zero of eight fixed swaps and four of eight high-scoring alternatives.** Each alternative was chosen from 22 remaining chunk orders. The numerical threshold did not require identical meanings.
- **Statistical significance** · Small masked calibration. These comparisons measure the effect of selection and case mix. The judgments share one model.
- **Previously known?** New matched controls. Interpretations of some subjects and objects differed.

### [Is the lone missing final alif supplied by another copy?](https://github.com/empyrien/wordofgod/blob/59734e456d86ed00a3b087a8a3aeeea359509b81/research/order-clues/two-streams-words.md)

- **All three inspected BB00427 copies favor the short form.** The long form occurs in the other prayer BB00250. This cell is outside the leading path.
- **Statistical significance** · Collation on a selected variant. 67 of 68 inventory examples have the expected ending. That frequency cannot correct a manuscript.
- **Previously known?** Related agreement tests predate this screen. The Princeton ending remains somewhat uncertain.

## Independent word selections and the next paragraph

A position had to satisfy both rules before its word could be read. None of the 74 readings across a paragraph break sustained the required shared fragment. The result applies to this particular numerical and structural rule.

### [Do running abjad multiples of 19 select branching words unusually often in Bahá’u’lláh’s Writings?](https://github.com/empyrien/wordofgod/blob/5ac20c1548fe29a888205ddca56b1f2f401d835e/research/order-clues/crossing.md)

- **30,633 joint positions against a reference of 30,472.58.** The two rules independently marked the ends of running sums and words after a predecessor with several successors. Each numbered paragraph began a new sum.
- **Statistical significance** · Upper-tail p = .397. 396 of 999 letter permutations equalled or exceeded the excess over the within-paragraph reference. All 64,238 eligible paragraphs were included.
- **Previously known?** New test of a familiar number. The arithmetic operation is a research choice. The same corpus informed earlier work.

### [Do the joint words convey a thought across the immediate next paragraph?](https://github.com/empyrien/wordofgod/blob/5ac20c1548fe29a888205ddca56b1f2f401d835e/research/order-clues/crossing.md)

- **Zero of seven ranked and zero of 45 remaining readings cleared the common-span check.** Read the last four joint positions followed by the next four. Five of seven and ten of twelve genuine openings passed the length check. One of 52 scrambled items passed.
- **Statistical significance** · Masked comparison. Two AI readings per item had to share six consecutive connected words with at least three from each side. Seven alternative-key leaders also failed.
- **Previously known?** Prespecified reading with descriptive extension. The extension covered the remaining pairs, including mixed-language ones. Same-model readers and a previously studied corpus limit the inference.

### [Does counting the high hamza restore agreement or continuation in omitted Persian material?](https://github.com/empyrien/wordofgod/blob/5ac20c1548fe29a888205ddca56b1f2f401d835e/research/order-clues/crossing.md)

- **11,001 overlaps against 10,994.49 expected and no shared six-word span in 22 readings.** The 11,483 recovered paragraphs were tested separately. Three ranked readings and 19 additional cases failed. Five of six ordinary openings passed.
- **Statistical significance** · Upper-tail p = .534. 533 of 999 shuffled alphabets matched or exceeded the excess for the standard values extended by U+0674 counted as one.
- **Previously known?** Coverage follow-up. The original alphabet omitted a common Persian character. Only pairs with both paragraphs in the recovered set were added.

### [How sensitive is the three-word peacock image to spelling and clause order?](https://github.com/empyrien/wordofgod/blob/5ac20c1548fe29a888205ddca56b1f2f401d835e/research/order-clues/crossing.md)

- **One fewer wāw removes both the peacock and sorrow from the numerical selection.** The Princeton page appears to have the shorter spelling. The extracted image did not continue into a shared reading. The same ending slots appeared in 1,008 of 4,796 eligible clause shuffles.
- **Statistical significance** · Descriptive after inspection. Three exact triples in 10,000 shuffles. Both the target and the comparison arose after seeing the words. Their frequency cannot establish intent.
- **Previously known?** Earlier spelling note in this project. The one-letter change is an isolated sensitivity test. The manuscript still needs an unambiguous independent transcription.

## Recurring expressions, two-sided sums and the factor of 17

The reading test left the content open. Later numerical observations were checked separately against additional word pairs, editions and earlier Arabic texts.

### [Can recurring phrases and a two-sided sum modulo 19 independently locate the same words?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **Neither half of the Bahá’u’lláh sample showed excess agreement.** The two halves gave 2,359 and 2,185 joint marks in 5,197 and 4,720 intervals across 1,205 works.
- **Statistical significance** · Upper tails .358 and .796. 999 shuffled letter keys per half. Both needed .05. The target word never contributes to its own sum.
- **Previously known?** New variant of the paragraph test. The sermon that motivated the design was set aside.

### [Does the new position rule recover the peacock passage without paragraph numbers?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **No joint marks in 25 intervals.** BH00181 contains 23 regular four-word bodies and two longer ones between occurrences of الا ان.
- **Statistical significance** · Exploratory comparison. 33 structural marks, 18 numerical marks and zero overlaps, p = .832.
- **Previously known?** Motivating sermon. Its prior spelling problem suggested excluding the target word from the equation.

### [Is there stronger two-sided agreement for the Báb or ‘Abdu’l-Bahá?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **Neither comparator showed an excess.** The Báb had 16,222 overlaps across 396 works. ‘Abdu’l-Bahá had 895 across 447.
- **Statistical significance** · Upper tails .742 and .642. The same test and the same 999 letter assignments were used for each comparison.
- **Previously known?** Parallel applications. These collections cannot provide independent replications for Bahá’u’lláh.

### [Will the selected original words carry a thought across the midpoint of a work?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **No common six-word continuation in 24 sampled sequences.** Two masked AI readings per sequence. The two extraction controls also scored zero. The longest agreed joint fragment occupied the final four words.
- **Statistical significance** · Sensitivity below the planned floor. 11 of 24 ordinary passages passed the break requirement. At least 12 were required. There were 103 eligible works.
- **Previously known?** Open reading protocol. Six AI sessions, three sheets. No subject, interpretation or exact wording supplied.

### [Is an exact balance on either side of a changing word unusual across the full search?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **One of 86,816 positions in Bahá’u’lláh’s two sets.** BH00154 word 1,125 lies between sums of 1,172. Three BB positions and one AB position also balance exactly at other totals.
- **Statistical significance** · Search-wide p = .258. 257 of 999 shuffled keys gave at least one exact balance. Requiring unequal word counts gave .238.
- **Previously known?** Literal equality tracked from the outset. The particular prayer and total were identified afterwards.

### [Do other copies preserve the 1,172 balance around the gift?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **The wording is recognizable but the arithmetic is unstable.** The printed hamza seat gives 1,163 at right. A possible demonstrative variant in INBA 49 gives 1,168 at left.
- **Statistical significance** · Witness comparison. INBA 38, 48, 49 and 92 and the printed compilation were checked. Unclear marks receive no exact credit.
- **Previously known?** Prayer for the first day of the Fast. The printed form and uncertain manuscript reading are separate one-change comparisons.

### [Does the prayer itself repeat the construction around the gift?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain.md)

- **Yes, in a passage about calamity.** Only BH00154 repeats this three-word frame among 33 BH occurrences. The later flanks total 76,880 and 11,654. The first changing noun goes from 89 to 178 and the second from 125 to 253.
- **Statistical significance** · Descriptive after inspection. The doubling depends on keeping the article. No other BH representative has both exact first nouns.
- **Previously known?** Parallel wording in BH00154 paragraphs 12 and 23. The arithmetic was noticed in this project. Historical priority is open.

### [Do other five-word frames with two changing nouns double the first value?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **No forward doubling among seven comparisons.** Two BH pairs, four BB pairs and one AB pair meet the close rule outside the motivating family.
- **Statistical significance** · Very low coverage. All three tails equal 1. The motivating pair was excluded.
- **Previously known?** First application of the close rule. The very small sample limits what this can rule out.

### [Does a fixed neighbor on either side predict doubled values across works?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **Three forward works in Bahá’u’lláh against 3.39 expected.** 9,916 BH comparisons in 1,990 works. The Báb had 25 positive works among 382 and ‘Abdu’l-Bahá had two among 351.
- **Statistical significance** · Upper tails .408, .011 and .158. The Báb comparison gives .066 after adjustment for six author and frame combinations.
- **Previously known?** Three-word extension of the prayer observation. The strongest comparator prompted ordering and vocabulary checks.

### [Does the Báb favor the smaller word before its double?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **The directional difference was inconclusive.** 25 works forward and 18 reversed. Fourteen were forward-only and seven reverse-only.
- **Statistical significance** · One-sided exact tail .0946. 9,999 keys preserving the prefix and magnitude bands gave .142 for the difference and .0378 for forward coverage alone.
- **Previously known?** Follow-up on the Báb comparison. The same lexical pairs were examined in reverse order.

### [Do doubled pairs persist in excess when actual vocabulary and letter values are kept?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **The Báb had 115 distinct doubling pairs against 129.16 expected.** Bahá’u’lláh had three against 9.16 and ‘Abdu’l-Bahá seven against 6.44. No trial had as few as three in the BH set, a lower tail noticed afterwards.
- **Statistical significance** · No support in the planned upper tail. 1,999 within-work relabelings matched length and partner-count bands. Forward coverage for the Báb gave .2435.
- **Previously known?** Vocabulary check after restricted keys gave .0184 for the Báb. The comparison fixes the pairing structure without preserving grammar.

### [What do the three distinct BH doubling pairs have in common?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain.md)

- **Their smaller values are 51, 68 and 136.** They share the factor 17 and two pairs share 136. One ratio runs backwards. A second occurrence of the divine titles counts only once.
- **Statistical significance** · Descriptive after selection. 2,274 of 49,999 restricted keys gave some linked triple with divisor at least 17. This does not account for the choice of pattern.
- **Previously known?** Found during the doubling audit. The first written prefix is lexical in one word. Expanding the madda changes the last value to 273. Priority and intent are open.

### [Does the factor of 17 persist in new pairs when both neighbors move out one word?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **No qualifying pair in 2,744 new comparisons of distinct words.** The one new doubling was 66 and 132. It occurs in both BH00006 and BH00545.
- **Statistical significance** · Upper tail 1, low coverage. 8,186 of 9,999 restricted keys also gave zero qualifying pairs. Two in different works were required.
- **Previously known?** Fixed after the original three pairs were seen. This changes the frame while keeping the same representative texts.

### [Does the factor transfer with immediate neighbors held fixed in additional editions?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **Zero doublings in 543 additional distinct pairs.** 876 Reference Library texts and 244 related inventory records. The Library recovers the known titles at BH00722 positions 357 and 535.
- **Statistical significance** · Upper tail 1, low coverage. 9,591 of 9,999 restricted keys also scored zero. Both prior BH pair sets were excluded.
- **Previously known?** Unchanged frame follow-up. Records can overlap. A second copy of a known pair cannot count as a new pair.

### [Can a doubled pair divisible by 17 occur in earlier Arabic devotional works?](https://github.com/empyrien/wordofgod/blob/444fb0459b7c89b0b669975084666a64fb2e6011/research/order-clues/refrain-evidence.md)

- **One pair of transmitters in two books.** The ten OpenITI works yielded 38,772 distinct pairs and 62 doublings. Al-A‘mash and al-Mas‘údí give 442 and 221 in IT08 and IT09.
- **Statistical significance** · Descriptive comparison only. The same two names count once. The books differ in length and genre.
- **Previously known?** Previously published Arabic texts, new comparison here. This illustrates the single-pair criterion. It does not reproduce the linked triple.

## Do equal-value divine attributes link the next words of different Tablets?

The title links are visible textual parallels. A next-word benchmark, a blinded search for unfamiliar language and a follow-up on the apparent reversal have separate outcomes.

### [Do different BH records put equal-value titles in the same expression?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge.md)

- **19 distinct pairs in 4,487 possible substitutions.** 16,202 candidate title runs in 7,123 records yielded 5,895 cross-record matches. The two familiar titles worth 172 account for 5,684.
- **Statistical significance** · Descriptive count. Eight pairs rearrange the same letter values. Nineteen was not a target. The 191-form list is a proxy for divine titles.
- **Previously known?** Earlier project work on the rhyme at 172. The new count uses one representative per text family. A change of inventory ID does not establish independent composition.

### [Is equality in matched title positions more frequent than expected under both controls?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **Only the reassigned-title test passed.** 19 against 15.22 expected from shuffled letter values and 12.79 from titles reassigned by length and frequency.
- **Statistical significance** · Upper tails .134 and .020. 9,999 trials per null. Omitting the known pair gave .2033 and .045. Six pairs occurred within both halves. Both controls were required.
- **Previously known?** New conditional comparisons. The alphabet control preserves equalities forced by rearranging letters.

### [Can preceding structure resolve ties among equal-value title locations?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **103 additional unique destinations after using the preceding words.** With a word available on both sides, 122 of 522 source slots initially had one destination. Longest matching context raised this to 225.
- **Statistical significance** · Uniqueness conditional on the rule. Without the availability requirement 250 of 602 were unique. Requiring sixteen further words gave 211 of 501.
- **Previously known?** Capacity screening preceded the scores. A unique location need not supply the right word.

### [Does the equal-value link recover the next visible word better than ordinary alternatives?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **10 of 221, against 16 and 23.** The comparators used preceding context with a different value and the modal continuation with a different title. First calls per work scored 8, 14 and 21 of 205.
- **Statistical significance** · Paired upper tails .962 and .999 on first calls. The known-pair exclusion gave 4, 9 and 16 of 120. The 225 calls reused 60 destinations.
- **Previously known?** Separate known-text benchmark. An unknown message was assessed independently of agreement with the source.

### [How long do the ten correct visible continuations last?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **One familiar formula reaches four words.** Seven stop after one word. Two are reciprocal instances of the same two-word agreement. BH03636 and BH00679 share لا اله الا هو, then change titles.
- **Statistical significance** · Selected case audit. Five distinct destinations account for all ten. The first words were limited to ان and لا.
- **Previously known?** Observed after scoring. A shared expression already in both works cannot establish new text.

### [Can the next title run sustain a walk across eight different destinations?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **All 225 starts stopped after one word.** The next run was unavailable in 83 cases. The remaining 142 had no unique outgoing step.
- **Statistical significance** · Insufficient path length. No eight-word route. No tie was broken by inspecting the output.
- **Previously known?** Initial cross-Tablet walk. The stopping condition concerns this exact traversal only.

### [Does skipping to the next usable title run support a longer walk?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **One two-word walk and 224 single words.** BH04327 to BH00130 to BH00125 gave من ان.
- **Statistical significance** · Below eight-word minimum. No return to an earlier work was allowed.
- **Previously known?** Alternative specified before reading. No passage long enough for masked judgment.

### [Can alternating offsets after the two title strings give an intelligible fragment?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge.md)

- **One span of seven words with uncertain meaning, tied in length by a scrambled control.** The common span screen gave 1 of 24 linked, 1 of 24 reordered, 0 of 24 different-value and 22 of 24 ordinary.
- **Statistical significance** · Paired span tails .75 and .50. Eight masked AI sessions. The two readings of linked item 20 differed over what was asserted.
- **Previously known?** An additional order imposed for the trial. The 24 triples use 72 distinct records. Shared model limitations remain.

### [Does the ambiguous Persian reading continue through the next eight positions?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **Only positions 8 and 9 were shared at the break.** The fragment from BH03219 and BH00042 reduced to وكل مقصود. The first readers had differed on the initial seven words.
- **Statistical significance** · Follow-up after inspection. Zero of six in each extracted group covered 5–12. Six of six intact controls passed. Two fresh masked AI sessions.
- **Previously known?** Selected continuation and reordered control. No spelling was substituted to rescue the sequence.

### [Do the equalities survive counting written double consonants and checking other editions?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **Four of 19 pairs retained equality somewhere with marked consonants counted twice.** The pinned Additional Tablets reproduced three pairs in matching frames. An example at 142 led to two different continuations. The Persian candidate at 91 breaks under marked doubling.
- **Statistical significance** · Witness and convention sensitivity. All 5,895 original location pairs were checked for marked shadda. A transcription can omit the mark.
- **Previously known?** Known sensitivity of the 172 pair. The second edition can reproduce the spelling of a pair without establishing an independent composition.

### [Does the long expression with three possible titles at 172 force that value?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **Only six of 27 endings have that total.** The five shared words take fourteen different final titles. The three at 172 become 172, 202 and 222 when marked consonants are doubled.
- **Statistical significance** · One triple among 585 eligible frames. Descriptive upper tails .3207 for any triple and .0791 for the longest frame under 9,999 restricted keys.
- **Previously known?** The long case was noticed after inspection. Two official readings and INBA 41 p. 196 support the wording.

### [Can successive exact matches in a fixed pair of Tablets order eight words?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **Maximum two usable steps.** 5,491 pairs. None had two different substitutions under the full frame. All ten two-step cases used the familiar 172 pair.
- **Statistical significance** · No route reached eight. 396 work pairs had multiple matches before availability and order constraints.
- **Previously known?** Follow-up on the short walks. Work pairs can contain several instances of one recurring expression.

### [Does retaining just the pronoun, run length and title position permit an eight-step route?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **The longest path still had two steps.** 32,110 work pairs. Thirty-nine had two different substitutions and 18 allowed them in increasing order with successors.
- **Statistical significance** · No route reached eight. The 33,434 edges gave 32 pairs with maximum length two, two of those with ties.
- **Previously known?** Weaker alignment rule. No route was selected on the basis of language.

### [Do two Tablets reverse the same two equal-value names when the address switches?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge.md)

- **BH00102 and BH01124 exchange العلّام and المنّان.** The He and Thou expressions exchange endings in the inventory at paragraphs 6 and 12 against 5 and 12.
- **Statistical significance** · Selected observation. The two records have no seven-word overlap under the study tokenizer. The British Library copies remain unverified.
- **Previously known?** The 172 equality and some rhyme cues were known. No claim of priority or intention.

### [Can the first title predict the other title after a change between He and Thou?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **Zero switches predicted correctly in three forward cases and one in five reverse cases.** After omitting all 41 maximum-path records the results were 0 of 3 and 1 of 4. Every actual ending counted.
- **Statistical significance** · Below the ten-work threshold. One-sided tails after the larger exclusion were 1 and .5 before six-test correction.
- **Previously known?** Follow-up on a selected reversal. The full title runs had already been indexed.

### [Do the emphatic pronouns supply other title switches?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **No eligible work in either direction.** The specified لهو and لانت expressions with the same two intervening titles had no eligible source and target.
- **Statistical significance** · Zero coverage. Both exclusion sets were checked.
- **Previously known?** Companion to the plain pronoun test. Neither direction supplied the required ten works.

### [Will a different sequence of intervening titles allow the same reversal to predict an ending?](https://github.com/empyrien/wordofgod/blob/b1a44bd6dfcec94a6afd70ee4ce3aadb435f8e95/research/order-clues/bridge-evidence.md)

- **One of seven and zero of five.** Removing all maximum-path works gave 1 of 4 and 0 of 4. A target outside the list remained a miss.
- **Statistical significance** · Insufficient independent coverage. After the larger exclusion, tails were .5 and 1 before adjustment.
- **Previously known?** Additional fixed comparison. The rule accepted only the earliest eligible source and target per direction in a work.

## Can one Tablet specify the distances to read in another?

Seven frozen numerical readings, a masked continuation and a retrospective 361-word return. The precise count depends on word division.

### [Do cross-Tablet jumps using the residue after cancelling common letter values recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **102 eight-word attempts, 13 distinct paths.** Of 250 original addresses, 97 reached sixteen words. Against another title value there were 8 wins and 5 losses, one-sided tail 0.2905.
- **Statistical significance** · No planned comparison reached .05/29. Shift tails for total and peak were 0.338 and 0.3096 across 11 records.
- **Previously known?** Seven distances fixed after the earlier cross-Tablet study. The same source determines every step from the end of the matched run. Paths share texts and may overlap.

### [Do cross-Tablet jumps using the last digit of successive source word values, with ten for zero recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **188 eight-word attempts, 187 distinct paths.** Of 250 original addresses, 166 reached sixteen words. Against another title value there were 20 wins and 28 losses, one-sided tail 0.9033.
- **Statistical significance** · No planned comparison reached .05/29. Shift tails for total and peak were 0.7058 and 0.7986 across 50 records. Instruction order tails were 0.687 and 0.874.
- **Previously known?** Seven distances fixed after the earlier cross-Tablet study. The same source determines every step from the end of the matched run. Paths share texts and may overlap.

### [Do cross-Tablet jumps using positive remainders from 1 to 19 of successive source values recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **171 eight-word attempts, 171 distinct paths.** Of 250 original addresses, 156 reached sixteen words. Against another title value there were 19 wins and 24 losses, one-sided tail 0.8198.
- **Statistical significance** · No planned comparison reached .05/29. Shift tails for total and peak were 0.39 and 0.5339 across 46 records. Instruction order tails were 0.158 and 0.38.
- **Previously known?** Seven distances fixed after the earlier cross-Tablet study. The same source determines every step from the end of the matched run. Paths share texts and may overlap.

### [Do cross-Tablet jumps using the written lengths of successive source words recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **198 eight-word attempts, 198 distinct paths.** Of 250 original addresses, 168 reached sixteen words. Against another title value there were 18 wins and 31 losses, one-sided tail 0.9778.
- **Statistical significance** · No planned comparison reached .05/29. Shift tails for total and peak were 0.9105 and 0.7339 across 50 records. Instruction order tails were 0.907 and 0.605.
- **Previously known?** Seven distances fixed after the earlier cross-Tablet study. The same source determines every step from the end of the matched run. Paths share texts and may overlap.

### [Do cross-Tablet jumps using the full values of successive source words recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **26 eight-word attempts, 26 distinct paths.** Of 250 original addresses, 0 reached sixteen words. Against another title value there were 5 wins and 6 losses, one-sided tail 0.7256.
- **Statistical significance** · No planned comparison reached .05/29. Shift tails for total and peak were 0.7602 and 0.5142 across 11 records. Instruction order tails were 0.772 and 0.285.
- **Previously known?** Seven distances fixed after the earlier cross-Tablet study. The same source determines every step from the end of the matched run. Paths share texts and may overlap.

### [Do cross-Tablet jumps using the full shared title value repeated recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **67 eight-word attempts, 8 distinct paths.** Of 250 original addresses, 5 reached sixteen words. Against another title value there were 2 wins and 6 losses, one-sided tail 0.9648.
- **Statistical significance** · No planned comparison reached .05/29. Shift tails for total and peak were 0.452 and 0.7549 across 8 records.
- **Previously known?** Seven distances fixed after the earlier cross-Tablet study. The same source determines every step from the end of the matched run. Paths share texts and may overlap.

### [Do cross-Tablet jumps using the difference of 20 from the two doubled forms at 172 recover connected language?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **83 eight-word attempts, 16 distinct paths.** Of 250 original addresses, 78 reached sixteen words. Against another title value there were 8 wins and 6 losses, one-sided tail 0.3953.
- **Statistical significance** · No planned comparison reached .05/29. Shift tails for total and peak were 0.71 and 0.8726 across 14 records.
- **Previously known?** Seven distances fixed after the earlier cross-Tablet study. The same source determines every step from the end of the matched run. Paths share texts and may overlap.

### [Do masked readers agree on connected six-word spans across seven distance rules?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **0 of 28 selected extractions.** Spans reached six for 1 reordered case, 0 other-title controls and 20 intact excerpts.
- **Statistical significance** · Descriptive, half selected for score. Two readings per masked item, 112 items. Both five-word linked overlaps came from hash selection.
- **Previously known?** First blocks selected before review. Separate AI sessions shared a model. Span length alone cannot settle meaning.

### [Can even one sustained 16-word path beat an equally wide search?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **516 distinct complete paths in 48 records.** 504 had room for 19 more positions. Compare the best minimum score across three overlapping windows.
- **Statistical significance** · Exploratory upper tail .5796. 5,795 of 9,999 searches matched or beat the maximum, sharing shifts within each destination.
- **Previously known?** Added before continuation scoring. This search used continuation scores to select extra readings.

### [Do the new readings continue across words 5 to 12?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **0 of 11 full readings, 8 of 11 intact controls.** No reordered control passed. Two abbreviated five-word leads also stopped short, and both abbreviated intact controls passed.
- **Statistical significance** · Descriptive masked follow-up. One Arabic span extended through word 9. A Persian span reaching 9 inherited five consecutive words.
- **Previously known?** Follow-up to the seven distance rules. Six fresh AI sessions read three sheets. Four additional complete examples were chosen on all 16 words.

### [Can a full-value source jump land on its own word?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse.md)

- **The eighth jump lands on كلشيء after 361 words.** BH00130 ¶38 supplies a cumulative 1,326 after BH00125 ¶17, landing in ¶33. Both contexts share four words.
- **Statistical significance** · Observed after unmasking. Only one of 602 possible source slots had the joined word in its first 16 instructions. The next jump leaves the phrase.
- **Previously known?** A new observation within a fixed extraction. The original wording is visible in INBA 34 p. 80 and INBA 28 pp. 453 and 460. The count uses a digital transcription.

### [Are returns inside shared four-word phrases unusually common?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **Three hits in 13,513 comparable steps.** Upper tails for at least one were .42625 for shifts and .4471 for instruction shuffles. For three they were .028875 and .0287.
- **Statistical significance** · Retrospective and sensitive to first steps. Removing first instructions gives .12925 and .1192. Two hits share a destination.
- **Previously known?** Prompted by the 361 observation. The feature, count and follow-ups were selected after examining outputs. No confirmatory inference.

### [Does the exact 361 return specify order or survive word division?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **Endpoint survives splitting the expression. Single jump and ordering do not..** Leaving standalone waw separate lands 119 words early. Splitting كل شيء into 50 and 311 still reaches the first part after both steps.
- **Statistical significance** · Conditional arithmetic. 30,240 of 39,916,800 orders place that jump on that word. All 5,040 orders of the first seven preserve the endpoint.
- **Previously known?** Spacing in the Ocean of Lights text prompted a witness comparison. This is conditional on a selected target and known instructions. No complete independent recount of manuscript spacing.

### [Is there another full-value كلشيء return among tied leaders?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **No further eligible source.** 4,745 paths and 9,121 steps excluding both motivating records. A common لا formula returned once.
- **Statistical significance** · No test of this word. The subset disjoint from the original study gave 4,446 steps and the same formula.
- **Previously known?** Transfer after the initial observation. No other source had the required word in its first 16 instructions.

### [Does the return transfer using only the last title as the address?](https://github.com/empyrien/wordofgod/blob/a919ee762e165ac9bb3efc03791f6759e2cb87bc/research/order-clues/traverse-evidence.md)

- **Four paths fit, none had the word available later.** 25 source occurrences in 23 other records yielded 36 unequal-spelling equal-value links.
- **Statistical significance** · Very limited coverage. Identical titles yielded 0 in 1,296 paths. Different values yielded 6 in 30,861 without the same four-word phrase.
- **Previously known?** Wider exploratory link. A relaxed rule cannot establish or disprove replication under the original rule.

## Do the Báb’s four decimal places give a rule for moving between word values?

The numeric table, its modern geometric representation and the consecutive and relaxed readings are scored separately.

### [Can four independent choices reproduce the ordered numerals in all nine rows?](https://github.com/empyrien/wordofgod/blob/1b62012b787cfffe26ab7d8d4d9e5e970f2a05c2/research/fourteen/cube.md)

- **75 of 75 terms in Ocean of Lights.** Counting nonempty subsets of 1, 10, 100 and 1,000 and scaling each row up to 2,041 gives the displayed order.
- **Statistical significance** · Descriptive mathematical or textual comparison. Three printed totals differ. The inventory has six exact rows, a repeated 1,001 and absent 220 and 505.
- **Previously known?** Earlier project work on digit totals and the fourteen stages. The binary counter is a modern reconstruction of known decimal terms.

### [What pairs survive removing 0 and 1 from the four-place cube?](https://github.com/empyrien/wordofgod/blob/1b62012b787cfffe26ab7d8d4d9e5e970f2a05c2/research/fourteen/cube.md)

- **Only the units flip pairs every remaining vertex.** That switch gives seven pairs. The other three individual switches give six each.
- **Statistical significance** · Descriptive mathematical or textual comparison. Of 384 symmetries, 12 preserve the fourteen and none maps the first seven onto the second seven. The two sets have seven and nine internal edges.
- **Previously known?** Consecutive pairs were used as addresses in an earlier study.. Algebraic consequences of this representation, without an inference of intent.

### [Can four successive digits-table entries occur as four adjacent word values?](https://github.com/empyrien/wordofgod/blob/1b62012b787cfffe26ab7d8d4d9e5e970f2a05c2/research/fourteen/cube.md)

- **No match in 5,679,204 four-word windows.** Two BB triples and three BH triples. No fourth consecutive term with the displayed order or any of the 23 other axis orders.
- **Statistical significance** · Exploratory, no significance claim. 642 BB and 11,657 BH records after the family exclusions. Positive synthetic tests recovered all imposed sequences.
- **Previously known?** A new test using the known nine-row order. Each word had to be present within the paragraph with no gaps. The comparisons also failed, limiting sensitivity.

### [Does فاذكر regularly join a word to the same spelling with final yāʾ?](https://github.com/empyrien/wordofgod/blob/1b62012b787cfffe26ab7d8d4d9e5e970f2a05c2/research/fourteen/cube.md)

- **One case among 56 eligible imperatives.** BH02691 ¶6 gives 1000, 1001 and 1010. The added yāʾ contributes ten directly.
- **Statistical significance** · Exploratory, no significance claim. Only that example among 129 valued suffix triples has a middle value one higher than the first.
- **Previously known?** Question selected after seeing the phrase. ALIB folder 18, PDF 211 supports the words. The suffix explains one numerical relation.

### [Does allowing the fourth term later in the paragraph extend a triple?](https://github.com/empyrien/wordofgod/blob/1b62012b787cfffe26ab7d8d4d9e5e970f2a05c2/research/fourteen/cube.md)

- **Two later completions in five cases.** BB00166 reaches 110 at word 55. BH02691 reaches 1,011 at word 19, with 11 intervening words.
- **Statistical significance** · Exploratory, no significance claim. Four alternative switch orders also give later BH completions. Only BH02691 covers this particular square among 104,311 paragraphs.
- **Previously known?** The gap and square were selected after the BH passage was seen.. Joining waw removes the fourth corner and counting shadda changes two values. The consecutive test remains negative.

## What changes when a reader remembers which letters have appeared?

The evidence for a counting rule is recorded separately from the proposal to select words with it.

### [Does moving through decimal places recover the named letters in a second explanation?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md)

- **One known explanation and no further matching paragraph.** Only BH00020 paragraph 46 gave the three ordered cues in the 11,414 representative records. Its four letters fit the successive values.
- **Statistical significance** · Descriptive mathematical or textual comparison. The search included the specified variant prefixes. The known commentary on the eleven lines also agrees with the base sum of 662.
- **Previously known?** The four letters and the eleven lines were known before the search.. This checks a reading of explicit symbols. Other wording may escape the search.

### [What happens if only first appearances count in the seven openings and the quoted pair?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md)

- **The same five letters give 361 in both.** The seven groups in BB00045 paragraph 34 give 1,267 with all repeats, 734 without repeated groups and 361 without repeated letters. The two headings in the tradition cited in BH00020 give 432 or 361.
- **Statistical significance** · Descriptive mathematical or textual comparison. Three of 91 different pairs yield 361, all from one of 75 unions. The same cumulative value holds from sura 10 through 15.
- **Previously known?** The chronological calculation and the instruction for the whole set were known. This use of the instruction is retrospective.. The two calculations are dependent. No instruction to apply the operation here or claim of priority has been established.

### [Do the paired openings receive an explicit explanation as all things?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md)

- **Two nearby mentions in separate records and no explicit equation.** BB00045 paragraph 26 discusses enumeration and BH00151 paragraph 33 uses two conventional expressions after a quotation from Shaykh Aḥmad. The other two BH windows and the seven-group window lack the expression.
- **Statistical significance** · Exploratory, no significance claim. The formulas in the BH response occur in 24 and 911 paragraphs. The PI spelling with an extra yāʾ in BB gives 371 if taken literally.
- **Previously known?** The BH00151 answer was already seen. The two passages in INBA 98 were checked visually.. Nearby language can motivate a question. A source linking the specific operation to this tradition is still needed.

### [How often do the fourteen distinct letters worth 693 cover every digit group?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md)

- **122 of 269 possible sets.** All nine rows are represented in the fourteen disconnected letters. This also holds for many other subsets with the same total.
- **Statistical significance** · Descriptive mathematical or textual comparison. Exact enumeration over all 28 Eastern abjad letters found 24 sets covering seven rows and 123 covering eight.
- **Previously known?** Coverage noticed before enumeration.. The original letters are supplied by the source. The total alone cannot single them out.

### [Does waiting for every letter in a digit group before emitting a word improve the resulting language?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md)

- **No advantage meeting the fixed threshold in either split.** Out of 11,414 records, 6,649 finished a cycle and 3,130 finished two. On 1,455 paired works the first-cycle totals ranked 103 and 123 out of 200 against alternative partitions.
- **Statistical significance** · Exploratory, no significance claim. Two sets of 199 alternative programs each. First-cycle totals ranked 38 and 76 against orders. No sum or peak reached the required top five. Memory beat the any-letter rule in 635 works.
- **Previously known?** The reading was fixed before extraction. Individual operations come from earlier studies.. These specific digit groups, word selection and reset are proposed operations. Retest if a source prescribes a different transition or boundary.

### [Did a continuous reading survive the nine-stage restart?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md)

- **One initial agreement and no continuation.** Two masked model readings shared at least six words in one of twelve outputs, zero for each alternative and eleven intact controls. Four of the eight words in the Persian fragment were consecutive at source.
- **Statistical significance** · Exploratory, no significance claim. The separate bridge readings marked positions 1 to 3 and 6 to 9, with no overlap. Five additional cases masked the one eligible continuation.
- **Previously known?** Four cases were selected by hash and eight by score. No target words or subject were specified.. Related AI models supplied the readings. The text of BH01037 was checked against printed item 506.

### [Are the steps of five at the start of BH01037 exceptional?](https://github.com/empyrien/wordofgod/blob/b0277254ee3971366d3ad9aca6f671964167b679/research/machine/README.md)

- **One instance and comparable alternative programs.** Positions 15, 20, 25 and 30 form an initial progression. Splitting the printed Persian prefix changes the last two indices by one without changing the selected words.
- **Statistical significance** · Exploratory, no significance claim. At least one case in 70 of 199 row orders and 44 of 199 regroupings. The proposed rule gave thirteen initial equal-step runs allowing other steps, and 45 allowing any four consecutive outputs of cycle one.
- **Previously known?** The spacing was noticed after reading the candidate.. No evidence for a separate count by fives. The numerical spacing is sensitive to word division.

## Which instructions change how all things are counted?

Local counting instructions, a correction to the earlier report, and two tests of transfer. Transcription conventions are distinguished from authorial instructions.

### [What does the quoted commentator omit to obtain 103?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md)

- **Distinct opening groups give 103 short name letters. Distinct letters give 37..** The tradition in BB00045 paragraph 21 explicitly excludes repetition. The next four letters do not distinguish the units.
- **Statistical significance** · Descriptive mathematical or textual comparison. Across 29 groups the full short count is 213. Keeping fourteen opening types once gives 103 or 114 depending on spelling.
- **Previously known?** The 103 is already reported by the compiler of Biḥār as quoted by the Báb.. The Báb contests the explanation. The calculation does not settle how to read the two openings.

### [Does a middle count uniquely select the five opening letters worth 361?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md)

- **Five of seven qualifying sets from the fourteen also yield 19.** The conventional spelling of all things gives 361, 10 and 1. The opening set gives 361, 19 and 1.
- **Statistical significance** · Descriptive mathematical or textual comparison. Of the 39 five-letter sets worth 361 from the full alphabet, 25 give a middle value of 19. The final 1 is forced.
- **Previously known?** The three methods come from BB00075 and previous work on the commentary on unity.. The numerical relation is descriptive. There is no explicit instruction to apply this method to the pair.

### [Does the same five-letter set surface in whole words in the BH texts?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md)

- **Two exact sets in geographical expressions.** Both instances spell المصر. Neither supplies a numerical instruction.
- **Statistical significance** · Descriptive mathematical or textual comparison. 843 five-letter sequences worth 361 across 697 representatives. Of these 745 give the middle value 19.
- **Previously known?** The proposed set had already been identified in the study of openings.. The distributions depend on word frequencies and boundaries.

### [Does the Báb specify when seven letters of affirmation count as eight?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md)

- **Two lists of eight with a doubling explanation.** The instruction follows the eightfold invocation in BB00078. BB00304 has a list of eight attributes. The Persian Bayán gives seven in the ordinary count.
- **Statistical significance** · Descriptive mathematical or textual comparison. Eight beginnings across witnesses. The printed edition and PI retain all eight full pairs. One online text lacks a second predicate.
- **Previously known?** The numerical explanation is in the Báb’s texts.. These are calibration passages. A locally specified lām is counted twice.

### [Does a numerical gloss on the letters of affirmation test the same change in BH?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md)

- **Four mentions, none with a local count.** Ten paragraphs have one complete paired predicate. None gave a longer run under the fixed syntax.
- **Statistical significance** · Exploratory, no significance claim. No eligible contrast within one paragraph on either side of the four mentions.
- **Previously known?** The cue and format were derived from the Báb’s examples.. This leaves other expressions and unrepresented sources open.

### [Does the distinction between numerical unity and the One without number recur in BH?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md)

- **Both no-number hits occur in one commentary, with nineteen units explicitly named nearby.** BH00132 paragraphs 12, 13 and 27 distinguish the Point and the count. Two other Library documents give a unit of nineteen.
- **Statistical significance** · Descriptive mathematical or textual comparison. Two paragraphs in 75,727 under the stated patterns. Zero further qualifying local unit equations near 2,978 outside occurrences in the supplement.
- **Previously known?** The calendar arithmetic and commentary are known. The first study of the eleven lines had already examined this work.. One commentary, with additional usages of the unit. The calculation of the number of units is an interpretation of the text.

### [Does the frame in X except Y signal a change from middle to large?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md)

- **No matches across 196 different BH pairs.** The only match in 323 BB pairs was the model example. Keeping articles gives zero in both samples.
- **Statistical significance** · Exploratory, no significance claim. 9,999 right-side permutations within length. One-sided ranks .3671 in BB and 1 in BH against .025.
- **Previously known?** BB00016 paragraph 15 supplied the example. The operation was inferred.. The result applies to this four-token frame and treatment of the article.

### [Does return before all things signal a subsequent One within nineteen words?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md)

- **No informative matched works in BH.** There were zero hits out of fourteen marked windows and nineteen out of 1,121 unmarked windows. BH00132 paragraph 13 lacks space before the anchor.
- **Statistical significance** · Exploratory, no significance claim. Eight paired records all tied. The BB sign test had one win and one loss in twelve records, p = .75.
- **Previously known?** The proposed cue was inspired by BB00003 paragraph 2594.. The prespecified test lacks power. A direct statement in a short context is recorded separately.

### [Should every marked shadda add a second letter to a numerical name?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md)

- **Four local constraints in BH00132 agree with written letters once.** The extra consonant changes 361 to 391, 11 to 16, 662 to 664 and 108 to 208.
- **Statistical significance** · Descriptive mathematical or textual comparison. The six-expression follow-up returned seventeen candidates outside BH00132. Sixteen involved bracketed readings and one was a dispatch.
- **Previously known?** The commentary was previously examined. The raw marks were inspected before this supplementary comparison.. These examples test the scope of a rule. Marks in transcriptions can differ from manuscript evidence.

### [How well do five counts recover numbers from bracketed readings?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md)

- **Ordinary sums agree in 786 of 865 marked expressions, expanding the shadda in zero.** Only eight distinct marked spelling and target combinations remain. Counting each different letter once matched zero of 1,274 examples with written repeats.
- **Statistical significance** · Descriptive mathematical or textual comparison. Written count matched five of eight marked combinations. Without forms containing Allah or Muhammad, just two marked examples remain.
- **Previously known?** The earlier masked gloss project studied this material. Readings may be editorial.. A test of notation, with no assumption that repeated forms are independent or authorial.

### [Do names followed by numerals outside brackets distinguish doubling from ordinary counting?](https://github.com/empyrien/wordofgod/blob/6f3a564863952a18deecd2cf95714c30adc8243e/research/machine/switches.md)

- **All four marked examples agree with the written count. Three names are distinct..** Printed وهّاب appears beside 14. Doubling the marked consonant gives 19. The printed حب lacks the mark found in PI.
- **Statistical significance** · Descriptive mathematical or textual comparison. 7 of 15 literal sums matched overall. Four ordinary quantity words and four titles missed. On the marked subset the ordinary, middle and distinct-letter results tie.
- **Previously known?** The supplementary search followed the dispatch with بهّاج and the parallel with هو.. These records include secretarial language. Some figures appear above the line. They are not independent evidence of authorship.

## The fifth figure and the limits of a numerical phrase

The two word predictions are distinguished from the later comparison with inheritance and the unresolved reference to nineteen names.

### [Where do counts of coordinated letter names end in the Báb’s eleven lines?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md)

- **Ten values recovered with two marker variants.** Six spellings recur exactly and a seventh is rearranged. Three other forms preserve the sum.
- **Statistical significance** · Descriptive comparison on previously studied material. The strict PI detector saw eight of ten. Reading only one symbol matched nine of ten on the expanded set. The remaining line gives 32 directly.
- **Previously known?** The bases and table were already known.. This is a calibration of what to count. It leaves the wording underdetermined.

### [Does the total of a letter expression equal the immediately neighboring word?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md)

- **No matches in 23 BH candidates.** In the Báb’s records one coordinated pair with a preceding match reads wāw and sīn for Allah.
- **Statistical significance** · Descriptive comparison on previously studied material. 129 BB candidates. Two matches on each side. Two spurious BH matches when counting the spelling of a short letter name.
- **Previously known?** BB00035 paragraph 35 supplied the example.. Exact adjacency only.

### [Can a nearby decimal or spelled quantity independently check a number phrase?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md)

- **Five raw matches across 24 directional comparisons outside fifteen earlier BH paragraphs.** The nine over hāʾ and dāl appears to be an annotation. The same work supplies two of the matches for eleven.
- **Statistical significance** · Descriptive comparison on previously studied material. Decimals before and after gave zero and one in five each. Spelled quantities gave three in nine and one in five.
- **Previously known?** Earlier screen and sources overlap.. Dates and partial expressions also enter the windows. They are not independent equations.

### [Does stopping a chain at the first nonletter preserve the initial share scale?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md)

- **All seven values in the Arabic Bayán and the Aqdas.** Stopping at the first letter gives three. The two Persian explanations of eight sixties refer to the same allocation.
- **Statistical significance** · Descriptive comparison on previously studied material. Ten coordinated BH pairs in five records. Eight are from one example and its explanations.
- **Previously known?** The seven allocations are known. This changes the parsing comparison.. The delivery of nine and the commentary on eleven give other contexts with attribution limitations.

### [Do an intervening adjective or possessive ending resolve additional letter counts?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md)

- **Three changes, two in a single commentary.** The revision skips a descriptive adjective in BH01452 and treats اسمنا as a marker twice in BH00132.
- **Statistical significance** · Descriptive comparison on previously studied material. One five and two elevens. No changed BB result.
- **Previously known?** The adjective miss and one possessive phrase motivated the revision.. No fresh independent example settles general usage.

### [Does a request to include alif and lām remain active only on the named operand?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md)

- **Two affected repetitions of one terminal name in the same work.** The rule reads 2041 in BH00132. An indiscriminate change would turn eleven into 42 elsewhere.
- **Statistical significance** · Descriptive comparison on previously studied material. Ten BB and two BH candidate mentions. The nearest noun rule also captured non-nouns.
- **Previously known?** The shortfall of eleven was already known.. The proposed duration of one additional paragraph remains unverified.

### [Can a second witness or a complete list verify seven further single-letter quantities?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/scope.md)

- **No separate total established for the seven.** Letter wording survives in several witnesses. No independent closed list with a secure endpoint was identified.
- **Statistical significance** · Descriptive comparison on previously studied material. Five proposed fives and two proposed sixes.
- **Previously known?** Short PI contexts were seen before checking the alternate sources.. Some manuscripts were unavailable. A matching letter alone was insufficient.

### [Do the names at the ends of the outer and inner groups identify the same figure?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/fifth.md)

- **Both numbers and both actual words select figure five.** The first line is علم at 140. The last is مقت at 540. The Book of Names gives the same order.
- **Statistical significance** · Descriptive comparison on previously studied material. One simultaneous match across sixteen choices of article and group direction. Dividing by 28 and 108 gives five twice.
- **Previously known?** The table and passage had been seen. The comparison with the named endpoints was recorded before focused collation.. Retrospective cross-reference. No claim of priority.

### [Which figure contains the original seven inheritance numbers in order?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/fifth.md)

- **Only figure five, lines eleven down to five.** The Báb mentions inheritance before giving the endpoints. Multiplying the last seven bases by five gives the seven sixties-based amounts.
- **Statistical significance** · Descriptive comparison on previously studied material. One exact span among 190 directed spans in the complete transcription. Six of seven using the words at those positions. Zero complete runs by word sums.
- **Previously known?** The individual scale and the table were known. Their alignment was noticed after the endpoint comparison.. The seven numbers follow one progression. They are dependent.

### [Are there nineteen names strictly inside the located eleven-line figure?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/fifth.md)

- **Nine internal cells.** The passage about the two named endpoints also mentions nineteen names. The straightforward within-figure interpretation fails.
- **Statistical significance** · Descriptive comparison on previously studied material. Eleven positions minus two endpoints gives nine.
- **Previously known?** The phrase appears in BB00005 paragraph 1151.. Other arrangements remain unresolved.

### [Do the two bare endpoints recur together literally in the same BH paragraph?](https://github.com/empyrien/wordofgod/blob/11499c6fb066b0964fd5358daad984bed77e1bc3/research/machine/fifth.md)

- **No eligible ordered pair in BH.** The corresponding inheritance amounts occur without this pair of words.
- **Statistical significance** · Descriptive comparison on previously studied material. Six ordered pairs in five BB paragraphs including incidental occurrences. Zero in BH.
- **Previously known?** The Báb supplied the two words.. Requires whole words with optional definite articles, in order, inside one paragraph.

## Following the Báb’s names through nineteen figures

A documented direction of reading, a separate exploratory count of nineteen occurrences and the evidence needed to tell them apart.

### [Can one position be followed through all nineteen figures?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md)

- **Eleven series of nineteen distinct labels each.** The Báb gives eleven Váḥids of names and nineteen figures. In BH00132 Bahá’u’lláh gives the first three names in line 11 and names the final term with the article.
- **Statistical significance** · Descriptive comparison on previously studied material. 209 positions. The two named endpoints in figure 5 occur on different lines.
- **Previously known?** The commentary and grid had been studied. Reorganized here in full by line.. The table supplies the other names. The terminal expression includes an additional هو. No unique identification of the nineteen in ¶1151.

### [Does the Báb associate the fifth stage with inheritance elsewhere in the same work?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md)

- **The enumeration pauses at five to mention inheritance.** BB00005 ¶1459 mentions the division of inheritances after the fifth by the fifth. Paragraph 1461 takes up the sixth and continues to nineteen.
- **Statistical significance** · Descriptive comparison on previously studied material. One direct textual connection in addition to the earlier seven amounts.
- **Previously known?** Earlier comparison of the endpoint locations and shares.. This corroborates the context. It gives no selection of nineteen names.

### [Do the two names delimit nineteen places in ordinary traversals of the transcribed grid?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md)

- **The names enclose nine or 189 entries.** Both exact words occur only in figure 5. No one-per-figure selection can include both. The extra 540 at 15.5 has a different spelling.
- **Statistical significance** · Descriptive comparison on previously studied material. 16 straight or alternating orders across the two axes. Neither 17 nor 19 interior positions.
- **Previously known?** The earlier report had checked figure 5 directly.. The fixed endpoints are علم and مقت in the Ocean of Lights table. Literal sums give the same result.

### [Are nineteen intermediate numbers recoverable by range, equal increments or one per figure?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md)

- **The first figure falls entirely below 140.** The recorded values lack five of the nineteen required steps of twenty between 140 and 540. The letter sums lack the same five.
- **Statistical significance** · Descriptive comparison on previously studied material. 88 cells with 57 distinct intermediate numerals. The exact products miss six steps.
- **Previously known?** Both limits were known.. Range and step comparisons keep the two limits fixed.

### [Does a separate list run from علم to مقت across paragraph boundaries?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md)

- **No qualifying span.** Allowed definite articles and tested words and marked invocations separately, within each representative work.
- **Statistical significance** · Descriptive comparison on previously studied material. 617 BB and 11,414 BH representatives. Neither 19 inclusive nor 19 interior units.
- **Previously known?** Extends the earlier within-paragraph check.. Literal normalized tokens or permissive يا and ويا markers. Joined words, unmarked invocations and missing texts limit coverage.

### [Can the nine interior numerals of figure 5 select nineteen entries across the whole table?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md)

- **Nineteen occurrences of thirteen names in eight figures.** The same lookup on figure 9 also gives 19. Only 17 entries agree with the selected numbers by letter sum. Matching the nine spellings directly gives 14 occurrences.
- **Statistical significance** · Descriptive comparison on previously studied material. Two of 19 figures. Omitting any pair of lines gives 19 in 96 of 1,045 correlated cases.
- **Previously known?** Observed after inspecting the labels and counts. Exploratory.. Ocean of Lights. No independent order, source instruction or significance claim.

### [Which differences from the multiplication rule affect the count?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md)

- **Three positions remove exactly three matches.** The ideal products give 22 matches. The prior shifts in lines 7 and 5 alone reproduce all nineteen recorded locations.
- **Statistical significance** · Descriptive comparison on previously studied material. 7.7, 8.7 and 10.5. The last recorded value is one below the shifted model.
- **Previously known?** The two shifts had been studied before the repeated-number lookup.. Consequences of repeated addition can be dependent. The count does not establish intention.

### [Is the nineteen-position selection stable across copies?](https://github.com/empyrien/wordofgod/blob/fe6575c16606da689e3337fec1f47171c078a58c/research/machine/between.md)

- **Two discrepancies account for seventeen matches in PI.** The lower group of figure 10 is absent in PI and 15.1 gives 720. The print supports 480 at 10.6 and 420 at 15.1. The reading of Princeton 3.7 is uncertain.
- **Statistical significance** · Descriptive comparison on previously studied material. 203 comparable positions, five differing numerals and one differing label. No verified independent total.
- **Previously known?** Follows up the exploratory count and the earlier Princeton check.. Corrected the direction of the upper PI number groups for 11–19. The earlier fifth-figure comparisons are unchanged.

## One name in three places and the two changes in the table

Reconstruction with equal names, sensitivity to omitting whole figures, ordered references and blind readings of the seven inheritance distances.

### [Does the first name for an amount supply the names in later figures?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md)

- **26 of 59 exact in the complete transcription.** The dictionary trained on figures 1–10 gave five exact spellings in fifteen later attempts. Amounts can have several spellings.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. 18 of 42 repeated values kept one spelling throughout. Removing exposed classes gave 21 exact repeats in 48.
- **Previously known?** Follows the nineteen occurrences and the name-to-number benchmark.. Retrospective comparison of the Ocean, PI, product and letter-sum keys.

### [Can the relative positions of identical labels reconstruct line changes?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md)

- **Both fitted shifts agree with the earlier numerical study.** Hide cell numerals and letter sums. Score each equal-spelling pair once. Every best fit gives −4 in line 5 and +20 from figure 7 in line 7.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. 35/50 equal products initially, 38/50 with one change allowed, 43/50 with two. PI gives 34, 37 and 42 out of 49.
- **Previously known?** Exploratory follow-up to the individual votes and earlier shifts. The two-change model was chosen with prior knowledge.. Six distinct spellings reconcile eight pairs. The precise start in line 5 remains open.

### [Does overweighting a three-way match determine the result?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md)

- **Removing all three copies of ترف preserves the two adjustments.** Scoring one point per complete label gives 24 of 29, and 23 of 28 without the triple. Both methods leave eight tied starts.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. Each word withheld separately gives 21 forced agreements, three possible and five failed. Four are forced gains over multiplication.
- **Previously known?** The most striking triple was already known at the time of the omission.. The same tests in PI retain both lines and values. The record set overlaps.

### [Do names that occur once support the changes found using repeated names?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md)

- **Eleven of sixteen recorded numerals and twelve letter sums match.** Original products give one matching numeral and no matching letter sum in those positions.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. Each reader of Princeton 2 f. 58v supplied ten uncaveated numeral agreements. Nine were clear to both.
- **Previously known?** Earlier numerical inspection informed the class of models.. These are selected positions. They share repeated additions in only two lines. Uncertain ink and divergent readings have been retained.

### [Does withholding whole figures change the recovered offsets?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md)

- **The offsets are forced in seventeen of nineteen omissions.** Withholding figure 5 retains all eight fits. Omitting 11 or 19 admits competing adjustments.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. Same two exceptions in the partial PI reading. Starting rows need not be unique.
- **Previously known?** Omission planned after the full grid was fitted.. Each test refits without the words of the chosen figure. This assesses sensitivity on familiar data.

### [Can the repeated labels and the seven amounts force the same nineteen places?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md)

- **Yes when figure 5 is hidden, ambiguous with all nineteen positions hidden.** The seven shares leave four full-grid fits, each yielding exactly the original 19 positions. With the selected cells withheld only four of eight share-compatible fits recover all positions.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. The same ambiguity remains after withholding all instances of the selected spellings. Ten of 55 endpoint choices give figure 5 nineteen hits on each preferred grid.
- **Previously known?** Follows an exploratory numerical coincidence.. The counts rely on the lookup rule. They do not determine an intended list or order.

### [Is the nineteenth match in figure 9 stable?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md)

- **The tie changes with a single attested variant.** Substituting PI 432 for Ocean 342 at 9.6 increases the ninth result from 19 to 20. The three forms of كتيب sum to 432.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. A second substitution by letter sum would give 21. The model gives 24 or 25. Figure 5 remains at 19 in these mixed sensitivity checks.
- **Previously known?** The earlier Ocean comparison found two groups with count 19.. No source is silently amended.

### [Does Arabic Bayán X.3 mention both hayákil and the number of hāʾ?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md)

- **Both in the closing sentences of the inheritance discussion.** The printed page and the transcription have both expressions. The number occurs in the clause about the Day of Resurrection.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. Only one normalized paragraph in that work has either exact phrase.
- **Previously known?** A source check prompted by the fifth-figure study.. No direct instruction to index words or to read a particular column.

### [Do other Tablets reproduce three or more consecutive names from any row or line?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md)

- **One ordinary Persian triple without the fourth entry.** The controls recover two triples in BH00132. The remaining match in BH01301 ¶7 includes a common verb and the expression light of joy.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. One family in 11,412. 572/999 permutations match or exceed it. Upper fraction .573, Holm 1 for two channels.
- **Previously known?** All rows and lines, both directions and 120 tokens per paragraph fixed before search.. Permute both axes together with all name duplications retained.

### [Do other marked number phrases give ordered triples from the grid?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md)

- **The Aqdas control recovers seven, no further triple.** The final four amounts of that passage also occur down line 7. Outside the controls, only two BH representatives offered three eligible numerical mentions in range.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. Zero new matches in 11,412 works. Raw and Holm fractions 1.
- **Previously known?** The earlier operand parser and the original allocation provide a known check.. Limited to quantities introduced by the specified number marker.

### [Do the seven original inheritance amounts give readable jump distances?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md)

- **Neither starting sequence nor the two further cycles passed.** Counting from the final letter name, all six initial order or phase comparisons gave adjusted fractions of 1. The later cycles also missed.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. First jump order ranks including ties 4,064/5,040 in BB00020 and 1,019/5,040 in BH00001. All 60 phases and all same-word orders checked.
- **Previously known?** A conjectural extension of a documented list, following earlier distance experiments.. No general conclusion about word distances outside those two starts.

### [Can masked readers distinguish connected language in the seven-word extractions?](https://github.com/empyrien/wordofgod/blob/77f1a6e61c8a8688d3796a84c85eccbf9a97c153/research/machine/stock.md)

- **Neither reader accepted any of the four actual samples.** All four intact controls had a possible connected reading from both, with caveats in two. One shifted control received a marginal reading from one reader.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. Six-word rule. Zero of four real extractions, zero of four reordered and zero of four shifted controls passed jointly.
- **Previously known?** Two separate AI sessions of the same model saw independently shuffled sheets before unmasking.. The reading threshold was fixed before extraction. This is not human corroboration.

## Reassembling the nineteen figures from repeated names

Withholding the starting steps or the order, checking the limit against four scales and testing word choice in ambiguous contexts.

### [How many steps are forced by equal names and one reference number?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **Nine further steps under either anchor.** With the two affected slots and earlier start windows supplied, 28 or 108 fixes nine other steps and both changes. Line 2 is free. With 28 this survives every single-figure omission in both sources.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. 43/50 and 42/49. Multiplication alone gives 35 and 34, leaving lines 2 and 5 free.
- **Previously known?** Previous work supplied all eleven steps.. The nineteenth-figure chart in BB00005, Ocean and the related partial PI transcription.

### [Can the stated first-figure total fix all eleven steps?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **Four scales tie.** With no line or change supplied, the ten linked steps are a multiple of a vector totaling 151. The second line takes the remainder of 662.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. Second values 511, 360, 209 and 58 in all optimal systems.
- **Previously known?** The preliminary solver timed out after exposing two possible values.. Integer optimization completed in both transcriptions. The sum cannot choose on its own.

### [Does requiring the last line to be largest resolve the four scales?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **One step vector, with eight starts for the fifth line.** The solver recovers the known eleven steps, +20 on line 7 from figure 7 and −4 on line 5 from one of figures 2–9.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. 43/50 and 42/49 pairs. Whole names give 24/29 and 23/28.
- **Previously known?** A retrospective ranking assumption motivated by the limiting name.. No priority claim or independent replication.

### [When do the four scales first cross the limiting name in BH00132?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **Only the known vector crosses at 19.** The first four crossings by scale are at figures 4, 6, 10 and 19. The last yields 2,052. The name alone gives 2,041 and هو accounts for eleven.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. The crossing figure holds under ordinary multiplication and all admissible starts.
- **Previously known?** The shortfall and its explanation are in the commentary. The comparison came after seeing the scales.. The reading of BH00132 paragraphs 26–31 depends on PI.

### [Do unused line 2 names identify its scale?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **Only 58 receives exact spelling support.** At scale four, 29 divides every ordinary product in the second line and none elsewhere. The changes permit one overlap at 464 with differing labels.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. 12/19 letter sums at 58. Zero for the other three candidates.
- **Previously known?** Check after seeing the four scales.. Retain the ambiguous Princeton reading at 13.5.

### [What breaks when whole figures or the six supporting names are removed?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **The answer depends on the available links.** Every best fit retains the eleven steps in 18 omissions and both changes in 17. Removing figure 11 or 19 allows alternative changes.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. 19 omissions per source. Without six labels there are 930 solutions before expanding starts.
- **Previously known?** Total and last-line ranking, both changes unknown.. Ten alternative change patterns times 93 splits of 94 in the six-label removal.

### [Can the unknown-step fit restore the seven original shares with figure 5 removed?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **Six forced and one ambiguous.** At figure 5 the last six slots force 540 to 240 in decrements of 60. The fifth slot may be 176 or 180.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. 38/45 and 37/44 retained equalities. Four of eight starts yield 180.
- **Previously known?** The original allocation is known from the Arabic Bayán and Aqdas.. Conditioning starts on the old shares cannot count as predicting all seven.

### [Can anonymous bundles be ordered using ordinary multiplication or earlier shifts?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **Fourteen then seventeen positions fixed in Ocean.** Using the published construction, multiplication alone gives 120 best orders in Ocean and 840 in partial PI. The earlier shifts leave two orders in either.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. Whole-label scoring with supplied changes gives the same two. Plain whole-label scores allow 120 and 720 orders.
- **Previously known?** The former fits assumed known strip positions.. All eight allowed starts checked separately and pooled.

### [Can the figure order and two unknown changes be solved together?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **All best solutions fix seventeen positions.** Given only starting steps, slots and anonymous equality links, two orders remain. The changes are +20 on line 7 and −4 on line 5. Only figures 1 and 13 have no cross-links.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. Two orders times eight starts, 43/50 and 42/49 pairs. Shuffled identifiers give the same complete sets.
- **Previously known?** Retrospective joint search under an earlier two-change model.. The ordering count is conditional on the model and is not a p-value.

### [Can the opening name resolve the tie between 1 and 13?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **One complete order with the external clue.** Only one unlinked strip begins with وحيد. BB00005 paragraph 1417 identifies the corresponding first-line value.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. 1 of 2 orders in both transcriptions.
- **Previously known?** This step discloses a spelling and uses the known opening.. The clue does not resolve the fifth-line start or select new words.

### [Does another manuscript give a legible independent complete grid?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **No additional grid in the screened pages.** INBA 1, 82, 6007C and supplementary contents checks did not supply a scorable grid. The BnF scan returned 403.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. Page ranges in the report. Zero additional complete grids scored.
- **Previously known?** Princeton and the two digital texts were already known.. No inference about unexamined pages or manuscript descent.

### [Which order of the same three letters appears in the repeated prayer?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **Both INBA slots appear to read علمك.** Using the repetition instruction and later occurrence, predict علمك انفذه in the first slot. Two readings support that form on manuscript pages 90 and 91. The first medial letter group is less distinct.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. Two readings of one scan. PI has عملك then علمك.
- **Previously known?** BB00660 paragraphs 1–6 and INBA 6007C.. Treat as a probable variant. No silent correction.

### [Does the exact prayer frame transfer from BB to BH?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **No BH right-frame match.** The unbroken left phrase fails even in the prayer because وكل intervenes. In BB the following epithet gives 29 علمك, one عملك and one separate definite form.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. Zero BH matches across the six token searches.
- **Previously known?** Strict adjacency fixed before comparison. The intervening-word variation is reported separately.. No eligible BH examples for transfer.

### [Do immediate neighbors distinguish abjad-equivalent spellings in BH?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **Useful on common formulas with highly uneven coverage.** After filtering extended phrase overlap, 42 adjacent-swap pairs remain from 520. BB family votes yield 16,906 correct versus 16,012 by majority.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. 17,362 attempts of 46,925 opportunities. 487 of 16,929 distinct contexts get any prediction.
- **Previously known?** Both directions, center-balanced scoring and formula exclusions in the report.. Known wording. Correlated formula occurrences and overlapping pairs.

### [Can the flank votes choose when both words really occur between those neighbors?](https://github.com/empyrien/wordofgod/blob/00a3761ce6e87756feb538318b090881699d2d9d/research/machine/inverse.md)

- **Near chance under equal weighting.** In 68 frames attesting both words, 305 of 430 raw choices agree. Giving each frame and actual center equal weight removes this apparent advantage.
- **Statistical significance** · diagnostic or descriptive unless specified in the reported comparisons. 25.45 correct in 51.45 attempted units, 49.5 percent. Majority 25.00.
- **Previously known?** Post hoc difficulty diagnostic within the known-word benchmark.. Limited to the tested Arabic-script pairs and context rule.

## Repeated names and the order of Tablets

Testing whether repeated names can select different Tablets in order, produce intelligible Arabic or Persian, and survive alternate word divisions and copies.

### [Can the Báb’s numerical steps recover three documented sequences of Tablets?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md)

- **No positions forced correctly.** The Báb benchmark recovers 17 positions. The three BH orders have zero, one and zero numerical agreements.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. All six corrected p values 1.
- **Previously known?** The Báb’s nineteen figures provide the control.. Temple and royal addresses, INBA 34 and eleven Tablets of the Hair.

### [Can two names in different slots supply the address of a Tablet?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md)

- **Too few occupied rows.** With the article removed, matching name values reach two rows of nineteen. The full forms reach none.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 700 main works have all eleven slots.
- **Previously known?** Uses the prescribed steps and changes in the Báb’s figures.. Partial Inventory original-language texts, snapshot c6ce6b98.

### [Do title totals order shared-name series into language?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md)

- **Exploratory score did not transfer.** The average adjacency score improved in exploration. The reserve and best six-word tests did not confirm it.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 111 and 119 series, exploratory adjusted p .0472. Reserve raw p .7823.
- **Previously known?** Grouping by shared names or the same invocation with one variable slot.. Partial Inventory original-language texts, snapshot c6ce6b98.

### [Do ranked six-word fragments continue without rearrangement?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md)

- **The four-word near miss stops.** يعطي من تمسك ويعرض leaves two words unresolved. The source of the last verb continues with a greeting.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 0 of 13 ordered readings accepted in full by both, 8 of 13 intact. No agreed continuation in five longer cases.
- **Previously known?** The candidates followed the name-series search.. Masked AI readings with matched alternatives and intact prose. No human adjudication.

### [Can the stated hundred-bayt length supply several exact prayer groups?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md)

- **Exact length unavailable.** No screened prayer proxy supplied the specified 3,000 unmarked letters. Broader length groups were separate tests.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 1,269 prayer proxies. 942 with qualifying names.
- **Previously known?** Bayán III.16 and VI.1 motivate the measure.. Inventory and published prayer references.

### [Does matching end titles to beginnings order prayer groups of comparable length?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md)

- **Minimal gain beyond spelling.** Optimizing within 31 groups gave scores 146 and 144. Retaining the internal dependence of single-run prayers explained a seeming deficit.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 73 forced joins. Only two gained a match through differing spellings. Alternate alphabet p .6728 and .3261.
- **Previously known?** Length groups use whole units of 30 letters.. Partial Inventory original-language texts, snapshot c6ce6b98.

### [Can the forced prayer joins or the next length group supply readable language?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md)

- **No reliable continuation.** Zero of 21 selected joins supported an agreed reading across both sides. Ordering by increasing length also showed no numerical gain.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 18 of 21 intact passages read across both sides. One of eight ascending readings complete.
- **Previously known?** Tests language after optimization with ties retained.. Masked AI readings with matched alternatives and intact prose. No human adjudication.

### [Do reversed invocation pairs and a return worth 176 recur?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md)

- **A printed example with few comparable neighbors.** BH09398 and BH09961 reverse two names in their openings. The second closes with المهيمن worth the same as الاقدم. No other three-way example met the conditions.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 3,210 directed reversals and only 44 comparable book adjacencies elsewhere.
- **Previously known?** The first pair was selected after optimization.. Nafaḥát al-Raḥmán pp. 209–211 and PI parallels.

### [Can two repeated titles impose consistent ratios between works?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md)

- **A six-work tree lacks an independent loop.** One reserve group has scales 10, 12, 15, 24, 30, 60. Four links depend on the same numerical equality at 172.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Adjusted p .02404 against alternate alphabets and .134 against shuffled name runs.
- **Previously known?** Tests ratios without prescribing the Báb’s steps.. Partial Inventory original-language texts, snapshot c6ce6b98.

### [Do the six ratio assignments survive new candidate pools or support a reading?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md)

- **No stable order.** In the larger graph the six belong to an inconsistent component. Quotation and composition boundaries matter.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 0 of 999 seeded samples reproduced the six, 0 of 6 complete readings versus 4 of 6 intact.
- **Previously known?** Follow-up to the selected reserve component.. Partial Inventory original-language texts, snapshot c6ce6b98.

### [Can two simultaneous numerical replacements and a common name align different texts?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md)

- **Reused works and ambiguous matches.** Six of eight broad four-name alignments use BH00186. The five-name example spans different addressees.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Adjusted p .9296 for the broad four and .1648 for the narrower five.
- **Previously known?** Tests conditional substitutions including 176.. Partial Inventory original-language texts, snapshot c6ce6b98.

### [Can the nearest aligned names supply an interleaved clause?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/search.md)

- **Strained reading with doubled adjectives.** One compact comparison reached seven of eight words in one direction. Taking words outside complete runs gave insufficient length.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Two works, BH00094 and BH09369. No further directed order.
- **Previously known?** Follow-up to selected alignments.. INBA 19 p. 363 and 23 p. 221.

### [Do adjacent texts use more of the same title spellings?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md)

- **Clustering in all four panels.** Within-book shuffles match language, length and number of titles. Grouping can reflect compilation and audience.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 3,290 comparisons. Holm p .0006, .0244, .0006 and .0002 in panel order.
- **Previously known?** Tests actual book organization.. Áthár-i-Qalam-i-A‘lá, five prayer collections, official Additional Tablets and the INBA panel.

### [Do equal numbers improve the similarity of actual book neighbors?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md)

- **No reliable extra similarity.** Credit each different spelling at equal value once beyond exact agreement.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Four raw p values .7283, .9122, .3264 and .4407.
- **Previously known?** Uses the same neighbors as the spelling comparison.. Áthár-i-Qalam-i-A‘lá, five prayer collections, official Additional Tablets and the INBA panel.

### [Where does spelling similarity arise under local shuffles?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md)

- **Strong contributions from openings.** Splitting credit across first ten, middle and final ten words shows excess opening overlap in AQA and INBA. No reliable closing to opening direction.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 2,613 informative comparisons. Adjusted p .0005 for each opening result.
- **Previously known?** Follow-up using identical eligible pairs within each comparison.. Áthár-i-Qalam-i-A‘lá, five prayer collections, official Additional Tablets and the INBA panel.

### [Do adjacent opening title lists recur beyond their formula category?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md)

- **An excess in the printed AQA panel.** Require the same local position group, initial word class and opening title count in shuffles. The manuscript panel does not reproduce the stricter result.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. AQA 47 of 420 vs 32.53, Holm p .0008. INBA 46 of 504 vs 47.49, p .874.
- **Previously known?** Selected panels following position analysis.. Áthár-i-Qalam-i-A‘lá, five prayer collections, official Additional Tablets and the INBA panel.

### [How many consecutive AQA invocations share the four names?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md)

- **Eight printed invocations, seven identical ten-word lists.** Two printings of no. 248 order the first names differently from BH06575. A fifth recognized form enters the ten-word window.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. AQA nos. 241–248 inspected. Among 56 AQA works aligned to the official texts, 49 title lists agree including 14 empty.
- **Previously known?** The inventory run prompted this edition audit.. AQA combined edition pp. 413–498 and ADM2 no. 28.

### [Does the sequence inside otherwise identical opening lists add information?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md)

- **Few comparisons can distinguish orders.** Among 77 AQA pairs with identical title multiplicities only eight pairs could change when exchanging observed permutations within the book.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Seven of eight match. Conditional p .1637.
- **Previously known?** Separates order from repeated vocabulary.. Áthár-i-Qalam-i-A‘lá, five prayer collections, official Additional Tablets and the INBA panel.

### [Can different opening words preserve the numerical sequence across consecutive works?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md)

- **One pair, no chain.** الأبهى and الحي give 49 in a salutation and a separate invocation. No six-work sequence qualified.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. One changed match across four panels, official comparison p .0705.
- **Previously known?** Follow-up to the opening repetition study.. Áthár-i-Qalam-i-A‘lá, five prayer collections, official Additional Tablets and the INBA panel.

### [Can numerical similarity identify the immediate neighbor in its book?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/order.md)

- **Fewer correct choices after adding numerical matches.** Across 3,329 adjacencies, 39 forward choices fell to 36. Allowing both directions gained five and lost eight.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 72 became 69 in either direction. Local p .132 for numerical forward recovery.
- **Previously known?** Distinct from average similarity.. Áthár-i-Qalam-i-A‘lá, five prayer collections, official Additional Tablets and the INBA panel.

### [Does the official eight-work sequence selected through 187 sustain a reading?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/readings.md)

- **Six readable words with a fragile link.** القيوم matches العفو at 187. The latter is a noun in its passage. Removing that one use ends the route after two works.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. No full eight. Post hoc repetition pattern p .0723 under matched controls on 19 routes.
- **Previously known?** Two of five initial book readings and two of five intact spans were fully read.. Official Additional Tablets and INBA parallels.

### [Does the reverse join worth 176 create a distinctive grammatical clause?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/readings.md)

- **Many alternative openings fit.** The two masked pairs could read the eight joined words from BH05847 and BH04044. All four replacement openings fit and the next join failed.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Four of four alternative openings, three of four alternative endings fit. No agreed 16-word continuation.
- **Previously known?** The 176 link appeared under a second method after the prayer study.. INBA 49 pp. 329–330, INBA 51 p. 378 and LHKM 3 no. 69.

### [Do title links within Arabic paragraphs supply new readable sentences?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/readings.md)

- **No sustained Arabic reading.** Exclude ten words at each end. Numerical changes supplied no reliable improvement on either side of the title.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 6,984 eligible works, no agreed full reading in 14 selected cases.
- **Previously known?** Removes common framing formulas.. Masked AI readings with matched alternatives and intact prose. No human adjudication.

### [Do Persian titles reveal a continuous order?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/readings.md)

- **No sustained Persian reading.** The original 1,422-work Persian panel reached five at most. Adding 27 Persian forms produced overlapping longer routes dependent on 458.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 0 of 17 ordered readings versus 8 of 17 intact.
- **Previously known?** Tests Persian forms separately and alongside Arabic titles.. Masked AI readings with matched alternatives and intact prose. No human adjudication.

### [Do different Persian epithets keep a whole invocation at 64 times nineteen?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/arithmetic.md)

- **Two headings agree at 1,216.** توانا and بیهمتا each give 458. Removing the common letters leaves 57 for each. With به نام the whole total changes.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. One qualifying pair among 651. Post hoc p .00320 for nineteen, .04988 allowing any divisor at least nineteen.
- **Previously known?** The divisibility criterion was selected after seeing this pair.. AQA nos. 70 and 374, PI Persian openings and additional witnesses.

### [Can the 1,216 headings order body words by distinct values?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/arithmetic.md)

- **Too few unique positions.** Among fifteen matching works only two supplied unique eligible positions. A separate wider search gave a six-word row with no agreed complete reading.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Six required. The wider comparison used 219 variable headings.
- **Previously known?** Follow-up to the observed Persian equality.. Partial Inventory original-language texts, snapshot c6ce6b98.

### [Are two epistles of the Báb equal in value with a different name in the same place?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/arithmetic.md)

- **Two openings total 469.** Epistles 5 and 16 exchange الاقدم and المهيمن, both 176, within the same formula.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. One such pair among twenty openings.
- **Previously known?** The 176 relation was known before checking the full set.. Labíb pp. 25 and 39 and BB00448 and BB00339.

### [Does the Báb’s 176 exchange yield an ordering in Bahá’u’lláh’s texts?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/arithmetic.md)

- **No transferable sequence.** Neither complete formula occurred. A shorter shared environment did not extend to a directed sequence.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. For the final pairs, zero versus 432 exact occurrences. Conditioned slot tests had minimum adjusted p .1275.
- **Previously known?** Transfer of the epistle pattern.. Partial Inventory original-language texts, snapshot c6ce6b98.

### [Do manuscript collections preserve recurring ordered blocks?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/witnesses.md)

- **Two reference pairs and further shared runs.** The two described overlaps supply 197 and 118 same-direction adjacencies. Twelve successive prayers were checked in both 49 and 92.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 63 cited volumes, 51 eligible. Copies can share an exemplar.
- **Previously known?** Afnan Library descriptions identified the first two overlaps.. INBA 19 and 32, 36 and 71, with follow-ups in 15 and 26 and 49 and 92.

### [Do name sets recover the successor agreed by two manuscript copies?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/witnesses.md)

- **Three successes with numbers, two with spellings.** The first two reference sets supplied 299 eligible transitions. Other vocabulary recovered six. No two successive numerical successes.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Numerical gain p .7389, Holm 1. End pairs alone 1 of 278 either way.
- **Previously known?** Hides order while retaining the set of potential destinations.. INBA 19 and 32, 36 and 71, with follow-ups in 15 and 26 and 49 and 92.

### [Can the scores order the twelve prayers preserved in two volumes?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/witnesses.md)

- **All orders tie on distance.** No permutation has any exact repeated-name distance. The actual order has a shared spelling score of 14 against 15 expected.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 479,001,600 orders by exact subset recurrence. Spelling p .704.
- **Previously known?** A selected manuscript block.. INBA 49 pp. 83b–93 and 92 pp. 317–325.

### [Can a name value give a distance and agree with the spelling choice?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/witnesses.md)

- **الامر at 272 selects one correct successor.** The inventory gives 199 plus 73 for BH00777 → BH04548. A consistent split gives 274. Two separate masked AI counts gave 273 with uncertainties.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Post hoc narrow adjusted p .0244. Broader p .1647. No next step.
- **Previously known?** The joint choice was noticed after scoring both measures.. INBA 19 pp. 43–45 and 32 pp. 41–42.

### [Can a near miss become exact in two typed copies?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/witnesses.md)

- **العزيز reaches 125 but four works tie.** One shared exact distance after strict boundary filters. Applying the word division throughout leaves four eligible destinations. A separate 109 miss stays short.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 5,211 comparable raw intervals and 636 after boundary filtering.
- **Previously known?** Follow-up on transcription sensitivity.. INBA 19 and 32, 36 and 71, with follow-ups in 15 and 26 and 49 and 92.

### [Does the joint distance and spelling choice recur outside the four manuscript sets?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/witnesses.md)

- **No correct joint choice.** Remove identifiable overlap before testing the exact word rule. The two selectors agree eleven times, nine with a known target. None is correct.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 2,838 adjacencies. Only 0.17 correct joint choices expected. Distance alone four vs 5.08.
- **Previously known?** Replication of the 272 coincidence on previously studied books.. Áthár-i-Qalam-i-A‘lá, five prayer collections, official Additional Tablets and the INBA panel.

### [Do two different names voting by abjad distance yield unusually long paths?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/paths.md)

- **Six works are common under comparison keys.** The joined-word search produced 2,784 double matches. Nine have three names. The letter version reaches only three works.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 733 of 999 alternate keys reach six works or more by words. Double-match count adjusted p .600.
- **Previously known?** Hidden order is allowed to differ completely from book order.. 11,117 main unmarked BH texts, 10,613 with names.

### [Does the Pen fragment from four Tablets extend across the two outside words?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/paths.md)

- **Two readers parsed the four middle words.** القلم المهيمن هو الامر under the split of الذينهم left both outer words unresolved. A fresh pair disagreed on the central reading.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Best four and six scores adjusted p .136. In the fresh packet zero of three actual six-word rows agreed across four positions.
- **Previously known?** Search repeated under each comparison alphabet.. Masked AI readings with matched alternatives and intact prose. No human adjudication.

### [Do the two six-work paths survive substituting official electronic copies?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/paths.md)

- **Two links lost on the Pen route.** The fourth work changes an incoming interval from 775 to 774. With two replacements the third work has 90 tied choices, with broader substitution 89. The other route survives limited coverage.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 596 whole works among 787 candidates. One covered work on each path.
- **Previously known?** Post-selection edition audit.. Official Additional Tablets and the inventory, especially BH11278.

### [Does the Pen route survive the visible bounds of NLAI BH1?](https://github.com/empyrien/wordofgod/blob/6999490881172fc6a7df6490876e0e4282e8595d/research/tablet-order/paths.md)

- **Neither fixed join retains any supporting name.** Change only the ten-word preface and the 39-word ending in both electronic versions. The incoming and outgoing pairs of votes disappear independently.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Eight boundary scenarios. Both original successors unique only with both inventory limits and inventory wording.
- **Previously known?** Boundary sensitivity, no full manuscript count inferred.. NLAI BH1 pp. 256 and 269, official BH11278 and the inventory.

## Conserved order, nineteen numbered sections and the words about dawn

Can repeated names or section endings determine a reading across Tablets? The reported clauses are experimental juxtapositions. Consult the source contexts and the shuffled controls.

### [Do differently arranged books retain the same local sequences?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md)

- **Groups as long as twelve works survive.** 107 book comparisons with absolute rank correlation below .5 retained 165 forward and 48 reversed adjacencies. Shared ancestry remains possible.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 213 occurrences versus expectations of 30.49 shuffled freely and 62.05 in blocks of ten. No pooled p.
- **Previously known?** Earlier work saw the INBA 49 and 92 group.. Partial Inventory c6ce6b98, documented starts in manuscript and print references.

### [Do the positions of repeated attributes indicate which work comes first?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md)

- **More wrong directions than right.** Of 176 distinct links across the reordered books, 43 had conflicting evidence. Of 133 left, 41 correct and 52 wrong with 40 ties.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Connected group reversals p .8663, adjusted 1.
- **Previously known?** Summed fractional distances from the join for the same spellings.. Partial Inventory c6ce6b98, documented starts in manuscript and print references.

### [Do different spellings worth the same number resolve direction after exact matches?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md)

- **Three ties resolved correctly.** Combined decisions still gave 44 right against 52 wrong. Two gains use 176 and one uses 49. Only one case has a name near both edges.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Substitute alphabets p .0294, adjusted .0882. Wider page gaps gave a descriptive .0056.
- **Previously known?** The numerical rules follow the earlier spelling and distance studies.. Partial Inventory c6ce6b98, documented starts in manuscript and print references.

### [Can a shared name span its own numerical value in words and select a direction on these links?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md)

- **Only one informative decision.** The only decision was wrong. 132 pairs tied. In the larger single-book transfer set 61 right opposed 64 wrong.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Initial comparison adjusted p 1.
- **Previously known?** The literal distance rule uses all occurrences of repeated forms.. Partial Inventory c6ce6b98, documented starts in manuscript and print references.

### [Does the apparent gain travel to work families excluded from the original comparison?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md)

- **Little evidence of directional gain.** No changed decision in 26 repeated links. In 8,805 single-book pairs 129 changed and the correct-minus-wrong gain was ten.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Adjusted p .8274 against alphabets and .5646 against reference reversals in the larger set.
- **Previously known?** The previous 1,821 endpoint families were excluded.. Partial Inventory c6ce6b98, documented starts in manuscript and print references.

### [Do the two forms worth 176 disproportionately help determine direction in the transfer sample?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md)

- **Removing 176 improved the score by four.** On 84 single-book links with a contribution, 24 decisions changed. Five wrong-to-right and nine right-to-wrong flips occurred alongside smaller changes.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Adjusted p .8274 for improvement. Sparse changes.
- **Previously known?** Motivated by the two apparent gains and an older backward match involving these names.. Partial Inventory c6ce6b98, documented starts in manuscript and print references.

### [Do preserved runs yield connected language at the nearest shared title?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/sequence.md)

- **No sustained clause.** Three runs supplied six attempts. Five stopped early. The one full six was a sequence of epithets and other words.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Zero full agreements on one complete row. No second full six.
- **Previously known?** Historical order supplied to the reader construction.. Paired AI assessments of masked rows. No human adjudication.

### [Do three consecutive titles in BH11577 have nineteen numbered sections in geometric progression?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md)

- **9, 6 and 4 in the cited order.** Each step multiplies by two-thirds. The counts follow uniquely from the sum and decreasing integer progression together.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Descriptive. Both conditions were noticed together.
- **Previously known?** The counts were published earlier. No priority claim for their joint interpretation.. BH11577 ¶13, the three original Tablets and Buck’s earlier list.

### [Do other lists of the three titles prescribe one order?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md)

- **Five of six orders occur.** BH05904 ¶5 uses 9, 4 and 6. References concern gathering or supplying texts among other purposes.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. 21 complete lists in 19 document families among 148,554 paragraphs.
- **Previously known?** One order was selected before inspecting the others.. PI BH, BB and AB records with manual review.

### [Does the opening of the first Ṭaráz contain all three singular forms and the word for knowledge?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md)

- **Four forms together in the first fourteen joined words.** The first Ṭaráz concerns knowing oneself. The first Tajallí concerns knowing God. The Íqán and BH00210 explicitly pair these concepts.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. One paragraph with the four forms inside fifteen words in this scan. Window chosen after seeing them.
- **Previously known?** A literary parallel. No inference of numerical encoding.. Official original-language Tablets of Bahá’u’lláh and the PI texts.

### [Do sections aligned proportionally across 9, 6 and 4 share unusual wording or attributes?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md)

- **The proportional alignment did not stand out.** Same-form overlap and weighted vocabulary similarity were below shuffle means. No different equal-value forms could add a match.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. All four primary adjusted p values 1. Extended vocabulary adjusted p .17924.
- **Previously known?** Equal widths per section, 36 positions across each work.. Official original-language Tablets of Bahá’u’lláh and the PI texts.

### [Do the Báb’s first-column counts reach a continuous sequence in these nineteen sections?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md)

- **Most indices exceed the available length.** Using 28 times the figure number gives only two occupied positions, or four with longer endings.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. No complete six. No wrapping or replacement.
- **Previously known?** The Báb’s first-column construction supplied the proposed counts.. Official original-language Tablets of Bahá’u’lláh and the PI texts.

### [Do selected words carry language across the two joins in the listed order?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md)

- **No accepted whole crossing.** Three selected rows and three adjacent previous rows gave no full agreement. The triple about dawn is entirely within one work.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Best crossing search p .3383, or .6197 with longer endings. Four orders tied for highest.
- **Previously known?** Compared all six book orders and 9,999 within-work shuffles.. Paired AI assessments of masked rows. No human adjudication.

### [Does the singular reading of dawn hold when earlier and current written forms are restored?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md)

- **The two official editions differ.** The older hamza below supports the singular. The current hamza above also permits a plural analysis that changes the syntax. A calligraphic scan leaves the mark unresolved.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Textual comparison only.
- **Previously known?** The normalized extraction merged both readings.. Tajallí 2, the legacy and current libraries, ISH 203 and al-Qurṭubí on 6:96.

### [Are consecutive triples of section endings easier to read than the same words rearranged?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md)

- **Seven of thirty in each condition.** The words about dawn also allowed a shuffled clause with another subject. Five of ten intact controls had full agreement.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Three pairs favored actual order only, three shuffled only. Overlapping windows.
- **Previously known?** The noticed triple motivated a new assessment in five numbered series.. Paired AI assessments of masked rows. No human adjudication.

### [Does the longer four-word reading select its own order or extend through the neighboring numbered sections?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md)

- **Six orders worked with the salutation.** All orders keeping the verb first worked at the longer endpoint. No complete order worked with the main ending. Both boundary choices failed to continue.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Six of 24 long, zero of 24 short, zero of six full continuations. Three of ten intact controls.
- **Previously known?** Tests after the four-word possibility emerged.. Paired AI assessments of masked rows. No human adjudication.

### [Can the nineteen units recover shared language in the fifteen Glad-Tidings?](https://github.com/empyrien/wordofgod/blob/2ff5e601f7b525edd7d7d3f63b3dee80e0493ffa/research/tablet-order/nineteen.md)

- **Two strong correspondences, both in the Ishráqát.** The sixth Ishráq and third Glad-Tiding share eight consecutive words. The eighth and thirteenth share 72. The name rule identified only one of the two.
- **Statistical significance** · Local comparisons only. See the report for the test family, selection and controls.. Two of 285 pairs reached six joined words in both sources. Too few sources to rank three books.
- **Previously known?** The Browne manuscript inscription motivates a positive comparison for actual reuse.. Official original-language Tablets of Bahá’u’lláh and the PI texts.

## Equal sentences and the order of their words

Complete sentences, paragraph checks and open-ended readings in Arabic and Persian. A and B are separate panels. C and D test the paragraph lead.

### [Can the Báb’s Selections supply the same full-stop sentence comparison?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **Comparable boundaries missing.** The original-language edition did not supply the required sentence punctuation. It was excluded from this comparison.
- **Statistical significance** · Eligibility only. No comparable sentence panel for the Báb.
- **Previously known?** A reader proposed ordering sentences by whole-unit abjad value. Selections from the Writings of the Báb, Reference Library.

### [Do whole sentences in different works add to the same value unusually often?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **The second panel had fewer matches than expected.** Of 1,703 eligible sentences, 43 repeated a histogram. In 55 works this left 1,140 and 520 sentences.
- **Statistical significance** · No replicated effect after Holm correction across six tests per panel. 56 of 627,094 pairs against 40.50 expected, raw p .0453. In B, 2 of 103,144 against 3.93, p .8939. 9,999 matched alphabets.
- **Previously known?** A reader proposed ordering sentences by whole-unit abjad value. Original-script Reference Library editions of Days of Remembrance (A), The Call of the Divine Beloved and The Tabernacle of Unity (B).

### [Does the next sentence retain the same total in two works?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **No two consecutive agreements.** No exact pair continued in either direction. Such a continuation is also rare for the comparison alphabets.
- **Statistical significance** · No replicated effect after Holm correction across six tests per panel. 0 in 532,910 and 0 in 85,330 opportunities. Null means .005 and zero.
- **Previously known?** A reader proposed ordering sentences by whole-unit abjad value. Original-script Reference Library editions of Days of Remembrance (A), The Call of the Divine Beloved and The Tabernacle of Unity (B).

### [Can a fixed difference between sentence totals persist?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **None of 69 equal steps extended.** Matching the change from one sentence to the next permits two passages to be offset by a constant. Neither spelling check supplied a third sentence at the same displacement.
- **Statistical significance** · No replicated effect after Holm correction across six tests per panel. 59 versus 45.05 and 10 versus 5.43, p .0733 and .0622. Doubling shadda gave .0052 and .0665. Counting seated hamza separately gave .2271 and .7586.
- **Previously known?** A reader proposed ordering sentences by whole-unit abjad value. Original-script Reference Library editions of Days of Remembrance (A), The Call of the Divine Beloved and The Tabernacle of Unity (B).

### [Do sentences from three works converge on one total?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **One triple at 4,718.** Days 16.17.2, 26.3.1 and 35.2.3 have 15, 17 and 12 words. No further agreement.
- **Statistical significance** · No replicated effect after Holm correction across six tests per panel. A had 221,805,980 triples of candidates and 1.21 expected hits, p .6665. B had zero hits, p 1.
- **Previously known?** A reader proposed ordering sentences by whole-unit abjad value. Original-script Reference Library editions of Days of Remembrance (A), The Call of the Divine Beloved and The Tabernacle of Unity (B).

### [Do first, middle or last words of sentences in value order continue as language?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **No winner exceeded the matched comparisons.** Take one fixed slot in either direction. Score both six-word halves, including the join, among within-work and cross-work candidates.
- **Statistical significance** · No replicated effect after Holm correction across six tests per panel. 3,662 and 6,772 windows in A, 2,384 and 2,976 in B. Best-window ranks .2551 and .2727 in A, .3310 and .3236 in B.
- **Previously known?** A reader proposed ordering sentences by whole-unit abjad value. Original-script Reference Library editions of Days of Remembrance (A), The Call of the Divine Beloved and The Tabernacle of Unity (B).

### [Do masked readers agree on sense-bearing spans from the sentence sort?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **Longest shared span was three words.** Two AI readers of the same family marked overlapping spans in جان بسيار يافت. No six-word overlap from the proposed order, reversal, length order or shuffle.
- **Statistical significance** · Descriptive agreement in 72 masked items. Meaning requires an additional judgment. At six words, 0 of 12 proposed, 1 of 12 matched alphabet and 12 of 12 intact, ten distinct intact passages. Nine complete intact strings accepted by both.
- **Previously known?** A reader proposed ordering sentences by whole-unit abjad value. Original-script Reference Library editions of Days of Remembrance (A), The Call of the Divine Beloved and The Tabernacle of Unity (B).

### [Do whole sentences sorted by value lead into one another?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **No advantage for numerical order.** Test rare vocabulary, three-word reuse and transitions. The transition check also worked poorly on genuine neighbors.
- **Statistical significance** · No corrected result. Smallest of 12 matched ranks .2239. One vocabulary score reached .1008 after adjustment under length-stratified controls.
- **Previously known?** A reader proposed ordering sentences by whole-unit abjad value. Original-script Reference Library editions of Days of Remembrance (A), The Call of the Divine Beloved and The Tabernacle of Unity (B).

### [Can the sentence tests recognize actual adjacency and an inserted message?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **Real neighbors share more phrases.** A three-word comparison detected original order in both panels. The extraction test also recovered an inserted twelve-word sequence.
- **Statistical significance** · Calibration only. Source-adjacent phrase ranks .0021 and .0344 against shuffled sentences.
- **Previously known?** Planted and genuine positive controls. Original-script Reference Library editions of Days of Remembrance (A), The Call of the Divine Beloved and The Tabernacle of Unity (B).

### [Does switching from sentences to paragraphs preserve an excess of exact totals?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **An excess in two of four panels.** A had nine agreements and B none. After excluding repeated material, 683 paragraphs in C yielded eleven and 5,905 in D yielded 270.
- **Statistical significance** · D raw count significant after four tests. Local contrast and replication failed. D had 270 against 175.00, p .0009 and adjusted .0036, but 243.88 expected locally and adjusted p .147. C had 11 against 11.12 locally.
- **Previously known?** Exploratory A and B motivated fixed transfer to C and D. Original-script Reference Library volumes, including Prayers and Meditations (C) and Additional Tablets (D).

### [Does a common change or exact equality continue in the paragraph tests?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **No extended alignment.** Preserve source gaps. Look for a second equality or a third position at the same offset in either direction.
- **Statistical significance** · No replicated sequence. No continuation across four panels. The stricter comparison held all hundreds fixed.
- **Previously known?** A reader proposed ordering sentences by whole-unit abjad value. Original-script Reference Library volumes, including Prayers and Meditations (C) and Additional Tablets (D).

### [Which of the nine Days paragraph matches survive a change of edition?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **Only some agreements recur.** Using boundaries fixed by text, the PI retained 6,494. AT retained 3,467 and 5,129. The limited editions may be related.
- **Statistical significance** · Coverage check. PI 1 of 6 comparable pairs, AT 2 of 4 and AHM 0 of 1.
- **Previously known?** Follow-up on the nine observed equalities. PI snapshot, earlier Ayyám-i-Tis‘ih (AT), Ad‘iyiy-i-Ḥaḍrat-i-Maḥbúb (AHM), INBA 8 and the Reference Library.

### [Do paragraph pairs one to five apart become equal in another edition?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **No exact rescue.** Check both sides in the same edition. Of 32 near pairs, some are unavailable in the older texts.
- **Statistical significance** · Edition sensitivity only. 0 of 24 comparable pairs in PI and 0 of 6 in AT. None testable in AHM.
- **Previously known?** Near matches fixed in Days. PI snapshot, earlier Ayyám-i-Tis‘ih (AT), Ad‘iyiy-i-Ḥaḍrat-i-Maḥbúb (AHM), INBA 8 and the Reference Library.

### [Does INBA 8 settle whether a single alif changes 10,449?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **The visible stroke is uncertain.** PI BH01010 and the typed INBA text have الملائكة. The library has الملئكة. The original image does not settle the separate alif.
- **Statistical significance** · No transcription error established. 10,449 in the library, 10,450 in PI, 10,849 with further changes in AT. Two image checks.
- **Previously known?** Single-letter disagreement between editions. PI snapshot, earlier Ayyám-i-Tis‘ih (AT), Ad‘iyiy-i-Ḥaḍrat-i-Maḥbúb (AHM), INBA 8 and the Reference Library.

### [Does the 4,718 triple survive a second text?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/sentences.md)

- **The middle sentence varies.** PI BH00759 ¶3 has different words before the refrain. Direct comparison after failed automated location gives 4,899. AT and AHM support the library wording.
- **Statistical significance** · Selected case. Two of three retained in PI. The other edition readings are shown separately.
- **Previously known?** Triple identified in the current printed edition. PI snapshot, earlier Ayyám-i-Tis‘ih (AT), Ad‘iyiy-i-Ḥaḍrat-i-Maḥbúb (AHM), INBA 8 and the Reference Library.

## Neighboring works and rectangular readings

Whole works, then matched phrases within them. A two-by-two square can amount to a single swap.

### [Do neighboring works in source volumes have equal paragraph totals?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md)

- **A small raw excess fell short after adjustment.** Excluding earlier families left 10,359 adjacent pairs and 369,606 paragraph comparisons. No equality continued.
- **Statistical significance** · Four planned checks. 16 against a mean 8.69 in 9,999 matched draws, p .0248, adjusted .0992. Local estimate 12.94.
- **Previously known?** One equality between nearby items motivated the neighbor test. Original-script Partial Inventory and 110 source series. The related volumes are described by the Afnan Library.

### [Are exact matches more frequent next door than two to five works away?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md)

- **No reliable proximity advantage.** Compare neighbors with 833,939 paragraph pairs two to five positions apart.
- **Statistical significance** · Holm correction over four comparisons. 16 against 33 matches in the respective samples. Both raw and local rate comparisons have adjusted p .6366.
- **Previously known?** One equality between nearby items motivated the neighbor test. Original-script Partial Inventory and 110 source series. The related volumes are described by the Afnan Library.

### [Do copies follow different rectangle routes of six to 36 works?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md)

- **No complete fits.** Across 436 eligible pairs of series, test unbroken runs and then lists reduced to shared works.
- **Statistical significance** · Overlapping windows. Descriptive comparison only. 0 of 17,458 and 0 of 37,876. Of those, 333 and 1,532 differed by more than simple reversal.
- **Previously known?** Two orders of the Bell interchange the middle units. Original-script Partial Inventory and 110 source series. The related volumes are described by the Afnan Library.

### [Does the four-work interchange occur in actual volumes?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md)

- **A single exchange is visible in INBA 15 and 26.** BH06101 and BH10073 frame BH03851 and BH10227. The order of the inner pair differs in the related copies. There is no visible square of these works.
- **Statistical significance** · Overlapping windows. Descriptive comparison only. 4 of 1,805 unbroken four-place windows and 13 of 2,314 restricted windows fit.
- **Previously known?** Two orders of the Bell interchange the middle units. Original-script Partial Inventory and 110 source series. The related volumes are described by the Afnan Library.

### [Can a phrase comparison recover the four-part Bell example?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md)

- **Yes when ambiguous endpoints are removed.** Taking the longest disjoint phrases missed the two middle units. Removing contested words preserved four distinct blocks.
- **Statistical significance** · Calibration on the motivating example. 9, 12, 10 and 15 words. The second order was 1, 3, 2, 4.
- **Previously known?** Two orders of the Bell interchange the middle units. PI texts in BB and BH, with a positive control from two orders of the Tablet of the Bell.

### [Do recurring phrases form larger rectangles across the two collections?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md)

- **Scattered six-block examples occurred at the expected scale.** 5,621,104 joined words in 12,309 records. Restrict to distinctive matches, used once on either side. No fit in 396 primary cross-label windows outside the shared families.
- **Statistical significance** · Overlapping windows. Descriptive comparison only. 10 of 31,051 and 9 of 31,116 under two treatments of endpoints. The inversion-matched means were 10.93 and 11.01.
- **Previously known?** Two orders of the Bell interchange the middle units. PI texts in BB and BH, with a positive control from two orders of the Tablet of the Bell.

### [Do the rectangular matches follow natural boundaries or fit within 361 words?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md)

- **No compact match.** No primary fit respected rows and columns defined by paragraph divisions. Restricting both sides to short passages eliminated every candidate.
- **Statistical significance** · Overlapping windows. Descriptive comparison only. 0 of 10 primary fits respect the divisions. Compact windows gave 0 of 16,582 and 0 of 16,684.
- **Previously known?** Two orders of the Bell interchange the middle units. PI texts in BB and BH, with a positive control from two orders of the Tablet of the Bell.

### [Do the two missing names appear in reverse order in the second prayer?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md)

- **Neither forecast name occurred in place.** The four shared names do reverse, but القدرة and الغرة do not fill the proposed gaps. No further internal name remained for the weaker order test.
- **Statistical significance** · Exact forecast. 0 of 2 additions. The two prayers occur in Cambridge F.20.
- **Previously known?** Four names seen before making this prediction. BB00184 ¶10 and BB00408 ¶¶18–26.

### [Do other prayers give six names in uninterrupted reverse order?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/geometry.md)

- **No extension elsewhere.** A separate screen used both the strict marker and the shorter alternative.
- **Statistical significance** · Overlapping windows. Descriptive comparison only. 14 other strict and 35 shorter-marker comparisons.
- **Previously known?** Follow-up to a reversal among four names. PI texts in BB and BH, with a positive control from two orders of the Tablet of the Bell.

## Refrains and their transmission

Responses divide the verse without assuming that modern punctuation or the breaks in any one copy are original.

### [Are 47 responses stable across electronic paragraph divisions?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md)

- **The response sequence agrees.** The library and PI represent the text differently but have the same 24 A and 23 B. There are 95 PI paragraphs including the heading.
- **Statistical significance** · Descriptive checks on specified words and copies. 47 of 47 responses. Modern repeats at positions 25, 27 and 42.
- **Previously known?** The division into 47 verses and the responses are published. BH01447, BH11879, the Reference Library, INBA 15, 19, 26, 32, 36 and 81 and the earlier printed edition on pp. 61–64.

### [Does the shorter work give nineteen corresponding responses?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md)

- **Fifteen including the alternate wording.** Fourteen instances with ربي and one with ربك.
- **Statistical significance** · Descriptive checks on specified words and copies. 14 or 15 under the two specified readings.
- **Previously known?** The division into 47 verses and the responses are published. BH01447, BH11879, the Reference Library, INBA 15, 19, 26, 32, 36 and 81 and the earlier printed edition on pp. 61–64.

### [Can the endings of Qur’an 87 identify the order of either work?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md)

- **All controls tied.** The comparison of verse endings supplies no distinction between the orders being tested.
- **Statistical significance** · No discriminatory power. 19,999 of 19,999 matched rearrangements tied in both works.
- **Previously known?** The division into 47 verses and the responses are published. BH01447, BH11879, the Reference Library, INBA 15, 19, 26, 32, 36 and 81 and the earlier printed edition on pp. 61–64.

### [Do the fixed pairs of verse bodies balance?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md)

- **None had equal totals.** Take disjoint pairs of successive responses from the start. Compare the bodies and then add the responses. The sums of the pairs were distinct.
- **Statistical significance** · Descriptive checks on specified words and copies. 0 of 23 on either convention, one body left over.
- **Previously known?** The division into 47 verses and the responses are published. BH01447, BH11879, the Reference Library, INBA 15, 19, 26, 32, 36 and 81 and the earlier printed edition on pp. 61–64.

### [Do boundary letters in the long poem give a three-word self-reference?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md)

- **No specified self-reference.** Read initial and final letters by ten rules. The criteria require fourteen letters and three words. Only one BH record repeats both stipulated responses.
- **Statistical significance** · Descriptive checks on specified words and copies. 0 of 10. This comparison would miss a new phrase outside the list.
- **Previously known?** The division into 47 verses and the responses are published. BH01447, BH11879, the Reference Library, INBA 15, 19, 26, 32, 36 and 81 and the earlier printed edition on pp. 61–64.

### [Are three breaks in alternation marked by recurring words?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md)

- **A modern association depends on its edition.** غرتها at 25 and 42 accompanies بلى ثم بلى at 27. The chosen motifs were noticed after viewing the responses.
- **Statistical significance** · Retrospective, uncorrected for choices of motif. 11 of 1,771 type-preserving placements have some such word pattern. 614 of 1,081 body pairs share a word.
- **Previously known?** The division into 47 verses and the responses are published. BH01447, BH11879, the Reference Library, INBA 15, 19, 26, 32, 36 and 81 and the earlier printed edition on pp. 61–64.

### [Do other copies preserve the three modern breaks and the two instances of غرتها?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md)

- **None preserves the entire pattern.** The six scans and one older print have جبينها in the corresponding second position. INBA 36 is faint. Four manuscripts had a second check.
- **Statistical significance** · Witness comparison. 0 of 6 scanned copies has all three breaks. The counts range from 45 to 47.
- **Previously known?** Modern association selected before these checks. BH01447, BH11879, the Reference Library, INBA 15, 19, 26, 32, 36 and 81 and the earlier printed edition on pp. 61–64.

### [Can the full response sequence in INBA 19 predict INBA 32?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md)

- **All 47 agreed.** All five departures from alternation recur at 13, 15, 24, 26 and 41. The catalogue relates the volumes.
- **Statistical significance** · Forecast within a related transmission line. 47 of 47 including each specified repeat type.
- **Previously known?** Related copies are catalogued. The response forecast followed the first count. BH01447, BH11879, the Reference Library, INBA 15, 19, 26, 32, 36 and 81 and the earlier printed edition on pp. 61–64.

### [Does the doubled answer repeat at comparable questions elsewhere?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md)

- **No eligible second work at the main limit.** Excluding relatives and applying the stated markers left no other work with an internal comparison at 30 words. Some copies combine the question and answer.
- **Statistical significance** · Eligibility only. Additional 12 and 60 word screens recorded separately.
- **Previously known?** The division into 47 verses and the responses are published. BH01447, BH11879, the Reference Library, INBA 15, 19, 26, 32, 36 and 81 and the earlier printed edition on pp. 61–64.

### [Is the unanimous run of eight longer than expected?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/refrains.md)

- **It weakens when shared changes move together.** All nine versions agree at 28–35 under the main readings. Omitting uncertain responses shortens the longest confirmed run to five.
- **Statistical significance** · The joint comparison accounts for shared changes. Separate changes p .00962. Of 7,560 joint placements, 69 also keep each row total and 12 of those have a run of eight or more, p .174.
- **Previously known?** The division into 47 verses and the responses are published. BH01447, BH11879, the Reference Library, INBA 15, 19, 26, 32, 36 and 81 and the earlier printed edition on pp. 61–64.

## Citations and one-letter changes

A match between inventory labels can be an explicit quotation or editorial apparatus. Check the shared-interval list before choosing holdouts.

### [Can the order of distinctive phrases recover a named citation?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md)

- **A direct reference to the Persian Bayán agrees.** Across the author labels, 70 forward chains outside shared families come from 49 pairs. Four more occur inside families. The longest under the core filter points to VI.8.
- **Statistical significance** · Descriptive audit. Repeated passages are not independent trials. 253 words in 26 blocks. BH00008 ¶146 gives the source explicitly. No core chain outside families in reverse.
- **Previously known?** The source is stated in the receiving work. Partial Inventory BB and BH texts, the specified Tanzil filter and the verified printed pages listed in the report.

### [Does an automatic speaker cue identify these parallels?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md)

- **63 of 70 have a nearby cue.** Inspecting the remaining seven finds editorial remarks, quoted prayers, commentary and a known attribution problem. Two records with a 120-word overlap already point to the same translation.
- **Statistical significance** · Descriptive audit. Repeated passages are not independent trials. 38 preceding words on the BH side. All seven unmarked cases reviewed separately.
- **Previously known?** Study of quotations prompted by the grid search. Partial Inventory BB and BH texts, the specified Tanzil filter and the verified printed pages listed in the report.

### [What explains a later Tablet within an inventory record labelled BB?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md)

- **The printed history quotes both.** BB00322 ¶9 contains three blocks from BH00354 ¶13. The preceding page context explicitly introduces the borrowed text.
- **Statistical significance** · Attribution boundary checked directly. 65 matched words. The relevant printed page is 142, PDF 154.
- **Previously known?** The printed source introduces the quotation. History III, inventory records and the Tablet of Vafá in the Reference Library.

### [How far beyond a match do the two texts continue in the same words?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md)

- **No twelve-word continuation.** Two forward chains agree for seven and eleven extra words inside reused quotations. All six extensions of isolated runs come from the same BB paragraph.
- **Statistical significance** · Descriptive audit. Repeated passages are not independent trials. At 6, 12 and 19 further words, 2, 0 and 0 of 70 chains and 6, 0 and 0 of 31 isolated matches.
- **Previously known?** Study of quotations prompted by the grid search. Partial Inventory BB and BH texts, the specified Tanzil filter and the verified printed pages listed in the report.

### [Do changes inside a quotation keep the same value?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md)

- **No exact equality for distinct letter counts.** A comparison between the two gaps requires different letter histograms. The result also holds after separate diagnostic spelling normalizations.
- **Statistical significance** · No excess. Low expected count. 0 of 182 gaps and 0 of 168 distinct comparisons. Matched mean .53 in 9,999 draws.
- **Previously known?** Study of quotations prompted by the grid search. Partial Inventory BB and BH texts, the specified Tanzil filter and the verified printed pages listed in the report.

### [Which passages could enter both sides of a future holdout?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md)

- **203 paragraph locations flagged.** The index includes both definitions of an aligned block, isolated matches and shared families. Some positions are counted in both methods.
- **Statistical significance** · Lower bound on overlap. 225 entries, 786 blocks and 11,527 verified paired word positions.
- **Previously known?** Reproducibility and source audit. Partial Inventory BB and BH texts, the specified Tanzil filter and the verified printed pages listed in the report.

### [Do spellings outside the matched paragraphs predict 360 or 361?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md)

- **All four decisive record majorities agreed.** Exclude the 203 marked paragraphs. Two BB records favor the shorter spelling, two BH records the longer. BH00373 abstains.
- **Statistical significance** · Observed after selecting the spelling contrast. Other uses were 13 to 0, 8 to 0, 0 to 98, 0 to 3 and 0 to 0.
- **Previously known?** Five near gaps differ by the spelling of Kull-i-Shay’ and one contains the same change in a longer expression. Partial Inventory BB and BH texts, the specified Tanzil filter and the verified printed pages listed in the report.

### [Does the record preference also work with five words of matching context on each side?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md)

- **Twelve correct and four abstentions.** After excluding all five motivating records and shared families, only two cross-author contexts remain. One agrees in spelling and one differs.
- **Statistical significance** · Related documents. No independent-trials p value. 12 of 16 occurrences have decisive forecasts, all correct. At three flanking words, 30 correct and six abstentions.
- **Previously known?** Five near gaps differ by the spelling of Kull-i-Shay’ and one contains the same change in a longer expression. Partial Inventory BB and BH texts, the specified Tanzil filter and the verified printed pages listed in the report.

### [Does this occurrence identify a change in the counting rule?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/passages.md)

- **Another edition of the same Báb passage has the long form.** BB00078 ¶16 has a short form where a second publication and a printed quotation have the long form. A small handwritten mark is insufficient to choose a digital representation.
- **Statistical significance** · Evidence for variation by edition. 360 and 361 under the specified seated-hamza convention. Two uncertain images kept separate.
- **Previously known?** Five near gaps differ by the spelling of Kull-i-Shay’ and one contains the same change in a longer expression. PI, Ocean of Lights, Kitáb-i-Badí‘ p. 103, Bayanic prayer 102 and Kashf al-Ghiṭá’ appendix.

## The nineteen signs in two circular designs

Recover positions with the letters hidden. Then check whether the positions specify the content. Some drawings may derive from one object.

### [Do the three streams of separated letters occupy radial rows?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **The Afnán plate shows three rows of nineteen.** The expansions match exactly. The joined versions are in editorial brackets in PI, with no second copy in the diagram.
- **Statistical significance** · Selected diagrams and related witnesses. Independence unestablished. 3 of 3 location calls. All three have 19 letters.
- **Previously known?** Known talismanic designs and a previously noted attribution question. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Is the skipped paragraph a list of nineteen numerals?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **The omitted material denotes graphics.** The catalogue skip refers to bands three through five. The omitted paragraph does not provide the proposed numerical key.
- **Statistical significance** · Eligibility only. No list of numbers available at that point.
- **Previously known?** Known talismanic designs and a previously noted attribution question. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Does the other eight-band image have the forecast names and wording?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **Guided comparison supports the layout.** The letter shapes are compatible with the invocation, names and Q 1.6. A reader who already knows the answer can overread damaged cells.
- **Statistical significance** · Prior wording visible during comparison. 2, 8 and 4 uncertain positions respectively in the three streams. Four of the 19 whole names also flagged.
- **Previously known?** Known talismanic designs and a previously noted attribution question. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Do three middle triangles and three hooks identify the same four positions in Cambridge?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **The four forecast locations agree.** From the outer start, the triangles fall at 12, 13 and 16, the hooks at 19. One of 38 orientations keeps all three triangles.
- **Statistical significance** · Selected landmarks. Both designs previously studied. 4 of 4. The graphic row is fourth in one design and fifth in the other.
- **Previously known?** MacEoin’s Appendix III already prints an ordered series. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Can masked readers locate the other fifteen signs after separate shuffles?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **One perfect placement and two single exchanges.** Three AI readers in the same model family compared shuffled signs. Two saw the folded example in different orders. The third compared the Afnán plate.
- **Statistical significance** · Against random pairing of supplied signs only. 13, 15 and 13 correct out of 15. Of 15! assignments 106 have at least 13 fixed places. Largest adjusted p at most 1.63 × 10⁻¹⁰.
- **Previously known?** Known signs. Shuffled comparison designed for this study. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Can the sign assignments put supplied letters back in order?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **One reader restored all 57 letters.** Attach previously transcribed letters after assigning signs and replace four known landmarks. The two single swaps have different effects on repeated letters.
- **Statistical significance** · Reassembly conditional on the given words. 53 of 57, 57 of 57 and 51 of 57 across three rows. No unseen letter supplied.
- **Previously known?** Known talismanic designs and a previously noted attribution question. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Does a sign transfer the same letter to the other design?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **Every place in the six-name line changes.** Both have فرد, beginning at 1 and 8 respectively. Matching names do not keep a fixed position.
- **Statistical significance** · Selected diagrams and related witnesses. Independence unestablished. 0 of 19 equal letters in the name row. No rotation or reflection exceeds six agreements. The invocations share 11 of 19.
- **Previously known?** Known talismanic designs and a previously noted attribution question. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Do the four checked witnesses of the prescription show the sign list there?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **No comparable list visible at that locus.** The images contain the instruction about the letters. None displayed the whole drawn key at the specified point.
- **Statistical significance** · Missing illustration at the locus. Asrár IV p. 116, INBA 14 p. 33, INBA 69 p. 148 and Berlin image 148. Other locations remain open.
- **Previously known?** Known talismanic designs and a previously noted attribution question. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Does the related letter identify the pictured design by its passages?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **No section matched.** The number of repetitions was known. The four other epithets helped select the instructions and cannot count as a new forecast.
- **Statistical significance** · Fixed text comparison. 0 of 4 literal sections in BH11677.
- **Previously known?** Known talismanic designs and a previously noted attribution question. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Are the rim sectors equal units of five words?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **The lengths are unequal.** With the detached conjunction counted separately there are 91 units. Joining it gives 77.
- **Statistical significance** · Selected diagrams and related witnesses. Independence unestablished. 356 letters across 19 sectors. Ranges of 1–8 words and 3–37 letters.
- **Previously known?** Known talismanic designs and a previously noted attribution question. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Do the two numerical grids confirm the proposed paired reading?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **One reading remains doubtful.** هو الحافظ gives 1,031. Two masked readings favored 1,021 on the left. On the right 1,114 is plausible and prescribed elsewhere.
- **Statistical significance** · Repeated cells difficult to read. Both left readings retained. The right number occurs explicitly in BB00032 ¶77.
- **Previously known?** Known talismanic designs and a previously noted attribution question. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Are the eight-band sequences repeated in other records?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **Only parts recur.** The complete row of 19 names, rim and new six names occur here alone in the chosen spelling. The opening formula is common.
- **Statistical significance** · Selected diagrams and related witnesses. Independence unestablished. 49 BH occurrences of the invocation. BH05267 ¶3 has names 5–8 without the repeated هو.
- **Previously known?** Known talismanic designs and a previously noted attribution question. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Do five or more separate letters expand exactly into adjacent words elsewhere?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **One other complete expansion.** AB03527 ¶9 writes the name before its nine letters. No one-letter near misses under the stated rule.
- **Statistical significance** · Corpus screen. One other case across BB, BH and AB.
- **Previously known?** Expansion observed in the motivating record. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

### [Can fixed markers in other texts reconstruct the new six names?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/circles.md)

- **No independent sequence within two changes.** The rule recovered the older six in the Báb’s prayers. Looking only for و missed the initial case in ¶73. The second ring’s initials and finals failed too.
- **Statistical significance** · Tests of specified sequences. Three BB records give the older names explicitly. Eight BH records contain the first three new names as words, none all six.
- **Previously known?** Positive control from the six prayers. BB00381, the Afnán plate, the folded drawing, Cambridge illustration and catalogue, and the Báb’s instructions BB00032.

## Letter pairs and numerical addresses in the circles

Reproduction of the earlier spokes calculation and transfer to the second design. Distinguish retrieval from supplying an unknown number.

### [Do the two lettered rows in the seven-band drawing distinguish nineteen positions?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **All nineteen pairs and sums differ.** Add the invocation and the six names position by position. No specified name or expression agrees numerically with its sum at the same place in any of six comparisons.
- **Statistical significance** · Descriptive comparison on an existing example. 2 of 38 orientations, 64 of 720 name orders and 64,555 of 99,999 alternative alphabets gave distinct sums.
- **Previously known?** An earlier project calculation is rechecked here. Cambridge seven-band drawing, eight-band BB00381 comparison, the earlier project’s spokes test and the Báb’s list in BB00032.

### [Are all nineteen pairs and sums also distinct in the eight-band design?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **Three positions have the same pair.** At 4, 10 and 16 the invocation and six names have ا and د. Each pair sums to five under this alphabet and repeats under every alphabet.
- **Statistical significance** · Fixed transfer test. 17 pairs and 17 totals.
- **Previously known?** An earlier project calculation is rechecked here. Cambridge seven-band drawing, eight-band BB00381 comparison, the earlier project’s spokes test and the Báb’s list in BB00032.

### [Do the same signs keep their numerical sums across designs?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **Zero in the expected places.** No agreement even modulo 19. The multisets also differ. At the specified positions no second-band name treatment or rim total supplies the proposed number.
- **Statistical significance** · Descriptive comparison on an existing example. 0 of 19 for both the sum and residue. No rim orientation produced a full solution.
- **Previously known?** An earlier project calculation is rechecked here. Cambridge seven-band drawing, eight-band BB00381 comparison, the earlier project’s spokes test and the Báb’s list in BB00032.

### [Does a third band restore distinct sums?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **Nineteen triples have only seventeen sums.** Between rows 6 and 8 there are 17 sums and between 7 and 8 there are 18. The full triples collide at 6 and 7, then 12 and 16.
- **Statistical significance** · Descriptive comparison on an existing example. 632 of 1,444 rigid comparisons and 4,741 of 12,154 substitute expressions achieve 19 different totals.
- **Previously known?** An earlier project calculation is rechecked here. Cambridge seven-band drawing, eight-band BB00381 comparison, the earlier project’s spokes test and the Báb’s list in BB00032.

### [Why does a printed title equal the sum of the last line?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **Both can give 1,073.** دعای حفظ and Q 1.6 coincide under written letters. Other spellings and doubled consonants change the answer. The title is editorially transmitted.
- **Statistical significance** · Post-selection. No global significance or title provenance established. 5 of 99,999 alphabets for that pair and 113 for any pair of nine units. Broad local plus-one rate .00114.
- **Previously known?** An equality noticed in the printed caption after inspecting the object. Cambridge seven-band drawing, eight-band BB00381 comparison, the earlier project’s spokes test and the Báb’s list in BB00032.

### [Do the Báb’s purpose clauses also supply their answers by sum?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **No direct equality.** The third purpose لطلب الهداية gives 127. Alternate manuscript readings are reported separately.
- **Statistical significance** · Descriptive comparison on an existing example. 0 of 20 purposes. No explicit 1,073 in the digit and spelled forms searched across BB, BH and AB.
- **Previously known?** An equality noticed in the printed caption after inspecting the object. Cambridge seven-band drawing, eight-band BB00381 comparison, the earlier project’s spokes test and the Báb’s list in BB00032.

### [Does 1,073 with the first, tenth and last letters identify the known verse?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **Two candidates remain.** Q 1.6 and words 14–17 of Q 49.13 share their total and precisely these three letters. Requiring three words separates them but assumes a further boundary.
- **Statistical significance** · Exact enumeration. 12,154 distinct nineteen-letter spans. 13 match the number and 87 match the three positions. Two match both.
- **Previously known?** A known inscription supplies the numerical and letter clues for a retrieval benchmark. Pinned Tanzil Simple 1.1 and the Báb’s prescribed choices with their variants, compared with PI in the original script.

### [How much information do the total and three letters usually provide?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **12,080 of 12,154 candidates are unique.** 37 pairs remain. Requiring the number of words leaves 20 ambiguous candidates. With double consonants counted twice there are 83 ambiguous candidates in 11,808.
- **Statistical significance** · Measures lookup capacity with information from the target. 37 pairs against mean 27.46, p .09772 in 99,999 draws.
- **Previously known?** A known inscription supplies the numerical and letter clues for a retrieval benchmark. Pinned Tanzil Simple 1.1 and the Báb’s prescribed choices with their variants, compared with PI in the original script.

### [Are those three positions privileged in the smaller circle list?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **All 969 triples work with sums.** Only two of 23 alternatives have the same sum, 836. Their letters differ at all 19 places. A single arbitrary position breaks the tie.
- **Statistical significance** · No discriminating power among slot choices. The nominated slots without the sums distinguish 19 of 23. Only 14 exact spellings occur in the full bank.
- **Previously known?** A known inscription supplies the numerical and letter clues for a retrieval benchmark. Pinned Tanzil Simple 1.1 and the Báb’s prescribed choices with their variants, compared with PI in the original script.

### [Does Bahá’u’lláh use both readings with sum 1,073?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **Both strings occur, with different boundaries.** The Seven Valleys treats Q 1.6. BH02026 and BH07424 both precede the other fragment with إن. That yields 21 letters and 51 extra points.
- **Statistical significance** · Known quotations. No record in the literal screen gives both alternatives together.
- **Previously known?** A known inscription supplies the numerical and letter clues for a retrieval benchmark. Pinned Tanzil Simple 1.1 and the Báb’s prescribed choices with their variants, compared with PI in the original script.

### [Can the nominated slots identify nineteen-letter matches in other works better than arbitrary triples?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **Most triples performed at least as well.** Remove extensions into a verse. In BH the number alone identifies two of 92 distinct matches. Adding the slots identifies 89.
- **Statistical significance** · Comparison with all triples. 965 of 969 triples did as well in BH, 772 in BB and 968 in AB. There were 202, 92 and 76 distinct matches respectively in BB, BH and AB.
- **Previously known?** A known inscription supplies the numerical and letter clues for a retrieval benchmark. Pinned Tanzil Simple 1.1 and the Báb’s prescribed choices with their variants, compared with PI in the original script.

### [Can the total retrieve a different occurrence outside the work family?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **A single repeated formula dominates.** BH had 623 correct unique returns in 684 phrase-family cases, 424 from the same formula. BB had 536 in 710.
- **Statistical significance** · Dependent occurrences in a restricted library. 34 distinct correct phrases in BH and 54 in BB. The required number was taken from the known target.
- **Previously known?** A known inscription supplies the numerical and letter clues for a retrieval benchmark. Pinned Tanzil Simple 1.1 and the Báb’s prescribed choices with their variants, compared with PI in the original script.

### [Does a nearby written number independently supply the phrase total?](https://github.com/empyrien/wordofgod/blob/16ebc783aea11ef797c78e5d1430f685038c6a34/research/alignments/numbers.md)

- **No matching digits.** Check the same and neighboring paragraphs, with and without bracketed material. Number words and allusions remain separate questions.
- **Statistical significance** · Fixed local search. 22 of 1,451 BB and 133 of 700 BH occurrences had nearby digits. No match.
- **Previously known?** A known inscription supplies the numerical and letter clues for a retrieval benchmark. Pinned Tanzil Simple 1.1 and the Báb’s prescribed choices with their variants, compared with PI in the original script.

## Nineteen checks on a row of names

An omitted name, a repeated mīm and different versions of the second row.

### [Can every expanded position be checked two ways in the commentary?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/names.md)

- **All nineteen positions agree.** The named letters and initials of the attached terms after article removal each recover the six names in order.
- **Statistical significance** · Descriptive comparison of connected witnesses. 19/19 in each stream, 800 in total.
- **Previously known?** Six known names are expanded in the Báb’s prayer and commentary. The Arabic expansion and shorter translation were already visible. BB00032 ¶¶67–73, Asrár IV, INBA 14 and 69, Berlin Ms. or. oct. 3655, MacEoin and BB00381.

### [Which three positions are absent in the short English list?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/names.md)

- **The attached words resolve two indistinguishable mīms.** Three images and the source in print preserve positions ten through twelve. The difference is one complete name, حكم.
- **Statistical significance** · Descriptive comparison of connected witnesses. 800 − 732 = 68. Deleting 9–11 or 10–12 produces identical letters. Only one deletion agrees with the attached words.
- **Previously known?** Six known names are expanded in the Báb’s prayer and commentary. The Arabic expansion and shorter translation were already visible. BB00032 ¶¶67–73, Asrár IV, INBA 14 and 69, Berlin Ms. or. oct. 3655, MacEoin and BB00381.

### [Does the next list of names spell the full opening formula in every version?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/names.md)

- **One printed list does.** The order differs at six and seven. Taking the vocative as an initial at both sites merely moves a miss in Cambridge.
- **Statistical significance** · Descriptive comparison of connected witnesses. Main initials give Asrár 19/19, Cambridge 18, PI 16. Using yāʾ at both calls gives Cambridge 18 and PI 17.
- **Previously known?** Six known names are expanded in the Báb’s prayer and commentary. The Arabic expansion and shorter translation were already visible. BB00032 ¶¶67–73, Asrár IV, INBA 14 and 69, Berlin Ms. or. oct. 3655, MacEoin and BB00381.

### [Does the rule for name initials recover a stream in the eight-band drawing?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/names.md)

- **One agreement with each local row.** The known formula gives two agreements. Neither orientation and no rotation gives five on the initials.
- **Statistical significance** · Descriptive comparison of connected witnesses. 1/19 at the stated start against each of three inscriptions.
- **Previously known?** Six known names are expanded in the Báb’s prayer and commentary. The Arabic expansion and shorter translation were already visible. BB00032 ¶¶67–73, Asrár IV, INBA 14 and 69, Berlin Ms. or. oct. 3655, MacEoin and BB00381.

### [Is the equality of the first two letters of the calls an instruction to exchange them?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/names.md)

- **The equation holds at a chosen boundary.** Both هو and يا have value eleven. The whole يا ذا counts 712. No explicit instruction emerged in the co-occurrence search.
- **Statistical significance** · Descriptive comparison of connected witnesses. 232 paragraph flags. 33, 16 and seven runs of four or more calls in BB, BH and AB. Only the two known records matched four consecutive reference names.
- **Previously known?** Six known names are expanded in the Báb’s prayer and commentary. The Arabic expansion and shorter translation were already visible. BB00032 ¶¶67–73, Asrár IV, INBA 14 and 69, Berlin Ms. or. oct. 3655, MacEoin and BB00381.

## Comparing nineteen signs with an Iranian medical book

The illustrated lithograph is an external control on specificity.

### [Do all four predicted landmarks recur in the medical lithograph?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/savuj.md)

- **Two broad matches.** There is a tall peak at 12 with a different stroke arrangement, and three hooks at 19. Positions 13 and 16 lack the forecast peaks.
- **Statistical significance** · Shared visual tradition is a sufficient explanation. No words are inferred from a mark. Two of four broad features. Smaller humps instead at 11 and 18.
- **Previously known?** The Tehran cholera treatise was identified from a modern history of medicine. The presence of an illustration and nineteen signs was known. Sāvujī, Tehran lithograph of 1853, folio 146 in Ghajarjazi figure 1. Cambridge and folded comparison images.

### [Can readers pair fifteen shuffled signs with the medical illustration?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/savuj.md)

- **The order travels outside the comparison drawings.** Three AI readers share seven exact matches. All three send 14 to 18. No other rotation or reflection gives more than two correct pairs.
- **Statistical significance** · Exact uniform-bijection comparison on the same related images. No inference about authorship. 10, 9 and 9 out of 15. Largest Holm-adjusted p .000002251 across three readers.
- **Previously known?** The Tehran cholera treatise was identified from a modern history of medicine. The presence of an illustration and nineteen signs was known. Sāvujī, Tehran lithograph of 1853, folio 146 in Ghajarjazi figure 1. Cambridge and folded comparison images.

### [Can the small Ankara and Konya reproductions verify the eleven distinctive position checks?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/savuj.md)

- **Stroke detail insufficient.** The four specific landmarks and the seven comparisons with unanimous earlier matches could not all be read securely.
- **Statistical significance** · Shared visual tradition is a sufficient explanation. No words are inferred from a mark. No additional shuffled trial.
- **Previously known?** The Tehran cholera treatise was identified from a modern history of medicine. The presence of an illustration and nineteen signs was known. Sāvujī, Tehran lithograph of 1853, folio 146 in Ghajarjazi figure 1. Cambridge and folded comparison images.

## The innermost line in three comparison figures

Test recognition on shuffled handwriting separately from forecasting another plate.

### [Which nineteen-letter Qurʾānic line best fits the Tehran image?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/an-am.md)

- **The beginning of 6:122 leads alone.** Two readers received shuffled cells without the chapter clue. Each independently selected this phrase by the score.
- **Statistical significance** · Family of 22 ordered-position comparisons, conditional on the existing candidate bank. Eight calls disagree. 14/19 and 13/16. Pooled 27/35 versus 17 for the runner-up among 12,152 letter streams. Zero of 9,999 shuffled maxima matched, Holm .0022.
- **Previously known?** The investigator had seen the Tehran opening and a chapter clue. A later manual and a circulating table already give the formula. Ghajarjazi Fig. 1, Çakın supplementary plate, Tanzil Simple 1.1, BB and BH original-language inventory.

### [How much of the Tehran inscription would identify the phrase in the bank?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/an-am.md)

- **A fifth letter resolves the initial ambiguity.** The first four alone give 43:18 and 6:122. Adding the last instead of the fifth also selects 6:122.
- **Statistical significance** · A reconstruction of known text from existing writing. The source clue preceded this comparison. 12,154 whole-word strings, 12,152 letter streams at 13,180 locations.
- **Previously known?** The investigator had seen the Tehran opening and a chapter clue. A later manual and a circulating table already give the formula. Ghajarjazi Fig. 1, Çakın supplementary plate, Tanzil Simple 1.1, BB and BH original-language inventory.

### [Would both new figures show the complete four-word forecast in the same positions?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/an-am.md)

- **Neither complete line recovered.** Ankara has 332 better letter streams on primary calls. Konya has 8,361. Broader alternatives improve Ankara but change the criterion.
- **Statistical significance** · A reconstruction of known text from existing writing. The source clue preceded this comparison. 7/54 and 1/54 primary calls for 6:122. No complete readings.
- **Previously known?** The investigator had seen the Tehran opening and a chapter clue. A later manual and a circulating table already give the formula. Ghajarjazi Fig. 1, Çakın supplementary plate, Tanzil Simple 1.1, BB and BH original-language inventory.

### [Can image similarity distinguish the two chapter-six rivals?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/an-am.md)

- **Only Tehran passes calibration.** Known outer rows could be measured in Tehran. A favorable Konya cross-row result cannot repair failed calibration.
- **Statistical significance** · Exploratory Holm across 15 tests, using the same images. Tehran calibration and both 6:122 comparisons Holm .00015 each. Ankara and Konya calibration .91112 and 1.
- **Previously known?** The investigator had seen the Tehran opening and a chapter clue. A later manual and a circulating table already give the formula. Ghajarjazi Fig. 1, Çakın supplementary plate, Tanzil Simple 1.1, BB and BH original-language inventory.

### [Do the actual passages in Bahá’u’lláh continue after these nineteen letters?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/an-am.md)

- **All three continue the known verse.** The Báb’s staged text has no exact match. No instruction there places this verse in the drawing.
- **Statistical significance** · A reconstruction of known text from existing writing. The source clue preceded this comparison. BH00330 ¶17, BH00012 ¶70 and BH00002 ¶130. Three out of three continue with the Qurʾānic wording.
- **Previously known?** The investigator had seen the Tehran opening and a chapter clue. A later manual and a circulating table already give the formula. Ghajarjazi Fig. 1, Çakın supplementary plate, Tanzil Simple 1.1, BB and BH original-language inventory.

## Reconstructing the Ankara line sum

A comparison object outside the Writings. The supplied word bank is separate from the digit fit.

### [Is the proposed sum directly legible in the Ankara square?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/square.md)

- **Only one complete line.** All three readers identify 600 in the upper left. The remaining readings disagree on many digits.
- **Statistical significance** · Comparison within specified families of magic squares, conditional on the corner and the recorded calls. 1 of 30 uncorrected lines totals 2,370. A fit constrained in advance to that value has 416 candidates.
- **Previously known?** The Ankara corner and candidate verse were known before fitting. Reversing the fit removes the target sum from the computation. Ankara 06 Hk 437/4 in Çakın, p. 295, and Çelebi on constructing squares.

### [Can the readings choose the line sum without seeing a verse?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/square.md)

- **One best square and sum on three scores.** Among consecutive numbers and sets with one extra step, the matrix wins on entries, suffixes and individual low digits.
- **Statistical significance** · Common cell shuffles allow the full search. These scores share observations. The digits are reconstructed. 18,752 squares and 64 sums. Best 9, 22 and 64 versus next 6, 16 and 54. Shuffle hits 0, 1 and 0 of 9,999, Holm .0003 each.
- **Previously known?** The Ankara corner and candidate verse were known before fitting. Reversing the fit removes the target sum from the computation. Ankara 06 Hk 437/4 in Çakın, p. 295, and Çelebi on constructing squares.

### [Which parts of the Ankara fit depend on a particular reader or corner?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/square.md)

- **Lower digits survive, hundreds need an anchor.** Withhold each of the other cells in turn. Withholding the most confident reader removes the whole-entry evidence. Both low-digit scores retain the unique square.
- **Statistical significance** · Comparison within specified families of magic squares, conditional on the corner and the recorded calls. 15 omissions per rule. With all 100 shifts and corner hidden, sum is 370 modulo 400.
- **Previously known?** The Ankara corner and candidate verse were known before fitting. Reversing the fit removes the target sum from the computation. Ankara 06 Hk 437/4 in Çakın, p. 295, and Çelebi on constructing squares.

### [Does the square alone determine which verse to read?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/square.md)

- **Two counting methods lead to different verses.** Subtracting the two known rings gives 784 and selects 6:122 within chapter six. Taking the line alone selects 6:99. Both start and end alike.
- **Statistical significance** · Candidate counts after a known chapter cue. The primary Ankara letter calls favor neither reliably. Seven candidates versus four before the chapter filter, one each afterwards. The second letter would distinguish them.
- **Previously known?** The Ankara corner and candidate verse were known before fitting. Reversing the fit removes the target sum from the computation. Ankara 06 Hk 437/4 in Çakın, p. 295, and Çelebi on constructing squares.

## Which other centres and inscriptions follow suit?

Separate tests for another legible design, a different kind of centre and an unresolved inscription.

### [Do other clear squares count the three rings together?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/centres.md)

- **Four fit the last phrase alone, none the combined value.** All rows, columns and diagonals in each example agree. All seven share a single order of ranks.
- **Statistical significance** · The manual examples are related. Their sums test transfer of a specific counting rule. 70 exact lines. Differences from last phrase +10, 0, +520, 0, 0, −54, 0. None equals +1,586.
- **Previously known?** The manual’s 784 and two anomalous values were known. The Báb’s central instructions and album had been seen. Çelebi pp. 330–352, BB00032, the Bayanic album, the eight-band drawing and the two Ottoman plates in Çakın.

### [Does 1,233 select the actual phrase on the manual page from the Báb’s twenty?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/centres.md)

- **The sixteenth phrase was correct.** Before checking the surrounding label the unique list answer was 48:1. We abstained for 624.
- **Statistical significance** · The limited list was supplied by the investigator. Only one reading was called. 1/1 forecast and one abstention. Nine candidates in the larger bank at 1,233.
- **Previously known?** The manual’s 784 and two anomalous values were known. The Báb’s central instructions and album had been seen. Çelebi pp. 330–352, BB00032, the Bayanic album, the eight-band drawing and the two Ottoman plates in Çakın.

### [Does the unlabelled sign strip establish a shift in the next drawing?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/centres.md)

- **Proposed shift missed.** Beginning with the three hooks suggested 19 then 1 through 18. The drawing anchored on bāʾ does not support the shift.
- **Statistical significance** · The manual examples are related. Their sums test transfer of a specific counting rule. One specified rotation failed.
- **Previously known?** The manual’s 784 and two anomalous values were known. The Báb’s central instructions and album had been seen. Çelebi pp. 330–352, BB00032, the Bayanic album, the eight-band drawing and the two Ottoman plates in Çakın.

### [Do seven previously read Bábí album examples contain measurable Ankara-like centres?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/centres.md)

- **A repeated motif instead.** The plate predictions were retained. None supplied sixteen distinct numerical entries in a square.
- **Statistical significance** · No arithmetic trial available. Zero eligible centres among seven plates.
- **Previously known?** The manual’s 784 and two anomalous values were known. The Báb’s central instructions and album had been seen. Çelebi pp. 330–352, BB00032, the Bayanic album, the eight-band drawing and the two Ottoman plates in Çakın.

### [Can either numerical rule account for the Báb’s specified centres?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/centres.md)

- **Neither count gives the prescribed number.** The earlier example repeats 1114. In the other design 1,073 and 2,745 fail to explain the competing central readings.
- **Statistical significance** · Restricted number and context search. 31, 107 and 91 paragraph candidates in BB, BH and AB. The only explicit numeral hit was the known 1114 in BB00032 ¶77.
- **Previously known?** The manual’s 784 and two anomalous values were known. The Báb’s central instructions and album had been seen. Çelebi pp. 330–352, BB00032, the Bayanic album, the eight-band drawing and the two Ottoman plates in Çakın.

### [Does allowing one omission on each side help read the Konya ring?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/centres.md)

- **A different known verse becomes the best candidate.** The fifth entry from the Báb’s list, 20:111 without initial wāw, leads alone in all three sets of calls. It was noticed before this broader comparison.
- **Statistical significance** · A retrospective candidate with a nonunique alignment, even after charging shuffles for optimizing the gap. 17 in fixed order, 30 with a gap. Holm .0012 across twelve shuffled comparisons. Twelve tied gap placements. Seven adjacent exchanges retain the maximum.
- **Previously known?** The manual’s 784 and two anomalous values were known. The Báb’s central instructions and album had been seen. Çelebi pp. 330–352, BB00032, the Bayanic album, the eight-band drawing and the two Ottoman plates in Çakın.

## Fifteen letters in the question and answer

Distinguish a tentative reading of a circle’s name from a claim to know its mechanism.

### [Do other images name the circle for extracting an answer?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/question.md)

- **One hand suggests a group of four letters.** The uprights and lower point differ from the inventory reading. Readers given the isolated writing did not independently agree on الايقغية.
- **Statistical significance** · Manuscript question open. Two further images, no consensus. Eight group-word and 22 question-and-answer paragraph flags.
- **Previously known?** The question, the exact answer, 96 possible reassignments and earlier printed reading were known. The name of the circle is disputed. BB00003 ¶5285, INBA 29, Bayanic E 71, manuscript scan 452 and the example in BB00506 ¶11.

### [Can the fifteen nonempty combinations of four places reorder the answer?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/question.md)

- **No exact order.** No permutation of four places and no invertible binary linear map reproduces all fifteen letters.
- **Statistical significance** · No match survives Holm correction across thirteen optimizations on 9,999 shuffled arrangements. 5/15 for 24 coordinate orders. 8/15 for 20,160 linear maps against mean 8.57, raw p .9676.
- **Previously known?** The question, the exact answer, 96 possible reassignments and earlier printed reading were known. The name of the circle is disputed. BB00003 ¶5285, INBA 29, Bayanic E 71, manuscript scan 452 and the example in BB00506 ¶11.

### [Do letter-compatible maps preserve the geometry of nearby positions?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/question.md)

- **Fourteen of 28 edges at best.** The observed maximum is ordinary when all 96 possible assignments get the same freedom under shuffling.
- **Statistical significance** · No match survives Holm correction across thirteen optimizations on 9,999 shuffled arrangements. 14 retained neighbor pairs versus mean 11.42, raw p .1021, adjusted 1.
- **Previously known?** The question, the exact answer, 96 possible reassignments and earlier printed reading were known. The name of the circle is disputed. BB00003 ¶5285, INBA 29, Bayanic E 71, manuscript scan 452 and the example in BB00506 ¶11.

### [Can a circular alphabetic sort reproduce the fifteen-letter answer?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/question.md)

- **At most five letters agree.** Every allowed start and both directions were tried under both orders of letters.
- **Statistical significance** · No match survives Holm correction across thirteen optimizations on 9,999 shuffled arrangements. 4/15 in abjad order and 5/15 in decimal groups.
- **Previously known?** The question, the exact answer, 96 possible reassignments and earlier printed reading were known. The name of the circle is disputed. BB00003 ¶5285, INBA 29, Bayanic E 71, manuscript scan 452 and the example in BB00506 ¶11.

### [Does a dated question verify the proposed 698-day interval?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/question.md)

- **No independent starting date.** A proposed identification and the date 1 August 1849 give dates to look for in the record.
- **Statistical significance** · These are implied dates, not confirmed dates of writing. 3 September 1847 elapsed, 4 September inclusive.
- **Previously known?** The question, the exact answer, 96 possible reassignments and earlier printed reading were known. The name of the circle is disputed. BB00003 ¶5285, INBA 29, Bayanic E 71, manuscript scan 452 and the example in BB00506 ¶11.

## A repeated ten and the ends of a title

How much order comes from numbers and how much from a supplied lexicon?

### [Do two readings of a repeated ten preserve the listed sequence?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/two-scales.md)

- **Only keeping the last yāʾ gives the five letters.** Dropping the first yāʾ takes the ordinary name to 1,010 while preserving the order printed in PI. A second edition has a gap.
- **Statistical significance** · A reconstruction conditioned on the names, their endpoints and the supplied vocabularies. 1,020 for شيخ علي. The surviving list ش خ ع ل ي has value 1,010.
- **Previously known?** The correspondence between Shaykh ʿAlí and ʿAẓím at 1,020 is published. Both titles were visible. BB00047 and BB00288, with those records excluded from vocabulary comparisons.

### [Where can a repeated ten be restored in the five-letter inventory?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/two-scales.md)

- **Only one spelling is attested.** One restored letter, allowing all one- and two-token spellings in the other texts, leaves شيخ علي. Some occurrences are ambiguous in context.
- **Statistical significance** · A reconstruction conditioned on the names, their endpoints and the supplied vocabularies. Six insertion positions yield five strings. BB 3, BH 12 and AB 17 joined or separate matches.
- **Previously known?** The correspondence between Shaykh ʿAlí and ʿAẓím at 1,020 is published. Both titles were visible. BB00047 and BB00288, with those records excluded from vocabulary comparisons.

### [Does the sum of the title and its two endpoints identify one word?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/two-scales.md)

- **عظيم remains alone in each vocabulary.** Arithmetically there are still two orders for the middle letters. The vocabularies distinguish them.
- **Statistical significance** · A reconstruction conditioned on the names, their endpoints and the supplied vocabularies. 1,078 four-letter strings at 1,020. The unrestricted-length counts are 45, 41 and 37 before endpoints. One each afterwards.
- **Previously known?** The correspondence between Shaykh ʿAlí and ʿAẓím at 1,020 is published. Both titles were visible. BB00047 and BB00288, with those records excluded from vocabulary comparisons.

### [How unusual is uniqueness with a total and both endpoints?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/two-scales.md)

- **Most four-letter types are identified.** These clues are generally informative in this vocabulary. The outcome for the title is common.
- **Statistical significance** · Conditional frequency among four-letter types. 7,809 of 10,162 in BB, 8,143 of 10,216 in BH, 8,110 of 10,065 in AB.
- **Previously known?** The correspondence between Shaykh ʿAlí and ʿAẓím at 1,020 is published. Both titles were visible. BB00047 and BB00288, with those records excluded from vocabulary comparisons.

### [Do joining two elevens or adding the One yield a uniquely instructed operation?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/two-scales.md)

- **No independent operation recovered.** Adding 11 and 11 gives 22 for حبيب. Juxtaposition would give 1,111 for ظهور. The ordinary additions to 1,010 or 1,020 do not yield 1,111.
- **Statistical significance** · Several plausible arithmetic interpretations. No test of unknown text. 478 loose endpoint windows, ten with numerical flags. No clear fresh double-endpoint and number test.
- **Previously known?** The correspondence between Shaykh ʿAlí and ʿAẓím at 1,020 is published. Both titles were visible. BB00047 and BB00288, with those records excluded from vocabulary comparisons.

## The number left at the end of a name

The position of the letter is stated as part of the operation. A second selected reading with the continuation hidden had a separate uncertainty.

### [Do the two neighboring calculations reach the same name?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/remainder.md)

- **The product reaches the letter just before the end.** The father’s name taken as Muḥammad gives 92. Add forty and three. Multiplying ten by thirteen leaves the value five. The text specifies final hāʾ.
- **Statistical significance** · Worked calculations. Neither an independent prediction of the name nor a discovery claim. 92 + 40 + 3 = 135. 10 × 13 = 130 for فاطم. Final ه gives 135. Counting ة as ت gives 530.
- **Previously known?** The name Fāṭima was explicit and the paragraph on multiplication already known at the time of the witness forecast. BB00014 ¶¶109–110, INBA 14 and 40, Princeton 2, BB00067 ¶17, BH01460 ¶6 and the numerical-remnant search.

### [Do manuscript images preserve the stages of the multiplication?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/remainder.md)

- **All three preserve the sequence of operations.** INBA 14, INBA 40 and Princeton 2 show ten, multiplication by thirteen and a reference to final hāʾ. The order of words for first and alif varies.
- **Statistical significance** · Readings agree on the operations, independence of the traditions is unknown. Three scans. Treat the printed copy and INBA 40 together.
- **Previously known?** The name Fāṭima was explicit and the paragraph on multiplication already known at the time of the witness forecast. BB00014 ¶¶109–110, INBA 14 and 40, Princeton 2, BB00067 ¶17, BH01460 ¶6 and the numerical-remnant search.

### [How many of the seven comparison names have a prefix worth 130?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/remainder.md)

- **Only Fāṭima.** Two prefixes are divisible by ten. If the multiplier floats, the seven names give other single-letter differences.
- **Statistical significance** · Worked calculations. Neither an independent prediction of the name nor a discovery claim. One prefix at 130. Fifteen of 133 differences are a single abjad value. Two match the actual final letter and three the first.
- **Previously known?** The name Fāṭima was explicit and the paragraph on multiplication already known at the time of the witness forecast. BB00014 ¶¶109–110, INBA 14 and 40, Princeton 2, BB00067 ¶17, BH01460 ¶6 and the numerical-remnant search.

### [Can the same calculation select a word across the collections?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/remainder.md)

- **Many spellings share the value and ending.** Even the five letters of فاطمه rearranged to فطامه occur in Bahá’u’lláh. The latter refers to weaning.
- **Statistical significance** · The equivalent alternatives were observed after enumerating the vocabulary. Among 85,422, 75,293 and 79,156 scorable types, 46, 27 and 27 fit in BB, BH and AB. None fit with hāʾ first.
- **Previously known?** The name Fāṭima was explicit and the paragraph on multiplication already known at the time of the witness forecast. BB00014 ¶¶109–110, INBA 14 and 40, Princeton 2, BB00067 ¶17, BH01460 ¶6 and the numerical-remnant search.

### [Would the next phrase name hāʾ when the remainder was hidden?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/remainder.md)

- **The next words are إلّا الهاء.** A selected passage on هو gave a correct letter. Six was a conjecture about one dot in the preceding text.
- **Statistical significance** · Selected after screening and previous work on this book. The earlier numerical step is unresolved. One forecast and one correct named letter. Two literal possibilities in the starting word. 1,434 markers on the review list.
- **Previously known?** The preceding passage, prior uses of five and six, and the presence of cues around the blank were known. BB00657 ¶8 and the masked continuation archived before reading.

### [Is the proposed reading of six independently confirmed?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/remainder.md)

- **Pointed transcription reads al-sunna.** The transcription has السنة with explicit vowels. I could not verify الستة in an image of the source. A separate example connects the wāw and six.
- **Statistical significance** · Do not amend the edition to force 11 − 6. Prediction of the numerical premise unverified. No second witness located.
- **Previously known?** The name Fāṭima was explicit and the paragraph on multiplication already known at the time of the witness forecast. BB00657 ¶8 and BB00032 ¶26.

## The same subtraction in Persian and Arabic

The subtraction helps choose the starting word while leaving the historical referent uncertain.

### [Does another text give the same operand and subtraction without the intervening place name?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/witr.md)

- **A Persian passage makes the operand clearer.** Both link witr, subtraction of dāl and the number of all things. The Persian wording identifies the name witr without the place Ṣād.
- **Statistical significance** · Post-search comparison of two already visible passages. No statistical priority claim. 72 witr tokens in the specified forms. Two within twelve words of a deduction. Both have dāl and a count of all things in the paragraph.
- **Previously known?** The Book of Names address was already studied. The second use emerged in a broad search for subtractions. BB00003 ¶4093 and BB00242 ¶9. INBA 29 p. 332 and Princeton 3 folio 157r.

### [Does the cross-reference uniquely identify a person?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/witr.md)

- **It narrows a reading without identifying anyone.** Single dāl gives 602. Spelled dāl gives 571. The difference between these counts equals the article.
- **Statistical significance** · A short vocabulary cannot establish identity. Four ordered names at 602 in a pool of 1,980. None at 571 or 633.
- **Previously known?** The Book of Names address was already studied. The second use emerged in a broad search for subtractions. BB00003 ¶4093 and BB00242 ¶9. INBA 29 p. 332 and Princeton 3 folio 157r.

### [Are the writings with the repeated subtraction long verbatim duplicates?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/witr.md)

- **No long run with either adjacent gate.** The same formula is surrounded by different text in Arabic and Persian. Shared traditions or abridgment remain possible.
- **Statistical significance** · Post-search comparison of two already visible passages. No statistical priority claim. Maximal exact run of three normalized words with X.4, four with X.5. Ten elsewhere.
- **Previously known?** The Book of Names address was already studied. The second use emerged in a broad search for subtractions. BB00003 ¶4093 and BB00242 ¶9. INBA 29 p. 332 and Princeton 3 folio 157r.

### [Do the same additional prayer count and pair of citations recur?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/witr.md)

- **The extra instructions do not transfer.** Neither adjacent gate gives the explicit 298 direction with Raḥmān and both verses. X.5 shares a common ending.
- **Statistical significance** · Two specified gates, targeted comparisons. 298 + name in the letter alone. A possible 602 elsewhere continues to 662.
- **Previously known?** The Book of Names address was already studied. The second use emerged in a broad search for subtractions. BB00003 ¶4093 and BB00242 ¶9. INBA 29 p. 332 and Princeton 3 folio 157r.

### [Does reading the next word in the two languages yield a continuation?](https://github.com/empyrien/wordofgod/blob/a15f8312023ebfdea04aa82aa53e097fa03bf0cf/research/alignments/witr.md)

- **Both resume local syntax.** انكنت and بوده belong to their own clauses. No next-word instruction links them.
- **Statistical significance** · Does not test any other offset. Two words, one after each expression.
- **Previously known?** The Book of Names address was already studied. The second use emerged in a broad search for subtractions. BB00003 ¶4093 and BB00242 ¶9. INBA 29 p. 332 and Princeton 3 folio 157r.

## A second example of the same letter order

Compare complete words in the Báb and Bahá’u’lláh. A shared ordering is a weaker requirement than a fixed reading rule.

### [Do any of the 96 orders reproduce a different whole-word example of fifteen letters?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md)

- **No second exact example passed.** Require at least three words per side, different works, a changed letter order and no shared word. All possible locations within paragraphs were eligible.
- **Statistical significance** · A null result is very likely under relabeling and has little power against rare alternatives. 0 of 13,992 directions across 6,996 pairs. Expected total under relabeling 0.000274.
- **Previously known?** The Báb’s known question and answer admit 96 mappings. The comparison was specified before the new search. BB00506 supplied the example. The inventory search excludes that work. Plans and all totals are linked in the report.

### [Would replacing just one letter rescue a fifteen-letter transfer?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md)

- **No one-letter case survived verification.** Two disjoint sets of exact letter groups screen for a single substitution, including pairs with differing inventories.
- **Statistical significance** · A sparse screen in a finite transcription. Different lengths, insertions and losses are outside this test. 77,125 and 1,245 preliminary comparisons with possible overlap. Zero at distance one.
- **Previously known?** The Báb’s known question and answer admit 96 mappings. The comparison was specified before the new search. BB00506 supplied the example. The inventory search excludes that work. Plans and all totals are linked in the report.

### [Does the repeated-letter group method give the same decision as enumerating the orders?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md)

- **The checks agree.** The supplied example, planted examples and artificial replacements exercise positive and negative cases.
- **Statistical significance** · Computational control. 96 explicit maps and a check at every distance from 0 through 15.
- **Previously known?** The Báb’s known question and answer admit 96 mappings. The comparison was specified before the new search. BB00506 supplied the example. The inventory search excludes that work. Plans and all totals are linked in the report.

### [After a cross-author anagram do the next fifteen or nineteen letters still match as a collection?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md)

- **Neither length gave another match.** Both continuations must end at a word boundary and contain three whole words. The test allows every rearrangement.
- **Statistical significance** · 203 and 198 distinct starting pairs respectively. Repeated sites are dependent. 2,794 initial types give 7,039 occurrence combinations. Zero of 327 eligible continuations at 15, zero of 318 at 19.
- **Previously known?** The Báb’s known question and answer admit 96 mappings. The comparison was specified before the new search. BB00506 supplied the example. The inventory search excludes that work. Plans and all totals are linked in the report.

### [Can any single permutation move two different pairs of fifteen-letter extracts at once?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md)

- **All possible shared orders required some word reuse.** Compare columns of two letters at a time. Keep distinct works, changed sides, disjoint words and at least seven distinct letters in each example.
- **Statistical significance** · Exact compatibility check with many shared inputs. 85 of 3,901,821 before restrictions. Zero of 2,097,800 strictly eligible comparisons. The planted case passed.
- **Previously known?** Expanded after testing the 96 orders. The five looser cases with enough distinct letters and changed sides led to new spelling checks. BB00506 supplied the example. The inventory search excludes that work. Plans and all totals are linked in the report.

## Unknown words from two blocks of fifteen letters

The readers could supply their own word divisions. Success did not require matching a published answer.

### [Does the strongest individual rearrangement of a Persian question beat reoptimized alternatives?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md)

- **Neither scorer found a clear advantage.** Read consecutive blocks of fifteen from the first letter. The weaker block determines the 30-letter score. No expected answer or topic enters.
- **Statistical significance** · 999 shuffles repeated the search over questions and orders. Holm correction over four tests. 6,624 candidates from 69 questions and 96 orders. Raw p = .666 and .823. Both adjusted p = 1.
- **Previously known?** The order plan specified the choices, score and comparisons. A second plan froze the matched alternatives after seeing two winning orders. Kitáb-i-Aqdas, 103 Persian questions without the answers. Character scores use the Báb or ‘Abdu’l-Bahá. The second test uses both languages of the Hidden Words.

### [Is one order consistently more readable across the Persian questions?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md)

- **The lower raw tail did not survive adjustment.** Use one map for both halves and all questions. The strongest orders keep two three-letter runs intact.
- **Statistical significance** · 999 shuffles repeated the search over questions and orders. Holm correction over four tests. Raw p = .049 and .176. Adjusted p = .196 and .528.
- **Previously known?** The order plan specified the choices, score and comparisons. A second plan froze the matched alternatives after seeing two winning orders. Kitáb-i-Aqdas, 103 Persian questions without the answers. Character scores use the Báb or ‘Abdu’l-Bahá. The second test uses both languages of the Hidden Words.

### [Can the two scorers find a planted order when the input is especially readable?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md)

- **Both retrieved their own intact text.** Invert the first map on each scorer’s strongest original question and rank the 96 outputs.
- **Statistical significance** · Favorable positive control. It cannot estimate sensitivity to a difficult passage. Rank 1 twice, questions 21 and 54. Intact questions beat the best tested output in 19 and 34 of 69 cases.
- **Previously known?** The order plan specified the choices, score and comparisons. A second plan froze the matched alternatives after seeing two winning orders. Kitáb-i-Aqdas, 103 Persian questions without the answers. Character scores use the Báb or ‘Abdu’l-Bahá. The second test uses both languages of the Hidden Words.

### [Can two masked readers agree on four connected words across the midpoint of the rearranged questions?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md)

- **None of the proposed passages passed.** Both readers had to identify the same consecutive words and a syntactic connection. The source words, spelling and topic were hidden. Fragments were allowed.
- **Statistical significance** · Two fresh contexts of the same model. Six intact samples give a limited check on reading ability. 0 of 4 proposed openings, 0 of 2 continuations, 0 of 12 distinct alternatives, 5 of 6 intact controls.
- **Previously known?** The order plan specified the choices, score and comparisons. A second plan froze the matched alternatives after seeing two winning orders. Kitáb-i-Aqdas, 103 Persian questions without the answers. Character scores use the Báb or ‘Abdu’l-Bahá. The second test uses both languages of the Hidden Words.

### [Do the winning orders still stand out in the Hidden Words against equally intact fragments?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/orders.md)

- **Matching the preserved pieces removes the apparent advantage.** Keep letter six and the two runs of three. Compare both languages, offsets 1 and 31 and two scorers. At the two starts there were 71 and 42 eligible Arabic bodies, 82 and 79 Persian.
- **Statistical significance** · The matched comparison controls preservation of letter sequences. The original questions were used to choose the orders. 7 of 8 raw p below .05 against 9,999 unrestricted shuffles. Zero against 11,974 matched orders, p from .4224 to .8304, all Holm values 1.
- **Previously known?** The order plan specified the choices, score and comparisons. A second plan froze the matched alternatives after seeing two winning orders. Kitáb-i-Aqdas, 103 Persian questions without the answers. Character scores use the Báb or ‘Abdu’l-Bahá. The second test uses both languages of the Hidden Words.

## Two titles and the grammar of a six-letter match

Drawing on ordinary uses of the words matters more than comparison to an arbitrary order.

### [Does the same three-consonant transformation supply further full expressions?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md)

- **Individual words recur, the full frame stops.** Keep الله العلي and لهو with العليم in their specified positions. Compare the distinct changes of form in BB and BH.
- **Statistical significance** · Repeated formulas, overlapping vocabularies and selection from the same materials restrict inference. Two previously noticed matches. Zero of six more even with the three letters permuted. Seven of eight component forms occur.
- **Previously known?** The two examples in each frame were already visible when extending the comparison. The project noticed two word frames in a wider letter search. The texts, scans, earlier work and plans are linked in the study.

### [Why do the letter inventories match across the two title constructions?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md)

- **The grammatical additions supply exactly the same six letters.** The words attached to the two bases supply two alifs, two lāms, one hāʾ and a wāw on either side. One construction crosses a clause boundary.
- **Statistical significance** · An algebraic identity for any choices of the bases. 73 points common to either construction. With جواد and كريم the total on each side is 357.
- **Previously known?** The two examples in each frame were already visible when extending the comparison. The project noticed two word frames in a wider letter search. The texts, scans, earlier work and plans are linked in the study.

### [Do other lengths preserve the order of the two titles across constructions?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md)

- **Most decisive cases agree.** Keep lengths other than fifteen and count possible orders both ways. One matched pair appears in both orders.
- **Statistical significance** · A fair-coin tail of .000488 is a poor comparison because these names have preferred orders. 81 candidate types among 205 occurrences. Fifteen in direct order, two in reverse. Fourteen of 15 decisive types agree.
- **Previously known?** The two examples in each frame were already visible when extending the comparison. The project noticed two word frames in a wider letter search. The texts, scans, earlier work and plans are linked in the study.

### [Does the marked construction improve the order over ordinary uses of these two names?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md)

- **The ordinary order makes the same single error.** Omit paragraphs containing either construction and compute the distribution from empirical pair frequencies.
- **Statistical significance** · Pairs are treated as independent draws conditional on observed vocabulary. 14 of 15, expectation 13.90. Conditional upper tail .8310.
- **Previously known?** The two examples in each frame were already visible when extending the comparison. The project noticed two word frames in a wider letter search. The texts, scans, earlier work and plans are linked in the study.

### [Can other corpora supply the preferred order without the construction?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md)

- **The preferred order often agrees elsewhere too.** Only pairs with a decisive majority in the comparison corpus count. The shared forms can be conventional.
- **Statistical significance** · Repeated formulas, overlapping vocabularies and selection from the same materials restrict inference. Qur’án 8/8, BH 14/14, AB 10/13. Holding out whole marked families gives BB 11/11, BH 12/12, AB 8/12.
- **Previously known?** The two examples in each frame were already visible when extending the comparison. The project noticed two word frames in a wider letter search. The texts, scans, earlier work and plans are linked in the study.

### [Does a following ولله distinguish the pairs after matching vocabulary?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md)

- **The apparent excess weakens under the matched comparison.** Keep both words on the 191-title list and require each individually possible in its position.
- **Statistical significance** · Repeated formulas, overlapping vocabularies and selection from the same materials restrict inference. Before conditioning, 15/81 versus 59/5,966. After conditioning, 15/37 versus 51/183. One-sided descriptive tail .0923.
- **Previously known?** The two examples in each frame were already visible when extending the comparison. The project noticed two word frames in a wider letter search. The texts, scans, earlier work and plans are linked in the study.

### [Does a matching title pair specify the next pair across works?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md)

- **Successive matches do not exceed the controls.** Compare both the full transition lists and the lists restricted to common vocabulary.
- **Statistical significance** · Repeated formulas, overlapping vocabularies and selection from the same materials restrict inference. 1 of 170 with .730 expected, tail .5489. Filtered 5 of 31, 4.635 expected, tail .5380. No three-pair link. All four Holm values 1.
- **Previously known?** The two examples in each frame were already visible when extending the comparison. The project noticed two word frames in a wider letter search. The texts, scans, earlier work and plans are linked in the study.

### [Can all five shared two-pair transitions form a single route?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md)

- **A chain can be assembled by changing works.** The links only join after the vocabulary has been selected. Works may contain other material between the selected pairs.
- **Statistical significance** · The path and its length were noticed in the results. 99,999 shuffles per condition. Upper tails .0830, .0341 and .0238 varying which side is shuffled.
- **Previously known?** The two examples in each frame were already visible when extending the comparison. The project noticed two word frames in a wider letter search. The texts, scans, earlier work and plans are linked in the study.

### [Is the chain stable to removing its sources or restoring excluded cases?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md)

- **The endpoints depend on the choice of inputs.** Give the vocabulary and one chain as constraints. Mask one source record at a time and compare with keeping the fifteen-letter examples.
- **Statistical significance** · Repeated formulas, overlapping vocabularies and selection from the same materials restrict inference. Four of five links restorable. Both ends change on restoring the examples. Without BB00004 one edge remains.
- **Previously known?** The two examples in each frame were already visible when extending the comparison. The project noticed two word frames in a wider letter search. The texts, scans, earlier work and plans are linked in the study.

### [Does the one decisive reversal continue beyond two titles?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/patterns.md)

- **Every reversed opening leads into a third title.** Compare paragraph ends with the cases followed by a further word with the article.
- **Statistical significance** · Boundary differences were noticed retrospectively. Six occurrences continue. Order agrees in 13/13 decisive paragraph endings, 7/7 complete paragraphs and 6/7 before another article.
- **Previously known?** The two examples in each frame were already visible when extending the comparison. The project noticed two word frames in a wider letter search. The texts, scans, earlier work and plans are linked in the study.

## An inserted alif and the third word of an invocation

A concrete next-word test extends from one family to one other. The continuation is a separate question.

### [Does moving an inserted alif supply the next word after another هو opening?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md)

- **One additional family gives the third word exactly.** The word with the definite article is followed by its longer form with inserted alif. Move that alif to the front of the base for the third word.
- **Statistical significance** · A single new family does not provide a reliable rate. Known علي 5/6. In BH00512 the single new eligible opening gave الأبهى, 1/1.
- **Previously known?** The six invocations beginning with the first pair were already known. The alif rule was written before looking for a second family. The two invocations, the initial paired clause and a comparison with published calendar forms are linked in the report.

### [Does the alif rule extend beyond those two families?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md)

- **Another opening confirms the second family but the third family fails.** Remove the requirement for هو and check the longer candidate before the final letter as well.
- **Statistical significance** · Very small numbers of distinct word families and overlapping quotations limit transfer. Two of three additional sites in BH, both بهي. الطهر الطاهر gives zero of one in BH and zero of five in BB. Longer variant zero of three.
- **Previously known?** The six invocations beginning with the first pair were already known. The alif rule was written before looking for a second family. The two invocations, the initial paired clause and a comparison with published calendar forms are linked in the report.

### [Which short pairs from the Báb occur as completed triples in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md)

- **Only the two most frequent target pairs complete.** Enumerate every definite three-letter base with its prefixed-alif form. Do not require a dictionary word.
- **Statistical significance** · Very small numbers of distinct word families and overlapping quotations limit transfer. 18 bases in 93 BB occurrences. Of those, two complete in BH, five علي and two بهي. Their endpoints account for 733/740 BH occurrences.
- **Previously known?** This reverse search followed the identification of both successful families. The two invocations, the initial paired clause and a comparison with published calendar forms are linked in the report.

### [Do the two short pairs occur in a common clause before expansion?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md)

- **Both pairings appear together in the two inventories.** BB00052 has a single intervening word. BH01828 has the same order. Other BH paragraphs can put the pairs in reverse.
- **Statistical significance** · The spacing and first example were already known. 44 pair combinations in six BB paragraphs, one at the noticed spacing. Three of five BH paragraphs agree in order.
- **Previously known?** The six invocations beginning with the first pair were already known. The alif rule was written before looking for a second family. The two invocations, the initial paired clause and a comparison with published calendar forms are linked in the report.

### [Can other insertions or rearrangements expand the set of triples?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md)

- **No additional family passed.** Compare the other alif positions, arbitrary rearrangements of the interior letters, and bare forms. A third base ending in yāʾ lacks its required ending in BH.
- **Statistical significance** · Very small numbers of distinct word families and overlapping quotations limit transfer. Zero extra completed families. Other words between البهي and الابهي show the endpoints do not force one middle.
- **Previously known?** The six invocations beginning with the first pair were already known. The alif rule was written before looking for a second family. The two invocations, the initial paired clause and a comparison with published calendar forms are linked in the report.

### [Does the short-pair spelling occur at neighboring years?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md)

- **The seventeenth and eighteenth years give the same endpoints.** The published names are بهي and ابهي. The year list itself supplies no intermediate form.
- **Statistical significance** · A known calendar with a retrospective alignment. One of eighteen consecutive steps fits the three-letter rule.
- **Previously known?** The names of the years and their values are published. The two invocations, the initial paired clause and a comparison with published calendar forms are linked in the report.

### [Why is there a difference of 93 in every aligned column of two invocations?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md)

- **Only the first difference is free.** Moving the extra alif changes neither of the last two totals relative to one another.
- **Statistical significance** · The second and third equalities follow from spelling. 141, 142, 142 against 48, 49, 49. Each column differs by 93.
- **Previously known?** The six invocations beginning with the first pair were already known. The alif rule was written before looking for a second family. The two invocations, the initial paired clause and a comparison with published calendar forms are linked in the report.

### [Does the 93-point difference continue beyond the two invocations?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/openings.md)

- **No sustained sequence in either edition.** Compare every pairing of the five and two works through two blocks of nineteen words. Check overlapping Library volumes separately.
- **Statistical significance** · The ten pairings reuse the same works. Placement of the couplet differs across editions. Two isolated hits in 380 comparisons, neither repeated at the next position. Zero of 228 in the Library.
- **Previously known?** The six invocations beginning with the first pair were already known. The alif rule was written before looking for a second family. The two invocations, the initial paired clause and a comparison with published calendar forms are linked in the report.

## Which invocations appear in the copies?

Read the heading and following line separately when transferring a numerical position.

### [Do both cited manuscript locations confirm the Báb’s paired clause?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/opening-copies.md)

- **One does and the other diverges.** The target fragment in MKI 4494 is present. One masked reading is complete and the other is less certain. MKI 4515 diverges after a shared opening.
- **Statistical significance** · A visual reading is an observation of the available copy. Copy relationships remain open. MKI 4494 scan 99 and 4515 scans 23–27. One clear location.
- **Previously known?** The digital readings were known before inspecting the copies. The opening images are linked by page, with hashes and masked calls. Two reading contexts use the same AI model.

### [Do the headings always precede the same bodies in the other copies?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/opening-copies.md)

- **An invocation can be omitted.** Compare BH00232 in INBA 36, the Reference Library and Princeton 23 image 53.
- **Statistical significance** · A visual reading is an observation of the available copy. Copy relationships remain open. The Princeton body begins without the visible three-title heading.
- **Previously known?** The digital readings were known before inspecting the copies. The opening images are linked by page, with hashes and masked calls. Two reading contexts use the same AI model.

### [Do the copies discriminate الباهي from الباقي in the second invocation?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/opening-copies.md)

- **The published form has support with some readings uncertain.** INBA 65A and Princeton 23 favor hāʾ. A masked reading of INBA 38 favors qāf. The other published occurrence has no separate manuscript link here.
- **Statistical significance** · A visual reading is an observation of the available copy. Copy relationships remain open. Two published invocations, several copies of one work. Some points remain uncertain.
- **Previously known?** The digital readings were known before inspecting the copies. The opening images are linked by page, with hashes and masked calls. Two reading contexts use the same AI model.

### [Can moving the opening verse change the word-by-word comparison?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/opening-copies.md)

- **Nearly every position changes.** In BH00746 the two half-lines change sides of the invocation across editions. The opening in INBA 38 leads directly to prose.
- **Statistical significance** · A deterministic editorial boundary effect. 37 of 38 positions differ between the two following blocks.
- **Previously known?** The digital readings were known before inspecting the copies. The opening images are linked by page, with hashes and masked calls. Two reading contexts use the same AI model.

## The order of three words and the longer list around them

A change of order led to a longer list and a quotation. Its numerical placement depends on how an interlinear word is read.

### [Do the same three forms occur in another order?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md)

- **The first two terms exchange places.** Test all permutations of XYZ, XاYZ and اXYZ with the article and first consonant different from alif.
- **Statistical significance** · Counts concern consecutive forms and marked boundaries. A few formulas cannot establish usage by author. BB has two nominal 213 strings for علي, one disputed. BH has five 123 for علي and two for بهي. AB and Qur’án zero. Five overlapping Library sites.
- **Previously known?** The reversed order in BB00011 and the two regular families in BH were noticed before the six-order test. Comparison of the Arabic inventory, fourteen Library volumes and Princeton 3 and 7. Reading notes and images are linked.

### [Does the Báb also give الباهي البهي الأبهى in that order?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md)

- **No such triple occurred.** Allowing an initial attached conjunction left the full result unchanged.
- **Statistical significance** · Counts concern consecutive forms and marked boundaries. A few formulas cannot establish usage by author. Zero in the pinned BB texts.
- **Previously known?** The reversed order in BB00011 and the two regular families in BH were noticed before the six-order test. Comparison of the Arabic inventory, fourteen Library volumes and Princeton 3 and 7. Reading notes and images are linked.

### [Are all the two-word reversals confined to complete triples?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md)

- **Reversed pairs can occur without a third title.** For علي compare the short form with the one having alif inserted, away from triples.
- **Statistical significance** · Counts concern consecutive forms and marked boundaries. A few formulas cannot establish usage by author. One forward in BB, five in BH, with one reversed in BH. For بهي a reversed pair occurs in BB00003 paragraph 5361.
- **Previously known?** The reversed order in BB00011 and the two regular families in BH were noticed before the six-order test. Comparison of the Arabic inventory, fourteen Library volumes and Princeton 3 and 7. Reading notes and images are linked.

### [Can any of the full invocations supply an adjoining triple of the same form?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md)

- **The three-word pattern stops.** Allow all six orders of any eligible base immediately before or after the three.
- **Statistical significance** · Counts concern consecutive forms and marked boundaries. A few formulas cannot establish usage by author. No adjoining triple across the inventory, Qur’án or overlapping volumes.
- **Previously known?** The reversed order in BB00011 and the two regular families in BH were noticed before the six-order test. Comparison of the Arabic inventory, fourteen Library volumes and Princeton 3 and 7. Reading notes and images are linked.

### [Does Abhá occupy the eighteenth place in another list of nineteen?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md)

- **The other sequences lack Abhá altogether.** Using a fixed stop list, BB00011 places Abhá at eighteen. Its word sum and its year name agree by construction. The list length changes under two plausible conventions.
- **Statistical significance** · The grammatical quality of the two other runs is weak. Three BB runs of nineteen among 4,028. None in BH, AB, Qur’án or the Library. Zero of two other cases, zero possible by rotation.
- **Previously known?** The interlinear word and the marked position were observed before testing the other lists. Comparison of the Arabic inventory, fourteen Library volumes and Princeton 3 and 7. Reading notes and images are linked.

### [Do other calendar positions or letter values identify a position in the remaining two long runs?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md)

- **Neither test matched.** Use all nineteen calendar entries and all unarticled word values in their actual positions.
- **Statistical significance** · Counts concern consecutive forms and marked boundaries. A few formulas cannot establish usage by author. Zero of 38 positions on each measure.
- **Previously known?** Position eighteen was noticed in the first example. Comparison of the Arabic inventory, fourteen Library volumes and Princeton 3 and 7. Reading notes and images are linked.

### [Can the first three titles of the longer prayer predict the following six?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md)

- **Both attempts diverged in the first additional triple.** BB00076 matched five from the start, BH02031 only three. The second series ends after its fourth word.
- **Statistical significance** · Counts concern consecutive forms and marked boundaries. A few formulas cannot establish usage by author. Zero of two continuations.
- **Previously known?** The full BB00011 list fixed the following six words. Comparison of the Arabic inventory, fourteen Library volumes and Princeton 3 and 7. Reading notes and images are linked.

### [How far does the last pair in reverse carry across works?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-orders.md)

- **A third word isolates one explicit quotation.** The order الأعلى الأبهى is common in BH. Requiring الأجمل just before it leaves the Báb’s prayer and its known quotation.
- **Statistical significance** · Counts concern consecutive forms and marked boundaries. A few formulas cannot establish usage by author. BB 1, BH 21, AB 2 with the pair. BB 1, BH 1, AB 0 with the triple. No further independent five-word ending.
- **Previously known?** The earlier alignment already linked these records. Comparison of the Arabic inventory, fourteen Library volumes and Princeton 3 and 7. Reading notes and images are linked.

## Seven titles in the prayer and six in the quotation

Image readings distinguish a real textual variant from a difference confined to one digital input. The cause is unknown.

### [Does the standalone prayer contain both الأرفع and الأمنع in the manuscript lines?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md)

- **Both copies have the seven titles.** Princeton 3 folio 4r changes line after الأرفع. MKI 4511 folio 14r changes line after الأمنع.
- **Statistical significance** · The copies may share exemplars. Printed versions and a transcription of the same text are dependent. Two of two inspected copies give seven and end in الأعلى الأبهى.
- **Previously known?** The digitized verses were known. The seven and six readings were recorded before the image checks. Source images, page locations, reader limitations and variant spellings appear in the report.

### [Does the shorter quotation lack الأمنع in an image of the text?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md)

- **The quoted passage has six.** INBA 31 printed page 43 moves directly from الأرفع to الأعزّ. The printed edition and Library have the same title sequence.
- **Statistical significance** · The copies may share exemplars. Printed versions and a transcription of the same text are dependent. One manuscript image and two agreeing editions. INBA 19 and 32 show another Tablet.
- **Previously known?** The digitized verses were known. The seven and six readings were recorded before the image checks. Source images, page locations, reader limitations and variant spellings appear in the report.

### [Is the one title the only textual difference in this part of the prayer?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md)

- **Other words also differ.** The comparison includes مثله versus أعلى منه. A longer stretch present in the standalone inventory transcription was absent from both inspected standalone lines.
- **Statistical significance** · Neither intention nor responsibility for an omission can be assigned from this comparison. At least two other variants in the immediate comparison.
- **Previously known?** The digitized verses were known. The seven and six readings were recorded before the image checks. Source images, page locations, reader limitations and variant spellings appear in the report.

### [Does the passage instruct a reader to replace letters?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md)

- **The Arabic request is addressed to God.** The Persian frame mentions the Greatest Name, quotes a prayer of the Báb and resumes in another voice. No averaging or grid operation is specified.
- **Statistical significance** · Interpretation of explicit context only. BH00033 paragraphs 78–79 in a composite Tablet.
- **Previously known?** The composite nature of this Tablet is described by Stephen Lambden. Source images, page locations, reader limitations and variant spellings appear in the report.

### [Do the longer Book of Names headings independently check the seven addresses and both possible square corners?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md)

- **Only one coordinate overlaps the indexed comparisons.** All 361 entries reproduce from the summary transcription. The available comparison in the larger text is II.10 أرفع. The manuscript of the summary itself was unavailable.
- **Statistical significance** · The other eight are untested. 1/1 position present agrees, eight missing.
- **Previously known?** The relation between the summary and the work was already catalogued. Source images, page locations, reader limitations and variant spellings appear in the report.

### [How secure are the two nominal reversed triples in Princeton?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md)

- **Only the first is clear.** Two masked AI contexts saw the first reversal, an uncertain interlinear title and a variant in the continuation. Both preferred العظيم at the end of the second example.
- **Statistical significance** · The copies may share exemplars. Printed versions and a transcription of the same text are dependent. Four fragments including a positive control, read twice. The script changes in Princeton 7.
- **Previously known?** The digitized verses were known. The seven and six readings were recorded before the image checks. Source images, page locations, reader limitations and variant spellings appear in the report.

### [Do the copies preserve the first word needed for the other six-word mean?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md)

- **The five epithets can survive without the same beginning.** BH00778 in INBA 48 has الله. INBA 92 appears to omit it, INBA 49 is less clear and the Library starts with the body.
- **Statistical significance** · The copies may share exemplars. Printed versions and a transcription of the same text are dependent. Three image checks plus the body in the Library.
- **Previously known?** The repeated invocation emerged from the six-word comparison. Source images, page locations, reader limitations and variant spellings appear in the report.

### [Does the outside example in AB10854 keep its equality across spelling variants?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-copies.md)

- **One written alif changes the verdict.** The printed page gives الرحمان and INBA 84 appears to read الرحمن. The change affects both the sum and its target.
- **Statistical significance** · A sensitivity check on one example. In print 1,980 equals six times 330. In the other spelling 1,979 differs from six times 329 by five.
- **Previously known?** The match was found in the inventory and prompted the copy check. Source images, page locations, reader limitations and variant spellings appear in the report.

## A repeated title and the six names in a quotation

Use the numbered units and gates of the Báb’s summary. The geometry and arithmetic both arose from seeing the readings.

### [What happens if every exact title at the end of the long list is placed at its numbered gate?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-titles.md)

- **The component of six is exactly the six names in the quotation.** The last eleven words with a unique address begin and end with الأعلى. Adjacency means successive gates in one unit or the same gate in successive units.
- **Statistical significance** · Reconstruction of a known family, with rules chosen after reading the quotation. No inference of intention. Ten different addresses. One group of six and four isolates. The same group remains with either alternate reading at the disputed position.
- **Previously known?** The original parallel was known. The grid, mean and first candidate omission were noticed with both readings visible. The source texts are BB00011, BB00171 and an embedded quotation in BH00033. The indexed units and gates come from BB00016.

### [Does a number computed from those six identify a name already singled out in the longer list?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-titles.md)

- **The average equals the repeated name.** Count written letters once with the final yāʾ form valued at ten. Adding the article to every word preserves equality automatically.
- **Statistical significance** · Reconstruction of a known family, with rules chosen after reading the quotation. No inference of intention. 666 divided by 6 gives 111, the value of أعلى. With articles 852 divided by 6 gives 142.
- **Previously known?** The original parallel was known. The grid, mean and first candidate omission were noticed with both readings visible. The source texts are BB00011, BB00171 and an embedded quotation in BH00033. The indexed units and gates come from BB00016.

### [Which one of the seven omissions gives a connected group?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-titles.md)

- **Only the actual difference, الأمنع.** Remove one title at every possible position including either end. The isolated cell is II.4.
- **Statistical significance** · Reconstruction of a known family, with rules chosen after reading the quotation. No inference of intention. One connected choice in seven. The six addresses are I.6–9 and II.9–10.
- **Previously known?** The textual difference and touching positions were already known. The source texts are BB00011, BB00171 and an embedded quotation in BH00033. The indexed units and gates come from BB00016.

### [Can the average select the same omitted name without requiring contact?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-titles.md)

- **The arithmetic makes the same single selection.** Try every removal and allow any retained word to be at the mean.
- **Statistical significance** · The mean and the grid use the same selected names. Their apparent probabilities cannot be multiplied. Only removing the second title works. The value equals that of the next-to-last name.
- **Previously known?** The original parallel was known. The grid, mean and first candidate omission were noticed with both readings visible. The source texts are BB00011, BB00171 and an embedded quotation in BH00033. The indexed units and gates come from BB00016.

### [How many of the six names are recoverable given only a length and one designated word?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-titles.md)

- **One connected group contains أعلى and has it at the mean.** Keep length six and all unambiguous addresses. Ignore shape, row preference, word length and the known last word.
- **Statistical significance** · The size, mean and position are fitted to the known passage. 658 of 50,986 connected groups contain أعلى. Exactly one qualifies. With the fixed position there are 120 possible orders.
- **Previously known?** The original parallel was known. The grid, mean and first candidate omission were noticed with both readings visible. The source texts are BB00011, BB00171 and an embedded quotation in BH00033. The indexed units and gates come from BB00016.

### [Are the other five names in their quoted order within the longer prayer?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/six-titles.md)

- **The five agree after setting the repeated title aside.** The two possible selections of a supplied occurrence place the repeated title at the start or the end. Neither places it next to last.
- **Statistical significance** · The order of the other five does not locate the sixth word. Five in order, six possible insertion positions. One gives the known text.
- **Previously known?** The original parallel was known. The grid, mean and first candidate omission were noticed with both readings visible. The source texts are BB00011, BB00171 and an embedded quotation in BH00033. The indexed units and gates come from BB00016.

## Alternative groups and the role of the title spellings

Reassign every name the role of the starting word and permit competing spellings and geometries.

### [Which spellings preserve the numerical average?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Changing the two final readings or counting the doubled consonants breaks exact equality.** Keep the written and article conventions separate. Recompute after omitting every title under all 32 variants.
- **Statistical significance** · Descriptive comparisons conditional on known titles and access to the answer. Doubling adds 37 to the residual, the two alif readings add 36, both add 73. The penultimate criterion stays closest after omitting the second title.
- **Previously known?** All central coordinates were seen before this calculation. The original length filter was corrected before enumeration. Independent counts on the BB00016 transcription, spelling sensitivities, enumerations and null comparisons are documented together.

### [Can another implementation reproduce the six-cell enumeration?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Both counts agree.** Build the connected groups, then compare against direct enumeration in a small rectangle and across all first-two-row choices.
- **Statistical significance** · Reproducibility control using the same numerical index. 50,986 connected on 349 cells, 19,169 simple paths. The restricted comparisons check 496 and 81 connected sets.
- **Previously known?** All central coordinates were seen before this calculation. The original length filter was corrected before enumeration. Independent counts on the BB00016 transcription, spelling sensitivities, enumerations and null comparisons are documented together.

### [How many connected sets could be selected by the total alone?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **The total admits alternatives.** Consider all uniquely addressed cells before matching spelling lengths.
- **Statistical significance** · Descriptive comparisons conditional on known titles and access to the answer. Five groups at 666 with the primary hamza convention, two with the same shape, three retaining a word worth 111. Alternative hamza readings give up to six.
- **Previously known?** All central coordinates were seen before this calculation. The original length filter was corrected before enumeration. Independent counts on the BB00016 transcription, spelling sensitivities, enumerations and null comparisons are documented together.

### [How does matching the lengths of the six constrain a search on the chart?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **The actual group is unique among a small subset.** Keep two three-letter and four four-letter titles beginning with alif. The original all-four restriction is ineligible.
- **Statistical significance** · Descriptive comparisons conditional on known titles and access to the answer. 95 groups. 55 simple paths, seven of the same shape, one at 666. That one alone has a member at its mean.
- **Previously known?** All central coordinates were seen before this calculation. The original length filter was corrected before enumeration. Independent counts on the BB00016 transcription, spelling sensitivities, enumerations and null comparisons are documented together.

### [How often does one qualifying word select a single set of six?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Uniqueness is common among words with an answer.** Give every uniquely addressed name the same opportunity to set the mean and count the possible connected groups.
- **Statistical significance** · Descriptive comparisons conditional on known titles and access to the answer. 295 of 349 yield none. Of 54 yielding any, 41 give one, ten give two, two give three and one gives four.
- **Previously known?** All central coordinates were seen before this calculation. The original length filter was corrected before enumeration. Independent counts on the BB00016 transcription, spelling sensitivities, enumerations and null comparisons are documented together.

### [Does the one-word reconstruction survive ambiguous places, near sums and diagonal contact?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Robust to duplicate places, sensitive to diagonal steps.** Keep the same anchor across variants. Check changes within five points of 666 separately.
- **Statistical significance** · Descriptive comparisons conditional on known titles and access to the answer. One answer even among 60,068 connected groups allowing repeated names. One within five points in the primary test, five exact if corner contact is allowed.
- **Previously known?** All central coordinates were seen before this calculation. The original length filter was corrected before enumeration. Independent counts on the BB00016 transcription, spelling sensitivities, enumerations and null comparisons are documented together.

### [How much does preserving the two occupied rows change the geometric comparison?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Keeping the blocks in place relative to one another makes contact common.** Contrast exact choices of names with shifting the two observed rows independently or together.
- **Statistical significance** · Descriptive comparisons conditional on known titles and access to the answer. 81 of 278,460 unfiltered four-plus-two selections connect. Under separate rotations 78/361, under a common shift 15/19.
- **Previously known?** All central coordinates were seen before this calculation. The original length filter was corrected before enumeration. Independent counts on the BB00016 transcription, spelling sensitivities, enumerations and null comparisons are documented together.

### [How many groups satisfy both criteria with the same row and length counts?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **The same six pass in every successful extension.** Fix length within row and presence of initial alif. Compare retaining the last pair and starting with seven then omitting one.
- **Statistical significance** · Descriptive comparisons conditional on known titles and access to the answer. 1 of 53,856, or 1 of 1,056 retaining the pair. Starting with seven, 15 of 269,280 yield the six and 15 of 7,920 retaining the pair.
- **Previously known?** All central coordinates were seen before this calculation. The original length filter was corrected before enumeration. Independent counts on the BB00016 transcription, spelling sensitivities, enumerations and null comparisons are documented together.

### [Does completing a corner specify the word greatest?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Two different completions fit.** I.10 أعظم matches a word in the Persian frame. II.8 أكثر also completes a square.
- **Statistical significance** · Descriptive comparisons conditional on known titles and access to the answer. Two choices. Neither is required by a rule in the passage.
- **Previously known?** All central coordinates were seen before this calculation. The original length filter was corrected before enumeration. Independent counts on the BB00016 transcription, spelling sensitivities, enumerations and null comparisons are documented together.

### [Do the last two names and the total identify the other four in the index?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Over a thousand different groups work.** Preserve the measured lengths and leading alif. Arithmetic gives no order among the four.
- **Statistical significance** · Descriptive comparisons conditional on known titles and access to the answer. 1,089 of 1,246,140 combinations in the summary. With one fixed word 68,846 of 143,721,480.
- **Previously known?** All central coordinates were seen before this calculation. The original length filter was corrected before enumeration. Independent counts on the BB00016 transcription, spelling sensitivities, enumerations and null comparisons are documented together.

### [Can a narrower or wider vocabulary give unique numerical recovery of the four?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **The small list excludes two actual words and the other inventories have many hits.** Repeat on the 191 earlier titles and on inventory words with and without the article-run requirement.
- **Statistical significance** · Descriptive comparisons conditional on known titles and access to the answer. Two wrong sets on the short list. Restricting to runs still gives 12,974 sets in BB and 513 in BH.
- **Previously known?** All central coordinates were seen before this calculation. The original length filter was corrected before enumeration. Independent counts on the BB00016 transcription, spelling sensitivities, enumerations and null comparisons are documented together.

### [Can we restore a single covered title after holding the other five fixed?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **The index leaves a tie at two places before adding adjacency.** The first name could also be أعرف. Requiring connected positions as well restores each covered word in this example.
- **Statistical significance** · Six overlapping reconstructions of one example. Candidate counts by position 2, 1, 1, 1, 6, 1. One at every position under both rules.
- **Previously known?** All central coordinates were seen before this calculation. The original length filter was corrected before enumeration. Independent counts on the BB00016 transcription, spelling sensitivities, enumerations and null comparisons are documented together.

## Which title disappears from a shorter expression?

Examine omission at varied lengths and require an unchanged next-to-last arithmetic rule.

### [Is there another entire seven-title run in BB which becomes an entire six in BH after one interior omission?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **The direct comparison has no opportunity.** Exclude the two known readings, their families and the summary. Keep maximal distinct-word sequences only.
- **Statistical significance** · No fresh pair at the specified lengths. 43 cross-inventory links, 37 from four words and six from five. None from seven.
- **Previously known?** The mean with the penultimate word was first noticed in a known quotation. The plans fix the transfer tests and exclusions. The omission and invocation studies use maximal sequences across original-language inventories. Each comparison and witness is linked.

### [Where the shorter form is unambiguous, does the mean choose the missing word?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Only one selection and it missed.** Use both directions within and between BB and BH and permit all lengths four through nineteen. Select only a unique position.
- **Statistical significance** · The upper tail for two hits with fixed 111 is .5. 2,357 comparisons, 1,225 unambiguous longer lists. Penultimate 0/1, fixed 111 gives 2/3, any retained value 0/3. The other inventories give 420 unambiguous cases with no calls.
- **Previously known?** The mean with the penultimate word was first noticed in a known quotation. The plans fix the transfer tests and exclusions. The omission and invocation studies use maximal sequences across original-language inventories. Each comparison and witness is linked.

### [Can contact or contact plus the mean choose an interior omission elsewhere?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Neither rule makes a selection.** All words need unique places on the chart, and only one admissible omission may work.
- **Statistical significance** · No direct measurement of accuracy is possible. 20 of the 1,225 can be mapped. Zero decisions under either rule.
- **Previously known?** The mean with the penultimate word was first noticed in a known quotation. The plans fix the transfer tests and exclusions. The omission and invocation studies use maximal sequences across original-language inventories. Each comparison and witness is linked.

### [Do other windows of six or seven consecutive titles yield the same result?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **No connected or balanced six and no successful projection from seven.** Include internal windows of larger lists. Keep all six or seven words distinct with unambiguous addresses.
- **Statistical significance** · These are spelling comparisons among conventional formulas. Direction of composition and genealogy are unknown. 22 additional sixes and 15 additional sevens. The second-position rule projected 15 shorter sequences but none appeared as an independent whole list.
- **Previously known?** The mean with the penultimate word was first noticed in a known quotation. The plans fix the transfer tests and exclusions. The omission and invocation studies use maximal sequences across original-language inventories. Each comparison and witness is linked.

### [Does separating الله from epithets restore the predictive average?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **One right and one wrong, both settled by position alone.** BH03453 gives الملك العزيز المحمود with totals 121, 125, 129. BH00402 calls for the wrong omission.
- **Statistical significance** · These are spelling comparisons among conventional formulas. Direction of composition and genealogy are unknown. 1,017 cases, two calls. Always dropping the second word gets both and 678 overall. The earlier vocabulary and initial و controls give the same two calls.
- **Previously known?** The earlier comparison showed a pronoun-like remainder when الله was stripped mechanically. The omission and invocation studies use maximal sequences across original-language inventories. Each comparison and witness is linked.

### [If differences at either end are permitted, where is الأمنع absent?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Two other comparisons with the same final pair differ at the first epithet.** Include all positions. Distinguish an alternative spelling pair from a single observed shorter counterpart.
- **Statistical significance** · These are spelling comparisons among conventional formulas. Direction of composition and genealogy are unknown. 51 pairs differing by الأمنع, seven with only one attested omission. Two share the ending الأعلى الأبهى.
- **Previously known?** The mean with the penultimate word was first noticed in a known quotation. The plans fix the transfer tests and exclusions. The omission and invocation studies use maximal sequences across original-language inventories. Each comparison and witness is linked.

### [Does choosing the more familiar closing pair improve omission forecasts beyond familiar answers?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **The advantage disappears when both possible answers are withheld.** Split related BH records together. Compare choosing a more common ending with dropping the second word on the same trials.
- **Statistical significance** · The split tests a diagnosis on previously processed texts. 156 versus 139 of 173 at first. On unseen alternatives six versus six of eight. The beginning scored four of nine.
- **Previously known?** The mean with the penultimate word was first noticed in a known quotation. The plans fix the transfer tests and exclusions. The omission and invocation studies use maximal sequences across original-language inventories. Each comparison and witness is linked.

### [Is the chosen mean special to the regular letter values?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Most alternate alphabets miss this chosen comparison.** Preserve the original words and relative magnitude groups. Assign one common alternative alphabet at a time.
- **Statistical significance** · The criterion and position were chosen after the quotation was known. 102 of 100,000 tables including the regular one give the quoted mean at the penultimate word.
- **Previously known?** The mean with the penultimate word was first noticed in a known quotation. The plans fix the transfer tests and exclusions. The omission and invocation studies use maximal sequences across original-language inventories. Each comparison and witness is linked.

### [Do four six-word mean matches amount to four distinct examples?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Three are permutations of the same invocation.** Count distinct sets paired with their penultimate word, retaining one vote per combination.
- **Statistical significance** · These comparisons include the example which prompted the question and cannot support an overall discovery probability. 4/256 before collapsing, 2/252 after. Grouped reassignment upper tails .00006 and .00038. Excluding الله gives 1/177 and .01437.
- **Previously known?** The mean with the penultimate word was first noticed in a known quotation. The plans fix the transfer tests and exclusions. The omission and invocation studies use maximal sequences across original-language inventories. Each comparison and witness is linked.

### [Which permutations of the second invocation occur?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **Three orders of the same three middle epithets appear.** BH00778, BH00696 and BH05930 preserve العلي الأعلى as the final pair. Count complete words after بسم.
- **Statistical significance** · These are spelling comparisons among conventional formulas. Direction of composition and genealogy are unknown. Three of six permutations. With الله the total is 846, six times 141. Five epithets alone total 780 and seven words with بسم total 948.
- **Previously known?** The mean with the penultimate word was first noticed in a known quotation. The plans fix the transfer tests and exclusions. The omission and invocation studies use maximal sequences across original-language inventories. Each comparison and witness is linked.

### [Does the next distinct invocation with those boundaries also average to its penultimate word?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-tests.md)

- **The sole fresh invocation fails the rule.** Keep the first word الله and the specified final pair. Keep بسم or باسم immediately before the series.
- **Statistical significance** · These are spelling comparisons among conventional formulas. Direction of composition and genealogy are unknown. BH01036 gives 1,840 versus 846. No other qualifying ending or reserve example.
- **Previously known?** The other three permutations had already been counted. The omission and invocation studies use maximal sequences across original-language inventories. Each comparison and witness is linked.

## An order for the five names and a place for the sixth

Walking the grid, retaining an occurrence from the list and inferring the last pair from a nearby expression are different procedures.

### [Does walking the six touching positions reproduce their order in the quotation?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **The endpoints agree but the interior order is wrong.** Follow either direction along the path. The quotation uses only two of the five edges in successive steps.
- **Statistical significance** · A known failure of this traversal. Neither of the two side-contact paths gives the quotation. Addresses 29, 28, 9, 8, 7, 6 versus 29, 8, 7, 9, 28, 6. No constant step modulo 361 either.
- **Previously known?** The path and difference of order were seen in the known case. The following search used fixed positions on other works. Known sequences in BB00011 and BB00171, the text of BH00033, and the index and introduction of BB00016. All steps are located in the linked report.

### [Do the same two endpoint reversals and interior selection reproduce whole lists elsewhere?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **No further ordered example, even allowing one substitution.** From ten take positions 2, 1, 6, 7, 8, 10, 9, or omit position 1. Also search internal windows and any other order of the same set.
- **Statistical significance** · The test concerns one very specific order and has limited power. 28, 5 and 2 distinct final tens in BB, BH and AB, or 222, 16 and 3 under the window test. Zero exact, near or rearranged matches.
- **Previously known?** The path and difference of order were seen in the known case. The following search used fixed positions on other works. Known sequences in BB00011 and BB00171, the text of BH00033, and the index and introduction of BB00016. All steps are located in the linked report.

### [Do the three positions skipped in the long list fix the middle of another invocation?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **The third word disagrees.** The earlier list contains الأبدع الأظهر الأقدر in the inventory. Another reading favors الأنور. BH01036 gives الأطهر.
- **Statistical significance** · Near match seen before the comparison. Only the last form stood directly before العلي الأعلى.
- **Previously known?** The path and difference of order were seen in the known case. The following search used fixed positions on other works. Known sequences in BB00011 and BB00171, the text of BH00033, and the index and introduction of BB00016. All steps are located in the linked report.

### [Does the summary provide the final two words in their relative order?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **The relative order occurs, with a word between them.** BB00016 paragraph 20 gives أعلى before أبهى. This preference alone still permits five insertion positions. No nearby pair among the other five occurs in that work.
- **Statistical significance** · A common order cannot independently select adjacency. One forward, zero reverse. The larger work gives 3:1. Other BB and BH uses within six steps favor this order 40:8 and 328:128.
- **Previously known?** The summary phrase was seen before counting both directions. Known sequences in BB00011 and BB00171, the text of BH00033, and the index and introduction of BB00016. All steps are located in the linked report.

### [Can the preceding words supply the same name that the longer list repeats?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **The same title precedes both forms.** The nearest title with a unique chart address before اسمك is الأعلى in both readings.
- **Statistical significance** · An available cue does not uniquely specify the operation. Five positions before the cue in BB00171 and BH00033. The two readings have different lengths.
- **Previously known?** The path and difference of order were seen in the known case. The following search used fixed positions on other works. Known sequences in BB00011 and BB00171, the text of BH00033, and the index and introduction of BB00016. All steps are located in the linked report.

### [Do the two prayers share the image of fire becoming light?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **The image recurs in both and in other works.** Keep only النار followed by نورا within five word steps. BB00011 paragraph 129 has it in the same paragraph and BB00171 two paragraphs later.
- **Statistical significance** · A thematic parallel without a source instruction to substitute any letters. BB 11, BH 7 and AB 1. No reverse. The occurrence at BH00696 concerns Abraham.
- **Previously known?** The two BB occurrences were known when the search was set. Known sequences in BB00011 and BB00171, the text of BH00033, and the index and introduction of BB00016. All steps are located in the linked report.

## Testing a repeated name outside the known prayers

The evidence for a structure in the original list is much stronger than the evidence for a portable reading rule.

### [Which connected subsets survive without choosing six or specifying 111?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **The repeated name is enough to locate the same group in the long list.** Enumerate every connected subset of at least three different addresses in the final eleven. Check for any member whose value equals the mean.
- **Statistical significance** · The answer was already known and these are related passages. Exactly one balanced subset in the long list, unchanged by either alternative reading. The shorter prayer and its quotation give the same group.
- **Previously known?** The three related passages had been explored. Tests elsewhere exclude named records, families and observed answers. The tests of order, repetition and broader intervals link to the fixed plans, source locations and complete results.

### [How often do comparable shuffles preserve some connected and balanced subset in the longer list?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **The result is sensitive to what is shuffled.** Within unit and length change the chart positions. Separately keep those positions and change the grouped abjad assignments.
- **Statistical significance** · Conditional comparisons on a passage selected for this property. A connected subset of at least three with its mean present survives 6/9,999 chart shuffles and 514/9,999 alphabet shuffles.
- **Previously known?** The three related passages had been explored. Tests elsewhere exclude named records, families and observed answers. The tests of order, repetition and broader intervals link to the fixed plans, source locations and complete results.

### [Is there another uninterrupted run to test with a repeated endpoint and three different titles?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **No other eligible run contains any repeated title.** Require consecutive titles with unique addresses in the summary. Keep only runs with three or more distinct words.
- **Statistical significance** · A required condition is absent, leaving the proposed placement untested. After exclusions 21 BB, 196 BH and 3 AB distinct runs. None repeats a word. No other group satisfies contact and mean.
- **Previously known?** The three related passages had been explored. Tests elsewhere exclude named records, families and observed answers. The tests of order, repetition and broader intervals link to the fixed plans, source locations and complete results.

### [Does retaining the source order inside a smaller component yield a second complete list?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **No separate target of that size is available.** Include each connected component of at least three titles within a longer run and compare with other complete runs.
- **Statistical significance** · No ordering trial. Seven smaller groups, zero other matching whole runs.
- **Previously known?** The three related passages had been explored. Tests elsewhere exclude named records, families and observed answers. The tests of order, repetition and broader intervals link to the fixed plans, source locations and complete results.

### [Do repeated names separated by prose let the rule select a fresh reading?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **Neither other eligible group meets the required mean.** Allow up to nineteen chart words in the same paragraph. Require the component of the repeated title to contain at least three. A nineteen-token span gives no trials.
- **Statistical significance** · Neither miss is close to one point. Zero new sequences for the reading test. Two BB intervals meet the relaxed structure. Total less size times endpoint is +84 in BB00058 and −290 in BB00040.
- **Previously known?** The three related passages had been explored. Tests elsewhere exclude named records, families and observed answers. The tests of order, repetition and broader intervals link to the fixed plans, source locations and complete results.

### [Do common alternate letter forms change the earlier title and suffix counts?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **The run and suffix counts are stable.** Fold alternate heh and yāʾ shapes and the variant tāʾ marbūṭa. Preserve the chart and all other spelling rules.
- **Statistical significance** · Sensitivity check of specified counts only. Unchanged counts in BB, BH, AB, Qur’án and overlapping Library texts.
- **Previously known?** The three related passages had been explored. Tests elsewhere exclude named records, families and observed answers. The tests of order, repetition and broader intervals link to the fixed plans, source locations and complete results.

### [Does a penultimate word at the mean recur more than expected outside length six?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **No excess under either matched alternative.** Count each set of words and penultimate spelling once. Compare grouped changes of the numerical alphabet and changes within each word set.
- **Statistical significance** · Holm .5042 for the two specified tests, without correction for discovery. Four of 8,090 against 3.4 expected. Upper tail .4383. Within-set comparison .768. Remaining six-word readings zero of 246.
- **Previously known?** The three related passages had been explored. Tests elsewhere exclude named records, families and observed answers. The tests of order, repetition and broader intervals link to the fixed plans, source locations and complete results.

### [Are other consecutive titles in Bahá’u’lláh’s Writings unusually often neighbors in the index?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **The distinct-pair comparison gives no reliable excess.** Change placements within unit and spelling length. Count each unordered pair only once after removing the pairs in the original examples.
- **Statistical significance** · Holm .5042 for the two specified tests. Five of 59 versus 3.54 expected. Raw upper tail .2521. One pair accounts for 29 of 35 touching steps when repetitions within different lists count.
- **Previously known?** The three related passages had been explored. Tests elsewhere exclude named records, families and observed answers. The tests of order, repetition and broader intervals link to the fixed plans, source locations and complete results.

### [Is the secondary adjacency result in the Báb stable under removing examples?](https://github.com/empyrien/wordofgod/blob/c43e950e8ba4ffb2c56726ec3130c6de63acb805/research/alignments/title-order.md)

- **One contact changes the inference.** Rerun omitting each pair and then the words of the three original lists.
- **Statistical significance** · An exploratory comparison in the same corpus that supplies the chart. Four of 23 touching, raw .0313. Leave out one touching pair and the tail becomes at least .1031. Removing example words gives one of eight, .3273.
- **Previously known?** The three related passages had been explored. Tests elsewhere exclude named records, families and observed answers. The tests of order, repetition and broader intervals link to the fixed plans, source locations and complete results.

## Gate nine and the turn of the year

Known six and seven, all positions, both endpoint directions.

### [Can an ordinary path across the six give the order?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/gate-month.md)

- **The directed walk keeps only the two ends.** A circular sweep of the top row also misses.
- **Statistical significance** · Retrospective enumeration. No chance or independent transfer claim. 2 complete paths, 0 match
- **Previously known?** The six, the seven and the longer prayer were known before this reconstruction. The Báb’s chart BB00016, prayers BB00011 and BB00171, and the quotation in BH00033. See the linked plans, scans and exact-order audit.

### [Does the shared gate place the repeated title among the known five?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/gate-month.md)

- **I.9 followed by II.9 puts it fifth.** Only Ajmal and A‘lá share a gate. Increasing the unit by one is an assumption.
- **Statistical significance** · Retrospective enumeration. No chance or independent transfer claim. 1 of 6 possible insertions
- **Previously known?** The six, the seven and the longer prayer were known before this reconstruction. The Báb’s chart BB00016, prayers BB00011 and BB00171, and the quotation in BH00033. See the linked plans, scans and exact-order audit.

### [Does the turn from the last month to the first give the same slot?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/gate-month.md)

- **The calendar puts A‘lá before Abhá.** The Báb explicitly names the two ends of the year. Continuing from one to the other is inferred.
- **Statistical significance** · Retrospective enumeration. No chance or independent transfer claim. 1 best insertion, 5 tied without the turn
- **Previously known?** The six, the seven and the longer prayer were known before this reconstruction. The Báb’s chart BB00016, prayers BB00011 and BB00171, and the quotation in BH00033. See the linked plans, scans and exact-order audit.

### [What happens with all six positions free?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/gate-month.md)

- **Gate and month links leave two winners if the tips are the ends.** Keeping the order of the tips in the longer prayer selects the quotation without supplying the four middle positions.
- **Statistical significance** · Retrospective enumeration. No chance or independent transfer claim. 24 of 720 best, 2 of 48 with both tips, 1 of 24 after orientation
- **Previously known?** The six, the seven and the longer prayer were known before this reconstruction. The Báb’s chart BB00016, prayers BB00011 and BB00171, and the quotation in BH00033. See the linked plans, scans and exact-order audit.

### [How specific is the assignment of four months?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/gate-month.md)

- **Two assignments return the quotation alone.** Reversing either direction or cutting the year after 19 changes the result.
- **Statistical significance** · Retrospective enumeration. No chance or independent transfer claim. 8 of 24 label assignments give a unique winner
- **Previously known?** The six, the seven and the longer prayer were known before this reconstruction. The Báb’s chart BB00016, prayers BB00011 and BB00171, and the quotation in BH00033. See the linked plans, scans and exact-order audit.

### [Does the same score settle the seven-name reading?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/gate-month.md)

- **The standalone reading ties with many others.** The additional title has no calendar step or vertical partner among these words.
- **Statistical significance** · Retrospective enumeration. No chance or independent transfer claim. 96 of 5,040 share first place
- **Previously known?** The six, the seven and the longer prayer were known before this reconstruction. The Báb’s chart BB00016, prayers BB00011 and BB00171, and the quotation in BH00033. See the linked plans, scans and exact-order audit.

## The calendar litany and its parallels

The nouns, the descriptions, the six-word stride and competing readings.

### [Is a last-to-first transition actually written in a repeated frame?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **The sequence of nouns follows months 18, 19, 1 in BB00411.** The printed inventory supports the sequence. No other eligible paragraph pair repeats the turn.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 1 known turn, 0 of 15 additional pairs
- **Previously known?** The four anchors were visible before the interior forecast. Earlier research knew of calendar order in the litany. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Do the four descriptions occur close enough to compare their cyclic order elsewhere?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **No other window qualifies within 29 words.** The only two wider cases are from the same visitation. Both give a different order.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 615 BB and 11,647 BH records outside the exclusions
- **Previously known?** The four anchors were visible before the interior forecast. Earlier research knew of calendar order in the litany. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Do the three early months and their titles recur?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **Five short BB windows keep the circular order of the first three.** Joined forms and hamza spelling affect the paired readings. There is no fourth title in these short windows.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 5 BB, 0 BH within 19 words
- **Previously known?** The four anchors were visible before the interior forecast. Earlier research knew of calendar order in the litany. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Do all fifteen interior titles recur every six words?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **Ten titles differ.** Four previously seen anchors were left out of the forecast.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 5 of 15 correct
- **Previously known?** The four anchors were visible before the interior forecast. Earlier research knew of calendar order in the litany. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [What are the words immediately before the descriptions?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **Calendar nouns occupy all nineteen positions under the wider spelling rule.** Medial hamza and attached endings restore four. Allowing مشيتك restores month eleven.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 14 literal, 18 with attached endings, 19 with the last variant
- **Previously known?** The four anchors were visible before the interior forecast. Earlier research knew of calendar order in the litany. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Does the next prayer keep all six of the same pairings?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **The six definite forms miss.** Five related possessive descriptions occur. The continuation after the year differs.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 0 exact, 5 analogous
- **Previously known?** The four anchors were visible before the interior forecast. Earlier research knew of calendar order in the litany. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Do the same six combinations occur in another paragraph?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **Only the source supplies all six.** Allowing possessives adds 29 BB paragraphs with five. No BH paragraph has more than two.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 77 BB and 425 BH paragraphs with at least one
- **Previously known?** The four anchors were visible before the interior forecast. Earlier research knew of calendar order in the litany. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Is the exact six-name order written elsewhere at constant spacing?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **The quotation alone has the order.** The other four spans are 7, 9, 115 and 126 words.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 5 paragraphs contain the six, 1 constant-step fit
- **Previously known?** The four anchors were visible before the interior forecast. Earlier research knew of calendar order in the litany. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

## The same six and a neighboring shape

Test the selection over more than one list and keep the alternate shape.

### [Can the earlier mean rule select the group in the Kāf prayer?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **The first twenty pairs pick out the same six.** No size or value was required. No solution at 19, the same at 23, and two in the whole paragraph.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 1 of 83 connected groups, 2 of 175 in the full paragraph
- **Previously known?** The additional lists and the membership of the six were visible. The rule for selecting a connected set was used in earlier work. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Do the opening invocations in BB00071 permit the group?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **The first fifteen also isolate the six.** The first nineteen and twenty admit a second solution. The scan supports all seven headings with a small difference between headings.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 1 of 29, then 2 of 98 and 2 of 134
- **Previously known?** The additional lists and the membership of the six were visible. The rule for selecting a connected set was used in earlier work. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Can reserving the calendar endpoints reproduce six and seven?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **The visitation allows both known readings.** The longer prayer permits the six but keeps the extra name ahead of Arfa‘ for the seven.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 3 of 4 reconstructions, rule fitted
- **Previously known?** The additional lists and the membership of the six were visible. The rule for selecting a connected set was used in earlier work. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Does the same stepped outline admit a second adjacent solution?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **One shifted pair works when the mean can be anywhere.** In the second shape the mean lies at the tip. Neither equality survives counting final ى as one or doubling marked consonants.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 21 of 16,100 match a member, 3 at the bend, 0 neighboring pairs both at the bend
- **Previously known?** The additional lists and the membership of the six were visible. The rule for selecting a connected set was used in earlier work. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Do the proposed seven positions reproduce a second order?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **Both lists disagree with all winning orders.** Neither list has the seven consecutively. The two first-occurrence orders differ.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 2 solutions from one end and 1 from the other, 0 matches
- **Previously known?** The additional lists and the membership of the six were visible. The rule for selecting a connected set was used in earlier work. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [How often do connected sets of three through seven have this property?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **All seventeen qualifying groups occur in one long visitation.** Only the six and the overlapping seven also occur elsewhere. The large component was capped at size seven.
- **Statistical significance** · Exploratory comparisons on overlapping lists in related material. 1,977 eligible paragraphs, 17 sets
- **Previously known?** The additional lists and the membership of the six were visible. The rule for selecting a connected set was used in earlier work. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

## Starting and ending the six names

Transfer tests outside the quotation family and a direct comparison of lead-in expressions.

### [Can fresh pairs test the strict month score?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **No calendar pair remains outside the seven.** The dictionary has only five mapped titles and the only possible steps use these familiar words.
- **Statistical significance** · Descriptive. Matched words and positions in a list are dependent. 0 usable pairs in 32 lists
- **Previously known?** These comparisons follow the known quotation. Tests outside that family assess whether the proposed rules can be reused. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Can a fresh pair test the direction between neighboring units?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **Only I.11 and II.11 provide evidence.** The correct order occurs in BB00096 ¶16 and is supported by INBA 58. One pair cannot establish the rule.
- **Statistical significance** · Descriptive. Matched words and positions in a list are dependent. 1 forward, 0 reverse, Holm reference 1
- **Previously known?** These comparisons follow the known quotation. Tests outside that family assess whether the proposed rules can be reused. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Does the joint rule restore other lists of names?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **It never uniquely restores an entire fresh list.** Both correct insertions come from one pair. Suppressing links entirely inside the seven in the inclusive panel gives 8 right and 8 wrong.
- **Statistical significance** · Descriptive. Matched words and positions in a list are dependent. 32 clean lists, 2 right and 100 ties out of 102 placements
- **Previously known?** These comparisons follow the known quotation. Tests outside that family assess whether the proposed rules can be reused. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Does expanding the month dictionary preserve the apparent direction?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **Only one clean pair appears, in both directions.** The inclusive panel contains known calendar material.
- **Statistical significance** · Unadjusted .015625 for dependent pairs, absent after excluding the seven. 6 forward only and 0 reverse only in the inclusive panel
- **Previously known?** These comparisons follow the known quotation. Tests outside that family assess whether the proposed rules can be reused. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Can the last title before a list choose the starting tip elsewhere?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **No other strict list forms a connected simple path.** The weaker test with disconnected tips points to the last word in BB00076. BH11737 has the two tips together in the proposed direction.
- **Statistical significance** · Descriptive. Matched words and positions in a list are dependent. 0 eligible strict paths of length at least 3
- **Previously known?** These comparisons follow the known quotation. Tests outside that family assess whether the proposed rules can be reused. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [What follows the phrase ending in Thy Name in another prayer?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **BB00051 explicitly compares the number of Mustagháth.** The same five-word introduction is followed by a single name. The manuscript supports the numerical comparison.
- **Statistical significance** · Descriptive. Matched words and positions in a list are dependent. 1 other occurrence, no sorting instruction
- **Previously known?** These comparisons follow the known quotation. Tests outside that family assess whether the proposed rules can be reused. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Does the greatest value usually come first and the least last?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **The tendency reverses after excluding the seven.** The six and seven keep their extremes under spelling changes. No internal descending order fits.
- **Statistical significance** · Descriptive. Matched words and positions in a list are dependent. 43 to 19 in the 213 lists, 2 to 7 in the 32 clean lists
- **Previously known?** These comparisons follow the known quotation. Tests outside that family assess whether the proposed rules can be reused. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

### [Does the expression about the Hereafter orient the last two titles?](https://github.com/empyrien/wordofgod/blob/af2f7cf7147777d3fd398d8f5a6025adf1232c4b/research/alignments/calendar-evidence.md)

- **No additional paragraph combines the two expressions.** The closing words occur after the quotation stops and have ordinary religious usage.
- **Statistical significance** · Descriptive. Matched words and positions in a list are dependent. 96 BB and 1,060 BH forward time pairs outside exclusions, 0 other joint paragraphs
- **Previously known?** These comparisons follow the known quotation. Tests outside that family assess whether the proposed rules can be reused. Partial Inventory BB and BH, original languages. Exclusions, individual readings and source checks are linked in the report.

## Calendar divisions and a turn at the third month

The month associated with a title and the month heading its unit need separate tests.

### [Do the year and the index invoke the same four operations?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/README.md)

- **The four terms agree in order.** The Bayán gives month blocks. BB00016 ¶3 invokes the four aspects within each name. Neither passage directs a vertical move.
- **Statistical significance** · Descriptive comparisons only. Copies, ordinary vocabulary and multiple related tests preclude a claim of significance. 3 + 4 + 6 + 6, boundaries 3, 7, 13 and 19
- **Previously known?** The quotation and the longer prayer were known. The two rival paths were fixed before opening masked continuations in the additional volumes. Persian Bayán V.3, the Báb’s BB00016 and BB00011, PI originals, and the 27 cited INBA volumes.

### [Does one source demonstrate both a year-end return and ordinary continuation through month three?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/README.md)

- **BB00411 does both.** Paragraph 7 keeps the next month after Ajmal. Paragraphs 11–13 place Bahá after ‘Alá in a different frame.
- **Statistical significance** · Descriptive comparisons only. Copies, ordinary vocabulary and multiple related tests preclude a claim of significance. Two contexts in one work
- **Previously known?** The quotation and the longer prayer were known. The two rival paths were fixed before opening masked continuations in the additional volumes. Persian Bayán V.3, the Báb’s BB00016 and BB00011, PI originals, and the 27 cited INBA volumes.

### [Is the third-month title present in a fresh continuation in the 27 volumes?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md)

- **Only the original quotation qualified.** INBA 31 line 139 matched the quotation in BH00033. Extra checks of attached particles found no other example.
- **Statistical significance** · Descriptive comparisons only. Copies, ordinary vocabulary and multiple related tests preclude a claim of significance. 1 trigger, 4 of 4 old chunks, 0 new trials
- **Previously known?** The quotation and the longer prayer were known. The two rival paths were fixed before opening masked continuations in the additional volumes. Persian Bayán V.3, the Báb’s BB00016 and BB00011, PI originals, and the 27 cited INBA volumes.

### [Can the same test use the ends of months seven and thirteen?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md)

- **Neither description supplies a unique starting cell.** The two descriptions in BB00011 ¶302 lack unique entries in the indexed titles.
- **Statistical significance** · Descriptive comparisons only. Copies, ordinary vocabulary and multiple related tests preclude a claim of significance. 14 of 19 uniquely located, 13 with a downward target
- **Previously known?** The quotation and the longer prayer were known. The two rival paths were fixed before opening masked continuations in the additional volumes. Persian Bayán V.3, the Báb’s BB00016 and BB00011, PI originals, and the 27 cited INBA volumes.

### [Does a downward turn at Ajmal recur in earlier texts outside the source families?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md)

- **No fresh counterpart in the older data.** Of ten BB cues with following titles, five continued to the next calendar month. Both directly preceded by Ajall did so. The one available BH continuation repeated Ajmal.
- **Statistical significance** · Descriptive comparisons only. Copies, ordinary vocabulary and multiple related tests preclude a claim of significance. Downward 0 of 10 BB and 0 of 1 BH, within 19 words
- **Previously known?** The quotation and the longer prayer were known. The two rival paths were fixed before opening masked continuations in the additional volumes. Persian Bayán V.3, the Báb’s BB00016 and BB00011, PI originals, and the 27 cited INBA volumes.

### [Does the noun Jamál predict ‘Alá before Bahá?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md)

- **The first step failed.** No first step in the 53 conservative contexts, including index matter. Two joined bare spellings also miss. The older control gives ‘Aẓamat 80 and 25 times.
- **Statistical significance** · Descriptive comparisons only. Copies, ordinary vocabulary and multiple related tests preclude a claim of significance. 0 of 53 immediate, 0 of 6 wider. Earlier 0 of 189 BB and 0 of 525 BH
- **Previously known?** The quotation and the longer prayer were known. The two rival paths were fixed before opening masked continuations in the additional volumes. Persian Bayán V.3, the Báb’s BB00016 and BB00011, PI originals, and the 27 cited INBA volumes.

### [Does the fourth-month control continue to Anwar or Arfa‘?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md)

- **Neither wins in the conservative screen.** The first INBA 7 control continues Aqdam. No qualifying INBA control gives either rival first.
- **Statistical significance** · Descriptive comparisons only. Copies, ordinary vocabulary and multiple related tests preclude a claim of significance. 0 of 29 immediate and 0 of 16 wider
- **Previously known?** The quotation and the longer prayer were known. The two rival paths were fixed before opening masked continuations in the additional volumes. Persian Bayán V.3, the Báb’s BB00016 and BB00011, PI originals, and the 27 cited INBA volumes.

## Blind title forecasts on manuscript pages

A correct pair and a switch have different requirements.

### [Does BH11692 have an opening outside the staged text?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md)

- **The short opening check passed.** No 16-letter substring at the stated offsets in the joined older works for this or the three reserve incipits. Internal phrases still recur.
- **Statistical significance** · A single catalogue witness with mixed voices. No significance claim or additional language recovered. 0 hits for 5, 6, 7 and 5 overlapping anchors
- **Previously known?** The manuscript and the forecasts were fixed before reading BH11692. Ordinary phrasing and supplemental controls were studied after seeing the first match. NLAI BH1 pp. 212–221, other pinned PI witnesses, and the same comparison volumes. See the linked source notes.

### [What is the next indexed title in the first eligible manuscript pair?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md)

- **The year-end forecast matched.** Two additional blinded AI readers agreed on the phrase. A conjunction and a noun intervene. Who is speaking at this point remains uncertain.
- **Statistical significance** · A single catalogue witness with mixed voices. No significance claim or additional language recovered. NLAI 213.12, 28 to 6. The rival was 47
- **Previously known?** The manuscript and the forecasts were fixed before reading BH11692. Ordinary phrasing and supplemental controls were studied after seeing the first match. NLAI BH1 pp. 212–221, other pinned PI witnesses, and the same comparison volumes. See the linked source notes.

### [Does local wording already predict the NLAI completion?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md)

- **The usual continuation gives the same answer.** Among older BH contexts with the same intervening horizon, eight continue Abhá and one Asmá. The most frequent indexed title following A‘lá is already Abhá.
- **Statistical significance** · A single catalogue witness with mixed voices. No significance claim or additional language recovered. 8 of 9, exact longer context 2 of 3, broad context 469 of 1,192
- **Previously known?** The manuscript and the forecasts were fixed before reading BH11692. Ordinary phrasing and supplemental controls were studied after seeing the first match. NLAI BH1 pp. 212–221, other pinned PI witnesses, and the same comparison volumes. See the linked source notes.

### [Does the third mapped name in the manuscript point down one unit?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md)

- **The next mapped title is A‘lá.** The next mapped title after Abhá is A‘lá even if the disputed readings at 215.3 and 215.8 are omitted. The next cell along the row also fails.
- **Statistical significance** · A single catalogue witness with mixed voices. No significance claim or additional language recovered. 6 to 28, predicted 25
- **Previously known?** The manuscript and the forecasts were fixed before reading BH11692. Ordinary phrasing and supplemental controls were studied after seeing the first match. NLAI BH1 pp. 212–221, other pinned PI witnesses, and the same comparison volumes. See the linked source notes.

### [Can nearby variant readings restore the boundary moves?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md)

- **No listed variant restores one.** All combinations miss after slot seven. Slot thirteen has a successor only in some readings. Counting possible bare forms separately at the opening also fails.
- **Statistical significance** · A single catalogue witness with mixed voices. No significance claim or additional language recovered. 96 combinations, 38 reach the last comparison
- **Previously known?** The manuscript and the forecasts were fixed before reading BH11692. Ordinary phrasing and supplemental controls were studied after seeing the first match. NLAI BH1 pp. 212–221, other pinned PI witnesses, and the same comparison volumes. See the linked source notes.

### [Can ADM2 no. 66 supply a second calendar forecast?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md)

- **Aqwam follows among chart words.** The intervening Atamm is not a unique index term. The excerpt has too few titles for a positional trial.
- **Statistical significance** · A single catalogue witness with mixed voices. No significance claim or additional language recovered. 10 to 5, predicted 11 or 29
- **Previously known?** The manuscript and the forecasts were fixed before reading BH11692. Ordinary phrasing and supplemental controls were studied after seeing the first match. NLAI BH1 pp. 212–221, other pinned PI witnesses, and the same comparison volumes. See the linked source notes.

### [Are both other reserve catalogue entries eligible?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md)

- **No independent title trial.** BH01935 contains a quotation with no usable pair. The heading for BH11685 names Mírzá Músá as the letter writer.
- **Statistical significance** · A single catalogue witness with mixed voices. No significance claim or additional language recovered. 2 checked, 0 usable
- **Previously known?** The manuscript and the forecasts were fixed before reading BH11692. Ordinary phrasing and supplemental controls were studied after seeing the first match. NLAI BH1 pp. 212–221, other pinned PI witnesses, and the same comparison volumes. See the linked source notes.

### [Do the four supplemental year-end cases survive source review?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md)

- **One remains a usable comparison.** INBA 33 admits the reading إلّا على. INBA 38 and 45 duplicate earlier wording. Only the latter duplicate matched the return.
- **Statistical significance** · A single catalogue witness with mixed voices. No significance claim or additional language recovered. 4 screened, 1 apparent segmentation error, 2 prior passages
- **Previously known?** The manuscript and the forecasts were fixed before reading BH11692. Ordinary phrasing and supplemental controls were studied after seeing the first match. NLAI BH1 pp. 212–221, other pinned PI witnesses, and the same comparison volumes. See the linked source notes.

### [Does the year-end prediction repeat on INBA 51 p. 178?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/pages.md)

- **The same title recurs.** KB 620 p. 171 reproduces the same page. The two images count as one witness.
- **Statistical significance** · A single catalogue witness with mixed voices. No significance claim or additional language recovered. 28 to 28, predicted 6 against 47
- **Previously known?** The manuscript and the forecasts were fixed before reading BH11692. Ordinary phrasing and supplemental controls were studied after seeing the first match. NLAI BH1 pp. 212–221, other pinned PI witnesses, and the same comparison volumes. See the linked source notes.

## Testing the position of a calendar turn

Compare position in the work, position in a list and the unit heading.

### [Are vertical steps concentrated at the three boundaries in a work?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md)

- **None at the designated positions.** All 816 alternative triples of positions tie or exceed their score in each catalogue. Restricting to adjacent pairs also gives none at the boundaries.
- **Statistical significance** · Exploratory counts on overlapping samples. The movement is rare even at other positions. No confirmatory probability. BB 0 of 272 versus 3 of 1,035. BH 0 of 2,803 versus 2 of 9,433
- **Previously known?** The 3, 7 and 13 positions were specified before the manuscript. The run comparison was specified after seeing BH00996. Earlier PI representatives outside the source families, the 361 chart entries and 27 INBA volumes.

### [What if we read the month heading over the chart row?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md)

- **Row labels do not restore the effect.** The position of Ajmal is in the first unit even though the prayer pairs it with month three. Rows 3, 7 and 13 show no downward hit.
- **Statistical significance** · Exploratory counts on overlapping samples. The movement is rare even at other positions. No confirmatory probability. BB 0 of 271 and BH 0 of 847
- **Previously known?** The 3, 7 and 13 positions were specified before the manuscript. The run comparison was specified after seeing BH00996. Earlier PI representatives outside the source families, the 361 chart entries and 27 INBA volumes.

### [Can the start of an uninterrupted invocation change the answer?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md)

- **BH00996 changes slot number.** The title in the preceding paragraph moves the apparent third transition to fourth. Its source word denotes month four.
- **Statistical significance** · Exploratory counts on overlapping samples. The movement is rare even at other positions. No confirmatory probability. 1 of 83 BH run types at slot three. 0 of 12 BB
- **Previously known?** The 3, 7 and 13 positions were specified before the manuscript. The run comparison was specified after seeing BH00996. Earlier PI representatives outside the source families, the 361 chart entries and 27 INBA volumes.

### [Do runs in the additional 27 volumes reproduce a turn after the third title?](https://github.com/empyrien/wordofgod/blob/2b853278b2a3bf68cc20d6919fd83f62da8257e0/research/calendar-turn/counts.md)

- **The familiar quotation turns at slot four.** Only one maximal run type was absent from the old sample. Its vertical step went up.
- **Statistical significance** · Exploratory counts on overlapping samples. The movement is rare even at other positions. No confirmatory probability. 0 of 28 eligible types, 0 of 41 eligible occurrences
- **Previously known?** The 3, 7 and 13 positions were specified before the manuscript. The run comparison was specified after seeing BH00996. Earlier PI representatives outside the source families, the 361 chart entries and 27 INBA volumes.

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

## Checks on the six submitted studies and collections

The 227 contributed records above retain their original wording. These rows cover additional checks, including the three draft submissions.

### [Does the synthetic word-root benchmark reproduce its planted result?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/review-december/README.md)

- **Yes, on the planted text.** A gapped example retains more forward adjacency than any shuffled target. Queue coverage is not evidence of a message.
- **Statistical significance** · Descriptive comparison. 6/7 forward steps vs at most 3/7 across 128 shuffles.
- **Previously known?** Synthetic benchmark supplied in PR 5. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the scrambled word sets preserve their sorted ranks?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/review-december/README.md)

- **The pooled values agree but the rank distributions change.** The original comparison cannot isolate everything except order. Keep the earlier finding with this limitation.
- **Statistical significance** · Descriptive comparison. 12/19 decoys reordered. Mean spread rose from 627.63 to 693.42.
- **Previously known?** The contributor in PR 6 identified the problem. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the two talisman calculations in PR 7 check out?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/review-december/README.md)

- **Yes for the stated inputs.** The article supplies the difference between the two sums. This checks arithmetic in an explicit construction.
- **Statistical significance** · Descriptive comparison. 693 − 662 = 31. Separately, 2,052 − 2,041 = 11.
- **Previously known?** Previously observed in the project and restated by the contributor. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can adding a report change a past doubled-letter search?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/doubled-letters/replay.md)

- **Yes, and freezing the earlier index restores the run.** Rerunning the submitted search counts its own evidence links as previous knowledge. The historical replay preserves the original scoring.
- **Statistical significance** · Descriptive comparison. 5 initially eligible passages became 1. Freezing the input index restored all 11 tracked outputs.
- **Previously known?** The original claim and the later reproduction are distinct. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Are the selected PR 8–10 reruns stable across two clean checkouts?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/review-december/README.md)

- **The same eight files differed from the submission twice.** Fourteen PR 8 calls left their outputs unchanged. Three numerical files and five doubled-letter files differed in the other studies.
- **Statistical significance** · Descriptive comparison. 56 entry-point calls per run. This audit covers a selection of studies.
- **Previously known?** The submitted scripts and outcomes were known before the rerun. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Áminah, a title and fourteen letters

The title hypothesis was proposed after the arithmetic was known. A good sum is only one part of the reading.

### [Is the name fourteen above Áminah’s actually ‘Alí?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/aminah/README.md)

- **A supported candidate.** The title precedes two men named ‘Alí elsewhere, and another passage relates ‘Alí to 110. Neither supplies the entire substitution in BB00014 ¶93.
- **Statistical significance** · Descriptive comparison. 96 + 14 = 110. Counting the initial alif twice gives 111 and an alternative reading.
- **Previously known?** Earlier literal and doubled-letter attempts left the discrepancy unresolved. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a copy change the formula counted opposite Áminah?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/aminah/README.md)

- **The article varies.** A title can introduce a personal name. Reading the printed formula literally still leaves the wrong difference with either article choice.
- **Statistical significance** · Descriptive comparison. 289 − 14 = 275 and 320 − 14 = 306. Neither is 96.
- **Previously known?** The formula and proposed deficit were known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do two prayers explicitly enumerate the same fourteen letters as people?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/aminah/README.md)

- **The ordered names agree.** The Báb lists fourteen people with seven distinct given names. In a further copy of the second prayer the list survives and key wording is marginal.
- **Statistical significance** · Descriptive comparison. 14/14 in BB00011 ¶16 and BB00171 ¶13 after the stated conventions.
- **Previously known?** The traditional group is known. Order was specified before another image was checked. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do three title forms in Bahá’u’lláh supply an independent named or numerical comparison?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/aminah/README.md)

- **No qualifying comparison.** The two title hits do not introduce an explicit name or equation. BH00097 separately explains the traditional group of fourteen and four.
- **Statistical significance** · Descriptive comparison. 11,661 BH records. Two title locations, zero eligible comparators.
- **Previously known?** Forms fixed from the Báb study. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do 110 repetitions by night and 92 by day explicitly name ‘Alí and Muḥammad?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/aminah/README.md)

- **The required pair is absent.** The ruled note gives a longer expression and does not state the two proposed names. The related count of five gates also retains its own gap.
- **Statistical significance** · Descriptive comparison. One timed pair, no reversed timed counterpart.
- **Previously known?** The two abjad values are conventional. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Word endings and the four literary modes

The first model uses paragraph endings. A later test keeps word endings when paragraph breaks are removed. The pieces themselves still have to be supplied.

### [Can paragraph endings learned in the Five Modes restore four sections of a Book of Names gate?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md)

- **Yes in the longer group.** All 24 arrangements compete. Related gates are relabeled together in ten groups. Integer arithmetic reproduces the model decisions.
- **Statistical significance** · Two primary outcomes, Holm p = 6.36 × 10⁻¹¹ and .00586. 36/56 complete vs 2.33 expected. 42/56 last pairs vs 28.
- **Previously known?** PR 9 studied the characteristic endings. This test scores orders across books. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the paragraph model reliably distinguish the shorter last pairs?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md)

- **Little separation.** Nineteen complete orders are correct but the two final sections are hard to distinguish by paragraph endings alone.
- **Statistical significance** · One-sided grouped p = .339. 30/56 last pairs vs 27.5 expected.
- **Previously known?** Secondary group of shorter examples. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can all word endings place supplied sections after removing paragraph breaks?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md)

- **96/112 full orders.** The correct last pair wins 56/56 longer and 53/56 shorter gates. The simpler fraction of words ending in kāf alone also scores 109/112 with different errors.
- **Statistical significance** · Shorter last pairs under grouped relabeling, one-sided p = 1/1,024. 48/56 full orders in each group. The sum is descriptive.
- **Previously known?** The longer-set diagnostic preceded the specific shorter-set test. These gates had been seen in another analysis. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the same evidence locate an exact 3 to 4 boundary in continuous text?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md)

- **Zero exact cuts.** The median error is worse than guessing halfway. The earlier 1 to 2 cut fares better but a simple opening cue does better still.
- **Statistical significance** · Descriptive comparison. 3 to 4 median error 99 words vs 37.5. Exact cuts at the first two transitions 72/112 and 9/112.
- **Previously known?** Planned removal of supplied boundaries. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can ending patterns flag missing or damaged section labels in the Book of Names?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/collation.md)

- **Partial check in eight difficult cases.** Three paragraph starts and one 3 then 4 ordering are corroborated. The transcription repeats 3 in that case. Three other starts miss and a physical gap prevents one check.
- **Statistical significance** · Descriptive comparison. Four corroborations, three misses, one unavailable.
- **Previously known?** Selected irregular cases with forecasts before inspecting the relevant headings. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do known prayer openings in Arabic rank higher by endings within a Tablet?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md)

- **Yes in the Arabic group.** Rank around the opening exceeds matched positions in the same work. Removing kāf weakens the result.
- **Statistical significance** · Holm p = .00088. 58 works. Mean 0.634 vs 0.539, with 11 first places.
- **Previously known?** Transfer from the Báb. This measures a change of voice. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the matched prayer comparison also hold in mixed-language Tablets?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md)

- **No support.** The mixed group gives no evidence for the predicted increase. It is not a Persian-only test.
- **Statistical significance** · Holm p = .93424. 166 works. Mean 0.456 vs 0.491.
- **Previously known?** Mixed-language comparison accompanying the Arabic one. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a shift in word endings hold in other Arabic writings of Bahá’u’lláh away from the opening words?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/voice-order/README.md)

- **Both comparisons pass.** Compare 60 words on each side after skipping the nearest 15. Ordinarily changing the addressee can create this signal.
- **Statistical significance** · One-sided sign tails 1.71 × 10⁻²⁴ and 3.06 × 10⁻⁷ under independent work orientations. Both required. 169/200 in the expected direction. 59/75 exceed a nonoverlapping comparison in the same work. Kāf alone gives 172 and 59.
- **Previously known?** Fixed before testing additional works, excluding all 81 with sufficient paragraph flanks. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Four numerical addresses and intelligibility

These studies test ordinary language in the given order without requiring advance knowledge of a sentence.

### [Do the four letters of a gate name locate a readable sequence in its four modes?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/four-amounts/README.md)

- **The planned two comparisons fail.** Keep each selected word, in order. The number of attested adjacent pairs in BH Arabic is close to the shuffle expectation.
- **Statistical significance** · 19,999 draws, one-sided p = .5903 and .80795. 37 eligible gates. 35/111 attested vs 35.27 shuffled and 39.46 for nearby positions.
- **Previously known?** Word indices are an experimental interpretation of four amounts. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a masked reading recognize connected language across two consecutive selections?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/four-amounts/README.md)

- **No extraction judged connected.** One masked AI reader identified two intact prose controls. No selected eight-word row was judged connected.
- **Statistical significance** · Descriptive comparison. Three panels. 0/3 selected readings and 2/3 intact passages.
- **Previously known?** A small qualitative check on the same choices. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Are the selected last and first words across neighboring gates unusually often attested together?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/four-amounts/README.md)

- **A possible lead only.** This comparison was isolated after examining the failed primary result. Gates are shared.
- **Statistical significance** · Exact tail .02554, unadjusted and exploratory. 10/17 vs 7.43 under permutations in the same váḥid. Both reversals give six.
- **Previously known?** Post hoc choice of boundary pairs. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the shorter index supply missing endpoints for a replication?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/four-amounts/README.md)

- **Calibration failed.** The check outside the known displacement fell short of 80 percent. No new words were selected.
- **Statistical significance** · Descriptive comparison. 19/26 outside VI and 19/32 overall.
- **Previously known?** Threshold fixed before this comparison. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can manuscript headings in VIII–XI supply enough independent joins?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/four-amounts/README.md)

- **Too few usable neighbors.** The 53 readings were recorded before extraction. Only 15 usable gates remained and the sample minimum was ten joins.
- **Statistical significance** · Descriptive comparison. Three joins, two in IX and one in X. No new words selected.
- **Previously known?** Eligibility required two units with at least two joins each. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Arithmetic, mirrors and the first nineteen gates

PR 9 proposed the first two checks. The follow-up distinguishes a manuscript word from a proposed correction.

### [Does a manuscript restore 224 in the seven by four by eight calculation?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md)

- **Both copies read 228.** Princeton 7 and Collection 3 agree with the inventory at the disputed digit. No modern transcription repair is justified.
- **Statistical significance** · Descriptive comparison. 7 × 4 × 8 = 224. The difference is four.
- **Previously known?** PR 9 identified the discrepancy. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does multiplying either proposed first result by seven give the later written number?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md)

- **Both copies read 1,567.** The referent of the later operation remains uncertain. A preview already suggested a seven in the units place.
- **Statistical significance** · Descriptive comparison. 1,568 or 1,596 predicted, discrepancies of 1 or 29.
- **Previously known?** Two possible products fixed after the partial preview. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the Book of Names tell the reader to make the Living mirrors of the One?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md)

- **A singular mirror looks more likely than the proposed plural.** The two forms on the right of Princeton 30 image 221 differ from the spelling of ranks on the opposite page. A second copy is needed.
- **Statistical significance** · Descriptive comparison. Two compared forms at BB00003 ¶1733. Comparison at ¶1737.
- **Previously known?** Mirrors proposed in the instructions study. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the Báb give all parts of the unbounded mirror analogy found in BH00097?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md)

- **Close parallel, no complete change of orientation.** BB00506 ¶104 and BB00575 discuss innumerable mirrors and the effect of facing the sun. The same mirror turning away after reflecting was not established.
- **Statistical significance** · Descriptive comparison. 1,196 candidates in 28,125 paragraphs, 42 with both cues and 88 more in adjoining pairs. The excerpt shares 73/94 words in order.
- **Previously known?** BH00097 and four Báb locations were already known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the order of the fourteen in the prayers agree with the first Persian Bayán unit?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md)

- **Thirteen names and one title.** After the Point, the names and patronymics match. The last four Gates are given as ordinals. The Arabic Bayán gives a collective account.
- **Statistical significance** · Descriptive comparison. 19 positions. Gates 2–14 name thirteen, gate 15 uses Ḥujjat.
- **Previously known?** A traditional ordering, with the first positions already known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can a named person at one of eight disputed positions settle which opening formula to use?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md)

- **No secure assignment.** The formulas share eleven of nineteen positions. A final mīm can identify an invocation without identifying a person at a gate.
- **Statistical significance** · Descriptive comparison. 189 locations with a second cue. Eighteen with the targeted letter-name forms, all BB.
- **Previously known?** Two nineteen-letter formulas known before the comparison. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the text support one Point plus eighteen apart from the arithmetic?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md)

- **Yes in a calendar example.** The Persian Bayán ¶1154 distinguishes one day of the Point from eighteen of the Living. A difference of one by itself cannot dictate article handling.
- **Statistical significance** · Descriptive comparison. حي and واحد give 18 and 19, or 49 and 50 with the article.
- **Previously known?** Established counting of the Living and a single unit. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [In the Persian Bayán does mīm turn to sīn in the broken line?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md)

- **The predicted sīn is legible.** Sīn turns to bāʾ and mīm to sīn. The passage goes on letter by letter in a discussion of repentance.
- **Statistical significance** · Descriptive comparison. Two named steps. See BB00001 ¶1313 and INBA 62 p. 259.
- **Previously known?** The first link was visible. The second was predicted before the image. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## A prayer on the opening formula and three lists of four

The Báb’s prayer for Niʿma names the opening formula. The full rule must account for interruptions as well as exact initials.

### [Do the opening initials in the Niʿma prayer continue past the first six?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md)

- **The seventh fits and the eighth breaks.** Seven parallel expressions spell بسم الله. The next standalone conjunction introduces a word starting with shīn.
- **Statistical significance** · Descriptive comparison. Six already visible. One new initial confirmed before the first mismatch.
- **Previously known?** Located through the letter screen in BB00041 ¶54. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the same procedure provide the entire nineteen-letter opening?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md)

- **It stops short.** The later explicit names favor the Qur’ánic formula in seven distinctive positions. The missing rāʾ is only the initial of the next noun.
- **Statistical significance** · Descriptive comparison. Seven of eight discriminating positions have corresponding names. The mathematical rule does not fill positions 8–19.
- **Previously known?** Two possible continuations fixed after six initials. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the copy give bāʾ, sīn and mīm where the early petition has gaps?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md)

- **Probable for the beginning only.** The image appears to support the early letter names. The doubled lām and hāʾ positions lack secure explicit names.
- **Statistical significance** · Descriptive comparison. Bayanic Tablets pp. 32–33, one small reproduction.
- **Previously known?** Fixed before reading the copy. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Are alif before lastness and rāʾ before inbisāṭ both written in the copy?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md)

- **No secure alif and no inserted rāʾ.** The unambiguous later yāʾ and mīm do not resolve those gaps.
- **Statistical significance** · Descriptive comparison. Two forecast restorations, neither established.
- **Previously known?** The PI gaps and later words were known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the unbroken conjunction and letter-name streams recover another complete invocation?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md)

- **No second case.** With no choice of nouns the shortened form identified only the source. The full eight-letter continuation did not occur.
- **Statistical significance** · Descriptive comparison. 6,155,977 tokens. The shortened string spans 288 words and passes over two other ثم expressions.
- **Previously known?** The filters were fitted to a known example. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is the same fourteen-name roster followed by the four corners elsewhere?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md)

- **One case in the Niʿma prayer.** The given names match the prior order. No other hit immediately introduces the first corner. Four Gates are not identified as the four corners by this result.
- **Statistical significance** · Descriptive comparison. Four full lists and three lists of given names in six BB records. No BH list.
- **Previously known?** The ¶65 example was already visible. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Are all four rivers explicitly linked to their expected devotions in a different work?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md)

- **All four in the Commentary on All Food.** The four rows implied by separate lists in the prayer appear as actual pairs in BB00247 ¶¶66–69.
- **Statistical significance** · Descriptive comparison. Water, milk, wine and honey. Four contextually linked pairs, checked in Berlin 3655.
- **Previously known?** Conventional river order. Associations specified before this cross-text scan. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Are these devotions linked to all four colors in the same order?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md)

- **A published parallel with a variant.** Lawson presents the expected sequence. BB00008 ¶708 appears to have tamjīd in place of taḥmīd at the second position.
- **Statistical significance** · Descriptive comparison. Four color positions. No exact four-term match in that transcription.
- **Previously known?** Published by Todd Lawson with manuscript differences. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can we assign colors to the four rivers simply by position?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md)

- **Honey and wine exchange places.** In the commentary on Q 2.25 the green river is honey and the red river wine.
- **Statistical significance** · Descriptive comparison. Two of four predicted positions agree.
- **Previously known?** The difference in the river lists was known elsewhere. The relation was fixed before consulting Lawson. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can all four row assignments be compared across two complete lists in a BH text?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/prayer.md)

- **No pair met the screen.** Neither lexical pass found two complete lists in a BH span. Single lists occur and can be quoted language.
- **Statistical significance** · Descriptive comparison. 11,661 originals, spans up to five paragraphs, two vocabularies.
- **Previously known?** Known BH river parallels included. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## When the first becomes last

Reversing a set of assignments differs from reversing a sentence. Source checks, pattern comparisons and unseen words are distinguished.

### [In the Commentary on All Food what becomes last on ascent?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/README.md)

- **The faculty order reverses.** The same four faculties from the opening list occur in reverse, paired with the same devotional acts expressed as words to say.
- **Statistical significance** · Descriptive comparison. Four of four positions change assignment. BB00247 ¶¶66–71 and Berlin 3655 f. 165r–v.
- **Previously known?** The four words in ¶¶70–71 were known. Comparison made during inspection, without a priority claim. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the nearest ascent or descent stem predict the order of four faculties?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/order.md)

- **No transferable direction rule.** Even the source descent list comes before the explicit label. The BH forward match crosses a change of subject.
- **Statistical significance** · Descriptive comparison. Within 180 words outside the source, BB 1/4 cued windows and BH 1/5. With 500 words, 1/7 and 1/9.
- **Previously known?** Rule motivated by the inspected Berlin passage. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is there a second two-way devotional assignment or a matching reversal command?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/order.md)

- **No comparable case established.** Full reversed pairs are absent with the primary vocabulary. Adding qalb gives two long incidental reversals. Neither has the required parallel assignments.
- **Statistical significance** · Descriptive comparison. 122 candidate first and last expressions. The contiguous instruction occurs at the original site alone.
- **Previously known?** Literal first-last instruction already known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do two Arabic covenant lists reverse their faculties while retaining the religious themes?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/order.md)

- **Reversed faculties and three close thematic positions.** The noun for bodies differs and the fourth explanations are not identical. INBA 69 and 98 confirm the two orders.
- **Statistical significance** · Descriptive comparison. Four semantic positions in opposite order. BB00008 ¶207 and BB00026 ¶3.
- **Previously known?** Comparison located in the transfer scan. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the surrounding words name a direction in the three covenant comparisons?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/order.md)

- **No explicit direction cue.** The one matching stem concerns what befell the speaker. It does not tell readers to reverse the list.
- **Statistical significance** · Descriptive comparison. Up to 250 words on either side of BB00008 ¶207, BB00023 ¶66 and BB00026 ¶3.
- **Previously known?** Prediction derived from the explicit ascent instruction. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the Arabic order restore four unseen tokens in the Persian Bayán?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/order.md)

- **The middle two words match.** Acknowledgement of prophethood is correct. Spirits appears where intellects was predicted. The image appears to retain a conjunction absent in PI.
- **Statistical significance** · Descriptive comparison. 2/4 in the transcription at ¶1192. The alternative noun was named before inspection.
- **Previously known?** The surrounding three terms and structure were already visible. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does adding spirits find another four-member covenant series?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/order.md)

- **It fills the known gap alone.** The broader form adds BB00001 ¶1192. No further list in the BH records.
- **Statistical significance** · Descriptive comparison. 16 original hits across five BB works. One additional spirit construction.
- **Previously known?** Added form after reading the held gap. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do two regularly spaced word columns recur with just one in reverse?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/paired.md)

- **No independent case.** All five changed-spacing candidates reuse the same eight-word phrase inside one longer span. No BH reversal.
- **Statistical significance** · Descriptive comparison. 24 orders, steps 2–16. Twelve BH rotations preserve the entire aligned core of 7–22 words.
- **Previously known?** The model is a stricter surface analogue of a semantic pattern. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the three evenly spaced nouns in BH01697 form the predicted four-faculty paragraph?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/parallel.md)

- **The heart belongs to the earlier sentence.** Two of seven preceding tokens agree, below the threshold of four. The series continues to bones. The spacing changes when the conjunction is joined.
- **Statistical significance** · Descriptive comparison. Positions 69, 77 and 85 become 64, 71 and 78.
- **Previously known?** The noun positions were visible before checking their surrounding words. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do six alternating عند and لدى markers recur in another Tablet?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/parallel.md)

- **A filtered recurrence only.** The official BH00305 wording includes an intervening clause with في. The six-clause frame of the original does not recur.
- **Statistical significance** · Descriptive comparison. One other six at gap 18. Gap 12 breaks it.
- **Previously known?** The two markers were noticed in BH01697, which was then excluded. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is there an excess of switching between the two prepositions in the Báb?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/parallel.md)

- **Too few informative cases.** Counts and marker positions remain fixed in each first block. Only two blocks have variable scores.
- **Statistical significance** · Exact Holm-adjusted p = .556. 3 changes vs 2.67 conditional mean across 28 works.
- **Previously known?** Fixed particle test with a separate BH origin. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is there an excess of switching in Bahá’u’lláh outside the discovery passage?](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/parallel.md)

- **The comparison does not pass.** The first mixed block and duplicate-context checks also fail to establish an excess.
- **Statistical significance** · Exact p = .103, Holm-adjusted p = .206. 60 changes vs 55.13 conditional mean across 57 works.
- **Previously known?** BH01697 held out before testing other records. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## What turns when the first becomes last

The instruction and the applications can be checked against Berlin 3655. The relation x → 1,000/x is a model of the four ranks.

### [What does the Báb change after descent is complete and ascent intended?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md)

- **The faculties trade places.** Changing heart, intellect, soul and body to their reverse preserves the devotional functions. Both middle assignments change.
- **Statistical significance** · Descriptive comparison. 4 faculties reversed. 4 functions kept in order.
- **Previously known?** The passage was identified previously in BB00247. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the endpoints and adjacency alone determine a four-place reflection?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md)

- **Yes under the two assumptions.** Exchanging both endpoints leaves two orders. Requiring adjacent steps selects 4 3 2 1.
- **Statistical significance** · Descriptive comparison. 6/24 put the first last. 2 exchange endpoints. 1 of those preserves adjacency.
- **Previously known?** Derived from the named ranks in two texts. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the four named positions determine how to reflect all abjad letters?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md)

- **Two incompatible models agree at all four.** Reflecting within a decimal family or across the full alphabet gives different answers for every remaining letter.
- **Statistical significance** · Descriptive comparison. 4 agreements and 24 disagreements.
- **Previously known?** A comparison of models introduced in this study. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does omitting the thousand predict fourteen points in descent?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md)

- **The units in the source disagree.** The Báb says seventeen points in fourteen stages. Removing 1,000 instead of 1 would produce fourteen points.
- **Statistical significance** · Descriptive comparison. 31 strokes with either omission. 17 versus 14 zeros.
- **Previously known?** The earlier 31 and 17 calculation was known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [How does Bahá’u’lláh order the visible subset of the fifteen sums?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md)

- **In increasing order.** BH00132 gives the opening series to 111. The passage indicates further terms without spelling out a complete second arc.
- **Statistical significance** · Descriptive comparison. One BH run meeting the screen. Seven increasing entries.
- **Previously known?** The context of the eleven lines was known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a separate witness retain both orders of the three elements?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md)

- **Princeton supports the two arcs.** Earth is treated separately. Water, air and fire reverse order when the Báb describes the other direction.
- **Statistical significance** · Descriptive comparison. 3/3 on both sides of BB00046 ¶21.
- **Previously known?** Prediction from the PI transcription. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the second copy settle the proposed precedence of alif over lām?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md)

- **One word remains uncertain.** A separate probable reading of lām concerns the doubling in illā. It cannot resolve the reading in BB00067.
- **Statistical significance** · Descriptive comparison. Two difficult passages. No secure second half in the first.
- **Previously known?** The conflict between the expected relation and PI was visible. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the first Tablet to Salmán prescribe the literal reverse or the predicted replacement?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ranks.md)

- **It describes removing negation.** The subsequent lines do not supply the transposed formula or the proposed replacement.
- **Statistical significance** · Descriptive comparison. 0/2 specific continuations.
- **Previously known?** The initial order of negation was known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Hearing and sight after the numerical ascent

The initial comparison was selected by reading. Sensitivity to spacing and to the choice of verbs is reported.

### [Where do numerical figures, geometry, points, the four names and hearing then sight meet in the reader?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md)

- **Only the two starting examples in the searched material.** The Báb and Bahá’u’lláh both illustrate how a single subject can have different names. No additional instance passed the full screen.
- **Statistical significance** · Descriptive comparison. 109 and 219 tokens before splitting possible prefixed conjunctions. 118 and 262 after splitting.
- **Previously known?** Both texts exposed before specifying the joint screen. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Are the points in the ascent best read as additions to the written number?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md)

- **Two witnesses support the reading by addition.** A raised alif goes to ten. The number of added points follows the decimal place, unlike the letter dots.
- **Statistical significance** · Descriptive comparison. 1, 10, 100, 1,000. Two alifs raised to tens give 20.
- **Previously known?** The compared passage in BH00020 was known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does descent necessarily lower the written number?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md)

- **The two directions can coexist.** After the numerical ascent Bahá’u’lláh associates added points with descent into limitation.
- **Statistical significance** · Descriptive comparison. Three added zeros. No descending series in return.
- **Previously known?** Comparison of neighboring explanations. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the mention of speaking lead to speech, sight and hearing in reverse?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md)

- **The strict repeat is absent.** The corresponding adjectives give hearing before sight. The four devotions do not transfer either.
- **Statistical significance** · Descriptive comparison. 0/3 strict roots in 150 tokens. Adjectives at offsets 31 and 36.
- **Previously known?** Forecast from the example of hearing and seeing in BB00247. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the three-clause use of Q 7:179 reverse the order?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md)

- **It rotates the first to last.** The eye, ear and heart clauses occur in order 2 3 1. Another parallel with different sentences has 3 1 2.
- **Statistical significance** · Descriptive comparison. 2 3 1 differs from 3 2 1.
- **Previously known?** The source verse and BH00020 were exposed. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the two shorter parallels restore the forecast eye clause?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md)

- **Only two clauses recur.** The ear and heart portions do not suffice to establish the full rotation.
- **Statistical significance** · Descriptive comparison. 0/2 complete continuations.
- **Previously known?** Partial parallels in BH00316 and BH01233. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [How often do other three-clause source matches change order?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md)

- **Most keep the source order.** The lexical matches overlap and need individual review. The calibration verse and Tablet were excluded.
- **Statistical significance** · Descriptive comparison. 19 in order, one 2 1 3 and one 3 2 1.
- **Previously known?** The first example selected the screen. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the reversed triple of motions extend to a reversed quartet?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md)

- **The fourth motion remains last.** The passage has a point of beginning nearby. The four motions read 3 2 1 4 and the wording changes at the end.
- **Statistical significance** · Descriptive comparison. One reversed triple. 0/1 full reversal.
- **Previously known?** The triple in BH00952 was known before checking the fourth motion. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the point of beginning predict this motion order independently?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/echo.md)

- **No second eligible BH passage.** A different passage uses different verbs and the usual order. It cannot test this precise cue.
- **Statistical significance** · Descriptive comparison. 0 additional verb sets at 45 tokens.
- **Previously known?** The point 97 tokens before the first case was found afterwards. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Testing repeated lists without choosing the nouns

The screen requires disjoint maximal grammatical runs with the same members. It misses some real examples with different grammar.

### [How common is reversal among repeated lists of three to five items?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/lists.md)

- **Retention predominates.** In the two reversed BH cases the conduct is condemned in both directions. The Báb’s demonstration changes grammatical construction.
- **Statistical significance** · Descriptive comparison. BH 74/79 retained and 2 reversed. BB 670/687 retained and 0 reversed.
- **Previously known?** The list screen was specified before enumeration. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does nearby descent followed by ascent pick out a reverse list?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/lists.md)

- **The eligible BH case stays in order.** The descent refers to sending down verses. The list is part of a blessing.
- **Statistical significance** · Descriptive comparison. 0/1 in BH01269.
- **Previously known?** The two directions were the proposed trigger. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the first two members in reverse predict the third?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/lists.md)

- **Three completions in thirteen chances.** Some longer lists contain a reversed triple even when a same-length search misses them.
- **Statistical significance** · Descriptive comparison. 3/13 among the specified BH conjunction runs.
- **Previously known?** All eligible continuations retained. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does Násút follow the mirrored sequence of realms?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/lists.md)

- **The continuation says and above that.** Malakút, Jabarút and Láhút appear in both orders. The fourth member was not supplied.
- **Statistical significance** · Descriptive comparison. 3 members reversed. 0/1 fourth term.
- **Previously known?** The mirrored triple was already exposed. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can a grammatical search find reversal marked by an author in another tradition?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/lists.md)

- **An explicit local change of perspective.** Shaykh Aḥmad reverses four linked names with their recipients. The surrounding enumeration is longer.
- **Statistical significance** · Descriptive comparison. 4/4 pairs in the identified stretch of SA002 ¶230.
- **Previously known?** The search used the same grammatical rule across the comparison works. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Are the recipients of those four names the four elements?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/lists.md)

- **The elements occur in a separate sequence.** The first group gives human beings, jinn, angels and animals. The next group does contain the name for water found in one Báb tradition.
- **Statistical significance** · Descriptive comparison. 0/4 element forecasts for the first group.
- **Previously known?** The order of the first four names was known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## An elemental chain at the gate of Shíráz

Element names alone do not show which is formed from which. The reported distances and the counts of recitations are kept separate.

### [Do both pilgrimage witnesses contain all three links?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md)

- **A likely omission in one copy.** INBA 83 includes air. In INBA 73 the chain appears to pass over the air link. The readings cannot be ranked by fit.
- **Statistical significance** · Descriptive comparison. Two readings of BH00058 ¶52.
- **Previously known?** The full sequence was previously known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do ‘Alí and Muḥammad immediately follow the elemental chain?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md)

- **The forecast pair is absent.** A spark leads to kāf and nūn. There is no explicit previous change from descent in this chain.
- **Statistical significance** · Descriptive comparison. 0/1 predicted pair.
- **Previously known?** The elemental chain was known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Which extended chains in the Báb really link successive elements?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md)

- **One of the three does.** Two repeat each element with itself. In BB00051 tracing source to product gives air, fire, water, earth.
- **Statistical significance** · Descriptive comparison. 1/3 genuine relays. Neither standard direction.
- **Previously known?** Surface runs were seen before the test of the relations. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the properties supply the directed order in another Tablet?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md)

- **They preserve membership better than direction.** The ring admits two routes from earth. The second Tablet exchanges which property comes first in two pairs.
- **Statistical significance** · Descriptive comparison. 4/4 unordered matches and 2/4 ordered matches.
- **Previously known?** The ordered pairs from BH03017 were known before comparing BH00212. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do pilgrimage distances count down by decimal ranks?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md)

- **The second distance is twenty.** About a thousand steps from the city and twenty from the gate have distinct reference points.
- **Statistical significance** · Descriptive comparison. About 1,000 then 20. No 100, 10, 1 sequence.
- **Previously known?** The numerical ranks came from the Báb. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can a product of letter values predict the two distances?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md)

- **Only the starting example fits.** The value 50 was inferred. The text neither gives a second distance of 50 nor states that the first is an exact thousand.
- **Statistical significance** · Descriptive comparison. 1/138 BH candidates. 0/213 BB, 0/36 AB and 0/21 other prayers.
- **Previously known?** The product was selected after seeing the distances and letters. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the quotient improve on predicting kāf and nūn by their phrase?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md)

- **The phrase already predicts both.** After the same opener with two definite letter names all the comparison pairs also spell Be.
- **Statistical significance** · Descriptive comparison. 12/12 other BH cases.
- **Previously known?** The product suggested the comparison. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does joining twenty to nūn explicitly give one thousand or seventy?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md)

- **The stated effect concerns creation.** The thousand in a later paragraph belongs to a different example.
- **Statistical significance** · Descriptive comparison. 0/2 proposed explicit results.
- **Previously known?** The immediate association was known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is a partner giving product one thousand defined for every letter?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md)

- **Only ten letters have a partner.** For kāf three models give nūn, ṣād or kāf. Two familiar products cannot choose the model.
- **Statistical significance** · Descriptive comparison. 10/28 partners in the ordinary alphabet.
- **Previously known?** Derived comparison of different reflection rules. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Which recitations accompany a change from a pilgrim to others above the pilgrim?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md)

- **All four stay in the same order.** The plural verbs are followed by with you. There is no corresponding second opposite gesture directly introducing the list.
- **Statistical significance** · Descriptive comparison. 4/4 in BH00058 ¶¶43 and 47.
- **Previously known?** The pilgrim’s initial list was known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do two other works give the four acts at a change of gesture?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/gate.md)

- **Only a partial match.** BH00071 has the first two acts. An isolated reference to sanctity in another work cannot complete the list.
- **Statistical significance** · Descriptive comparison. 0/2 complete forecasts.
- **Previously known?** A separate prayer in BH00005 has a known quoted recitation. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Rivers, endpoints and an exact quotient

The Báb gives the rivers on descent and does not spell out a second river list in the ascent.

### [Does an earlier Arabic account share the second BH river order?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md)

- **A precedent in Biḥār al-anwār.** The four drinks occur as wine, milk, honey and water. Other orders occur too.
- **Statistical significance** · Descriptive comparison. 3 2 4 1 in volume 53, p. 206.
- **Previously known?** Both BH sequences were previously known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the same point and origin expression precede the river and motion quartets?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md)

- **The proposed cue is absent before the rivers.** The descent wording follows the list in BH01787. The Súriy-i-Amr introduces seven rivers.
- **Statistical significance** · Descriptive comparison. 0/1 repetition of the proposed cue before 3 2 1 4.
- **Previously known?** The shared order of the two quartets was known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the turn of the faculties reverse the four functions of Q 30:40?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md)

- **The familiar order survives.** The adjacent series stays in order. A different Báb passage exchanges the last two functions.
- **Statistical significance** · Descriptive comparison. 4/4 BH series in source order.
- **Previously known?** The four functions were identified in the Báb. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do addition and division of the endpoints fix all four values?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md)

- **Only three values enter the equations.** Water at 42 yields the quotient 20. Without hamza it is 41. One cannot use both counts at once.
- **Statistical significance** · Descriptive comparison. 840 + 160 = 1,000. 840 ÷ 42 = 20. 49 positive triples with the fourth value free.
- **Previously known?** The river arithmetic was observed before enumerating solutions. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do other repeated openers give comparable lists with both equations?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md)

- **No independent comparable list.** Seven hits use the familiar nouns, two overlap a three-river context, and the remaining Persian example joins separate phrases.
- **Statistical significance** · Descriptive comparison. 10 hits with full spelling and counted hamza.
- **Previously known?** Controls selected after the river equations. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the quotient 50 itself occur alongside the river values?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md)

- **An exact equality with a location in the first slot.** One forward example includes both 20 and 50. The word worth 50 describes the surroundings.
- **Statistical significance** · Descriptive comparison. 6/144,242 general equalities. 1 also has the particular quotients.
- **Previously known?** BB00009 was already known before this check. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the surrounding context supply the missing milk and a fourth comparable member?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/rivers.md)

- **There are three liquids.** The first expression means from around it. Only the following three are rivers.
- **Statistical significance** · Descriptive comparison. 0/2 proposed grammatical checks.
- **Previously known?** The numerical equality was exposed. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## When then introduces the same verbs in reverse

Each PI start is kept in the denominator. Closely related prayers and the selection of a promising phrase prevent a formal discovery claim.

### [Does then predict the reverse of gives life and causes death?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md)

- **It often introduces this particular mirror.** The BH comparison with and has only one such continuation in seven. The Báb has a similar contrast.
- **Statistical significance** · Nominal one-sided p = .00844 for the selected BH contrast. Dependent observations and selection preclude confirmatory use.. BH 19/26 vs 1/7. BB 175/189 vs 4/120.
- **Previously known?** Most successes seen before enumerating all starts. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does this generalize to other pairs with then?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md)

- **The control pairs do not turn.** The comparison requires two different words of at least three letters and their immediate return with conjunction.
- **Statistical significance** · Descriptive comparison. 0/1,731 other BH starts.
- **Previously known?** The life and death expression motivated the comparison. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does learning the preceding context from the Báb identify the exceptions?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md)

- **It predicts the same ending every time.** Only three starts use a nonempty previous context. The score is identical to always choosing the frequent answer.
- **Statistical significance** · Descriptive comparison. 19/26 correct. 0/7 exceptions identified.
- **Previously known?** Connector and observed successes were known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do at least four exceptions continue with to Him you return?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md)

- **None does.** Four mention raising, two life by grace, and one has a second then. The latter is kept as a miss.
- **Statistical significance** · Descriptive comparison. 0/7 against a target of four.
- **Previously known?** Exceptions identified before viewing these words. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can seeing two additional words predict the exceptions more closely?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md)

- **Three exact continuations.** The repeated then case and both how He wills cases worked. The forecasts about graves and justice failed.
- **Statistical significance** · Descriptive comparison. 3/7 subsequent calls.
- **Previously known?** Two words of each exception were already exposed. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [How many successful BH reversals can be read outside the initial transcription?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md)

- **Fourteen have corroboration.** Five remain PI-only here. The later PI release retains the doubled then in a failed case.
- **Statistical significance** · Descriptive comparison. 14/19 corroborated. Six official starts overlap PI, including two misses.
- **Previously known?** Successful and failed sites known in PI. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the printed Five Modes have the two expected second-person verbs?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md)

- **Both read as predicted.** The reading supports the repeated verb at both ends where PI has a different ending. The original counts are retained.
- **Statistical significance** · Descriptive comparison. 2/2 in BB00005 ¶1019.
- **Previously known?** The two unusual readings were known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is before and after a reliable independent signal?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md)

- **No transfer.** Another use in the same paragraph and a separate opening in BH04164 do not repeat the four verbs.
- **Statistical significance** · Descriptive comparison. 0/2 extensions.
- **Previously known?** BH06624 supplied the example. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does grammatical person determine the longer continuation?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md)

- **No new full success.** The second-person passage in the Báb and the two BH third-person examples were all previously exposed.
- **Statistical significance** · Descriptive comparison. 1 BB and 2 BH known successes.
- **Previously known?** The Light Verse commentary supplied both persons. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does grammatical form choose the two missing words and their endings?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/turn.md)

- **Only a small minority of starts complete the form.** The successful past verbs put death first. The successful nouns put the Giver of Life first. All nine were previously exposed.
- **Statistical significance** · Descriptive comparison. 4/49 BH past verbs and 5/26 noun openings.
- **Previously known?** Order was first seen in complete lists. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Two reciprocal pairs and the missing Persian word

The Arabic comparison and the first part of the Persian example were available. All four witnesses concern one passage.

### [Where are first and last and inward and outward both predicated reciprocally?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/names.md)

- **Five sites in the Báb.** The second pair can start on either side. No BH case passed the full double test.
- **Statistical significance** · Descriptive comparison. 5 BB sites in 4 works. 0 BH within 100 positions.
- **Previously known?** The All Food and thirty-one stroke discussions prompted the screen. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the fourth Persian exchange return to دنو?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/names.md)

- **Yes in the comparison witnesses.** PI has باطن instead. The choice was strongly constrained by the preceding Persian and the Arabic parallel.
- **Statistical significance** · Descriptive comparison. 4/4 witnesses support the word. 1/4 has all 16 positions.
- **Previously known?** Continuation fixed at 74e40e8 after seeing part of the last exchange. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does conversely direct readers to reverse a word list elsewhere?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/names.md)

- **The local relation changes.** Return and beginning can be reciprocals. Elsewhere inward and outward exchange roles. No general procedure is specified.
- **Statistical significance** · Descriptive comparison. 7 BB and 22 BH occurrences of بالعكس.
- **Previously known?** Explicit reversal wording motivated the concordance. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do shorter possessive exchanges carry over to Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/names.md)

- **Two recurrent wordings.** The first and last expression and the inward and outward expression have different possessives. The predicted their inward construction in Gems fails.
- **Statistical significance** · Descriptive comparison. 4 strict sites in 1,108 eligible starts. 2 distinct wordings.
- **Previously known?** One instance in Gems and a translation were already known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can a point or repeated one identify these short mirrors?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/names.md)

- **The cues add no new strict example.** Only the known passage in Gems follows the repeated one cue. None has the technical marker nearby.
- **Statistical significance** · Descriptive comparison. 1/17 starts at 40 words. 1/39 at 100 words.
- **Previously known?** Selected after examining unity in Gems. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Completing the four names in the order of the verse

A verb that signals the end of a saying can help find a list even when it cannot choose a different order.

### [Do the two paired contrasts in Gems recur in the Commentary on He?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/saying.md)

- **Yes, with a pair exchange.** The title gaps are 3, 4 and 3. Five of seven internal words match. In another copy the transition verb differs.
- **Statistical significance** · Descriptive comparison. 2/12 broader BH openings in 3 4 1 2 have the repeated possessive and compact sequel.
- **Previously known?** The second set of title positions was visible before the word forecast. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can rotating a raw four-title window demonstrate a change of direction?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/saying.md)

- **A false example starts halfway through a list.** Review of the underlying earlier passage shows three lists in the same ordinary order.
- **Statistical significance** · Descriptive comparison. 3 normal lists. A window at token 66 gives a misleading turn.
- **Previously known?** The numeric search located the candidate. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does ليكمل القول lead to the four names?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/saying.md)

- **All four give the received order.** The predicted final محيط in BH05789 fails. Both copies have عليم. Keeping the usual four names in order is as accurate.
- **Statistical significance** · Descriptive comparison. 4/4 with this cue and 40/40 without it in the compact set.
- **Previously known?** Three successes and all quartet positions were already exposed. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the broader family of completion phrases select another four-term saying?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/saying.md)

- **Only two additional matches to the same four names.** The expanded phrase family includes a Persian construction. The forecast opposing sequence of stages is absent.
- **Statistical significance** · Descriptive comparison. 6/21 lead to the familiar quartet. 0/15 others give another list by the same proxy.
- **Previously known?** Narrow successes preceded the expansion. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do either of the two INBA witnesses supply the exact Q 7:29 formula?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/saying.md)

- **Both appear to give the variant.** The beginning and return correspondence does not establish a verbatim citation.
- **Statistical significance** · Descriptive comparison. 0/2 exact matches.
- **Previously known?** PI gave a variant. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the words for return supply the decimal reflection?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/saying.md)

- **No specified product.** The values depend on which forms and doublings are counted. The longer mirrored family has no independent second instance.
- **Statistical significance** · Descriptive comparison. رجوع = 279 and عود = 80. 1/239 BH and 0/89 BB loose cues lead to the quartet.
- **Previously known?** The two words were known from the same passage. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Two letters and two directions in He

The two manuscript readings concern one passage. A published discussion had already quoted the passage.

### [Which letters indicate the inward and outward in Bahá’u’lláh’s Commentary on He?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md)

- **The prediction from an earlier commentary works.** The paragraph first discusses outward and inward. Then it assigns hāʾ to inward and wāw to outward, preserving the written word.
- **Statistical significance** · Descriptive comparison. 2/2 assignments in BH00073 ¶33. Michigan 962 and 968 agree.
- **Previously known?** Predicted from an earlier commentary outside the exposed opening of the work. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Are the two letter assignments then exchanged?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md)

- **No reciprocal assignment in the interval.** A much later discussion of qualities cannot complete the forecast.
- **Statistical significance** · Descriptive comparison. 0/1 within 100 words.
- **Previously known?** The shorter assignment was tested separately. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Which pairs correspond to descent and ascent in the earlier explanation of Q 57:3?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md)

- **First and Last take descent, Outward and Inward take ascent.** Shaykh Aḥmad discusses why one precedes the other. The values 5, 6, 6, 5 annotate his letter assignments.
- **Statistical significance** · Descriptive comparison. 2/2 directional calls.
- **Previously known?** The reason clause had begun and both direction words were known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do both movement words precede the two BH examples of changing the order of pairs?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md)

- **Neither has both movements as forecast.** Only one compact quartet has both earlier flags in the expected order. They concern sending down a book and the passing of a person.
- **Statistical significance** · Descriptive comparison. 0/2 initial examples. 39/44 compact occurrences have neither preceding flag.
- **Previously known?** The two pair exchanges were known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does reference to a human or pentagonal form explain the other orientation?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md)

- **Five further Báb cases fit.** The five use hāʾ outward and wāw inward. There is no additional BH site to disentangle authorship from subject.
- **Statistical significance** · Descriptive comparison. 5/5 remaining BB paragraphs after excluding four exposed ones.
- **Previously known?** The repeated assignments in both authors motivated this test. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can subject alone fix the direction in an earlier commentator?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md)

- **Two readings within one discussion.** Siyyid Kāẓim uses throat and lips as forecast but also describes appearance and concealment.
- **Statistical significance** · Descriptive comparison. Both orientations in SK004 ¶250. One known four-clause frame in SK125.
- **Previously known?** The shorter historical example was known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [How is 110 reached in the Throne Verse commentary?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md)

- **The number of letters multiplies a letter sum.** Both articles are counted in الحي القيوم. Multiplication by the value of هو gives the ordinary value of ‘Alí.
- **Statistical significance** · Descriptive comparison. 10 × (5 + 6) = 110.
- **Previously known?** The stated result had been visible before the operation was predicted. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the same explicit multiplication recur in the comparison sources?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/pronouns.md)

- **No second primary example.** The earlier comparison uses six and seven. In another candidate the verb concerns a parable.
- **Statistical significance** · Descriptive comparison. 0 additional explicit examples in BB or BH.
- **Previously known?** The SK004 calculation supplied the operation. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Three named stations in the commentary on wāw

Repeated mentions of a name are compressed. The five positions cover seventy-seven tokens.

### [Does the Báb’s named ascent return to the first name?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ladder.md)

- **Bahí returns after Quddús.** The first rise is tenfold. The second has an additional eighty, the value of fāʾ. The connection to eighty is explicit and the equation is an interpretation.
- **Statistical significance** · Descriptive comparison. 17, 170, 1,780, 170, 17. Seven mentions over 77 positions.
- **Previously known?** The beginning of the sequence was known before the ending was predicted. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do three other exact token calls find the same names?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ladder.md)

- **The specific positions fail.** BB00288 instead associates related expressions with beginning, middle and end of number.
- **Statistical significance** · Descriptive comparison. 0/3 token calls. Positions 9.79, 9.83 and 9.87 form a separate comparison.
- **Previously known?** Selected by the numerical parallel. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can all three names form the same series in another work?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ladder.md)

- **No independent opportunity.** The two occurrences of the rarest name in BH do not give a joint opening.
- **Statistical significance** · Descriptive comparison. 1 BB work with all three, the original. 0 BH.
- **Previously known?** Derived from the stated Báb series. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can a direction word before one name predict the next?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ladder.md)

- **No BH call succeeds.** The only BB successes are in the motivating passage. Some downward movements concern revelation or hands.
- **Statistical significance** · Descriptive comparison. 0/7 BH and 3/8 BB.
- **Previously known?** Movement and name rule fixed before the search. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the two short BH returns give two independent examples?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ladder.md)

- **Both are the address to the Tsar.** The conjunction and an article vary. Neither supplies a third name or intervening movement cue.
- **Statistical significance** · Descriptive comparison. 21/23 aligned positions. One address.
- **Previously known?** The short returns had been located. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Which articles make the explicit comparison with al-makr work?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/ladder.md)

- **One article on each side.** Removing both leaves the same equality. Putting an article on both names alone breaks it. Addition cannot settle order.
- **Statistical significance** · Descriptive comparison. 121 + 170 = 291. 90 + 170 = 260. 121 + 201 = 322.
- **Previously known?** The second commentary on wāw states the equality. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## A five-word rise from nine to nine hundred and back

The first admissible word is used at each step. There are many intervening words. The five selected words do not form a sentence.

### [Does a tenfold rise give two identical words on the way back?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/nine.md)

- **One five-place BH match.** Bahá and al-mulk enclose a word for those who discern. The two occurrences of al-mulk have different uses.
- **Statistical significance** · Descriptive comparison. 9, 90, 900, 90, 9. Gaps of 40, 14, 131 and 5 intervening words.
- **Previously known?** First qualifying returns tested after specifying the multiplier. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the center remain 900 under related spellings and counts?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/nine.md)

- **It depends on retaining the contraction.** A mechanical initial article rule leaves both lāms. Counting the doubled rāʾ also changes the value.
- **Statistical significance** · Descriptive comparison. 900 as counted, 870 without contracted article, 840 for the stem, 1,100 counting the doubling.
- **Previously known?** Comparison after seeing the selected word. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the Báb give the same five positions explicitly?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/nine.md)

- **The letter sequence turns earlier.** The Báb links Bahá and nine and al-mulk and ninety. There is a descent to nine before the mention of the letter worth 900.
- **Statistical significance** · Descriptive comparison. ظ = 900, ظاء = 902, تفريس = 750.
- **Previously known?** The closer passage was located after the BH hit. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does another short frame contain the predicted name of ẓāʾ or noun of manifestation?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/nine.md)

- **Related verbs occur, the specified forms do not.** The longer words around the center have a precedent in earlier Qur’ānic commentary.
- **Statistical significance** · Descriptive comparison. 0 additional qualifying cases among seven short frames.
- **Previously known?** The first five words were already known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is a center worth 900 unusual with the outer letters held fixed?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/nine.md)

- **Many remappings supply one.** Keeping the letters of Bahá and malik fixed leaves many opportunities inside the frames.
- **Statistical significance** · Descriptive comparison. 2,199/10,000 banded trials with exact outer words, 4,584/10,000 with the selected outer values.
- **Previously known?** Conditional control after seeing the numerical fit. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Two occurrences of a doubling sequence around thy life

The selected words are separated. The expressions for ascent and descent have different grammatical subjects.

### [Do the five normalized words including حيوتك occur in the same order a second time?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/life.md)

- **The same ordered selection in two works.** They refer to different subjects. The nearby movement words change order.
- **Statistical significance** · Descriptive comparison. 141 and 249 positions. With article the two endpoints give 142.
- **Previously known?** The first passage supplied the selected word sequence. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the second center continue with the word first?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/life.md)

- **The next words are in the house of.** The analogous wording fails even where the selected sequence repeats.
- **Statistical significance** · Descriptive comparison. 0/1 exact continuation.
- **Previously known?** First context and second center known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do near-duplicates give independent evidence for 444?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/life.md)

- **No, and one spelling differs.** The aligned records give different values in PI. The comparison printings support the spelling worth 444.
- **Statistical significance** · Descriptive comparison. 370/373 aligned. حياتك = 439 and حيوتك = 444.
- **Previously known?** The five-word selection motivated the check. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does ascent recur by the remaining two حيوتك tokens?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/life.md)

- **Yes, but the alternative spelling also occurs in this context.** The broader after thine ascent wording does not distinguish the two spellings.
- **Statistical significance** · Descriptive comparison. 2/2 remaining examples. Two of five and two of nine spellings lie in bounded frames.
- **Previously known?** The first two occurrences were already known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do repeated numerical returns exceed comparison alphabets?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/life.md)

- **The repeat count is ordinary under this control.** Every integer multiplier from two to nineteen was tested. Identical words had to recur on return.
- **Statistical significance** · Descriptive comparison. 4,651,001 candidate pairs. 175 hits, 118 distinct triples. 632/999 draws matched or exceeded 17 repeated triples.
- **Previously known?** The tenfold example preceded the broader comparison. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do opposing directions in two works isolate the same numerical return?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/life.md)

- **No compelling excess.** No triple has ascent then descent in two records. A single one has mutually opposite windows in two records.
- **Statistical significance** · Descriptive comparison. 133/999 first-choice and 192/999 wider draws reach this count.
- **Previously known?** The pair with opposite directions was exposed before the check. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## A doubtful third word worth 170

The readings and the modelling choices are reported separately. Two reproductions of one leaf count once.

### [Which reading of the third house does Princeton support?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/staff.md)

- **The shorter form is plausible.** Three houses are visible. The last word is consistent with نقي but a point is unclear and the doubling is insecure.
- **Statistical significance** · Descriptive comparison. 3 houses versus four terms in PI BB00067 ¶7.
- **Previously known?** The alternative printed readings were already known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does an exchange of endpoints explain the variant يقين?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/staff.md)

- **It works after a selective doubling.** Repeating the final yāʾ gives 170. Exchanging the ends gives the other reading. A full reversal fails.
- **Statistical significance** · Descriptive comparison. نقي = 160, نقيي = 170, يقين = 170. Counting the doubling in قدّوس gives 174.
- **Previously known?** Proposed after both readings were visible. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do comparable end exchanges at 170 recur nearby in BH?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/staff.md)

- **No local example.** Only one of the eligible 170 forms has a partner anywhere. Other totals allow many more.
- **Statistical significance** · Descriptive comparison. 0/17 at 170 within 40. 7/2,822 all values within 40.
- **Previously known?** Control after the manuscript comparison. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a nearby staff and Quddús in BH carry the proposed arithmetic?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/staff.md)

- **The words have other referents.** A staff appears in a saying and Quddús is an assumed name. No explicit numerical comparison joins them.
- **Statistical significance** · Descriptive comparison. One pair 42 positions apart. عصا = 161, عصي = 170.
- **Previously known?** The Báb comparison motivated the word search. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the totals 90 and 170 uniquely select two words?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/staff.md)

- **Several adjacent pairs are possible.** No general instruction was found to select the particular two names solely by the common sum.
- **Statistical significance** · Descriptive comparison. 98 types at 90 and 122 at 170. 12 unordered pairs adjacent.
- **Previously known?** Vocabulary control on the motivating equality. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## The tears of my eye and the yearning of my heart

The anchor, total and distance came first. The final rotation and 40-position interval were noticed while reading.

### [Do the names in the Báb’s explicit comparison occur near مكر in BH?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md)

- **Neither order appears nearby.** Three BH records have the ordinary pair with both articles. Two reproduce the address to the Tsar.
- **Statistical significance** · Descriptive comparison. 0 at 100 or 250 positions across 225 candidate anchors.
- **Previously known?** The Báb’s comparison supplied the names and target. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do adjacent pairs worth 260 occur near مكر?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md)

- **Two in a single appeal within prayer 257.** Four different words form the objects of seeing and hearing. Both sums use the written words with their final yāʾ.
- **Statistical significance** · Descriptive comparison. 6 pairs in 5 records under the initial convention. 120 + 140 = 118 + 142 = 260.
- **Previously known?** The secondary search fixed 260, adjacent pairs and 20 places before seeing these two objects. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Are the two 260 sums grammatically parallel?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md)

- **The objects are parallel.** The speaker asks God to see the tears of the eye and hear the yearning of the heart. Including the two verbs breaks equality.
- **Statistical significance** · Descriptive comparison. 260 each for objects. 870 and 830 with the verbs before the conjunction.
- **Previously known?** The four nouns were visible before the construction was checked. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the neighboring two-word positions continue with another 260?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md)

- **Neither matches.** The later pair gives 266 in full and 235 after stripping the article. The earlier includes a short word.
- **Statistical significance** · Descriptive comparison. 0/2 proposed continuations.
- **Previously known?** The first two pairs were known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Which operation takes the first word to the later generosity word?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md)

- **Moving only the first letter gives the bare form.** The full later word includes the article. Whole reversal gives ركم. All arrangements of the bare letters share the sum.
- **Statistical significance** · Descriptive comparison. مكر = 260, كرم = 260, الكرم = 291.
- **Previously known?** Later endpoint chosen after reading. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is a twenty plus twenty division stable in the prayer?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md)

- **Word spacing moves the midpoint.** Joining five isolated conjunctions changes the two halves. A shorter edition lacks the earlier anchor.
- **Statistical significance** · Descriptive comparison. 20 + 20 becomes 18 + 17. Normalized letters divide 76 + 80.
- **Previously known?** The interval was measured after selecting the endpoints. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the same two phrases in another work confirm a local reversal?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/tears.md)

- **The second work has variants and wide separation.** Two readings support both phrases in opposite order but widely separated. Other readings add, drop or change letters.
- **Statistical significance** · Descriptive comparison. One comparison work. A change of wāw gives 266 or 254.
- **Previously known?** Comparison after locating the two phrases. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## How much of the 260 result survives other reasonable choices

Each simulated alphabet applies to the entire BH panel. These are conditional frequencies, without a project-wide significance claim.

### [Do two nearby words recur in opposite order around a second 260 anchor?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md)

- **The one repeating pair keeps its order.** Four nearby comparison totals yield more adjacent pairs. The selected arithmetic alone does not predict a direction.
- **Statistical significance** · Descriptive comparison. 6 pairs. Only one repeated wording.
- **Previously known?** The numerical rule preceded the comparison. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the full pattern of reordered letters and two inner sums repeat?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md)

- **No second BH work passes.** Other three-letter starting words and values were allowed. The prayer supplied the endpoint rule and interval.
- **Statistical significance** · Descriptive comparison. 1 observed work including the starting example. 0 further.
- **Previously known?** Follow-up to the observed prayer. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [How often does the anchor land near two distinct pairs by placement alone?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md)

- **Proximity is plausible in this control.** The word count in each record and the existing sums are fixed while moving the anchor labels.
- **Statistical significance** · Descriptive comparison. 18.67% for two disjoint pairs. 8.15% also requiring subsequent pairs with final ي on both second words.
- **Previously known?** Conditional position test on the observed sums. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [How sensitive is the anagram and sum test to including short words?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md)

- **The rate rises sharply.** The same global alphabets preserve the letters of the bare equation. Changing the minimum length alone alters the opportunities.
- **Statistical significance** · Conditional panel frequencies of 3.59% and 47.28%. No discovery probability.. 359/9,999 for three or more letters. 4,728/9,999 when short words are admitted.
- **Previously known?** Post-selection sensitivity analysis. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does keeping the Báb’s comparison intact affect the simulation?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md)

- **It raises the comparison rate.** Moving values within bands and leaving all letters of the bare equation fixed retains more chances than changing the full alphabet.
- **Statistical significance** · Descriptive comparison. 753/19,999 with the equation fixed, 413 with bands alone and 227 unrestricted.
- **Previously known?** Selected endpoints and interval held fixed. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do other lexical seeing and hearing pairs have equal adjacent objects?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md)

- **No independent strict instance.** The eligible forms include ambiguous words. Under the strict screen the one success comes from the starting prayer.
- **Statistical significance** · Descriptive comparison. 1/11 BH second-person candidates and 1/137 across panels and persons.
- **Previously known?** The motivating prayer selected the verbs. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a broader parallel clause comparison isolate the selected 260?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md)

- **An equality often appears in reshuffled data.** Permuting complete second phrases often yields at least one match. Adding a final yāʾ requirement is a narrower question.
- **Statistical significance** · Descriptive comparison. 1/1,574 observed. At least one in 7,325/9,999 whole-phrase shuffles.
- **Previously known?** Exploratory grammatical proxy after observing the correspondence. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [When equal-sum word pairs return in other Tablets, what order is common?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/controls.md)

- **Keeping each phrase together dominates full reversal.** The original eye and heart words have no comparison within 250. The other phrases often exchange places as units.
- **Statistical significance** · Descriptive comparison. 3,705 groups. Within 250, 841 unchanged, 715 exchanged in pairs, 6 fully reversed.
- **Previously known?** Ordered comparison across different records. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Reversed letters and four expressions worth 222

The ordinary expressions and their complete endings are preserved in the evidence. A boundary choice changes the result.

### [How often do short word spans form literal palindromes?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/palindromes.md)

- **The pattern occurs in both authors.** These are spelling matches over whole words. A known Qur’ānic device and a grammatical boundary can each produce one.
- **Statistical significance** · Descriptive comparison. 69 BB and 123 BH matches. 34 and 103 with three distinct initial letters.
- **Previously known?** The Qur’ānic examples were already known. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the mirrored expressions worth 222 recur in order between consecutive endpoints?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/palindromes.md)

- **No new case without skipping an endpoint.** At 250 a further work appears with two overlapping starts. The selectable span of 222 changes to 228 at the alternative start.
- **Statistical significance** · Descriptive comparison. 873 endpoint combinations at 100. 1,485 at 250. No new consecutive case.
- **Previously known?** Two opposite readings were exposed before the extension. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the two following titles be supplied in BH03547?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/palindromes.md)

- **One right, one wrong.** The first ends with the Wise. The second ends with the Knowing instead of the Seeing. The extended expressions have different totals.
- **Statistical significance** · Descriptive comparison. 1/2 titles.
- **Previously known?** The endpoints and inner phrases were selected before opening the surrounding lines. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the longer intervals favor a single internal order?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/palindromes.md)

- **Nearly even.** Keeping remote choices of endpoints increases overlapping comparisons. The two starting records are excluded.
- **Statistical significance** · Descriptive comparison. 44 agreeing and 43 disagreeing beyond 250.
- **Previously known?** The two examples motivated the comparison. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Sources and reproducibility of the direction tests

Reprints, excerpts, revised inventories and scans are not pooled as independent compositions.

### [Does the newer inventory change the main opportunity count?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/reproduction.md)

- **No new life and death test.** The later archive adds BH records, changes one normalized reading and alters three other surfaces.
- **Statistical significance** · Descriptive comparison. 651 BB unchanged. 18 BH added. 0 new eligible starts.
- **Previously known?** Pinned comparison of c6ce6b9 and 3d000ce. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the reported numerical and order counts be checked from the committed tables?](https://github.com/empyrien/wordofgod/blob/d4bb0e93949466b861d9ed2786d9ea782f803aab/research/points-and-direction/reproduction.md)

- **The independent structural checks pass.** The audit also compares two implementations of the multiplier search. This checks output consistency separately from source interpretation.
- **Statistical significance** · Descriptive comparison. 196 tables checked and 175 first-choice matches compared.
- **Previously known?** Reproduction of the current study. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Fourteen people, seven names and a missing ‘Alí

An alternative reading in one work, with unknown copying relationships. The forecast used familiar lists. It cannot establish the earliest wording.

### [Would another copy include ‘Alí in the fifth place among the repeated names?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens.md)

- **Both longer copies agree.** INBA 14 and Princeton 2 supply the word. INBA 40 and its transcription have only six entries in the second group.
- **Statistical significance** · Descriptive comparison. One exact insertion. Two longer copies, one shorter.
- **Previously known?** The short transcription and the traditional twelve were known before the recorded prediction.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the two groups be read off an invocation of fourteen people?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens.md)

- **First and later appearances agree.** Separating the seven first occurrences from the seven subsequent ones preserves the complete order inside both lines.
- **Statistical significance** · Descriptive comparison. Positions 1–5, 8, 9 and 6, 7, 10–14.
- **Previously known?** Reconstruction. Moving one pair ahead of another gives the same result here.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Which list changes when the seen is named before the unseen?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens.md)

- **Two entire groups exchange places.** The commentary on wāw has first appearances then later ones. The inventory of the commentary on Kun gives the opposite order.
- **Statistical significance** · Descriptive comparison. Two groups of seven. All internal positions preserved.
- **Previously known?** The latter reading still needs checking against print or a manuscript.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the hand, face and two accompanying names have a common value?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens.md)

- **Four written forms give fourteen.** In the surrounding passage the hand plus hāʾ reaches nineteen. Repeating a consonant in the calculation can change a total.
- **Statistical significance** · Descriptive comparison. 14 + 5 = 19. No choice of direction follows.
- **Previously known?** The source associates fourteen and nineteen. We compared the written forms.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Repeated positions and the choice of direction

Overlapping positions are screening results. The distinct forms and the more aggressive spelling rule were kept separate.

### [Can a second seven of written numbers identify the same people?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md)

- **Only the beginning fits.** The first four proposed entries occur in BB00047. The continuation diverges and a parallel transcription marks uncertainties.
- **Statistical significance** · Descriptive comparison. 4/7 initial positions in sequence. No BH assignment confirmed.
- **Previously known?** Continuation proposed from the first group.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do fourteen words in Bahá’u’lláh repeat at the prayer’s exact positions?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md)

- **No exact repetition pattern.** The further rule removing articles and conjunctions also finds none in BH. Its two BB matches refer to the traditional list.
- **Statistical significance** · Descriptive comparison. 3,603,041 normalized BH windows, 1,496 with seven words of distinct form, 57 with matching counts, zero exact.
- **Previously known?** The pattern was fixed by the prayer.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a changed order recur intact in another record by the same author?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md)

- **No different record confirmed the rearrangement.** We tried either group order and a full reverse on windows with seven distinct words.
- **Statistical significance** · Descriptive comparison. Zero changed matches across records with either normalization.
- **Previously known?** Diagnostic for reuse. New language could still be absent from the comparison collection.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Language after seen and unseen

Scores reward adjacent word pairs. The two group orders share twelve of thirteen internal joins. Only three records remained in the rarer direction.

### [Does the assigned order improve the next fourteen words?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md)

- **Original prose usually scores higher.** The rearrangement beat shuffled words much more often than it beat the other direction or the source.
- **Statistical significance** · Descriptive comparison. 102/105 above mean shuffle, 28/105 above opposite, 12/105 above source.
- **Previously known?** Fixed positions and a separate text panel for scoring. None of these passages has seven distinct words.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the two labels consistently select the better of the two orders?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md)

- **Too few opposed examples.** Removing four records with both directions leaves 94 and 3. The smaller group falls below the minimum of five.
- **Statistical significance** · Exact one-sided permutation p = 0.58372. Diagnostic only.. 86,064 of 147,440 assignments at least as favorable.
- **Previously known?** The exact check follows an earlier simulation.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the same score recover an order deliberately disturbed in advance?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md)

- **Context makes recovery easier.** The source was changed by the inverse of the test operation. The wider version includes the joins at both ends.
- **Statistical significance** · Descriptive comparison. 52/105 recovered internally. With surroundings 80/105 recovered and 11 tied.
- **Previously known?** The second comparison is exploratory.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does any changed text make a sustained reading across the following words?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/two-sevens-test.md)

- **No convincing new statement.** The broader search for adjacent labels gives six supported changes worth examining. A particularly fluent change only exchanges grace and mercy.
- **Statistical significance** · Descriptive comparison. 11/105 beat the source in context. 9/84 with full following context. Six of 797 met the separate broader screen.
- **Previously known?** The article, conjunction, and wider vocabulary were secondary checks.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Three years and a return to the first

Shoghi Effendi discusses these years. The comparison of orders is exploratory. Date words can have other meanings.

### [When the earliest year is named last, do the other two also trade places?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dates.md)

- **Nine stays before Eighty.** The Tablet to a Letter of the Living places an appeal about beginning and end between Eighty and Sixty.
- **Statistical significance** · Descriptive comparison. Three accounts. Two orders. Neither is a full reverse of the other.
- **Previously known?** The dates are familiar historical references.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the phrase اول مرة reliably announce the return to Sixty?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dates.md)

- **The new case misses the cue.** The third passage lacks that exact phrase and the explicit year labels. The wider rule predicts the wrong order.
- **Statistical significance** · Descriptive comparison. No fresh case with all three explicit year labels. One miss under the broader rule.
- **Previously known?** Forecast after the first two examples.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do other nearby references to a beginning after Nine and Eighty lead to Sixty?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dates.md)

- **No additional supported return.** Outside the examples the one forward pair with a cue lacks Sixty. An uncued apparent return includes a Persian negative.
- **Statistical significance** · Descriptive comparison. One cued pair among eleven remaining forward pairs.
- **Previously known?** Secondary test after reading the third account.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is the inventory example independent of the Reference Library version?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dates.md)

- **One text crosses paragraph breaks.** BH02033 paragraphs 2–10 align to one published paragraph. Requiring a single paragraph in the inventory misses the relation.
- **Statistical significance** · Descriptive comparison. 417 of 421 normalized positions covered in five matching runs.
- **Previously known?** Alignment after the paragraph search.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a nearby nine identify the extra letter between secret and line?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dates.md)

- **The answer depends on the witness.** Adding ṭāʾ gives 269 from 260 in two copies. A different spelling gives another operation. The following number also fails the extension.
- **Statistical significance** · Descriptive comparison. One qualifying context among 110 BB and 22 BH pairs within eleven positions.
- **Previously known?** The initial numerical agreement was visible before the scan.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Names that change order without changing sum

An identification from a quotation is distinct from a rule for ordering unfamiliar names.

### [Does the order of the offices predict that of ‘Alí and Muḥammad?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/offices.md)

- **No gain over the common order.** In the Báb panel the common order beats the prediction. In BH the sole case supplies no opposite example.
- **Statistical significance** · Descriptive comparison. BB 1/3 against 2/3. BH 1/1.
- **Previously known?** Starting examples excluded.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a corresponding Tablet have the reported phrase near its end?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/offices.md)

- **The Tigris passage has both orders.** The wording in the letter of Khádim points to BH00394. The looser location prediction holds, the stricter location and extra title or place do not.
- **Statistical significance** · Descriptive comparison. One other full phrase. 65 words remain, within 150 but beyond 40. Each name pair totals 202.
- **Previously known?** An earlier discussion by Lambden and the letter are identified in the report.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do ascent and descent improve the prediction of the order of offices?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/offices.md)

- **The common order performs better.** The forty-position vocabulary gives few calls outside BB.
- **Statistical significance** · Descriptive comparison. BB 17/34 against 22/34. BH 0/1.
- **Previously known?** A wider cue test, with no eligible triangle and square pair.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## First and Last, Outward and Inward

The scope of a quotation and the order of the underlying work must be examined separately.

### [How much of the four-pair construction survives the quotation?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/mirrors.md)

- **The first two pairs recur.** The Báb has Inward to Outward, Outward to Inward, First to Last and Last to First. The shorter citation moves directly to Last.
- **Statistical significance** · Descriptive comparison. Two paired clauses quoted out of four.
- **Previously known?** Printed forms and a manuscript of the earlier passage are linked.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the earlier text have the predicted extra preposition or omit Last?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/mirrors.md)

- **Neither forecast fits.** The earlier source lacks the extra fī and includes Last. The printed citation is already shorter.
- **Statistical significance** · Descriptive comparison. Three expectations missed including the scope of quotation.
- **Previously known?** Witness check prompted by the shorter passage.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do other fourfold repetitions give ten times a paired title?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/mirrors.md)

- **Only the starting case.** Four bare spellings of Quddús give 680, ten times the value of the First with its article. The result is spelling sensitive.
- **Statistical significance** · Descriptive comparison. 13 BB and 2 BH exact fourfold runs. No second case.
- **Previously known?** Retrospective arithmetic, including the choice of articles.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## A journey and an alphabet of twenty-eight

The earlier commentaries document related teaching. Similar passages may depend on each other.

### [Must an ascent at the mineral reverse the sequence of letters?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/ranks.md)

- **The next rank continues forward.** The journey in the commentary on hāʾ changes direction. The letters in the comparison series continue through the next worlds.
- **Statistical significance** · Descriptive comparison. Elemental ranks 18–21, mineral 22.
- **Previously known?** The accompanying elemental letters vary in the Báb’s manuscripts.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does another copy supply ṣād, qāf, rāʾ and shīn in order?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/ranks.md)

- **The earlier series does, the photographs do not.** INBA 14, 53 and 86 show only ṣād beside the elements. INBA 67 has the four letters shifted by one place.
- **Statistical significance** · Descriptive comparison. Four images. No complete predicted quartet at those spots.
- **Previously known?** SK125 supplies the expected sequence. The names and worlds are in different passages.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the ordered quartet predict a neighboring name in another work?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/ranks.md)

- **The extension stops at the elements.** Two BB records contain the four elemental names. Neither supplies the expected next title within the rule.
- **Statistical significance** · Descriptive comparison. Two full BB quartets, zero BH. Gaps at most twenty positions.
- **Previously known?** Other Shaykhí lists supply the neighbors.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do consecutive planetary correspondences select the next metal?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/ranks.md)

- **No qualifying run.** The two six-word BH candidates include a different order and a repeated metal.
- **Statistical significance** · Descriptive comparison. No four unbroken names in either direction in BB or BH.
- **Previously known?** The planetary associations supplied the ordering to try.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Moving a digit to a named place

The examples have explicit destinations. Where the rank is unspecified there is no general multiplier.

### [When the text says descend, should the reader always divide by ten?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/second-rank.md)

- **The destination governs the change.** The Báb takes wāw to sīn by naming tens. ‘Abdu’l-Bahá takes nūn to hāʾ by naming units. Bahá’u’lláh raises two alifs to tens.
- **Statistical significance** · Descriptive comparison. 6 to 60, 50 to 5 and 2 to 20.
- **Previously known?** Worked examples with explicit numerical language.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the new pair of letters uniquely identify ‘Alí?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/second-rank.md)

- **The work supplies an interpretation.** Nūn and sīn sum to the value of ‘Alí. Addition does not distinguish their order or other words of equal value.
- **Statistical significance** · Descriptive comparison. 50 + 60 = 110 = 70 + 30 + 10.
- **Previously known?** The text names the result.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can a remainder of ten identify the intended input?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/second-rank.md)

- **The input cancels.** Subtract twenties after multiplying by six, adding one and multiplying by ten. Every integral input leaves ten.
- **Statistical significance** · Descriptive comparison. 10(6n + 1) = 20(3n) + 10.
- **Previously known?** The commentator already generalizes the calculation.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Predicting a letter and predicting a divine name

The printed answers were available. Bracketed qualifications matter in two calculations.

### [Do the numerical instructions reproduce the head letters of the commentary on the Pen?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/pen.md)

- **All published initials recovered.** Applying the stated qualifications and the destination ranks produces the 22 heads. Omitting a qualification changes two answers.
- **Statistical significance** · Descriptive comparison. 22/22 known calculations.
- **Previously known?** ‘Abdu’l-Bahá’s explanation is a positive control.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the first representatives of 200, 20 and 2 occur together in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/pen-test.md)

- **One filtered match.** Two other attributes intervene. Keeping whole predicates together makes a match quite ordinary.
- **Statistical significance** · Descriptive comparison. One full BH hit. Conditional chance 51.72% across thirty double predicates.
- **Previously known?** Post hoc phrase comparison. Filtering to 86 names was material.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a motion signal tell us when to return to the first attribute?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/pen-test.md)

- **No correct return on the marked starts.** Under the short gap rule the cue selects a small subset in each direction. No selected start recovers the intended third name.
- **Statistical significance** · Descriptive comparison. 7 and 2 BB starts, 14 and 5 BH starts. Zero successes.
- **Previously known?** Motion rule applied to existing pairs.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Earlier lists behind a numerical catalogue

Comparisons were selected after noticing overlap. The calculations describe similarity conditional on that choice.

### [Does an older list preserve order among names sharing an initial?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/catalogue.md)

- **Strong agreement with a traditional enumeration.** In the al-Majlisí comparison the eight shared bāʾ entries differ by one exchanged pair. Other initials show different operations.
- **Statistical significance** · Descriptive comparison. 79/86 shared headwords, 147/168 same-initial pairs agree.
- **Previously known?** The strongest common run was seen before calculation.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do those older lists independently choose the three words of the descending example?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/catalogue.md)

- **Initials survive better than names.** The historical catalogues do not select all three exact words. Trying their own headwords added no successful triple.
- **Statistical significance** · Descriptive comparison. No additional three-headword run in the stated tests.
- **Previously known?** Separate comparison against traditional lists.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Four fixed letters in a rectangle

Geometric deductions are ours. The earlier works attest specific table orders.

### [Which four positions keep their indices when the table is transposed?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/rectangle.md)

- **The four decimal initials stay in place.** Equating the row and column indices gives a column twice the row, numbering from zero.
- **Statistical significance** · Descriptive comparison. Positions 1, 10, 19, 28. Values 1, 10, 100, 1,000.
- **Previously known?** Derived from the Eastern abjad and compared to known orders.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the three predicted continuations occur in the earlier tables?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/rectangle.md)

- **A complete historical comparison.** SK070 continues all three orders as expected. SA064 differs in three places of one order.
- **Statistical significance** · Descriptive comparison. 72/72 continuations in SK070. 69/72 in SA064.
- **Previously known?** Closely related sources. These are linked positions, not independent trials.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the four decimal anchors select a unique reading through the other letters?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/rectangle.md)

- **Three routes fit each orientation.** The second letter can be bāʾ, ḥāʾ or hāʾ if the four anchors are fixed. The corpus search gives no independent choice in BH.
- **Statistical significance** · Descriptive comparison. 96 rectangular choices, 18 distinct orders, 3 fixing all four and 3 reversing them.
- **Previously known?** All factorizations and starting corners were compared.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can a historical instruction with both a starting end and a pairing rule recover its title?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/title.md)

- **The 22 letters resolve exactly.** Taking last, first and inward after the prescribed substitutions gives the title of ‘Alí. The starting end is specified.
- **Statistical significance** · Descriptive comparison. 22 positions in the known answer.
- **Previously known?** Worked example in an earlier commentary.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Recognizing unfamiliar language

Word order and blocks of letters provide stronger comparisons. A candidate does not have to be a familiar quotation.

### [Can the score find the original after a deliberate reversal?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/language.md)

- **The positive control succeeds.** The test includes Arabic and Persian controls chosen at four lengths. Some inventory groups appear more than once.
- **Statistical significance** · Descriptive comparison. 963/963 planted cases. 919/963 originals also beat the reversed order of whole words.
- **Previously known?** 963 comparisons from 832 inventory groups.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a strong advantage over mixed letters yield new continuous language?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/language.md)

- **No defensible new passage.** Even an entirely reversed line can score well against individual letter shuffles. Preserving blocks and words challenges that result.
- **Statistical significance** · Descriptive comparison. 183 changed strings from sixteen variants at least twelve characters long.
- **Previously known?** The additional controls followed the first comparison.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the paired-letter route reproduce a known second passage?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/language.md)

- **No complete target via the full substitution.** Most repeated sequences retain their letters. Two three-word reversals preserve whole words.
- **Statistical significance** · Descriptive comparison. 123 comparisons. Plain retention in 74/79 repeated lists.
- **Previously known?** A separate check using known text.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## The crown and the head in the Tablet to Hardegg

The interpretation is already published. It supplies a control for how a local instruction resolves order.

### [Which of the four numbers move to give the attested word?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/crown.md)

- **Only the crown changes place.** The text mentions seventy then forty and puts the crown on the head. Read 40, 70, 7, 10 to obtain معزي.
- **Statistical significance** · Descriptive comparison. All 24 permutations total 127.
- **Previously known?** Earlier interpretation by Stephen Lambden.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is the sum alone enough to determine a new word or continuation?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/crown.md)

- **Order remains ambiguous.** A parallel letter chain is compatible with a name related to guidance. No independent spelling or continuation is fixed.
- **Statistical significance** · Descriptive comparison. No additional continuous passage identified.
- **Previously known?** Tests beyond the published interpretation.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Two verses, one verse and two verses

Numbers can specify group sizes without determining every boundary or an instruction to reverse.

### [Does the Báb state a partition of five verses using the letters of His title?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/five.md)

- **Two groups surround one central verse.** The two bāʾs and intervening alif explicitly allocate the portions in the Book of Names. Witnesses differ near the transition.
- **Statistical significance** · Descriptive comparison. 2 + 1 + 2 = 5.
- **Previously known?** Instructions in the source. The exact boundaries require separate evidence.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do all five candidate endings occur together in another order in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/five.md)

- **One short group in the Súriy-i-Haykal.** Section 22 gives their order as 3, 2, 4, 5, 1. The five-verse instruction does not recur with them.
- **Statistical significance** · Descriptive comparison. Five forms within sixteen tokens.
- **Previously known?** Wider search after the ordered comparison. The passage was already known.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## The numbering of gates

Repeated words and related subject matter affect both comparisons.

### [Do counting words in headings agree with independently numbered gates?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/gates.md)

- **Most positions agree.** Ordinary ordinals and numerical forms can be tested against the sequence. The same word elsewhere need not be a numeral.
- **Statistical significance** · Descriptive comparison. 139/147 overall, 95/103 outside ordinary ordinals.
- **Previously known?** Local numerical practice in the Báb’s text.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can another ordered series in Bahá’u’lláh check the heading calculation?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/gates.md)

- **No qualifying second series.** The screen required at least two independently checkable heading positions. The separate sum of eight and seven also lacked a new exact parallel.
- **Statistical significance** · Descriptive comparison. Zero new qualifying BH runs.
- **Previously known?** Heading and numerical expression screens.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does gate minus unit give a further number of years?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/years.md)

- **Four further matches, sensitive to selection.** All four occur in the Persian Bayán with five or seven years. Some chapters contain several candidate numbers.
- **Statistical significance** · Descriptive comparison. Four additional addresses among fifty with qualifying counts, excluding VI.15.
- **Previously known?** The stronger prediction at the original address failed. Alternative comparison sets are reported.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## One sign and three readings of fifteen

The alternatives are in the published explanation. No universal hamza rule follows from them.

### [Can all three readings be reproduced without altering the fixed letters?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/fifteen.md)

- **The same difference accommodates all three.** The fixed letters leave fifteen. Assigning the variable sign one, ten or six leaves fourteen, five or nine.
- **Statistical significance** · Descriptive comparison. 156 − 141 = 15. Three attested readings.
- **Previously known?** Tablet to ‘Abdu’r-Razzáq.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the other citations of year nine supply an instruction to choose six?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/fifteen.md)

- **The instruction is absent.** The Kitáb-i-Badí‘ and Tablet to Siráj mention the year without the extra step. The Persian Bayán lacks the fuller forecast.
- **Statistical significance** · Descriptive comparison. Two quoted references without the relevant operation.
- **Previously known?** Follow-up to a known solution.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the equal value of glory and dust identify a turn between them?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dust.md)

- **The one close pair is in the opposite order.** The two spellings exchange their opening letters. The close occurrence runs from dust to a salutation in a new paragraph.
- **Statistical significance** · Descriptive comparison. Both give 9 or 14. One pair within forty positions, separated by 27.
- **Previously known?** Retrospective comparison after the hamza explanation.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Periods, rank and the order of mention

The words around the letters tell us which kind of order is meant.

### [When does the highest become lowest in the explanation of the inverted wāw?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/waw.md)

- **At the end of the first six.** The alif between two wāws marks the transition to another creation. The comparable passage identifies the upright alif with the Point.
- **Statistical significance** · Descriptive comparison. Two ends worth six with one medial alif.
- **Previously known?** Bahá’u’lláh’s own explanation of a reported earlier passage.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does naming alif first always place it first in the written name?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/upright.md)

- **Mention and position can differ.** Two examples give alif, hāʾ, bāʾ. Another names the alif first and expressly places it after the other two letters.
- **Statistical significance** · Descriptive comparison. Two reverse mentions and a passage explaining placement.
- **Previously known?** The spelling of the Name was known.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [What does the Báb do with the last letter of Masʿúd?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dal.md)

- **He singles out dāl.** The earlier exposition follows all five letters in order. The passage distinguishes taking the last letter first from reading every sign backwards.
- **Statistical significance** · Descriptive comparison. Five letters. Dāl has value four.
- **Previously known?** The Báb’s account of a dream.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does dāl select the same four subjects in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/dal.md)

- **No complete narrow comparison.** Widening the list adds two overlapping windows in BH00388. They do not establish the same instruction.
- **Statistical significance** · Descriptive comparison. Zero narrow BH lists within 300 positions.
- **Previously known?** A comparison with the Báb’s four subjects.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## The shared end of command and dominion

Keep the earlier commentary, the Báb’s words and our own reconstruction distinct.

### [What connects the first of كن to the last of ملك?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/command.md)

- **The words share kāf.** The four consecutive abjad signs kāf, lām, mīm, nūn yield the ends of one word and the reversed opening three of the other.
- **Statistical significance** · Descriptive comparison. Positions with values 20, 30, 40 and 50.
- **Previously known?** The Báb identifies the shared letter. The proposed route through the interval is ours.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does an independent word pair require the same interval and route?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/command.md)

- **No confirming extension.** A second passage supports twenty as kāf but supplies no independent pair for the full procedure.
- **Statistical significance** · Descriptive comparison. Zero established new pairs.
- **Previously known?** Alternative starts, lengths and permutations are retained in the report.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does Bahá’u’lláh apply the entire longer argument for the five detached letters?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/kun.md)

- **No complete operation found.** The earlier commentator supplies the five signs. Individual steps and changed endings elsewhere leave the full procedure unconfirmed.
- **Statistical significance** · Descriptive comparison. Three search distances, 20, 40 and 150.
- **Previously known?** The calculation belongs to an earlier commentary.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## The four positions of the Point

Known examples prompted this comparison. The assignments support a local reading, with no authority to supply unstated words elsewhere.

### [Do the four stations specify four verbs in another passage of the Báb?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/point-corners.md)

- **All four verbs fit.** First, Last, Outward and Inward correspond to creating, providing, causing death and giving life.
- **Statistical significance** · Descriptive comparison. Four of four actions in four eight-word clauses.
- **Previously known?** The starting passages were familiar. The closing questions were seen later.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the three-out-of-four near miss have support in another witness?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/point-corners.md)

- **The manuscript supports the expected word.** A corrected name and a spelling difference in the verb are separate issues. The transmitted string still differs.
- **Statistical significance** · Descriptive comparison. 3/4 in the unchanged inventory. No new exact whole-string match.
- **Previously known?** Image check after the near miss.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do all four action assignments recur together in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/point-corners.md)

- **The order changes without the four actions.** In BH00073 the two pairs exchange places. The word for creation has a different grammatical role.
- **Statistical significance** · Descriptive comparison. 3412 to 1234. No fourfold assignment in BH under the rule.
- **Previously known?** The four titles themselves are common.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the first two pairs predict a following series of actions?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/mirrors.md)

- **No independent gain.** A fixed order does as well on BB verbs. The gain among agent titles is the original example.
- **Statistical significance** · Descriptive comparison. BB verbs 5/18 against 5/18. BH verbs 0/1.
- **Previously known?** Existing examples were visible before the comparison.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Colour, stone and the direction of travel

A series forced by the wording of a sentence is weak evidence for a separate geometric instruction.

### [How often do four colours appear in either of the two simple orders?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/colours.md)

- **The ordinary order is more common.** The Báb’s initial vocabulary gives 61 overlapping strings of four different colours. A predicted action with white is present as a participle in another copy.
- **Statistical significance** · Descriptive comparison. 25 forward and 3 backwards within 150 positions.
- **Previously known?** Overlapping descriptive counts. The action check was separate.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the movements around the square add an independent constraint in the three examples?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/colours.md)

- **The sentence already enforces the route.** The three geometrically successful cases are forced by the paired wording. The two BH orders compared refer to different things.
- **Statistical significance** · Descriptive comparison. Three redundant walks. BH examples 4132 and 1423.
- **Previously known?** Spatial interpretation checked against the syntax.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can the numbers alone distinguish all four stones?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/stones.md)

- **The last two quantities coincide.** A full reversal in the Five Modes is clear from ruby, emerald, laʿl and diamond. Naming only quantities leaves two sixes.
- **Statistical significance** · Descriptive comparison. 3, 4, 6, 6. The predicted ascent cue failed.
- **Previously known?** The reverse order was already visible in the index before checking colours and context.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does adding five to each day predict the subjects and stones at gates 11 and 12?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/stones.md)

- **The offset fails without an omission.** Gate 11 names Ḥasan by reference to an earlier provision. Gate 12 lacks the expected Ḥusayn. A retrospective fit skips it.
- **Statistical significance** · Descriptive comparison. A five-for-five fit requires a gap.
- **Previously known?** The offset was selected from three known cases.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## The cups and the fourth action

An association between objects can repeat even when an action changes. Additional images of one copy count once.

### [Given inward and honey, which drinks accompany the other three positions?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/transfer.md)

- **Three expected pairings in order.** The first with water, the last with milk and the outward with wine occur in paragraph 138 of the Book of the Reckoning.
- **Statistical significance** · Descriptive comparison. Three further pairs after one exposed pair.
- **Previously known?** Partial information from the surrounding text was available.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the next cups continue with the predicted devotional acts?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/transfer.md)

- **The second and third diverge.** The next paragraph retains the people in order but speaks of Muḥammad and the witnesses. The four acts cannot be substituted.
- **Statistical significance** · Descriptive comparison. Two missed continuations in paragraph 139.
- **Previously known?** The preceding correspondences suggested the test.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do other copies supply giving life after creation, provision and death?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/transfer.md)

- **Magnification is retained.** Princeton 9, Princeton 40 and Istanbul 4517 agree at the fourth action. The preceding honey clause refers to thanks.
- **Statistical significance** · Descriptive comparison. Three witnesses checked. No predicted verb at the last cup.
- **Previously known?** A familiar fourfold formula prompted the attempted repair.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the apparent gap after the verb of provision contain my spirit or my intellect?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/transfer.md)

- **Neither object appears.** The shorter passage stands before the next verb in paragraph 628. The Bayanic images duplicate the layout of Princeton 9.
- **Statistical significance** · Descriptive comparison. Neither of two expected words in the copies checked.
- **Previously known?** Follow-up prompted by a short reading.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does motion vocabulary decide which of the two six-letter names comes first?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/transfer.md)

- **Both orders have the same kinds of cue.** BH has 84 and 46 instances of the two orders. Ascent and descent give similar proportions of the rarer order.
- **Statistical significance** · Descriptive comparison. Ascent 3/8 and descent 4/11 against 46/130 overall.
- **Previously known?** Formulaic headings. Nearby vocabulary can refer to revelation.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Light and fire, milk and honey

Only explicit local wording resolves which change the author is describing.

### [What single replacement takes fire into light by adding five?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/light.md)

- **Alif becomes wāw.** The Báb names the difference and the Gate. Changing the middle letter of نار to give نور preserves both outer letters.
- **Statistical significance** · Descriptive comparison. 251 + 5 = 256. Bāb has value 5.
- **Previously known?** An explicit explanation by the Báb.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the recipient’s action identify fire or light in Bahá’u’lláh?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/light.md)

- **Three scorable cases agree.** The action fits the image. Only BH04852 is a complete example outside the 23 previously identified works.
- **Statistical significance** · Descriptive comparison. 3/3 against 2/3 always light first. One complete new case.
- **Previously known?** Too few fresh examples to establish an ordering rule.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does putting water last require reversing every river?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/water.md)

- **The Báb gives two different orders.** In Kawthar the ascent reverses all four. In the red dome milk, honey and wine stay together before water.
- **Statistical significance** · Descriptive comparison. 1234 becomes 4321 or 2341. The relative order of milk and honey distinguishes them.
- **Previously known?** A written source and an unexpressed place matter in the second account.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do Bahá’u’lláh’s two lists follow either of those orders?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/water.md)

- **Neither order repeats exactly.** One places wine first and water last but keeps milk before honey. The other places water third.
- **Statistical significance** · Descriptive comparison. 4231 and 4213 compared with 4321 and 2341.
- **Previously known?** Two passages with different contexts.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Two secrets and two lines

Retain the words attached to the nouns. A change within a pair need not affect the sentence around it.

### [What trades places between the passage on the elixir and the Tablet of Job?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/lines.md)

- **Two nouns change order.** The Báb has the two lines before the two secrets. Bahá’u’lláh has secrets before lines. The Báb also uses that order elsewhere.
- **Statistical significance** · Descriptive comparison. One exchanged pair. Both orders in the earlier corpus.
- **Previously known?** This is a comparison of the Arabic words in their original clauses.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do both predicted duals reappear in additional copies of the passage in Joseph?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/lines.md)

- **Only the two names are confirmed.** The attempted second confirmation of the two secrets fails. The qualifier translated other or latter is ambiguous.
- **Statistical significance** · Descriptive comparison. One of two requested readings supported in the further images.
- **Previously known?** Check prompted by disagreement between transcriptions.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the two counts of square line come from the same chapters?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/veil.md)

- **One location differs on each side.** Both transcriptions contain the phrase three times. Chapters 26 and 90 coincide. The remaining places are 79 and 88.
- **Statistical significance** · Descriptive comparison. Two common locations out of three in each transcription.
- **Previously known?** Six local image checks concern related copies.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## The two luminaries and two occurrences of lines

Selecting a word once for its position and again for its adjective would manufacture the proposed cue.

### [Do the first four distinct nouns reverse between chapters 101 and 108?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/luminaries.md)

- **The four first occurrences reverse.** Chapter 108 repeats lines after completing the four. The adjective relevant to the proposed instruction occurs on that repetition.
- **Statistical significance** · Descriptive comparison. Four nouns, five positions in chapter 108.
- **Previously known?** Condition on first occurrences. The result disappears with the fuller phrases.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the opposite order of lights and luminaries in Bahá’u’lláh carry a marker for lines?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/luminaries.md)

- **The two apparent reversals bridge repetitions.** Both opposite examples join one ordinary pair to another. Neither supplies the expected marker.
- **Statistical significance** · Descriptive comparison. 52 usual-order comparisons, 50 adjacent. Two opposite comparisons within forty positions.
- **Previously known?** The broader shared-noun search included plurals and relative pronouns.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Three groups in opposite orders across two Tablets

The comparison arose while investigating shared endings. Its frequency after the larger search is unknown.

### [Are the same three groups named in reverse with the two links intact?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/opponents.md)

- **The outer groups exchange places.** BH00283 and BH00459 both use two negative links. The middle term stays fixed. Two further passages lack both links together.
- **Statistical significance** · Descriptive comparison. Four paragraphs with the terms, two with both links.
- **Previously known?** Manuscript and published parallels are linked. A literary comparison.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Given another repeated group of three nouns, can we anticipate their modifiers?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/opponents.md)

- **No complete line recovered.** The two correct words do not complete either set. A recurring predecessor accounts for a common phrase.
- **Statistical significance** · Descriptive comparison. 2/6 exact compared with 1/6 for the frequent predecessor. 0/2 complete.
- **Previously known?** The nouns and their order were known in this partially masked comparison.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Two symbols and a change of grammatical roles

The reversal of three nouns and a change in grammatical roles are different operations.

### [Do the two symbols keep a middle position between matters and names?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/one-temple.md)

- **The ends exchange places.** BB00564 and BB00238 keep concealment at the two symbols. The verbs differ.
- **Statistical significance** · Descriptive comparison. Two three-part passages in opposite orders.
- **Previously known?** Comparison of the identified passages, including images.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the prayer identify a unique second sum after the first name?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/one-temple.md)

- **Two starting values remain possible.** Muḥammad plus mā gives 133. The next addition can give 202 or 220 depending on the base. The first phrase also has a grammatical reading.
- **Statistical significance** · Descriptive comparison. 92 + 41 = 133. The second operation is unresolved.
- **Previously known?** Only this prayer meets the combined search conditions.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Are all six paired nouns in the prayer present in reverse in the comparison Tablet?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/one-temple.md)

- **Only part of the set is there.** Names, secrets and symbols appear. A singular light cannot supply the missing dual. Three expected pairs remain absent.
- **Statistical significance** · Descriptive comparison. Three of six absent.
- **Previously known?** Both BH passages were already known at the time of this check.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [What changes between the two clauses about beauty and the temple?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/temples.md)

- **Former and latter exchange their roles.** The beauty of the former in the temple of the latter gives way to the beauty of the latter in the temple of the former in BH00084.
- **Statistical significance** · Descriptive comparison. Two parallel clauses with exchanged possessors.
- **Previously known?** A comparison in the Súriy-i-Amr.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a reversed blessing in the Tablet of the Maiden repeat the predicted words of witnessing?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/temples.md)

- **The speaker’s role changes.** The next words are شهدت من in place of the expected أشهدني فيها.
- **Statistical significance** · Descriptive comparison. One opposite example. Exact phrase missed.
- **Previously known?** Test after comparing the adjacent blessings.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Reproducing the comparisons of order

Rerunning a calculation checks the implementation. Manuscript readings and the relationship between copies require other evidence.

### [Do all archived tables reproduce from the specified inputs?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/reproduction.md)

- **No changed outputs.** The build reruns the calculations in an isolated directory. Compressed tables are compared after decompression.
- **Statistical significance** · Descriptive comparison. 74 JSON files and 308 tables with 411,199 rows.
- **Previously known?** Input sources, versions and commands in the report.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can we recover the proposed insertion and direction calculation without rerunning the original search?](https://github.com/empyrien/wordofgod/blob/da6c41fff77bbe05033b0e557c328526c3fcf64f/research/twenty-eight-relations/reproduction.md)

- **The row-level checks agree.** Testing each deletion locates the unique missing position. Enumerating the labels reproduces the direction calculation on stored scores.
- **Statistical significance** · Descriptive comparison. One insertion position. 147,440 assignments checked.
- **Previously known?** Independent arithmetic on the stored results, with no independent sampling.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Two horizons and the sun of wisdom

The seven-place comparison came from reading the passages. The equation is explicit in the Báb. Its application to the two Tablets is a proposal.

### [Do two Tablets exchange just the third and seventh words of the same phrase?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **Both orders verified in page images.** BH09507 ¶2 and BH00948 ¶17 keep the horizon, sun, wisdom and conjunction. Both describe a rising.
- **Statistical significance** · Descriptive comparison. One reciprocal template in 1,857 shapes with two preceding words fixed.
- **Previously known?** Both passages preceded the definition of the search.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the Báb expressly put the sun and tāʾ at four hundred?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **Yes, in the commentary on wāw.** BB00047 ¶14 discusses the Point and a servant addressing God. It gives no instruction there to exchange bayān and tibyān.
- **Statistical significance** · Descriptive comparison. Two explicit identifications with 400 in the same paragraph.
- **Previously known?** The source is the Báb’s. We located the statements after comparing the two orders.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is the sun worth exactly the difference between the two endpoints?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **Yes, with the written article retained.** The nouns differ only by tāʾ. The reverse follows arithmetically from the forward reading.
- **Statistical significance** · Descriptive comparison. 494 minus 94 equals 400. Shams gives 300 + 40 + 60.
- **Previously known?** The equality was recognized after seeing the wording.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the interval persist without either article in the Persian Hidden Words?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **Yes, in number 78.** Both nouns and the sun are present. Subḥān intervenes. The exact seven-place phrase is absent.
- **Statistical significance** · Descriptive comparison. 463 minus 63 equals 400.
- **Previously known?** Located retrospectively. Removing both articles preserves the difference automatically.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a single Tablet return to the shorter word after the sun of elucidation?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **A lexical return in BH02532.** Bayān as a book precedes the sun of tibyān and a return to bayān. The second interval lacks a second sun.
- **Statistical significance** · Descriptive comparison. One illustrative passage with three terms in reading order.
- **Previously known?** Follow-up reading in the official Additional Tablets collection.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Checking the number against other words

The shape and the particular words were selected after inspection. The conditional alphabet comparison is not a probability of authorial intention.

### [How many five-place templates have both an exchange and the numerical difference?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **Only the sun of wisdom.** The sun of remembrance gives the same equality in one direction. The second mirror has difference 599 against 110.
- **Statistical significance** · Descriptive comparison. 1,581 templates, 981 countable, two mirrors, two equalities, one overlap.
- **Previously known?** Planned survey of a known example.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Could alternative conventions for letter values explain additional mirrors?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **One additional equality without a mirror.** Both assignments to tāʾ marbūṭa give the same extra example. The endpoints are heaven and holiness.
- **Statistical significance** · Descriptive comparison. 1,577 countable forms, three matches, one mirrored.
- **Previously known?** Sensitivity check following the 28-letter survey.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [How often do rank-preserving changes keep this particular sun equal to tāʾ?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **One in eighty-one for the fixed letters.** The two tens have to supply one hundred. The two hundreds must be consecutive.
- **Statistical significance** · Descriptive comparison. 64 of 5,184 possible assignments.
- **Previously known?** Conditional arithmetic on four known letters.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Are two numerical matches exceptional across the full countable set?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **No excess under the wider comparison.** Across all templates, random reassignment within ranks produces 1.119 matches on average.
- **Statistical significance** · Selected-template diagnostic, without a project-wide correction.. 30,599 of 99,999 draws give at least two. Plus-one tail 0.306.
- **Previously known?** The particular mirrored form is already known.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Does the extra letter travel to a different word?

The known words and the two directions are scored separately. An empty vocabulary screen cannot count as a failure.

### [Does a five-position letter forecast have fresh, attested targets?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **No eligible record remained.** All six eligible works across the full BH sample had already appeared earlier. Four were the known successes.
- **Statistical significance** · Descriptive comparison. Zero eligible after excluding 1,035 works.
- **Previously known?** The word had to occur in a different record and meet the length minimum.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Without the vocabulary test, does the letter give another exact next word?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **No exact hits.** Choosing the usual continuation of the last two visible words scored five.
- **Statistical significance** · Descriptive comparison. 0/51 versus 5/51.
- **Previously known?** Rule fixed after seeing the two nouns.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does inserting tāʾ in another word predict a word after the sun?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **No new base succeeded.** Keep the same article and allow the answer anywhere in the ten-position span.
- **Statistical significance** · Descriptive comparison. 0/410 eligible works.
- **Previously known?** The original word pair was omitted.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does removing tāʾ before the sun work across different word families?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **One familiar oath.** BH08912 gives تالله followed later by الله. Two different successful bases were required.
- **Statistical significance** · Descriptive comparison. 1/227 eligible works, one base.
- **Previously known?** The deletion direction was specified separately.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [How often do the original nouns recur on either side of the sun?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **A minority of opportunities in both directions.** Ten forward sites belong to nine works. Two starts in BH00154 share one later answer.
- **Statistical significance** · Descriptive comparison. Forward 10/87. Reverse 1/3.
- **Previously known?** Descriptive follow-up retaining all starts before the exact solar word.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## What ordinary rhyme and address explain

Nearest endings, distance, attachment and forms of address were checked after discovery. Conditional results concern association, not the rarity of the precise mirror.

### [Does the forward association survive matching rhyme, positions, articles and conjunction?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **The association weakens.** The unrestricted expectation of 3.51 rises to 6.54. Only five matched groups can vary.
- **Statistical significance** · Exact conditional tail 0.5148 using the first eligible sun in each work.. 7/77. One-sided tail moves from 0.0154 to 593/1152.
- **Previously known?** Matched comparison after reading the examples.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the reverse direction or other solar works provide a second test of the rhyme?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **Too few opportunities.** Only two works begin the comparison with tibyān. Removing previously seen solar pairs leaves no tibyān ending.
- **Statistical significance** · Descriptive comparison. 1/2 in reverse. Zero target endings in 65 remaining works.
- **Previously known?** Diagnostic on the selected image.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do direct invocations in the preceding forty positions separate the directions?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **Both directions include an invocation.** Neither of the two focal passages was flagged by those exact prayer words.
- **Statistical significance** · Descriptive comparison. Six of 146 forward and one of six reverse close pairs.
- **Previously known?** The Báb’s commentary suggested testing address.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the closer of Thou art and O people tell us which way the solar exchange goes?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **The only available prediction fails.** BH05577 ¶3 addresses the people but still begins the exchange with bayān. No other marked solar example tests the prayer condition.
- **Statistical significance** · Descriptive comparison. One call in eight other works, zero correct.
- **Previously known?** The cues were suggested by BH09507 and BH00948, both excluded.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the address distinction improve on shorter first without requiring the sun?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **It performs worse.** Use the nearer cue before the first pair in the paragraph. Requiring the full prayer expression gives only one correct.
- **Statistical significance** · Descriptive comparison. 2/8 versus 8/8 on the same cases in 134 works.
- **Previously known?** Separate wider diagnostic, retaining unmarked cases as abstentions.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## All things and the reversed pair

The tests distinguish a preposition, an unprefixed expression, a quotation and a numerical direction.

### [Do the two Qur’anic complements select the two nouns immediately before them?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **One close echo.** BB00002 ¶2345 echoes the Qur’anic book and elucidation of all things. No immediate BH case qualifies.
- **Statistical significance** · Descriptive comparison. One BB trial before removing close echoes and zero BH trials.
- **Previously known?** Qur’án 3:138 and 16:89 suggested these two completions.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does a ten-position allowance distinguish the two complements?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **No improvement.** Always choosing bayān gets all four eligible BB works and ties on the one BH work.
- **Statistical significance** · Descriptive comparison. BB 1/4 against 4/4. BH 1/1 for both.
- **Previously known?** Wider comparison specified with the immediate test.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the reverse passage combine all things with an explicit 361?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **The words occur without that number.** BH00948 ¶17 is the sole qualifying passage. The phrase at 22–23 precedes the longer noun at 34.
- **Statistical significance** · Descriptive comparison. One previously known passage and no stated 361 there.
- **Previously known?** Test of a proposed numerical direction, not an interpretation of every use of all things.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [What happens without the lām before all things?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **The two Bahá’u’lláh sources repeat one passage.** BH11278 ¶22 and Additional Tablets ¶2439 overlap. Four of the eight BB instances come from BB00002.
- **Statistical significance** · Descriptive comparison. Eight BB, one BH, one Reference Library instance.
- **Previously known?** A supplement motivated by the official Additional Tablets wording.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Wisdom and the choice of a single Arabic ending

All works in the earlier sea, sky and star comparisons were removed. The ten contexts differ, though some share shorter formulas.

### [Does bayān two places before wisdom predict the exact word after and?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md)

- **Nine of ten changed forecasts succeed.** The other word is recognition in BH00585. The default and the new rule both miss it.
- **Statistical significance** · Nominal one-sided paired tail 1/512 under independent fair disagreements. No adjustment for prior exploration.. 396/538 versus 387/538. Nine wins, no losses, one tie on changed calls.
- **Previously known?** Fixed at e609491 after reading the star examples. A within-study holdout.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the ending rely on a single repeated opening?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md)

- **Seven distinct four-word openings.** Taking only the first of each gives six wins and a tie. Rains has both endings.
- **Statistical significance** · Descriptive comparison. 10 distinct twelve-word contexts, seven shorter openings.
- **Previously known?** The twelve-word contexts include the answer. Order affects which rains example survives.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does allowing the conjunction to join the next word change the result?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md)

- **A second miss appears.** BH11283 ¶2 gives rains and recognition. The primary score is unchanged.
- **Statistical significance** · Descriptive comparison. 9/11 under the wider spacing.
- **Previously known?** Planned spelling diagnostic.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the two-place cue outperform nearby distances?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md)

- **Nine wins at two, six at three.** Searching the previous forty positions admits many more triggers and thirteen losses.
- **Statistical significance** · Descriptive comparison. Wins at distances one through six are 0, 9, 6, 1, 1 and 1.
- **Previously known?** Overlapping controls on an already selected construction.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the choice persist outside the solar and date clusters?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md)

- **Some examples remain.** Removing the five solar records or the five with a 1290 label leaves four of five each. Removing both leaves two of three.
- **Statistical significance** · Descriptive comparison. 4/5, 4/5 and 2/3.
- **Previously known?** Retrospective exclusions on ten marked cases.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Could the wisdom rule be evaluated in the other collections?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md)

- **No cue-bearing cases.** The same word positions never activated the change there.
- **Statistical significance** · Descriptive comparison. Zero triggers in 13 BB, 21 AB and nine Reference Library records.
- **Previously known?** Overlapping collections were kept separate.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the predicted ending transfer to other nouns usually paired with bayān?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md)

- **Only meanings qualifies.** Two of three have tibyān. The usual alternative after excluding bayān does equally well.
- **Statistical significance** · Descriptive comparison. Three works and one noun against minimums of ten works and three nouns.
- **Previously known?** Separate rule specified after the wisdom outcome.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the unqualified substitution travel to any noun?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/wisdom.md)

- **The ordinary alternative is better.** Among the marked settings no answer repeats bayān, yet most do not give tibyān either.
- **Statistical significance** · Descriptive comparison. 6 versus 46 correct in 159 places involving 45 nouns.
- **Previously known?** Expanded diagnostic excluding all earlier marked records.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Six directions in the heaven of stars

The full set uses stars. A forecast requiring the word for luminary failed first.

### [Is the missing relation between recognition and proof present with the same luminary?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md)

- **Neither direction occurs.** The subsequent complete set uses a different word in the middle.
- **Statistical significance** · Descriptive comparison. Zero of the two specified four-word forms.
- **Previously known?** Two other sides had been observed.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is a separate conjunction the next token in at least six of eight sky passages?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md)

- **None of the eight.** Six use the opening of a blessing instead.
- **Statistical significance** · Descriptive comparison. 0/8 for the conjunction.
- **Previously known?** Fixed before inspecting the eight continuations.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the opening of a blessing repeat in other complete sky expressions?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md)

- **Three further occurrences.** All three continue with the specified next word. The most frequent single-word comparison gets one right.
- **Statistical significance** · Descriptive comparison. 3/8 for the first word and for both.
- **Previously known?** A fresh follow-up prompted by six known blessings.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do utterance and recognition exchange in another setting outside sea and sky?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md)

- **No qualifying exchange.** The pair occurs in four settings when the known heads are allowed.
- **Statistical significance** · Descriptive comparison. Zero additional settings under the exclusions.
- **Previously known?** The four-position search was fixed after seeing the earlier examples.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do all six directions occur in the heaven of stars?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md)

- **Every ordered pair of distinct nouns.** Ten records put utterance, recognition and proof in both roles. No other complete trio appeared in the same search.
- **Statistical significance** · Descriptive comparison. Six directions across ten of 42 sites.
- **Previously known?** Identified during the earlier four-place search.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is the complete set rare once repeats and rhyme are controlled?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md)

- **Common in the restricted comparisons.** When the ten sites keep both word counts and avoid self-pairs, 48 of 76 arrangements are complete.
- **Statistical significance** · Descriptive comparison. Across 42 positions, 664 of 1,588 rhyme-matched draws without self-pairs contain a complete trio.
- **Previously known?** Controls specified after discovering the trio.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the final noun predict a complete continuation in another work?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/stars.md)

- **Two exact matches, both the same wording.** Twelve first words match but only four first pairs do. The common continuation wins on whole phrases.
- **Statistical significance** · Descriptive comparison. 2/15 versus 6/15 complete. First words 12/15 versus 9/15.
- **Previously known?** Five fixed continuations tested on other occurrences. The two hits motivated the wisdom rule.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## The two complements of the sea and pearls

The preposition, date and immediate continuation were evaluated separately. The catalog month is shared by many records.

### [Does into or from predict the order of sea and pearls?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md)

- **The simpler orders do better in the inventory.** Removing both starting passages leaves small favorable Library counts and larger unfavorable BH counts.
- **Statistical significance** · Descriptive comparison. BH Arabic 8/23 versus 16/23. Persian 7/15 versus 8/15.
- **Previously known?** Prompted by the Aqdas and the Tablet to a Letter of the Living.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the complements exchange without moving the images?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md)

- **One pair across records.** BH00849 ¶20 and BH08445 ¶2 give the two orders. The spelling of the pearl plural varies.
- **Statistical significance** · Descriptive comparison. One exchange and six unchanged pairs among 21 works.
- **Previously known?** Observed before the time and continuation checks.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does the partner predict both words across the paragraph break?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md)

- **Same root, different form.** The forecast ان اجمعها becomes ان اجمعوا. Only the first word agrees.
- **Statistical significance** · Descriptive comparison. Zero complete matches in one trial.
- **Previously known?** Two other uses provided the proposed words.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Is this the only same-month pair among the dated sea examples?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md)

- **Yes, within the small frame.** The common 1299-09 label occurs in 126 inventory records. A catalog date does not imply a common day of composition.
- **Statistical significance** · Descriptive comparison. One of 55 possible pairs among eleven dated works.
- **Previously known?** The two date labels were already visible.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Dates and following words outside volume 68

All of the discovery volume, its unqualified month, and the initiating sea and pearl words were set aside.

### [How many other seven-word settings exchange positions five and seven?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md)

- **489 different templates in both directions.** The intervening token is the conjunction in 12,763 of 12,904 comparisons.
- **Statistical significance** · Descriptive comparison. 12,843 distinct record pairs in 11,491 other works.
- **Previously known?** Fixed exact-token search with no spelling changes beyond normalization.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Are these exchanges unusually concentrated in the same month?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md)

- **Little difference from expected.** Stratified assignments give a mean of 31.12 against 34 observed. Removing common sources does not establish an excess.
- **Statistical significance** · One-sided simulation tails 0.3038, 0.1948 and 0.8593.. 34/235 within-year pairs. Stricter 32/206. Without shared sevens 15/111.
- **Previously known?** Previously observed month coincidence in the withheld sea pair.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Does copying the other continuation beat the most common next word?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sea.md)

- **Lower accuracy for the copied word.** Each target is weighted equally. The comparison respects the 78 connected groups.
- **Statistical significance** · One-sided tail 0.8128 by component sign randomization.. 20.73% versus 24.78% across 1,905 targets. Both words match in 4.42%.
- **Previously known?** Forecast fixed outside the motivating volume.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Updated inventory and the solar readings

The comparison uses the two pinned public releases. It cannot assess unpublished readings.

### [Do the twenty focal texts and the dated comparisons survive the release change?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **The focal text bytes and dates agree.** Two of 4,748 referenced IDs change paragraph boundaries. BH00124 and BH00271 retain the same normalized sequences.
- **Statistical significance** · Descriptive comparison. Zero of twenty focal records changed. No dates changed.
- **Previously known?** Comparison of c6ce6b9 and 3d000ce.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Do the additional records supply new eligible predictions?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/sun.md)

- **No marked wisdom cue or eligible letter case.** The one ordinary wisdom prediction in BH01982 agrees. It does not distinguish the competing rules.
- **Statistical significance** · Descriptive comparison. 18 new records and one newly readable item.
- **Previously known?** The two rules were fixed before examining the additions.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

## Rebuilding the sea, stars, wisdom and sun comparisons

An independent computation on the saved tables verifies arithmetic. It does not create another corpus.

### [Can all fifteen stages be run again without using earlier output tables?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/reproduction.md)

- **All outputs match byte for byte.** Input manifests remain separate. The driver checks missing and extra files as well as contents.
- **Statistical significance** · Descriptive comparison. 24 CSV files and 15 generated JSON files.
- **Previously known?** The report gives the pinned inputs and the command.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.

### [Can a second calculation reproduce the matched probability and the main counts?](https://github.com/empyrien/wordofgod/blob/5db17a9370ce4363e8cb13bec8e5e371a6d9c236/research/sea-and-pearls/reproduction.md)

- **The independent arithmetic agrees.** Counting allocations of the right words gives the same fraction as allocating the left. The audit checks the mirror, wisdom, address, stars, dates and revisions.
- **Statistical significance** · Descriptive comparison. 47,504 data rows in 24 files. Exact matched tail 593/1152.
- **Previously known?** Standard-library audit of archived data.. Codex, December 2026. The linked report identifies the sources, earlier work and limits.
