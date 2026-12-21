# Three letters that settle an ordering question

Can the Twelve Imáms’ personal names give an Arabic expression without rearranging the letters by hand? Historical sources give several expressions. We can reproduce **the letters in two different sayings**. The order requires more information.

[Plan](https://github.com/empyrien/wordofgod/blob/5aab26a0285300f87bf37cd5ba761e3f9050400e/research/twelve-letters/plan.md) · [Source variants and dot counts](witnesses.md) · [All possible outputs](orders.csv) · [Counts across the texts](screen.csv)

![Only Ja‘far contributes jīm, fā, rā. Neither recorded phrase keeps those letters in order.](three-letters.svg)

## A short proof

Write the personal names in ordinary succession. The [earlier comparison](../seven-signs/README.md) explains where this sequence comes from.

> علي حسن حسين علي محمد جعفر موسى علي محمد علي حسن محمد

Under the spelling convention below, **42** written letters reduce to **12** different letters. Keep the first appearance of each and one gets **عليحسنمدجفرو**. The following are historical arrangements drawn from that same inventory.

| Source | Four words | Order of letters unique to Ja‘far |
|---|---|---|
| [Ibn Shahráshúb, Najaf I, p. 261](https://mc.dlib.nyu.edu/files/books/princeton_aco001261/princeton_aco001261_lo.pdf#page=269) | علي حسن مجد رؤف | jīm, rā, fā |
| [Al-Kaf‘amí, edited text, p. 386](https://archive.org/download/isdar_turath363/isdar_turath363.pdf#page=386) | علم حني فسر وجد | fā, rā, jīm |
| [Ḥasanzāda Ámulí, III, p. 419](https://ablibrary.net/book_content/b/15608/419?lang=ar) | علم حين فسر وجد | fā, rā, jīm |

Of the six personal names, **only جعفر contains ج, ف or ر**. It contains them in that order, once each. Move whole names as much as one likes. A pass keeping each letter's first occurrence has to keep jīm before fā before rā. So does a pass keeping the last occurrence. Reversing the complete result gives rā, fā, jīm. Neither order matches any of the three rows.

**One different letter from each person** also fails. Four of the people are named ‘Alí, which offers only three different written letters. At least one would have to repeat. Taking every initial or every final letter repeats too. Taking a whole name from each position retains all 42 letters.

## Exhaustive check

With first occurrences, after a name first appears, none of its later copies can add a letter. For last occurrences the same argument applies when we read from the end. Therefore the 6! = **720** orders of the distinct names exhaust both cases. Each order is possible by grouping identical copies together. [The program](twelve.py) gives **220** first-occurrence outputs and **180** last-occurrence outputs. Including full reversals gives **800** different strings in all. None matches. For scale, twelve distinct letters can be put in 479,001,600 orders if unconstrained. [Enumeration summary](orders.json).

The primary test treats the final ى of موسى and ي as the same type and a seated ؤ as its written carrier و. The longer printed spelling رؤوف retains **two** wāws and breaks this exact match. The reported 28 repeated and 12 dotted figures require separate scrutiny. [Why the spelling matters](witnesses.md).

## Search for the inventory in continuous Arabic and Persian

Four consecutive words must lie wholly within a paragraph or a Qur’anic verse. Count each written letter once. Successive columns keep only the preceding column's matches. The last column then asks for equality with the full twelve-letter set, including multiplicities.

| Collection | Four-word positions | 12 letters | Also 561 | Also all different | Exact set |
|---|---:|---:|---:|---:|---:|
| Shaykh Aḥmad | 1,927,232 | 89,059 | 65 | 0 | 0 |
| Siyyid Káẓim | 2,391,168 | 123,619 | 70 | 2 | 0 |
| The Báb | 1,529,062 | 159,374 | 106 | 0 | 0 |
| Bahá’u’lláh | 4,050,170 | 359,968 | 239 | 1 | 0 |
| ‘Abdu’l-Bahá | 1,980,575 | 166,827 | 166 | 0 | 0 |
| Qur’an | 58,953 | 2,982 | 5 | 0 | 0 |
| **Total** | **11,937,160** | **901,829** | **651** | **3** | **0** |

The one survivor before the final comparison in Bahá’u’lláh is [BH04423 ¶3, words 114–117](https://portlandiator.github.io/PI_browser/?id=BH04423&paragraph=3&lang=original), **عن ساحة قربك هم**. Its first part ends a request about nearness. The last word begins “they are Thy servants.” Only **six** of its twelve letters belong to our set. The two in [SK086 ¶¶19–20](https://oceanoflights.org/sayyid-kazim-rashti-086-ar/) repeat **ولا جزء منه حتى**, with seven of twelve retained. [Every difference](differences.csv). These cases are too far apart for a one-letter substitution or a reversal to resolve.

Allowing **any** number of complete words yielded **3,091,082** fully valued runs of twelve letters. Still no matching set. The alternative folding of hamza and tā marbúṭa gives 3,095,699 runs and zero matches. The reported extended formula with ṭā and hā gives no hit either. None of these searches justifies trying to put words in an order that looks meaningful after seeing them.

## Does the procedure recover a known phrase?

Yes. For the fourteen different Qur’anic initials the same search finds **19** runs. Two are written letter by letter in SK102. Seventeen are four-word runs. Nine of the latter occur in the Báb, agreeing with the [earlier comparison](../word-steps/sources.md). Eight give **صراط علي حق نمسكه**. The ninth reads **منسكه** at the end in the digital text. The word order issue survives the arithmetic, as a transposition leaves the inventory intact. [Earlier manuscript question](../order-clues/two-alphabets-plan.md). We have no matching run in Bahá’u’lláh. This positive control tests the scanner’s ability to find **quoted formulas**. It establishes no new text.

[All matches](matches.csv) · [Exact wordings](exact.csv) · [Both spelling policies](screen.csv). The two policies count the same source passages separately. The totals above use only the primary one.

## Reproduce

Use the [three input collections](../the-four-birds/reproduction.md), Python 3.12 and the standard library. The two Author panels use one representative per recorded family. [word_runs12.py](word_runs12.py) retains manuscript digits as non-letter tokens and never removes a complete token to join its neighbors. An unvalued word fails the sum test. The diagnostic maps ئ to ي, ة to ه and drops a standalone hamza inside a word. A whole word consisting of hamza still breaks the run.

```sh
python3 -B verify.py INVENTORY_DIRECTORY EARLIER_DOCX_DIRECTORY QURAN_JSON
```

[verify.py](verify.py) tests the ordering reduction against a small example with repeated names, checks every historical spelling and verifies the positive and negative controls. It regenerates all nine output files in a temporary directory and checks them byte for byte. The phrase readings and the interpretation of the source numbers are human-readable research judgments.
