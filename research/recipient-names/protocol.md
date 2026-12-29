# Protocol: is the recipient’s name spelled in the letters of a tablet?

Written on 12 December 2026, before any letter stream in these texts was compared with a recipient. I had seen the list of recipients in the catalogue, the lengths of the texts, and the openings of five texts, which I read to learn the file format.

## The question

Many of the texts were sent to a named person. The *Partial Inventory* catalogue gives a recipient for most of them. If either author put names into the initial letters of words or paragraphs, or chose divine names with the same letter value as the recipient’s name, a text should contain its own recipient’s name more often than it contains the names of other people’s recipients. That comparison needs no guess about what a message should say.

Two things point this way. The letters addressed in BH03402 [spell the name of Mírzá Mihdí](../order/README.md). Scholars report that the Báb paired people with names of God of the same value ([frontier 2](../frontiers.md)).

**Earlier tests that are close.** A [search of letters at repeated markers](../letter-streams/README.md), which also read paragraph openings, looked for fourteen or more letters that spell words found elsewhere. It could not see a short name. A [test of invocations](../parallel-composition/README.md) compared the first word of an address with the invocation, including equal values, and found nothing. It used the addressed word, often a title, and not the recipient in the catalogue.

## Texts and names

- **Texts.** Every original text in the pinned collection, by the Báb (BB) or Bahá’u’lláh (BH), whose recipient field yields a name in [`names.json`](names.json).
- **Names.** `names.json` was made from the recipient field alone. It maps romanised given names and well-known titles to Arabic spelling. The longest match wins. Names shorter than three letters are left out.
- **Left out.** Recipients described through a relation (“wife of”, “son of” and so on), and everything after “et al”, “and” or an opening relation word.
- **Repeats.** Texts with the same names and the same first ten words after the opening paragraph count once. The lowest ID is kept.
- **Spelling.** The project’s `normalize`, then ة as ه, ؤ as و, ئ as ي, and no hamza.

## Letter streams

| Test | Stream | A hit |
| --- | --- | --- |
| 1 | First letters of successive paragraphs | The name stands in the stream without a gap |
| 2 | Last letters of successive paragraphs | The same |
| 3 | First letters of successive words, whole text | The same |
| 4 | Last letters of successive words, whole text | The same |
| 5 | First letters of words, from the first word of the text or of the second paragraph | The name starts exactly there |
| 6 | Opening paragraph of up to 16 words, Bahá’u’lláh | A word of three or more letters, with or without its article, has the same value as the name and is not the name |
| 7 | The same, the Báb | The same |
| 8 | Streams 1 to 4 together | Two or more of the recipient’s names run together in catalogue order, six letters or more |

Forward order only. No skips, no reversal, no other alphabets.

## Score and comparison

A hit counts −ln(r), where r is the share of all texts in which that name is a hit in that stream, so a rare name counts for more. A text’s score is the sum over its names. The statistic is the total over all texts. In test 8 every hit counts one.

The comparison deals the recipients out again at random among texts with the same author, the same catalogue language, the same fifth of the length range and the same sex of recipient. 9,999 deals, seed 20261212, one-sided, (1 + deals at least as high) / 10,000. Holm correction over the eight tests.

**A hit for the idea** is an adjusted p of .05 or less with at least five different recipients among the texts that count. Then the matches are read one by one. Every match in test 8 is read whatever its p.

**A miss** is anything else.

## Can the method find a name at all?

Two controls are run first. If either fails, the eight tests are not run.

- **A.** The name as an ordinary word of the text. Cataloguers took many recipients from the text itself, so this must be far above chance. It checks the spelling table.
- **B.** The name spelled by letters written separately or by letter names («ميم», «الحاء»), read in order. The single letter و is left out because it is the word “and”.

**Sensitivity.** For each of tests 1 to 5, names are planted in k randomly chosen texts that have a long enough stream, and k is raised until at least 80% of 200 trials pass p ≤ .05/8. The smallest such k is reported. A miss then means that fewer than about k texts carry a name in that way.

## What this cannot show

A name in a stream would be a feature of composition and not a message. A miss covers these eight rules and these typed texts only. Paragraph divisions in the typed texts may be the editors’.

## Addendum: control B failed, and the rule for stopping is changed

Written after the two controls were run and before any of the eight tests was scored.

**What happened.** Control A passed: 3,316 texts contain their recipient’s name as a word, far above chance. Control B failed: one hit, where shuffled recipients give about 0.8 (p = .61). The rule above says that the eight tests are then not run.

**Why it failed** ([`control-b.json`](control-b.json)). The detector was faulty. It misses the known case, BH03402, because the letter names «هاء» and «ياء» lose their hamza in the spelling rule and were then left out as ordinary words. The control was also badly chosen. Only 477 of 6,869 texts have three or more separate letters, and only 17 have three in a row. The catalogue, too, gives such recipients by single letters, which are not in the name table. So the control tested whether a rare practice is common. It did not test whether the method works.

**What changes.**

1. The detector is corrected: «هاء» and «ياء» are recognised before the hamza is dropped, and the letters that directly follow the vocative «يا» are also read as a stream of their own. The correction is accepted only if it finds مهدي in BH03402. Control B is then run once more and reported as B2, whatever it gives. The first result stays in the record.
2. B and B2 no longer decide whether the tests run. In their place, a name planted in each of streams 1 to 5 must be found by the same code in 100 of 100 trials.
3. The eight tests, their score, the shuffling and the threshold stay as they were.

**What this costs.** The stopping rule was changed after it had said stop. For that reason a positive result in the eight tests will be reported as a lead that needs a fresh sample, and not as a confirmed finding, whatever its p. A null result will be read only as far as the sensitivity figures allow.

## Second addendum: does the opening play on the recipient’s name?

Written after the eight tests gave no result, and before the rule below was run on any text.

**What was noticed.** All three matches of test 7 share the recipient’s own root: «الأجود» in two letters to Siyyid Javád Karbalá’í (جواد, root ج و د) and «أدين» in a letter to Dayyán (ديان, root د ي ن). That is open wordplay, not a hidden number. The examples were found by chance and cannot test the idea.

**Rule.** In the opening paragraph, up to its first 16 words, look for a word that has the root of the recipient’s name and is not the name itself. The roots and their patterns are in [`roots.json`](roots.json), written from the list of names without opening any text. Names without an Arabic root of their own (Ibráhím, Ismá‘íl, Manúchihr, Nawrúz, Ja‘far, Gawhar) are left out. A word that follows عبد, ابو, ابا, ابي, اسم or اسمي is skipped, because it belongs to a name.

**Sample.** The Báb: every recipient in this study except Siyyid Javád Karbalá’í and Dayyán, and except entries that the catalogue marks with “?”. Bahá’u’lláh: the same roots and rule, every recipient not marked with “?”.

**Score.** Each recipient has one vote, whatever the number of texts: the mean over the recipient’s texts of the sum of −ln(r) over the roots found, where r is the share of that author’s texts in which the root occurs. Names are dealt out again among recipients of the same author and sex. 9,999 deals, seed 20261213, one-sided, Holm over the two authors.

**A hit** is an adjusted p of .05 or less with at least five different recipients. The matches are then read one by one.

**Weak points known in advance.** A cataloguer may have inferred a recipient from such a word in the opening, which would make the argument circular. A hit would show a visible habit of address. It would not be a cipher and would not support one.

## Third addendum: seven openings in manuscript photographs

Written after the second addendum was scored and after I had seen one of the seven places myself (BH04183, INBA 51, image 43). It checks the typed text and is not a significance test.

Seven of the 36 matches for Bahá’u’lláh that do not involve the name ‘Alí have a link to a photographed INBA volume. Two language-model readers copy the lines above each text and above five other texts drawn at random from the same volumes ([instructions](reader-instructions.md)). They are not told the typed opening, the recipient or the purpose. A match is confirmed if both readers give the divine name. It is independent of the catalogue if the manuscript itself names the recipient, above the text or in it.
