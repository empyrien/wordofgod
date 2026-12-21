# Four places, sixteen choices and a phrase about affliction

17 December 2026 · [Fourteen stages of alif](README.md) · [Original research question](https://x.com/Plinz/status/2133397666814148676) · [Test fixed before checking prose](https://github.com/empyrien/wordofgod/commit/98770385a402bb06c1c308c63972105e21e5b1bc)

**There is a precise geometric interpretation of a numerical table in the Báb’s Writings.** One short phrase of Bahá’u’lláh follows three consecutive entries. The fourth word failed the test. An examination of the same paragraph afterwards located the missing number later. No additional text has been recovered.

## What a number can retain

Joscha Bach’s post points to the representation of statements and instructions by integers. In a standard [Gödel numbering](https://plato.stanford.edu/entries/goedel-incompleteness/sup1.html), positions can be represented by successive primes and symbols by their exponents. The order is recoverable. An [automaton](https://www.dsteurer.org/toc13/lectures/4/) needs a rule telling it what to do with each input in each state. Physical dimensions need not enter either construction.

Ordinary abjad assigns both علم and عمل the value 140. Summing destroys the order. A restricted alphabet changes the problem. The Báb describes [four points](https://oceanoflights.org/bab-camb-21-044-060-ar/) and Bahá’u’lláh names the corresponding letters in His [Commentary on the Disconnected Letters](https://oceanoflights.org/bahaullah-st-145-ar/). From the highest decimal place down they are ghayn غ (1,000), qāf ق (100), yāʾ ي (10) and alif ا (1). If each can appear once or be absent, the sum tells us exactly which places are present. The value 1,010 means 1,000 and 10. It cannot tell us which ordinary word with that value supplied it.

Four independent yes/no choices give the 16 vertices of a [four-dimensional cube](https://mathworld.wolfram.com/HypercubeGraph.html). An edge changes exactly one choice. The authors’ decimal places and numeric rows are textual evidence. Calling them coordinates and using a counter to reproduce their order are modern interpretations. We have no evidence that either author used Gödel numbering or intended a physical extra dimension.

## Checking all nine rows

The [earlier reconstruction](table.md) used the digit sums to explain a total. We checked the **ordered entries** against two digital texts. Write the ordinary binary patterns for 1 through 15. Read the shapes of the digits as decimal numerals. For example, binary eight gives the pattern 1000, valued here at one thousand. In each successive row replace each 1 by that row's digit, keeping the zeros. Stop before exceeding the established ceiling of المستغيث, 2,041. This is equivalent to sorting the nonempty subset sums and multiplying by the row digit.

* In [Ocean of Lights, Tablet of Letters](https://oceanoflights.org/bab-japa-11-16-fa/), all **75 entries** match in order. There are 15, 11 and then seven rows of 7. Three separately printed totals differ from the calculated digit sums, namely 23 versus 32, 26 versus 36 and 73 versus 72.
* In [PI, BB00005 ¶¶1428–1436](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1428&lang=original), reversing each list of terms from the stored descending order gives six exact rows. The first repeats 1,001, the second lacks 220 and the fifth lacks 505. The sixth total is also 73. We preserved all readings. The [earlier source review](table.md#scan-references) identifies the printed pages for collation.

The model was built with knowledge of this table. The 75 values are dependent outputs of one construction. A perfect fit in one transcription is a reconstruction of an existing pattern. [Full numeric comparison](cube.json) · [Code](cube.py)

### A useful constraint and a limit

Omit the empty choice, then the initial 1 in the [fourteen-stage reading](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=13&lang=original). Only one nonempty fixed combination of switches can be flipped everywhere without leaving the 14 remaining states. It flips the units place alone. The two missing vertices are 0 and 1, and that flip exchanges them. Any other fixed flip moves a missing vertex into the retained set. This explains why **seven pairs** arise. The other three individual directions each leave only six complete pairs.

Pairing is different from assigning one half of a list to another. In the reconstruction where the first seven run from 10 through 1,000, their vertices share seven internal edges. The remaining seven share nine. No rotation or reflection of the cube can send one group to the other. Enumeration confirms zero of 384 symmetries. [The Báb’s discussion of two sevens](https://oceanoflights.org/bab-camb-21-065-077-ar/) does not specify such a geometric operation. The [earlier study](transfer.md) discusses the treatment of the seventh term. This result applies only to that partition.

## The three-word result

In [BH02691 ¶6](https://portlandiator.github.io/PI_browser/?id=BH02691&paragraph=6&lang=original), a working translation of the opening is “And if any affliction befalls you, remember My affliction.” The [manuscript, ALIB folder 18, PDF page 211](http://bluefin.live/wp-content/uploads/2023/05/ALIB.folder18.pdf#page=211), right-hand page, lines 5–6, supports the local wording. The [catalogue](https://bahai-library.com/pdf/p/phelps_loom_reality_2024_1-of-2.pdf#page=139) also lists British Library Or 15694.384. We have not checked that second witness. The ALIB file examined had SHA-256 2c61eee879e4f53b4c67310c703482e880ed9ff1381a934d51a4bef39783263c.

| Word in ¶6 | Arabic | Letter values | Total | Role |
| ---: | --- | --- | ---: | --- |
| 5 | ضرّ | 800 + 200 | 1000 | Affliction |
| 6 | فاذكر | 80 + 1 + 700 + 20 + 200 | 1001 | Then remember |
| 7 | ضرّي | 800 + 200 + 10 | 1010 | My affliction |
| 8 | و | 6 | 6 | The required next value was 1011 |
| 14 | ضرّي | 800 + 200 + 10 | 1010 | Repetition |
| 19 | أعظم | 1 + 70 + 900 + 40 | 1011 | Greater |
| 21 | ضرّ | 800 + 200 | 1000 | Repetition |

These four target numbers form a square with the thousands place on and the hundreds place off. The table enumerates corners in counting order. The move 1001 to 1010 changes two places, a diagonal. Treating every successive table term as a single edge would be mistaken.

The word at position 6 is an imperative. That makes it tempting to read it as an instruction. The sentence itself already explains the relation between the first and third words. The possessive yāʾ contributes exactly ten. The words around the imperative therefore cannot count as two independent successes. A reader encounters 11 intervening words after word 7 before reaching word 19. No rule selected 19 ahead of time.

The numbers use written letters, fold alif variants, ignore shadda and keep a standalone waw separate, following [the earlier project count](counts.py). Counting the marked doubled rāʾ gives 1,200 and 1,210. Joining the conjunction changes أعظم to وأعظم, worth 1,017. The match depends on those choices. The manuscript supports words, while paragraph divisions and word indices are editorial.

## Did it recur?

**Planned test.** We excluded the motivating texts and their known families. [The rule](cube-plan.md) required four adjacent words valued at four successive terms in one row. No skips, wraparound or change of row. We found no match in **5,679,204** overlapping four-word windows, including windows broken by unknown letters. These are opportunities, not independent trials. The following figures include all eligible original-language records in the [pinned inventory](../partial-inventory/snapshot.json). A record may include a quotation, extract or secretarial material.

| Corpus | Records | Words | Four-word windows | Pairs | Triples | Four |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BB | 642 | 1,481,258 | 1,405,097 | 1,076 | 2 | 0 |
| BH | 11,657 | 4,508,873 | 4,274,107 | 2,206 | 3 | 0 |

All 24 orders of the axes gave zero four-word runs. The comparison lacks power to distinguish these orders at that threshold. The five actual triples follow. [All controls](cube-words.json) · [Code](cube_words.py)

| Location and first word | Values | Required fourth | Actual fourth |
| --- | --- | ---: | ---: |
| [BB00003 ¶1048](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1048&lang=original), 40 | 6, 60, 66 | 600 | 6 |
| [BB00166 ¶32](https://portlandiator.github.io/PI_browser/?id=BB00166&paragraph=32&lang=original), 26 | 11, 100, 101 | 110 | 6 |
| [BH01295 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01295&paragraph=3&lang=original), 42 | 9, 90, 99 | 900 | 194 |
| [BH02691 ¶6](https://portlandiator.github.io/PI_browser/?id=BH02691&paragraph=6&lang=original), 5 | 1000, 1001, 1010 | 1011 | 6 |
| [BH11710 ¶9](https://portlandiator.github.io/PI_browser/?id=BH11710&paragraph=9&lang=original), 31 | 6, 60, 66 | 600 | 902 |

**After inspection.** We ran two separate checks. Of 56 appearances of فاذكر with neighbors, only this example has the form X, فاذكر, Xي. Of 129 valued triples with that spelling relation and any middle word, only this one has a middle value one larger than the first. These filters were chosen because of this example. [Plan](cube-echo-plan.md) · [Locations and neighboring values](cube-echo.json)

Allowing the fourth value anywhere later in the paragraph completes two of five triples. The other case is يا مليك فؤادي in BB00166, followed by علي at 55. A 110 already occurs at 15. Four alternative axis orders also give later completions in BH. Only BH02691 contains all four specific values 1000, 1001, 1010 and 1011 in one paragraph, in any order, among 104,311 nonempty paragraphs checked. Attaching standalone waw removes that example. The paragraph and target square were chosen after seeing the words. No significance or authorial intent follows. [Plan](cube-face-plan.md) · [All cases](cube-face.json)

**What would move this forward?** A prospective operator must say when to stop, which of several matching words to take and how to advance to another state. A useful first demonstration would be an independently specified transition that predicts which states appear in another explicit letter table. Only then would we try using those transitions to select nonadjacent words, with the [blind reading protocol](../../READING.md). The [361-word return](../order-clues/traverse.md) is parked separately. Its first outstanding check is an independent count from the invocation to the destination phrase across the entire intervening text.

## Reproduce

Run from this directory with Python 3.9.6 and the pinned PI Browser collection. Save the Ocean of Lights page as HTML. The report records hashes of the extracted numerical rows, allowing changes to the site's surrounding markup. The driver compares four reports, exercises the detector with synthetic letter strings and independently recounts all triples and quadruples by tuple lookup. The manual image reading is separate.

~~~sh
collection=/path/to/PI_browser/data/collection
page=$(mktemp)
curl -fsSL https://oceanoflights.org/bab-japa-11-16-fa/ -o "$page"
python3 -B cube_verify.py "$collection" "$page"
~~~
