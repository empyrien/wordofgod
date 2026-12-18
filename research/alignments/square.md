# Can a square recover a number before we supply the text?

[Photograph, upper figure on p. 295](https://isamveri.org/pdfdrg/D03262/2020_6/2020_6_CAKIN.pdf#page=19) · [Exploratory arithmetic](square-plan.md) · [Fit at a fixed total](square-fit-plan.md) · [Reverse test](https://github.com/empyrien/wordofgod/blob/f2fa00c48fe745decc1a642bb6c8d698e50cb013/research/alignments/square-reverse-plan.md) · [Results](results/inverse.json) · [Test on seven other squares](centres.md)

**The partly readable Ankara square has a single best reconstruction under three scoring rules.** This is a promising way to check a damaged reading. It also shows why a numerical result can stop short of identifying the words.

## The proposed reconstruction

Read as photographed, with 600 in the upper left. Entries other than the initial 600 are **model estimates**. No corrections to an edition are proposed.

| | 1 | 2 | 3 | 4 | Sum |
|---|---:|---:|---:|---:|---:|
| 1 | **600** | 588 | 597 | 585 | 2,370 |
| 2 | 587 | 593 | 592 | 598 | 2,370 |
| 3 | 589 | 599 | 586 | 596 | 2,370 |
| 4 | 594 | 590 | 595 | 591 | 2,370 |
| Sum | 2,370 | 2,370 | 2,370 | 2,370 | |

Both diagonals sum to 2,370 too. The ten equalities are forced by the kind of square. They are **not ten independent confirmations** of the value. The question is whether the image favors this particular square over the others.

### What the readers actually saw

Three AI readers saw shuffled enlargements with no proposed total. All supplied 600 at upper left. Only one of their combined thirty raw lines added to 2,370. One frequently saw 4 for the leading digit where another read 5. The third withheld most hundreds. See [every entry in original position](results/square.json). The number 600 and the prospective verse were already visible to the investigator.

The first [fit](square.py) assumed the target of 2,370, leaving 416 possible consecutive-integer squares. That cannot show we can learn the total. The [second computation](inverse.py) retained the single agreed corner but removed the total and any text. It allowed 600 to have **any rank**. It tested every 4 × 4 magic square using sixteen consecutive integers and, separately, sets with a single extra step after the fourth, eighth or twelfth value. These step positions are motivated by the [instructions on p. 352](https://havassite.com/wp-content/uploads/2020/02/kupdf.net_usulul-bast-fi-sirril-evfak-vel-havas-1.pdf#page=352).

| Allowed set | Squares tested |
|---|---:|
| Consecutive | 7,040 |
| Extra step after 4 | 1,696 |
| After 8 | 8,320 |
| After 12 | 1,696 |
| **Total** | **18,752** across **64** possible sums |

### What chooses the winner?

Remove the agreed corner from the score. A question mark earns no credit. All other cells have equal weight. Give the same 18,752 choices to each of 9,999 common shuffles of the fifteen positions, preserving the readers’ agreement with one another.

| Score on the other cells | Winner | Best rival | Shuffles at least as good |
|---|---:|---:|---:|
| Entire number | 9/45 | 6 | 0 |
| Last two digits together | 22/45 | 16 | 1 |
| Tens and units separately | 64/90 | 54 | 0 |

All three winners are the same matrix. Each Holm-adjusted p is .0003 for this restricted comparison. The three scores share observations and cannot be counted as three independent successes. The test asks whether the **arrangement** is informative compared with exchanges of positions, conditional on the corner, family, scoring assumptions and reused readings. It does not test the historical prevalence of a magic square or a cryptogram.

**Sensitivity.** Omitting any one of the fifteen noncorner cells still selects the total. Omitting the reader who supplied most of the hundreds destroys identification from whole numbers. The two lower-digit scores retain the winner after removing any one reader. Finally, allowing all 100 low-digit shifts for all 18,752 arrangements, and even hiding the corner from the score, still gives a unique low-digit solution with upper-left 00 and sum 370 modulo 400. The hundreds cannot be recovered from those digits alone. The 600 matters.

## The fork in the reading

There are three lettered rings in addition to the graphics. Suppose the square counts all three. The opening formula totals 786 and the [six names](names.md) 800.

**2,370 − 786 − 800 = 784**

Suppose instead the square counts the last ring alone, as the [other manual examples](centres.md) suggest. Then the target is **2,370** itself. Compare both rules using the same [nineteen-letter lookup](an-am.md) and the same clue of chapter 6 from Çakın.

| Proposed rule | Distinct letter streams in the full bank | In chapter 6 | Candidate |
|---|---:|---:|---|
| All three rings | 7 | 1 | [6:122](https://quran.com/6/122) · اومن كان ميتا فاحييناه |
| Last ring alone | 4 | 1 | [6:99](https://quran.com/6/99) · الي ثمره اذا اثمر وينعه |

Both begin with alif and end with hāʾ. The **second** letter is wāw for the first candidate and lām for the other. This is a precise target for a better image. Giving the first two letters ا و selects 6:122 alone at 784 even without a chapter clue. Permitting a dropped initial conjunction expands the bank to 13,746 letter streams. The same chapter choices survive, from ten and four candidates respectively. See the [actual lookup sets](results/transfer.json).

The Tehran reproduction strongly favors the first line, independently of this square. It is a **different object**. The Ankara primary calls score 7 for the first line and 8 for its rival, out of 54, and the photograph fails the image-calibration check. We cannot transfer Tehran’s reading to Ankara on that basis. Finding the same total in another source with a legible accompanying line or identifying a better photograph of this particular Ankara leaf would materially change the evidence.

The Ankara object is a comparison outside the Writings. The [tests of actual Bábí circles and other centres](centres.md) are critical to interpreting it.

[Local copy of the test plan](square-reverse-plan.md)
