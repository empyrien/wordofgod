# Can divine names identify scattered words?

**A numerical total and three correct letters were enough to recover 106 of 120 deliberately hidden fragments in a blind test. We have not found a way to obtain those letters reliably from the Writings.** In the unaltered texts of Bahá’u’lláh, the names under study did not identify a second reading more often than alternative assignments did.

[Follow-up using three initials from a second source](../three-sources/README.md) · [All paired comparisons](../three-sources/pairs.csv)

[First protocol](protocol.md) · [Wider blind test](wide.md) · [All matching positions in the originals](paths.csv) · [Data and reproduction](reproduce.md)

## One match in the unaltered texts

In [BH01588 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01588&paragraph=3&lang=original), word 33 is **البرهان**, meaning “the proof.” Its value is 289. Take three later words in the order printed.

| Word number | Written word | Abjad |
| ---: | --- | ---: |
| 37 | حجة | 16 |
| 44 | ربك | 222 |
| 50 | ان | 51 |
| Total | | 289 |

Together the words have eight distinct letters. In [BB00241 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00241&paragraph=5&lang=original) the Báb’s text contains all three together, **ان حجة ربك**, in another order. The same total also belongs to الرحيم. Four different choices of positions give the same three words in the BH paragraph. The arithmetic leaves both the intended name and the choice of positions unresolved.

This example was selected after scoring. It shows why a striking match has to compete against all the other readings the method permits. We kept the original word order in every prediction.

## The search across the Writings

The [Báb’s worked example](../word-steps/sources.md) distinguishes two clues. The value of المتكبر equals the sum of fourteen different letters. A traditional four-word mnemonic uses those same fourteen letters once each. Once the letters are specified, their total follows automatically. These are overlapping clues.

We took the word after **معرفة اسم** in the inventory transcription of the [Book of Names](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3&lang=original). This gives **73 labels and 69 distinct totals**. The formula is a reproducible way to sample the book. Some labels can have other meanings in ordinary prose, and the sample is incomplete. [Stephen Lambden’s introduction](https://hurqalya.ucmerced.edu/node/3681) describes the larger structure.

We then searched the Báb’s texts for consecutive word groups totaling one of these values, with no letter repeated. The original four-word pattern gave only one example. We added a shorter test with three words and 8–12 letters. We [fixed the resulting sets of letters and tests](https://github.com/empyrien/wordofgod/commit/606d5186f4906b0db8a02705aa1585b71bee906b) before measuring the corresponding outcomes in Bahá’u’lláh’s texts.

| Consecutive groups in the source texts | Báb | Bahá’u’lláh |
| --- | ---: | ---: |
| Four words, 14 letters and one of the 69 totals | 5,468 | 13,247 |
| Also no repeated letters | 1 | 8 |
| Three words, 8–12 letters and one of the 69 totals | 56,042 | 141,719 |
| Also no repeated letters | 2,395 | 7,739 |

None of the eight four-word readings used the Báb’s one matching letter set. The smaller groups yielded **357 shared sets**. Ordinary language can reuse a set, especially when quotations or formulas recur. We therefore tested whether a preceding name could predict which set to look for and where to read it.

### What the preceding name predicted

We found **7,549** eligible places in Bahá’u’lláh’s records, covering 43 of the sampled labels. At each we allowed ordered selections from the next 19 words, with at least one intervening word at each step. We compared the actual name assignments with 9,999 ways of exchanging values among names of broadly similar value. Each name had equal weight. A paragraph could contain more than one label.

| Required properties of the selected words | Places with a match | Reference p |
| --- | ---: | ---: |
| Four words, 14 distinct letters, right total | 0 | 1.0000 |
| Three words, 8–12 distinct letters, right total | 25 | .7820 |
| Also exactly a letter set recorded in the Báb’s sample | 7 | .2576 |
| Also a new group of words and both joins favored by the language model | 0 | 1.0000 |

Three of the seven matches reused the same words found in the Báb’s texts, sometimes reordered. The other four failed the two-pair check. The program measures whether a pair occurs more often than expected from the individual words. It cannot decide grammaticality or spiritual meaning. The two zero rows were equally empty under the sampled alternatives and carry little statistical information. [All results](transfer.json)

## What a real clue could do

Consider an **artificial copy** of a 95-word passage. A separate agent planted a three-word fragment taken from [BH01503 ¶6, word 15](https://portlandiator.github.io/PI_browser/?id=BH01503&paragraph=6&lang=original). The program received the value of [السبحان](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1523&lang=original), 152. It had to find three nonadjacent words in their existing order, with no sentence supplied.

| Clue in this case | Distinct readings left |
| --- | ---: |
| Total 152 | 16 |
| Also forbid repeated letters | 4 |
| Also require ح, ف and ه somewhere in the fragment | 1 |

Positions **38, 63 and 71** in the altered copy give **ما يفوح به**. The values are 41 + 104 + 7 = 152. The phrase means roughly “that from which … wafts.” Its continuation in the donor text supplies the fragrance. The complete triple was absent from our training paragraphs. This is the first qualifying Arabic illustration where the total alone missed and the exact set recovered the target. The association between name and fragment was constructed for this test.

### Could a program do this repeatedly?

Each blind trial used 60 Arabic-classified and 60 Persian-classified passages. The first trial allowed 680 paths within 19 words. The second had **129,766** possible paths within 95 words, using different donor and carrier identifiers. A fixed language score ranked paths. We committed the [first predictions](https://github.com/empyrien/wordofgod/commit/606d5186f4906b0db8a02705aa1585b71bee906b) and [second predictions](https://github.com/empyrien/wordofgod/commit/68f3c6b31306d4cc249b4731c09a25070718a660) before seeing the respective answer keys.

| Information available | 19 words, exact triple | 95 words, exact triple | 95 words, first word right | Unaltered 95-word passages giving any candidate |
| --- | ---: | ---: | ---: | ---: |
| Total only | 112 | 55 | 57 | 120 |
| Total and no repeats | 113 | 94 | 97 | 77 |
| Also three letters supplied from the answer | 113 | 106 | 110 | 16 |
| Entire letter set supplied from the answer | 113 | 106 | 110 | 2 |
| Any allowed set found in the Báb’s source sample | — | 21 | 23 | 21 |

Every count is out of 120. The first four rows have the same word count and allowed length range. All planted fragments were chosen to satisfy the total and no-repeat conditions. The three-letter clue was sampled from the answer, without revealing order. The last row received no such help. It supplied a candidate in 48 altered copies and got all three words right in 21.

There is an important difference between **recovering a fragment** and **detecting whether one is there**. Three letters and the full set recovered exactly the same 106 triples. But the full set produced far fewer matches in the untouched passages. Repeated words can make the exact positions ambiguous. With three supplied letters only 54 of 120 position triples were right.

We also checked every possible three-letter clue across the 120 longer cases. Averaging within each case first, the recovery rate was **86.5%**, and 14.0% of the unaltered passages offered a candidate on average. These 10,051 alternative clues reuse the same 120 answers. [Subset check](subsets.json) · [Full calibration](wide-results.json)

## A source that does specify order

The Báb gives **فرد حي قيوم حكم عدل قدوس** in [His commentary on al-Ḥamd, ¶71](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=71&lang=original). Without the articles the six names contain 19 letters totaling 800. In [¶73](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=73&lang=original) the explicitly named letters and the initials of the accompanying expressions, after removing a definite article, both reproduce those 19 letters in order. The [earlier study](../semantics/README.md) already documented this correspondence.

In the present search, the exact 19-letter inventory, counting repeats and allowing any word boundaries within a paragraph, occurred twice. The other example is in [BB00067 ¶25](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=25&lang=original). Both give the same six words in the same order. An additional check allowing the article on each name found [BB00032 ¶68](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=68&lang=original) and [BB00047 ¶26](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=26&lang=original), again in that order. Neither search found a BH match. This is an example of explicit letter guidance. It gives us a model for the kind of **independent clue** a future test would need.

[Methods already tested](../methods.md) · [Reproduce this study](reproduce.md)
