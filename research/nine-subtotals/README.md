# A word that checks a number in the Báb’s eleven lines

**The row of sixes gives 72.** Count its twelve sixes, or add the letters of بساط. [PI ¶1433](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1433&lang=original) gives 73. Three handwritten passages give 72, including [Princeton 2 f. 54v](https://iiif-cloud.princeton.edu/iiif/2/80%2Ffb%2F98%2F80fb98e9c7d144b1bf7a36cc1d8afb53%2Fintermediate_file/full/full/0/default.jpg) and two appearances in Princeton 3, [41v](https://iiif-cloud.princeton.edu/iiif/2/99%2Fd8%2F0c%2F99d80cbe655c428db8c62e2e0e050508%2Fintermediate_file/full/full/0/default.jpg) and [130v](https://iiif-cloud.princeton.edu/iiif/2/02%2F60%2Fb3%2F0260b3dfa1424a5f8fc3740c4ce4f107%2Fintermediate_file/full/full/0/default.jpg). These are three physical locations in two volumes. They could depend on the same exemplar.

![Count twelve sixes or add the four letter values of bisāṭ. Both give 72. The manuscript passages give 72 and print gives 73.](digit-witness.svg)

[Recorded questions](https://github.com/empyrien/wordofgod/blob/b2efdcc69c5af99fca4a2da64c8cd7c76e76a8ac/research/nine-subtotals/plan.md) · [Readings, uncertainties and sources](witnesses.md) · [How four small headings led to the grid’s other transcript](headings.md) · [Machine checks](verify.py)

## What was already known

Our [previous calculation](../fourteen/table.md) gives the nine subtotals and also compares the nineteen later figures. [Earlier instructions](../machine/scope.md) explicitly include thirty-two alifs, جزل and اله. They give م and ح for the next total, س for the next, then **باسط**. Compare the letters of **بساط**. A change of order leaves their sum unchanged. The [fifth figure](../machine/fifth.md) and [repeated names](../machine/stock.md) have also been studied. Denis MacEoin describes the fifteen alif forms and their 32 ones in [“Nineteenth Century Bābī Talismans,” p. 86](https://hurqalya.ucmerced.edu/sites/g/files/ufvvjh1056/f/page/documents/maceoin_talismans.pdf#page=10). The 19 figures in [his later appendix](https://bahai-library.com/pdf/m/maceoin_rituals_babism_bahaism.pdf#page=115) reproduce the printed grids.

We found the overlap in the register after writing the first plan. **The calculations are replications.** The manuscript pages were partly known too. The new work here checks individual readings, how many restorations a constraint admits and how the physical position of a gloss affects the interpretation. Earlier work already found the [gap in the INBA 64 facsimile](../abjad-weights/letter-table.md). No claim of historical priority.

## Why three lines have a unique repair

The Báb [specifies a limit](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1418&lang=original), المستغيث, including the article, worth 2,041. For each digit from 1 to 9 take every nonempty selection of the places 1, 10, 100 and 1,000 and put the same digit into each selected place. Discard numbers above the limit. A six can only enter three places. Each of them is present in four of the eight selections. The empty selection contributes nothing. That makes twelve sixes. Ones use all four places. Twos admit only four values above a thousand, **2,000, 2,002, 2,020 and 2,022**.

| PI line | End word | Letter sum | Add the digits found in PI | Add the digits in the full series | PI subtotal |
|---:|---|---:|---:|---:|---:|
| 3 | بيدوي | 32 | 34 | 32 | 32 |
| 4 | جزل | 40 | 36 | 40 | 40 |
| 5 | اله | 36 | 36 | 36 | 36 |
| 6 | ليوب | 48 | 48 | 48 | 48 |
| 7 | دويم | 60 | 50 | 60 | 60 |
| 8 | بساط | 72 | 72 | 72 | **73** |
| 9 | عزز | 84 | 84 | 84 | 84 |
| 10 | ملوك | 96 | 96 | 96 | 96 |
| 11 | حق | 108 | 108 | 108 | 108 |

The subtotal column can be hidden. With just the words and the rule for eligible numbers, allow **one** insertion, deletion or substitution anywhere. Count different resulting lists, with order as in PI. Two edit operations can produce the same list. “Ordered” below permits ties until distinctness is also required. Arabic pages can list the terms in the other direction.

| Line | Lists meeting the word sum | Also distinct | Also ordered, allowing ties | Sum, distinct and ordered | Distinct and ordered without the sum | Joint solution |
|---:|---:|---:|---:|---:|---:|---|
| 3 | 29 | 2 | 1 | 1 | 1 | Remove the second 1,001 |
| 4 | 59 | 11 | 6 | 1 | 13 | Insert 220 |
| 7 | 22 | 7 | 3 | 1 | 9 | Insert 505 |

For example **505, 550 and 55 each add 10**. A sum cannot distinguish them. Distinctness rules out repeating 550 or 55. Ordering puts 505 between 550 and 500. The shortfall can itself be met by other kinds of edit. Once the expected **length** of a distinct ordered list is given, the arithmetic adds no information, since the eligible set then fills it exactly. The word is informative when the length and the kind of edit are unknown. The two insertions were already in another edition before this comparison. The set of eligible terms was inferred from the same tradition.

[All calculations](calculations.csv) · [Counts under each restriction](choices.csv) · [Every qualifying edit](repairs.csv)

For the complete rows, summing the integers, counting all written decimal places and reducing to one digit each give **0/9** word matches. Counting nonzero digits gives **1/9**. The shortcut twelve times the row digit gives **7/9**, adding the digits gives **9/9**. Raw PI gives only **6/9** by this last rule. The list of words is a sequence of named entries. A total supplies no ordering of letters, let alone a new sentence.

## The earlier two lines and the square

The first two totals are different kinds of count. Line one has the 28 letters of the standard abjad and gives وحيد, 28. PI has a suspicious letter group there, so we distinguish the conventional alphabet from the typed row. The next line counts the places occupied by their numerical values. Nine one-place numbers, nine two-place numbers, nine three-place numbers and a single four-place number give 9 + 18 + 27 + 4 = **58**, the value of محبوب. Thirty of those 58 places contain zeros.

The nine later rows sum to **576**. It is a square, but the text gives the full total **662**, the value of متكبر without ال, including the initial 28 and 58. [The Báb’s wording](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1437&lang=original) writes the name with the article. The additional 31 matters in [¶1421](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1421&lang=original). No direction to square 24 was established.

The raw numeral prediction of 576 **does** occur at four cells. There is a mechanical explanation. Among all 209 ordinary products, 288, 480 and 576 tie for most representations, with five each. For 576 the products use 6 × 96, 8 × 72, 12 × 48, 16 × 36 and 18 × 32. The fourth of these has **572** beside بعث, also 572, in the [shifted fifth column](../machine/stock.md). The four 576 entries give شروع followed by عتوق three times. These are [separately identifiable cells](products.csv). They give no evidence of a subtotal label or a continuous sentence.

## The two comparisons

- [BB00047 ¶23](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=23&lang=original) has 14 alif terms in one run. Against the full fifteen it lacks 10, 1,101 and 1,110 and repeats 111 and 1,111. Its six bāʾ forms are 20, 22, 200, 202, 220 and 222. The absent individual 2 and the thousands distinguish this from the full line. Do not silently divide the earlier string 9810684321 into preferred members. [¶24](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=24&lang=original) discusses fourteen, and the [separate alif study](../fourteen/README.md) supplies context.
- [Bahá’u’lláh’s explanation](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=26&lang=original) gives the first seven terms, the ceiling and examples of names. In ¶¶26–37 we did not find an explicit separate-digit addition rule, the stated subtotals 32, 40 or 36, or the square. Naming بيدوي indirectly specifies 32. It does not fulfill the stronger prediction. The examples حق, طرز and شيدود give 108, 216 and 324. The [earlier commentary study](../constraints/commentary.md) explains the terminal difference of eleven, the nineteen years and the caution in ¶37. There is no new result on why column seven shifts by twenty.

## Reproduce

Use Python 3.12 with [the pinned inventory and earlier editions](../the-four-birds/reproduction.md). From this folder run `python3 -B verify.py COLLECTION SCHOOL_DOCX_DIRECTORY`. It rebuilds ten files in a temporary directory and checks each byte. [Row code](rows.py) reads the inventory as it stands. Its second implementation scans **every integer from 1 through 2,041** for eligibility and tests ordered subsets by edit distance. [Cross-checks](crosschecks.json) include input hashes, digit runs and the occurrences of the selected figures. The products use the earlier [parsed grid](../machine/fifth.json), retaining its gaps. [Phrase scan](headings.py) and [source matching](leaves.py) are documented [alongside the manuscripts](headings.md). Visual readings are human-checkable judgments and cannot be certified by rerunning the code.
