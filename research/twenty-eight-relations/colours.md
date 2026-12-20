# What looks like a walk around a square

[Starting test](colours-plan.md) · [Two colours fixed before reading the previous paragraph](https://github.com/empyrien/wordofgod/blob/9d100ae/research/twenty-eight-relations/silks-plan.md) · [Missing words](near-silk-plan.md) · [Control for the grammar](throne-plan.md) · [The Point in the Báb’s own words](point-corners.md)

**A prediction about the actions worked. A prediction about walking around a square was redundant.** The first tells us what to expect in a partly visible passage. The second follows from the way the sentence was constructed.

## White and yellow, before we read them

In [Persian Bayán VIII.5](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1434&lang=original) the reader is asked to contemplate several groups of four in the letters of the invocation. Read the groups as written across each row. Reading down a column is the hypothesis to be tested.

| Group | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Unity in relation to | Essence | Attributes | Acts | Worship |
| Processes | Creation | Provision | Death | Life |
| Devotions | Glorify | Praise | Affirm unity | Magnify |
| Elements | Fire | Air | Water | Earth |
| Faculties | Heart | Spirit | Soul | Body |
| Light | White | Yellow | Green | Red |

The Báb’s [commentary on food](../points-and-direction/ranks.md) has intellect in the second faculty position. Keep the distinction. The former passage invites reflection. The latter gives a direction under an explicit condition. A reader has to establish the relation in each new passage.

In the *Book of the Reckoning*, ¶400 describes women with green silk and an affirmation of unity, then red and magnification. The proposal was **white silk with glorification, then yellow silk with praise**, immediately before these. [¶399](https://portlandiator.github.io/PI_browser/?id=BB00004&paragraph=399&lang=original) has both, with **ليسبّحن** and **ليحمدن**. Check [Princeton 9, images 74](https://iiif-cloud.princeton.edu/iiif/2/97%2Fcd%2F2a%2F97cd2a4beb4843b1b5dac3f88a65dfdc%2Fintermediate_file/full/full/0/default.jpg) and [75](https://iiif-cloud.princeton.edu/iiif/2/e7%2F0e%2F2c%2Fe70e2cb611a64098bdbc71f6c1b700b9%2Fintermediate_file/full/full/0/default.jpg), and [Princeton 40, image 158](https://iiif-cloud.princeton.edu/iiif/2/b1%2Fd2%2F1d%2Fb1d21d7cad0144da84ddfb8e6e0e56b2%2Fintermediate_file/full/full/0/default.jpg). The clause and its neighbours, subject, material, colour and verb all matter. The last two actions were given, so this is a completion of two.

| Follow-up in the same book | What happens |
|---|---|
| [¶554](https://iiif-cloud.princeton.edu/iiif/2/81%2F2d%2F65%2F812d655104494089a1d99c4b265012b1%2Fintermediate_file/full/full/0/default.jpg) · [second copy](https://iiif-cloud.princeton.edu/iiif/2/35%2Fbc%2Fac%2F35bcac9523714ec887928d13621f63ce%2Fintermediate_file/full/full/0/default.jpg) | The missing glorification with white is there as a participle, المسبحون. The other three verbs follow the other three colours. |
| ¶555 | All four acts **precede** the colour to which the grammar relates them. A forward search through neighbouring words alone gets the wrong assignments. |
| [¶600](https://iiif-cloud.princeton.edu/iiif/2/de%2F1f%2F33%2Fde1f33eea16a43f89ae469eed95dcfed%2Fintermediate_file/full/full/0/default.jpg) · [continuation](https://iiif-cloud.princeton.edu/iiif/2/a5%2F6f%2F14%2Fa56f14ec980846e095d018733c0ca873%2Fintermediate_file/full/full/0/default.jpg) · [compare](https://iiif-cloud.princeton.edu/iiif/2/ef%2Fe2%2Fd2%2Fefe2d29d5b00403091592b81b8d5ce52%2Fintermediate_file/full/full/0/default.jpg) | All four in the inventory and the fuller passage in Princeton 40. The corresponding text in Princeton 9 appears to skip the green member. |
| ¶601 | In the next set, yellow has giving thanks, green has attending or being present. Both precise forecasts fail. |
| [¶512](https://iiif-cloud.princeton.edu/iiif/2/29%2F84%2F86%2F298486d44ff2438692c27bb26095295a%2Fintermediate_file/full/full/0/default.jpg) · [second copy](https://iiif-cloud.princeton.edu/iiif/2/9a%2F68%2F2e%2F9a682ecf52a746cab43ed03da6262fef%2Fintermediate_file/full/full/0/default.jpg) | White is present as بيض. For yellow the clause includes giving thanks and glorifying with praise. Substituting a simple “they praise” would erase the actual wording. |

[Base vocabulary](colours.py) finds 61 overlapping strings of four successive different colours in at most 150 tokens in BB. Of these 25 are 1234 and three are 4321. Allowing one fixed direction each time, the first qualifying act in the 40 words before the next colour matches the forward correspondence for three windows. One overlaps another at ¶600. Looking back instead gives one match, ¶555. These are **windows**, not four independent replications. The reverse strings include a [leaf back to the root](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=2113&lang=original), [glass in a lamp passage](https://portlandiator.github.io/PI_browser/?id=BB00009&paragraph=408&lang=original) and a window spanning ¶¶950–951 of BB00002. Reversed colour words alone do not supply four reversed actions. [Raw cases](colours.csv) · [Collapsed repeats](colour-words.csv) · [Related lists](colour-links.csv) · [Counts](colours.json).

## Two different ways to put the colours on sides

[Shaykh Aḥmad, reply to Iṣfahān, p. 3](https://oceanoflights.org/file/autogenerated/shaykh-ahmad-al-ahsai-books-152_ar.pdf#page=3) describes the following arrangement. The digits always refer to the four colours in the row above.

| Height | Left | Right |
|---|---|---|
| Above | 3 · green | 1 · white |
| Below | 4 · red | 2 · yellow |

Compare [p. 4](https://oceanoflights.org/file/autogenerated/shaykh-ahmad-al-ahsai-books-152_ar.pdf#page=4). The angel assignments in this account give red to the creative function, white to provision, green to death and yellow to life. Later all four colours are repeated for each of four bearers, yielding [1234 four times](sixteen-colours.csv). The Báb’s [Book of Names ¶326](point-corners.md) has **white and green on the right**, yellow and red on the left. It does not specify height. The two descriptions therefore disagree on the sides of the middle colours. Rotating a drawing until a correspondence appears would hide that difference.

## Why three perfect walks cost nothing

| Wording | Sequence actually uttered |
|---|---|
| [Reckoning ¶400](https://portlandiator.github.io/PI_browser/?id=BB00004&paragraph=400&lang=original) · green before red, yellow after white | 3 4 · 2 1 |
| [Reckoning ¶513](https://portlandiator.github.io/PI_browser/?id=BB00004&paragraph=513&lang=original) · white before yellow, red after green | 1 2 · 4 3 |
| [Commentary on al-ʿAṣr, ¶71](https://oceanoflights.org/file/autogenerated/bab-inba-069-021-119_ar.pdf#page=8) · yellow after white, green before red | 2 1 · 3 4 |

For the last case only the second half was initially visible to the search. The first half was correctly anticipated. The colour terms there are abstract nouns, الصفرة بعد البياض. In the passage on **nūn**, yellow is also associated with the third pillar, opposite the first, white. In [¶226 of the Book of Names](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=226&lang=original) red follows yellow, yellow follows green and green follows white. That makes the precedence **1324**, despite the surface sequence **422331**. These are independent descriptions of order.

In the three cases in the table, keeping white before yellow and green before red, expressing one with “before” and one with “after”, and choosing which pair to say first leaves just four possibilities. The fourth is **4 3 · 1 2**. Every one of them traces three edges in the drawing. Conditioning on those words leaves no further achievement for geometry. A 4312 from the last two agates of ¶513 and the beginning of a new sentence in ¶514 is not another example with two connectives. See [all eight possibilities](square-options.csv) including equal connectives. Extending the two-clause screen to non-colour forms in BB gives 337 AA, 254 AB, 1,060 BA and 179 BB in [the lexical control](square.json), with A = after and B = before. It is a control for syntax, not a test of intention.

## Bahá’u’lláh

The four base windows in [the complete table](colours.csv) come from three works. None gives the four devotions in either direction under the same criteria. Neither author supplies a further instance with all four spatial relations independently identified in the [direction screen](square.py).

* [Tablet of All Food](https://www.bahai.org/r/146510487) has **1234** with Lāhūt, Jabarūt, Malakūt, Nāsūt. The red earth is then described in relation to yellow and white. This gives **123421**. Beginning at green one can extract 3421, using the *same* green and red. The return does not explicitly say to pass through green again. [Paragraphs 12–16](colour-food.csv) · [Terms for secret](colour-secret.csv).
* [BH00181 ¶21](https://portlandiator.github.io/PI_browser/?id=BH00181&paragraph=21&lang=original) has **4132** with a red throne, white Point, green island and yellow leaves. They are different referents.
* [BH01160 ¶2](https://portlandiator.github.io/PI_browser/?id=BH01160&paragraph=2&lang=original) has **1423** with white niche, red lamp, yellow cheeks and green Tablet. Including حمر for red tears gives **14423**. A 1423 also occurs in BB00036 ¶47 without a matched set of acts.

The positive result is local. The words on either side of the colour tell us what belongs to it. The bare geometric shape cannot decide which subject or word to read next.

[Pair directions](colour-before.csv) · [Grammar](square-grammar.csv.gz) · [Larger groups](square-groups.csv.gz) · [Spatial pairs](square-edges.csv) · [Inscriptions](square-inscriptions.csv) · [The transfer test](transfer.md)
