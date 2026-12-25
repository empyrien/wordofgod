# Does the Báb tell a reader to use a position in the Summary?

Written before any run of [`study.py`](study.py). Only the notes in this folder were read. They quote short phrases and describe other passages, and the full texts were not available.

## Answer from the supplied material

**No warrant has been shown.** Nothing quoted in these notes tells a reader to take a recurring position in the Summary (BB00016) as a direction to a passage of longer prose. The notes do show that the Summary and the Book of Names (BB00003) share an order of names. A shared order lets us compare the two works. It does not say that one is a set of reading instructions for the other.

The two closest passages are described without being quoted, so this answer is provisional. One, BB00003 ¶¶4927–4928, is printed at the start of the script's private output. The notes give no coordinates for the other, a direction to read a verse on beauty. BB00373 ¶¶7–9, which [invoke beauty](selection.md), are printed as a possible place to look.

## The quotations reviewed

| Wording or passage | Grammar or reported content | Directs a reader to a place? |
|---|---|---|
| قل الله … فوق, at all 361 verses ([README](README.md)) | قل, "say", is an imperative. What follows is the statement to be said. | No. It directs speech and names no other passage. |
| انه كان / ان كان with three related words ([protocol](protocol.md)) | A particle and a statement about God. No verb addresses the reader. | No |
| الباب التاسع والعشر ([README](README.md)) | A gate heading with an ordinal | No. It labels a place. |
| عدد هو, read by some as عدد هوانتم ([nine](nine.md)) | "The number of *He*", with its two letters named | No. It is a remark about letters and number, and the word division is disputed. |
| كل خير تدركون ([nine](nine.md)) | "You will attain all good". The ending ون marks a statement, not a command. | No. The other reading, تذكرون, has the same ending. |
| ليضاعفن اموالكم … ([selection](selection.md)) | An emphatic verb, most naturally a promise about wealth | No. It shows that an emphatic ending alone does not make an instruction. |
| اذا اردت موت احد ([selection](selection.md)) | "If you wish for someone's death": a condition addressed to "you" | Unknown. The main clause is not supplied, and the note gives the phrase as a forecast. |
| BB00003 ¶¶4927–4928 ([README](README.md)) | Described as reciting a verse suited to a purpose | Not as described. Purpose selects the verse, not position. **Read the original.** |
| A direction to read a verse, before a sequence on beauty ([README](README.md)) | Described only. An excerpt has a form close to Summary ¶55. | Not as described. The prose sends the reader to a verse, the reverse of the proposed rule. **Read the original.** |
| INBA 29, pp. 635 and 638 ([nine](nine.md)) | Described as separating words, numbers and calculation, and as warning against invented rules | No. If confirmed, it counsels caution. |

The [map](map.md) reports explicit operations elsewhere: the first letter of a group of ten (7), counting a name and deducting dāl (67), and taking letters out of a text (104). Not every entry names its author, and one instruction belongs to Rashtí (261). In these reports the operation is **stated in words**. That is a reason to look for a stated rule here too. It does not prove that every rule would be stated.

## Other explanations for positions 3 and 11

| Explanation | Evidence now | What would help decide |
|---|---|---|
| **A copied frame of nineteen verses** | Strongest at present. ان falls at 3 and 11 in all nineteen blocks. A second feature, و, falls at position 6 in eighteen blocks and at 5 in block 12. | Whether each position has its own recurring wording apart from ان |
| Sentence structure | Untested. The word before the particle might call for a different form. | The clause before ان, in the written spelling |
| A lost ه, copied onward | Possible. انه كان is the ordinary formula. In standard grammar, a lightened إنْ before كان usually has ل on the predicate, and "if" would need a main clause. | Images of the verses |
| Transcription practice | Possible. The relevant manuscript pages were not available. | The same images |
| A deliberate marker | Analogy only | A passage that states the use |

The 38 cases are about two facts about one frame, not 38 separate signs. Even a deliberate variation could serve rhythm or grammar.

The script tests the first explanation. It removes every ان and انه, then asks whether each verse can still be assigned to its position from wording shared by the other blocks. If at least 181 of 361 verses, and 19 of the 38 at positions 3 and 11, are placed correctly, the result is a position-specific frame. Chance would place about 19 of 361. If the check fails, the variation stays unexplained. That would not make it an instruction.

## Telling an instruction from a citation

The Arabic and Persian examples in this table are **invented** to show the grammar.

| Question | Instruction for a reader | Something else |
|---|---|---|
| 1. Who acts? | اقرأ, لتقرئن, فرض عليكم ان تقرؤا, بايد بخواند | يقرأ or خوانده شد alone reports an action. أقرأ is "I read". |
| 2. What is the act? | Reading, finding or counting in order to find | اكتب الحرف الأول concerns writing. كتب عليكم means "prescribed", not "wrote". |
| 3. What does the number modify? | الآية الثالثة locates a verse | تسع عشرة مرة counts repetitions |
| 4. What governs the place? | The verb of reading | كما ذكرنا في الباب الثالث cites a place |
| 5. How are guide and target joined? | A stated relation, such as "corresponding to" | Two texts that merely resemble each other |
| 6. Is it applied? | The author works an example or repeats the rule | A modern reader supplies the example |

Mark each passage with one level:

- **0** No direction to a reader. This includes citations and remarks on spelling.
- **1** Read or recite a text, with or without a purpose or a number of repetitions.
- **2** Find a place by position within one text.
- **3** Use one text to find a place in another, with both identified.
- **4** Use a recurring position or particle in the Summary to find longer prose, stated in the passage itself.

**Only level 4 warrants the proposed rule.** Level 3 would justify designing a separate test. Levels 1 and 2 do not support it, however many there are. Statements that meaning is hidden are level 0 unless they also say what to do.

Two readers should mark levels separately from the original words. Keep disagreements. For levels 3 and 4, read the whole paragraph and check a second witness.

## The fixed survey

All records in panel BB are read. Marks are ignored in searching and kept in the contexts. A text noun (verse, gate, letter, name and similar) must stand within 8 words of the verb. A place or a link may stand within 15.

| Label | Rule |
|---|---|
| `reader_rule` | Direction to read or look, a text noun, a place (text noun with an ordinal within two words) and a linking word |
| `located_reading` | The same without a link |
| `linked_reading` | The same without a place |
| `recitation`, `looking` | A direction and a text noun only |
| `writing` | A verb of writing with a text noun, or a spelling term beside a letter or word |
| `citation` | "As", "he said", "we mentioned" and similar, followed by a place, with no direction nearby |
| `worked_example` | "For example" with a text noun and a place or link, with no direction nearby |
| `known_quotation` | Familiar Qur'anic openings such as اقرأ باسم ربك |
| `set_aside` | Forms written with أ, probably first person |

Directions include imperatives, forms with ل, stated obligations, conditions such as "whoever reads", and Persian constructions such as تلاوت نمايد.

Two narrow searches run separately: "three" and "eleven" together near a text noun, and the particle ان or انه named as a word or letter.

**Duplicates.** Passages with the same verb and the same next four words count as one formula. For Persian the four words before are used. Families are counted by main catalogue ID. A further column shows whether five consecutive words recur in a listed passage of another family. Close variants can still be counted separately.

**Modern text.** Words in closed square brackets or containing Latin letters cannot supply a match, and their number is reported. An unbracketed modern heading in Arabic or Persian would not be detected. Readers should mark any they find as level 0.

**Selection.** Where there are more formulas than places on the list, families take turns in a fixed hashed order. Listed and total numbers are both reported.

## Reading the result

| Outcome | Meaning |
|---|---|
| `self_check_failed` | The labels fail on the nine invented sentences. Correct the script before using anything else. |
| `not_calibrated` | Nothing was found at BB00003 ¶¶4927–4928, where recitation is reported. The word lists or paragraph numbers do not fit, so an empty result means little. |
| `candidates_need_reading` | There are passages to read. This is not a finding. |
| `no_candidate_under_these_rules` | No explicit direction of this form was found. That is not proof that none exists. |

If no passage reaches level 4 after reading, say: "This survey found no stated warrant for the rule." Stop using positions 3 and 11 as an instruction, and keep them as a fact about the Summary's composition or copying.

Changes to the word lists after seeing results belong in a second, separately reported version.

## Limits

- Instructions phrased without a listed verb, or split across paragraphs, will be missed. So will nouns with attached pronouns such as "its verses", and numbers written as figures.
- Linking words such as تفصيل and مناسب are common. Many `reader_rule` passages may be ordinary prose.
- The survey covers the supplied transcriptions. Oral teaching, other manuscripts and page layout are outside it.
- The word lists come from general grammar and the supplied notes. `format.csv` was not in the folder, so the column names follow the written description.

## Running it

`python3 -B study.py RAW OUT`

The script has not been executed. Read the output in this order:

1. `OUT/results.json`: `summary`, `self_check`, `calibration`, then `survey` and `summary_frame`. Counts only, apart from the written forms of the particle ان.
2. `OUT/private/contexts.tsv`: the passages named in the notes, the parts of the Summary outside its 361 verses, then the candidates. The last two columns are blank for a reader's level and note.
3. `OUT/coordinates.tsv`: every labeled passage by record, paragraph and word, with the matched search word omitted and no source prose. This file can be shared.

The Summary's preface and block headings deserve the first reading. If the Báb explained how to use the list, that is a natural place to look, though nothing seen so far says that he did.
