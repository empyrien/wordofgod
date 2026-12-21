# When the first word reverses

[First plan](https://github.com/empyrien/wordofgod/blob/f9df5967243f042acb0607f6050839e10cb8a9d0/research/land-and-lord/plan.md) · [Follow-up after reading the mirror](https://github.com/empyrien/wordofgod/blob/6f075dc136897ca34f6e6290201b9b0219dc8dfa/research/land-and-lord/mirror-plan.md) · [Interpretation](README.md)

## Two adjacent calls

[Marker counts](addresses.csv) use the free tokens يا، ويا، فيا. Each is position 1 of a four-word frame. Pair each marker with the next in the same record, retaining all intervening words in the text. The two members of a pair can overlap. A reversal means two different words of at least two letters, one the exact reverse of the other. No removal of internal letters. Repeated words and palindromes are excluded. A match involving the fourth word requires four tokens from both markers. Arabic diacritics are removed, alif variants and final yā are normalized, and separately written particles are retained. Thus “as written” here always means normalized letters. No prefix search within the text of another word is allowed in the primary comparison.

| Panel | Markers | Neighboring pairs | Both frames complete | Same fourth | Reverse after yā, whole words | Both tests |
|---|---:|---:|---:|---:|---:|---:|
| The Báb | 7,364 | 6,938 | 6,935 | 821 | 0 | 0 |
| Bahá’u’lláh | 33,771 | 25,213 | 25,075 | 1,145 | 1 | 1 |
| ‘Abdu’l-Bahá | 4,664 | 2,350 | 2,318 | 207 | 0 | 0 |
| Shaykh Aḥmad | 2,088 | 1,991 | 1,991 | 131 | 0 | 0 |
| Siyyid Káẓim | 3,996 | 3,869 | 3,869 | 172 | 0 | 0 |
| Qur’an, superscript alif split | 350 | 291 | 291 | 59 | 0 | 0 |

The Uthmani reference text attaches *yā* to its host. The literal token rule gives zero examples and cannot test it. The [supplement](variants.csv) splits word-initial yā with fatḥa and superscript alif, including prefixed conjunctions. It includes exclamations. Applying an even broader written-prefix split in the other collections adds spurious markers, including ordinary Persian words. Three extra raw reversals in ‘Abdu’l-Bahá fail the fourth-word test. In a separate run, including ای، وای، فای with *yā* adds 6,189 candidate pairs in Bahá’u’lláh. [The same single pair](extra.csv) passes. Excluding all works except those specifically tagged Arabic leaves 11,379 complete BH pairs and 6,401 BB pairs, with no second success.

* [All reversed forms](reversed.csv). The **close** two-letter comparison adds nine BB pairs. It treats اله as ال with a possessive ending, and نبي as نب plus a possessive, among other errors. Compare [BB00256](https://portlandiator.github.io/PI_browser/?id=BB00256&paragraph=2&lang=original) and [BB00007](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=428&lang=original). No additional pair has the same fourth word.
* [All six pairs with fourth word أين](ayn.csv). Three repeat the address to the same land or house. In BH01154 an address to the land of Ṣád is followed by an address to a branch. BH00505 gives Syria then the Lord. In SK001, “where” is followed in the other frame by the question “from where.” The normalized Persian demonstrative این can also trigger this search. These six examples are interrogative in context. We did not classify all 184 single occurrences by hand.
* The [four frames starting with Syria](frames.json) have marker positions 9–12 in BH00505. Markers 9 and 10 are 27 tokens apart. The reported interval of one is their distance in the marker list, distinct from the intervening prose.

## Which words can count as BR or RB?

In [the order tables](br.csv), B denotes **بر** and R **رب**. In [the turn table](br-turns.csv) X denotes whichever spelling comes first and R its reverse. A triple uses **consecutive occurrences** of the chosen pair in the same book, in a span of at most ten tokens counting the endpoints. It can straddle a paragraph. The [26 mixed triples under the close rule](mixed.csv) include the next two occurrences regardless of distance, when present.

1. Strict accepts the two spellings alone.
2. Close adds a definite article **or** one of ك ه ي نا كم هم كن هن ها كما هما. Even this admits some misleading readings.
3. Broad also allows the conjunctions و and ف, and the prepositions ب ل ك in the usual order, including the contracted article. It can read كبري, “greatest,” as ك + بر + ي. No grammatical conclusion follows from this search alone.

| Form | BB, close | BH, close | Interpretation |
|---|---:|---:|---|
| BBB | 7 | 18 | No reversal |
| BBR | 0 | 3 | BH00505 and Persian prepositions in BH00025 and BH02500 |
| BRB | 0 | 0 | The first three terms in the Báb’s four-term passage actually span 14 tokens |
| BRR | 0 | 3 | Persian preposition in BH00014, BH00149 and BH00078 |
| RBB | 1 | 0 | BB00076, exactly ten tokens |
| RBR | 0 | 3 | Persian preposition in BH00377 and BH00635, righteousness and piety in BH02818 |
| RRB | 0 | 2 | Land as opposed to sea in BH09837, Persian preposition in BH11693 |
| RRR | 360 | 257 | Frequent repetition of Lord or a grammatical variant |

Of the five close repeated-then-reversed BH cases, **two continue with another reversed form**. It comes 20 tokens after the third in BH00505, but 319 tokens later in BH11693. A sequence filtered down to two spellings can disguise that distance. None of the BB or BH turns with these spellings survives in strict form. The broad search adds a real parallel in [the Hardegg Tablet](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138250307/1), “my Lord … land … by the goodness of God.” This RBB has the same **letter order** as the last three Báb forms. The senses of the two BR words occur in the **opposite order** on the nominal reading of the Báb. Other broad matches come from the verb كبّر or adjective كبرى. Broad parsing in BB includes the imperatives in BB00019 and BB00316. These fail as land or goodness.

The [secondary control](all.csv) applies the same three rules to **all** nonidentical two-letter reversals in the test alphabet. Under the close rule, 476 BH turns and 512 BB turns have the XXR shape. Only one of these starts directly after a yā marker. The next marker starts with the reversed word and agrees at position four. This is the passage we started with. The [single additional broad near miss](others.csv) in BB00001 involves a compressed formula containing لا اله and starts another call before the triple ends. Each token with both orientations possible for the same pair is marked ambiguous, and the affected triple is excluded. Only one broad BH triple was affected.

## Fourth term, other sources and number cues

The [quartet census](all-orders.csv) checks spans of 16 and 28 inclusive. Both widths come from seeing the two relevant passages. At 16, the single mixed BB quartet under the close rule is BRBB. [At 28](quartets.csv), only BH01078 adds that order in BH. Its three Bs are Persian prepositions. BH05690 in the broad analysis includes كبرى. **No BBRB** appeared in BB or BH within 28 under any of the three rules. The AB examples of BBRB involve Persian prepositions, including AB02425 within ten, or a false split such as بركن, “by a pillar,” in AB12448. AB08801 has BRBB with prepositions. Neither combination appeared within 28 in the earlier panels or Qur’an. Larger distances allow other arrangements.

The [pair search](coverage.csv) admits up to ten tokens including any opposite pair in this vocabulary. It checks the participating words and 48 tokens on either side for [clues](cues.csv), including words for letter, number, reversal, repetition and al-witr. A [second implementation](nearest.csv) keeps both article-bearing forms, possible arithmetic terms, words for letter, and 202 and 606 in figures and common written forms. In 279 close BH transitions there were 21 possible numerical indicators and seven letter indications. They include letter names, amounts and dates. None supplies an explicit numerical instruction tying those two forms together. Out of twelve close BB transitions, **four** have possible numerical language, **five** a letter term. [Two works merit a closer reading](fatimih.md). None of the six panels had a literal 202, 606 or al-witr within the fixed interval in any of the three searches. In the longer commentary, *al-witr* occurs earlier, beyond the cut. At the Syria pair even a reading of the full paragraphs gives no number rule.

For the other reversed *yā* pairs, the [cue columns](reversed.csv) include the entire stretch between the markers. No instance makes the order depend explicitly on abjad. The filters overgenerate ordinary قلب, heart, and words such as جملة, and may miss an oblique expression. No claim about every possible numerical gloss on two letters follows.

## Reproduce

Python 3.12, standard library. Use the [three inputs and verification information](../the-four-birds/reproduction.md). [turns.py](turns.py) enumerates all two-letter groups and neighboring calls. [mirror.py](mirror.py) constructs the strings directly instead of extracting stems and rechecks every binary order. [neighbors.py](neighbors.py) checks the local cues and the [place concordance](place.csv). The [verifier](verify.py) checks generated spellings, a second brute-force enumeration of short cases and all the main counts, then regenerates and byte-compares all 21 outputs. It cannot determine speech roles, interpret Persian homographs or verify manuscript readings.

```sh
python3 -B verify.py INVENTORY_DIRECTORY EARLIER_DOCX_DIRECTORY QURAN_JSON
```
