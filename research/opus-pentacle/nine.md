# A nine with 81 above it

[The language test](six-plan.md) turned up a congratulation with Persian **نه** and Arabic **تسع**, both words for nine. The digital line prints **81** immediately after them. The question was whether that was a page number, a number used by the writer, a reading note or something else. Here is how to check without taking the digital line on trust.

1. In [INBA 27, PDF 36](https://www.datocms-assets.com/74307/1663714855-inba-v027.pdf#page=36), look at **p. 70 on the left, third line from the bottom**, just before هنیئاً لجنابک. The two words are in the expected order. A small **۸۱** appears **above** تسع. My [prediction of no digits](nine-plan.md) in the manuscript missed. I cannot say from this image who supplied the raised note, or when.
2. Compare [the typed page](https://bahai-library.com/inba/_typed_pdf/INBA_typed_27.pdf#page=43), which retains a raised 81, with [YMM p. 34, PDF 40](https://bahai-library.com/bahailib/326.pdf#page=40), lines 6–7. The latter gives **(۸۱)** as predicted. The location argues against pagination. Neither the typed copy nor the print establishes an independent historical origin.
3. The raw [inventory line](https://portlandiator.github.io/PI_browser/?id=BH00666&paragraph=13&lang=original) puts **نه تسع ٨١** directly on the baseline. There is no extra arithmetic to discover in this transcription. Yet the order matters. The passage speaks about a congratulation that deserves to be said, and the digits give a sensible reading for how many times. In [BH00025 ¶17](https://portlandiator.github.io/PI_browser/?id=BH00025&paragraph=17&lang=original) another congratulation takes a count, **صدهزار بار**, a hundred thousand times. The Persian negation reading of نه would fit poorly here.

## Whose words?

In ¶12 a reported response ends with **انتهی**. The next paragraph returns to the surrounding letter and praises the recipient. [The following leaf](https://www.datocms-assets.com/74307/1663714855-inba-v027.pdf#page=37) and ¶14 give **خادم**, 9 Rajab 1308. The inventory assigns the document to BH, giving 18 February 1891, and names Áqá Mírzá Muḥammad-ʿAlí Tafrishí and others as recipients. Neither the document-level label nor that attribution makes every line direct speech by Bahá’u’lláh. Treat the phrase as **correspondence signed Khádim** and the raised figure as evidence for a reading.

## Does the square travel?

Following [the rule fixed before checking](nine-plan.md), take the next five words within each unbroken paragraph. Inspect [all candidates](nine-pairs.csv), [number boundaries and partial matches](nine-values.csv), [the counts](nine-counts.csv) and [the wording](nine-clues.csv). These are **string matches**, not necessarily quantities. Use the two spelling columns and context, not the first and last character of a match, to make the distinction.

| Candidate pairs in the 23,230 records | Number | What follows |
|---|---:|---|
| Same quantity in two languages, immediate, greater than one | 3 | One given 81. The other two are in AB, four and ten. Neither supplies its square. |
| Same quantity in two languages, distance 2–5, greater than one | 15 | No square or sum. Includes the motivating six. |
| Same quantity in two languages, one | 64 | Uninformative for separating a square from the identity. |
| Different quantities in two languages, immediate | 52 | The two apparent products are Persian negations in BH00060 ¶41 and BH00212 ¶12, with an ambiguous one on the other side. |
| Same language and same quantity | 3,736 | Five non-unit product candidates, examined below. |

The first two lines, excluding the observed case, comprise four BB, six BH, seven AB and no IT candidates. **There is no other immediate BB or BH non-unit example.** The stricter prediction has no transfer opportunity. [AB00046 ¶13](https://portlandiator.github.io/PI_browser/?id=AB00046&paragraph=13&lang=original) and AB01308 ¶3 simply juxtapose number words. At BH01295 ¶2 two mentions of four are followed by forty. Four squared is sixteen. Retain the miss.

For comparison, the [five same-language candidates](nine-pairs.csv) with possible non-unit product are BH00235 ¶16 (two and two, four fits addition equally well), BB00067 ¶17 (a ten and part of eleven), BB00047 ¶52 (eleven and a hundred and ten), BB00186 ¶15 (the grammatical ranges up to ten and from ten to a hundred), and BH00069 ¶129 (the final نه means “no”). None establishes a choice of multiplication over the alternatives. The program flags whole-number shapes before this adjudication, so a possible product in the CSV is not a verdict.

The search returned 23 forms of the address, all in BH. The only separate نه تسع pair is the example above. I did not identify an independent worked counterpart in the search of public sources. The [repeated Arabic number](nine-verse.md) and the [tiny-amount formula](period.md) show why one cannot simply carry the 81 across. The copies already supply the number. No new sentence is recovered.

### Reproduction

Run `python3 -B nine.py "$ROOT" "$OUT"` with the verified collection and prayers folders below `ROOT`. Without arguments it runs invented cases. Digit positions use the same convention as the language test, including numbers in the count. The shortened forms have false positives, including Persian نه inside سنه. The [variant list](nine-clues.csv) preserves them for review.

| File | SHA-256 |
|---|---|
| INBA 27 | `f8bb3c182b5e722768ede902a2648fcf06bc0822bb7af59a7e5329a5c2ed0783` |
| Typed INBA 27 | `d01d74c004cbf2b32030afbb5a2c383f19120de36400c6aa6d6691561258dcf3` |
| YMM | `b31a2236f4a5678486307428887c3089dc5aaf5642fc0a0f971eaececb19fc71` |
