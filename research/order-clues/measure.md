# A Persian phrase and two Arabic verse endings agree twice

**An exact, retrospective correspondence.** A short phrase in a Tablet of Bahá’u’lláh and a prayer in the Báb’s commentary on the opening chapter of the Qurʾān reach **187** after their first two words and **1,274** at their ends. If we restrict the search to pairs of 19-letter Qurʾānic verse endings in one simple Arabic spelling, the two sums recover that prayer in order. Changing the spelling or the permitted cuts can produce other answers. A search for a second example under the same rule failed.

## Read it on the page

Bahá’u’lláh contrasts two kinds of provision. Some receive a definite share by measure and reckoning. Others receive an unspecified share, and the passage quotes a verse about provision without reckoning. Read the first side **after** بعضی را and **before** و برخی را. The working gloss here and below is for orientation. [Printed p. 197](https://bahai-library.com/bahailib/649.pdf#page=199) · [Commentary, p. 198](https://bahai-library.com/bahailib/649.pdf#page=200) · [BH02611 ¶4](https://portlandiator.github.io/PI_browser/?id=BH02611&paragraph=4&lang=original)

> بمیزان و حساب علی قدر معلوم رزقی معیّن

In a prayer at the end of the Báb's instructions about a seven-ring circle, two excerpts follow each other without an extra conjunction. The sense is that God suffices, an excellent trustee, protector and helper. Each excerpt is the **last nineteen written letters in whole words** of a different verse. [INBA 69, manuscript p. 151, lines 7–8](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=153) · [BB00032 ¶76](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=76&lang=original) · [3.173](https://quran.com/3/173) · [8.40](https://quran.com/8/40)

> حسبنا الله ونعم الوكيل نعم المولى ونعم النصير

Here is every step. Join the single-letter conjunction و to the next word, as in our [earlier lookup](number-lookup-plan.md). Count each written letter once. Ignore decorative marks and vocalization, including shadda. Treat Persian ی and final ى as ي, worth 10. These spelling and segmentation choices matter.

| Position in reading order | Persian text | Value | Running sum | Arabic prayer | Value | Running sum |
|---:|---|---:|---:|---|---:|---:|
| 1 | بمیزان | 110 | 110 | حسبنا | 121 | 121 |
| 2 | وحساب | 77 | **187** | الله | 66 | **187** |
| 3 | علی | 110 | 297 | ونعم | 166 | 353 |
| 4 | قدر | 304 | 601 | الوكيل | 97 | **450** |
| 5 | معلوم | 186 | 787 | نعم | 160 | 610 |
| 6 | رزقی | 317 | 1,104 | المولى | 117 | 727 |
| 7 | معیّن | 170 | **1,274** | ونعم | 166 | 893 |
| 8 | | | | النصير | 381 | **1,274** |

The first words differ by 11 and the second by 11 the other way. Both passages have **1,087** left after the first two words. This last equality follows from the other two. The 19-letter division in the prayer falls after الوكيل, at **450**, leaving **824**. The Persian phrase has 30 letters. Nothing in the calculation requires it to have 38.

## How far can the two numbers take us?

Start with [Tanzil Simple Clean v1.1](https://tanzil.net/download/). From each verse take an ending of 19 letters, only if it starts at a word boundary. Keep every conjunction. Merge duplicate texts, even if the location differs. This gives **1,144** possible endings, hence **1,308,736** ordered pairs, allowing repetition. Here is a short way to check the result without trying all the pairs.

1. Only **two** of the 1,144 endings start with two words worth **187**.
2. [6.28](https://quran.com/6/28) gives نهوا عنه وإنهم لكاذبون, worth 1,098. The missing second half would have to total **176**. The lowest total of any allowed ending is 228.
3. [3.173](https://quran.com/3/173) gives حسبنا الله ونعم الوكيل, worth 450. That leaves **824**. Just **one** ending has that value, نعم المولى ونعم النصير from [8.40](https://quran.com/8/40).
4. Check the order of these two endings in the Báb's manuscript. The same two excerpts are **separate**, in the opposite order, in [Muḥammad al-ʿAlawī’s table, items 8 and 36, pp. 35–36](https://sufirfan.org/wp-content/uploads/2025/10/نيّل-المطالب-في-قضاء-الحوائج-السيد-محمد-العلوي.pdf#page=35). The printed totals there are 824 and 450.

**The size of the search is not a probability.** Using only 1,274 leaves 194 ordered pairs. Using the two sums and keeping every possible start and end inside a verse leaves 84. The [original test](two-totals-plan.md) treated endings as a secondary, answer-informed restriction. Its wider search allowing a change to an initial و leaves **119** answers. Neither the Báb nor Bahá’u’lláh has been shown to specify this two-number procedure. It is our reconstruction.

| Conditions | Pairs meeting both totals |
|---|---:|
| Printed simple spelling, literal endings | **1** |
| Same, omitting repeated chapter invocations before making the list | **1** |
| Simple, endings with optional loss of initial و | 2 |
| Tanzil Uthmani, literal endings | 2 |
| Simple, literal endings, counting alif maqṣūra as 1 in both passages | 2, with the shared total now 1,265 |
| Simple, whole verses only | 0 |
| Simple, 19-letter extracts anywhere in a verse | 84 |
| Simple, extracts anywhere with optional loss of initial و | 119 |

## What was found independently?

The old prayer is real. An [al-Azhar manuscript catalogue, entry 26529, copy dated 1119 AH](https://bibliography.mk.iq/files/8784e6258fb3065e.pdf#page=254) already records the two excerpts together, preceded by a conjunction. The [other BH record](https://portlandiator.github.io/PI_browser/?id=BH00075&paragraph=39&lang=original) that pointed us to this pair has a change of voice. The quoted passage ends in ¶39 with انتهی. The formula occurs in ¶40, apparently in the secretary's narrative. We cannot count that as a second use by Bahá’u’lláh.

The *comparison* arose during this investigation. Its priority in the literature is unestablished. The original [questions](two-quotations-plan.md) were about the history of the pair and whether a different numeral, 2,788, keyed the quotation in the Persian paragraph. The latter test failed. The unexpected 1,274 was noticed in [the output](https://github.com/empyrien/wordofgod/blob/b9fe345/research/order-clues/paired.json). The 187 was noticed after that. The arithmetic is exact, the discovery process exploratory.

## Does it predict anything else?

In the reverse direction the same two sums, seven words and 30 letters select only this phrase among **298,173** eligible passages in the BH collection. Those parameters were read off this example. Of 286,231 distinct comparison passages of the same size outside its record, **35,209** also select one unambiguous pair of verse endings. Most have no reason to belong together.

We [locked a new test](other-prayers-plan.md), excluded the initial records, [saved the forecasts](https://github.com/empyrien/wordofgod/commit/74c14d5) and then looked in the rest of the Báb's texts. **No new predicted pair recurred in contact.** There are very few such contacts to recover. No independent sentence of hidden instruction has been recovered. The most useful remaining question is whether a separate text gives these particular operations or supplies a new case in advance.

[Source readings and statistical controls](measure-controls.md) · [Independent 1-file verifier](verify_187.py) · [Search output](two-totals.json) · [Full reproduction](reproduction.md)
