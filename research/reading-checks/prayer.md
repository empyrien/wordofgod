# What can be read in the prayer for Niʿma?

[First six initials and predictions](invocation-plan.md) · [Manuscript predictions](invocation-copy-plan.md) · [Mechanical test](stream-plan.md)

## A short, exact beginning

In [BB00041 ¶54](https://portlandiator.github.io/PI_browser/?id=BB00041&paragraph=54&lang=original)
take the first letters of the first seven parallel expressions. The six
initials through the second lām were known before the test. The hāʾ was
the first new check.

| Token | 3 | 6 | 8 | 12 | 17 | 23 | 37 |
|---|---|---|---|---|---|---|---|
| Word in PI, normalized | بارئية | سبوحية | ملكوت | اولية | لطف | لوا | هداية |
| First letter | ب | س | م | ا | ل | ل | ه |

The sequence reads **بسم الله**, “In the name of God”. The text
itself mentions the basmala. This is an important positive control
for purposeful allusion. It does not uncover unknown words.

**The next letter by the same rule is wrong.** The next word after
a standalone و is شرفت, at 46, then اهل at 51. The expected eighth
is alif. A syntactic analysis can treat these as subordinate parts
of a petition. That is an extra decision. The following table records
the more generous reading of the parallel units. [All markers](markers.csv)
include the words omitted by this interpretation.

| Position | ¶.word | What the transcription supports |
|---|---|---|
| 8–9 | 54.54, 54.60 | بالاولية and لطائف. Removing the preposition at 8 gives alif, followed by lām. The later و انه is another interruption. |
| 10–13 | 54.70, 54.76, 55.2, 56.2 | After ثم the letters rāʾ, ḥāʾ, mīm and nūn are named in order. |
| 14 | 57.2 | آخريتك after an unread stretch. Alif initial, no secure explicit letter name. |
| 15 | 57.16 | بالليلة. Only removing both the preposition and article gives lām. Removing the preposition alone gives alif. |
| 16 | 58.2 | بانبساط رحمتك. The first noun begins with alif. The next begins with rāʾ. **Miss.** |
| 17–19 | 58.15, 59.2, 60.2 | Ḥāʾ, yāʾ and mīm are explicitly named. The next paragraph changes construction. |

The two possible formulas have [eight differing letters](positions.csv).
Of those, seven explicitly named letters fit the Qur’ánic opening.
The standard formula has رحمن then رحيم at those positions. The Bayán
opening would give امنع then اقدس. The second would disagree at all
seven. This comparison applies **to this prayer alone**. It does not
assign the nineteen people to letters of either formula.

### What the manuscript permits

* [Bayanic Tablets p. 32, last three lines](https://bayanic.com/lib/scan/sacred/Point/Tablets/taba32.jpg).
  The small image appears to include the bāʾ of the basmala, sīn,
  mīm and alif. The preceding gap is consistent with the first
  forecast. Confidence is lower than for the end of the sequence.
* [p. 33](https://bayanic.com/lib/scan/sacred/Point/Tablets/taba33.jpg).
  The first line continues to guidance. I cannot verify explicit
  names at all of 5–7 or 9. Lines 4–6 contain the next four named
  letters. Near the foot the wording looks closer to بابدية آخريتك
  than an explicit alif. The image does not secure the forecast of
  an alif. The next line with بانبساط does **not** insert the
  predicted rāʾ. We leave both forecasts unfulfilled.
* [p. 34](https://bayanic.com/lib/scan/sacred/Point/Tablets/taba34.jpg).
  See ḥāʾ near the head, yāʾ around line 4 and mīm around line 6.
  The prayer continues in a different form, with references to fire
  and Moses. This is not a boundary between two independent works.

These are readings of small reproductions. The copy may underlie
the inventory. It cannot provide a second independent attestation.

### A scan with no choice of nouns

[Code](streams.py) · [All hits and intervening words](matches.csv)

In 1,639,670 BB and 4,516,307 BH normalized tokens the initial
conjunction rule identified the original location alone. The second
filter, ثم followed by a complete letter name with a prefixed bāʾ,
returned 28 plausible spellings in BB and 16 in BH. It gave no
complete eight-letter continuation in either corpus. The shortened
رحمنحيم occurs only at this same prayer within 288 words. Two further
ثم expressions, آخريتك and بانبساط, intervene in that span. The joint
example extends across 355 words. Spacing and orthography matter.
These are counts of narrow strings, with no chance probability or
claim that other invocations lack comparable structures.

## What comes next in the same work

At [¶65](https://portlandiator.github.io/PI_browser/?id=BB00041&paragraph=65&lang=original)
the fourteen given names occur in the [familiar order](../aminah/roster.csv),
without the patronymics. They are followed by **four corners** of
the Sacred House. Then come four rivers, acts of praise and colors.
[Page 35](https://bayanic.com/lib/scan/sacred/Point/Tablets/taba35.jpg)
shows the list of names, corners, and three colors. Red is at the
head of [p. 36](https://bayanic.com/lib/scan/sacred/Point/Tablets/taba36.jpg).
This is a direct check of sequence, not evidence that the four corners
denote four particular human Gates.

The [name search](name-lists.csv) found seven exact-order candidates
in six BB records. Four include the patronymics under the allowed
article and case forms, three the given names alone. Only ¶65 has
the next words “the first corner” among these. Two mentions in one
work do not count as separate witnesses. No BH record matched
these tight Arabic forms.

## Checking the order of the four rows

[Prediction](fours-plan.md) · [Prior work and scope](fours-method.md) · [Code](fours.py)

The prayer gives lists in succession. Does another work explicitly
link their rows? The river order follows [Q 47.15](https://quran.com/47/15).
Two pairings look attractive until a third is checked.

| Position | River in ¶65 | Devotion in ¶66 | Color in ¶67 | River explicitly in that color in BB00008 ¶193 |
|---|---|---|---|---|
| 1 | Water | Glorification | White | Water |
| 2 | Milk | Praise | Yellow | Milk |
| 3 | Wine | Affirming unity | Green | **Honey** |
| 4 | Honey | Magnification | Red | **Wine** |

* **River with devotion, four of four.** In [“All Food” ¶¶66–69](README.md)
  each assignment has a local textual connection. Wine is expressed
  as ماء الخمر. Treating ماء in this expression as a separate river
  would put water in the wrong place.
* **Color with devotion, variant at two.** For Q 2.127 [Todd Lawson,
  discussion around notes 440–443](https://www.bahai-library.com/lawson_quran_commentary_bab&chapter=2)
  already tabulates the expected pairings and discusses differences
  across manuscripts. In [BB00008 ¶708](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=708&lang=original)
  and apparently [INBA 69, p. 368, line 6](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=370)
  the second term is **التمجيد** (extolling) rather than **التحميد**
  (praise). We cannot claim the exact four forms in this reading.
  The third expresses unity by tahlíl where the prayer uses a verb.
* **River with color, two of four.** The [Q 2.25 commentary, ¶193](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=193&lang=original)
  and [INBA 69, p. 216, lower half](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=218)
  give green honey and red wine, as Lawson already describes. For
  another order and a full reversal see the [Kawthar study](../order-clues/rivers-plan.md).

The first [index](fours.csv) missed some inflections, notably خمرا in
the source prayer. The [expanded index](fours-expanded.csv) retains
that case, tamjīd and the color verbal nouns. Its only BB record with
all three lists in a span of up to five paragraphs is the prayer
itself. With one or two paragraphs there is no triple. Some lists
appear at different boundaries, because the index keeps the shortest
covering paragraph ranges. In “All Food” the hit begins at ¶67 by
counting the word for water in the term for wine. Reading back to ¶66
is essential. The comparison of pairings above is a contextual check.

In BH neither pass found a pair of complete lists even within five
paragraphs. Individual lists do occur. [BH01787](https://www.bahai.org/r/881143306)
and [BH00084](https://www.bahai.org/r/409395414) have two different
river orders. These [were known](../order-clues/nine-rivers-plan.md).
In [BH00871 ¶5](https://portlandiator.github.io/PI_browser/?id=BH00871&paragraph=5&lang=original)
the match ما after milk is not water. The devotional list in
[BH00005 ¶266](https://portlandiator.github.io/PI_browser/?id=BH00005&paragraph=266&lang=original)
is introduced as a report from the Prophet. Counts cannot identify
new authorial pairings on their own.

**Lesson.** A one-to-one association can be exact in one text
and give a wrong result in another, even when both texts share the
same four items. Use the explicit local relation. No global codebook
has been established.
