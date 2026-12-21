# The thirteenth name

**The inventory gives مشكور. Before looking at this line in the manuscript we predicted شكور. The manuscript reads شكور.** It is the word that begins with shín. The most interesting control is that both words occur in the same older book of prayers, filed under **different letters**.

[Word prediction on record](https://github.com/empyrien/wordofgod/blob/03e7c1ec581731cc7b9fd6114e2325308ad64ebb/research/thirty-names/plan.md) · [The line](https://iiif-cloud.princeton.edu/iiif/2/21%2F36%2F7f%2F21367ff2671b44d8b4d4d13c084b7e67%2Fintermediate_file/1480,739,473,81/1250,/0/default.jpg) · [The whole page](https://iiif-cloud.princeton.edu/iiif/2/21%2F36%2F7f%2F21367ff2671b44d8b4d4d13c084b7e67%2Fintermediate_file/full/full/0/default.jpg) · [Thirty readings](readings.csv) · [Earlier alphabets](alphabets.md) · [Search and controls](tests.md)

## Let the heading set the task

The sixth prayer in the Báb's *Ṣaḥífiy-i-Váviyyih* has a lighter heading referring to **thirty letters**. The basmala includes **الوتر**. Each request in [the next paragraph](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=77&lang=original) starts with **باسمك يا**, “by Thy name, O …”. Keep one initial per invocation. The received order matches the ordinary teaching alphabet for twelve places, then has mím instead of shín, then takes up the alphabet again. It has a distinctive ending.

![Ordinary initials and the word at position thirteen](thirty.svg)

The diagram gives the most plausible **initials**, including a proposed place for the marginal word. The reproduced hand is less clear at the end. At position 13, a reader given only the manuscript page, without the inventory text or the predicted word, independently transcribed **شكور**. The letters around it are **سبوح، شكور، صبور**. Compare the mím in **مستغاث** two lines below. There is no comparable mím between يا and the shín. The first letter is the test of the order. The rest of the forecast came from retaining the other letters of the inventory word.

## Check it by eye

[Princeton, Bábí Collection, Third Series, 3](https://catalog.princeton.edu/catalog/99131595489406421), image 206. On **198v, the right page**, count the first full line as 1, the basmala as 8. [The heading and six lines](https://iiif-cloud.princeton.edu/iiif/2/21%2F36%2F7f%2F21367ff2671b44d8b4d4d13c084b7e67%2Fintermediate_file/1430,567,780,398/1500,/0/default.jpg). Normalized Arabic in reading order is below. These are reference readings with uncertainty, not a proposed critical edition.

| Line | Positions | Words after يا | Reading notes |
|---|---|---|---|
| 9 | 1–4 | الله، بر، تواب، ثابت | Bare بر at 2. |
| 10 | 5–9 | جواد، حي، خبير، ديوم، ذارء | PI has ديموم. The end of the ninth could be read differently, including ذا ود. |
| 11 | 10–14 | رب، زراع، سبوح، **شكور**، صبور | Bare رب at 10. The dot of zāy is indistinct. |
| 12 | 15–19 | ضامن، طاهر، ظاهر، علي، غياث | A second reader favored عليم. The initial is the same. |
| 13 | 20–24 | فرد، قيوم، كينوت، لطيف، مستغاث | The last letter in 22 is uncertain. The digital reading has كينون. |
| 14 | 25–29 | نور، ولي، هو، لاطف، ازل | The last two are crowded and discussed below. |
| Margin | 30? | يقين | Position and dots less certain. |

The [last corner](https://iiif-cloud.princeton.edu/iiif/2/21%2F36%2F7f%2F21367ff2671b44d8b4d4d13c084b7e67%2Fintermediate_file/1456,822,273,229/850,/0/default.jpg) matters. One reader saw a form of **الألطف** at 28 and was uncertain about what followed. Another, given the image and the request to read from **يا هو**, read **لاطف** then **ازل**. The joined uprights resemble the end of **إلا** lower on the page, distinct from the single lām of **لطيف** in the preceding line. We take the small marginal phrase as supplying **يقين**. Its placement is an interpretation. The inventory has that order. The prayer should not be cited as thirty equally certain manuscript readings. [All disagreements](readings.csv).

## Same two letters, another use

At positions 2 and 10, **بر** and **رب** are the only two-letter possibilities for 202 using the 28 ordinary letter values, as in [the commentary on al-Ḥamd](../three-neighbors/README.md). Here their order is predictable simply because bāʾ is second and rāʾ tenth in the teaching alphabet. Neither the value nor the initial determines which name to use. [Older prayer books offer many choices](alphabets.md).

The [six headings](../letter-streams/six.md) also supply an easy control. Three titles occur here, **حي** in slot 6, **فرد** in 20 and **قيوم** in 21. The order differs. The other three, حكم عدل قدوس, are absent from these thirty words. The text following the list speaks of the Tree, its branches, leaves and fruits. We found no instruction to select new words by these initials.

## The check in Bahá’u’lláh

No paragraph had 28 invocations under the three specified address rules. When we [removed the paragraph boundaries](https://github.com/empyrien/wordofgod/blob/915f0fd4140593731d3eeeb7c6d16acf1356b665/research/thirty-names/beyond-paragraphs.md), **122 works supplied 2,893 overlapping windows** of thirty addresses with يا. The longest exact run in the eligible lists was **four**. No comparable alphabetic sequence offered a test of the two specific divine names. No new text was generated.

Exactly one other work in the two Authors’ panels has **يا بر** followed later by **يا رب** in that order, after stripping an article. It is the [Tablet to the Christians](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/tablets-bahaullah/3). They are adjacent calls, one to the **land** of Syria, then Bethlehem addressing its Lord. This fails the interval and sense tests. It raises [a different literary question](../land-and-lord/plan.md).

## Reproduce

Use the first two inputs in [the reproduction guide](../the-four-birds/reproduction.md), with Python 3.12 and the standard library. Run here.

~~~sh
python3 -B verify.py /path/to/collection /path/to/school-docx
~~~

The check regenerates fifteen files, tests the accelerated search against a direct comparison, and checks the manuscript and gloss tables for internal consistency. The [original JPEG](https://iiif-cloud.princeton.edu/iiif/2/21%2F36%2F7f%2F21367ff2671b44d8b4d4d13c084b7e67%2Fintermediate_file/full/full/0/default.jpg) is 2,600 × 1,788. Its SHA-256 is `bee196ba9a48bc01f06b57368e3397510e1236dadf058c25a17be248a66fd72d`. The six-line region in that file is x=1430, y=567, width 780, height 398. The image check and the word choices in the comparison lists require human review.
