# Which river stands for recognition of Muḥammad's prophethood?

**A single jump across two identical phrases can turn a four-part explanation into a very plausible three-part one and attach a meaning to the wrong river.** The Báb announces four in his Commentary on the Letters of the Basmala. Compare [¶96 in the inventory](https://portlandiator.github.io/PI_browser/?id=BB00022&paragraph=96&lang=original) and the [provisional English version displayed by Anís](https://anis.oceanlibrary.com/doc/tafsir-huruf-al-basmala-provisional-translation-the-bab-956821). Look for “From it flow four rivers”. In each version a reader encounters water, honey and wine. Prophethood seems to go with water. The shorter Arabic really is in a manuscript, [INBA 60, p. 48](https://www.datocms-assets.com/74307/1659042283-inba_v060.pdf#page=50).

Three further copies separate **water with the acknowledgment of oneness** from **milk with the recognition of Muḥammad's prophethood**. Here is the relevant difference, with my abbreviated working translations.

| Place | Short reading in 60 | Fuller reading in 14 and 64 |
|---|---|---|
| 1 | Water … acknowledgment and recognition of the prophethood of Muḥammad | Water … acknowledgment of oneness |
| 2 | — | Milk whose taste does not change … acknowledgment and recognition of the prophethood of Muḥammad |
| 3 | Honey … falling short in knowing the people of infallibility | Honey … falling short in knowing the people of infallibility |
| 4 | Wine … love and other qualities | Wine … love and other qualities |

In the longer forms, the same expression, **بحر الإقرار**, occurs at the beginning of both explanations. Start after the first occurrence and resume after the second. The reader still gets a sentence. The switch removes the end of the explanation of water and the beginning of the one about milk. The stated total is the warning that the result needs checking. A skip between similar passages would suffice. The pages do not establish the history or the author's final wording.

## Verify the two sides

[What we specified first](https://github.com/empyrien/wordofgod/blob/ac4f15a886b3cfdfd5a6eebd816efdd3a7d63bc9/research/witness-additions/lists-plan.md) · [Typed comparison](numbered/rivers.csv) · [Image register](list-sources.csv)

| Page | Where to look | Milk and the full forecast | Separate explanation about falling short after honey |
|---|---|---|---|
| [INBA 60, p. 48](https://www.datocms-assets.com/74307/1659042283-inba_v060.pdf#page=50) | Middle, from four rivers to wine | Absent | Present |
| [INBA 64, p. 74](https://www.datocms-assets.com/74307/1659042201-inba_v064.pdf#page=77) | Upper part, lines 3–7 | Present, source of forecast | Present |
| [INBA 14, p. 97](https://www.datocms-assets.com/74307/1659038144-inba_v014.pdf#page=45) | Right page, middle, about lines 8–13 | Present | Present |
| [INBA 53, p. 39](https://www.datocms-assets.com/74307/1659040814-inba_v053.pdf#page=41) | Middle, about lines 8–12 | Present | Absent, though the Shiʿa and the blessing are there |

The phrase **اللبن الذي لم يتغير طعمه وهو بحر الاقرار والاعتراف بنبوة محمد** occurs exactly after [letter normalization](../epistle-context/typed.py) in 14, 53 and 64. The test started with 64 in type. The two additional successes are 14 and 53. The negative is 60. The table reflects inspection of the scans for the words and their placement. Exact character comparisons use the accompanying transcriptions. No inference of four independent lines of transmission is warranted.

There is a useful check in the opposite direction. The text in 53 keeps milk but loses a different explanation. One can take the 44 letters after the first repeated phrase through the end of the second in 53 and insert them in 60. Or take the 29 letters explaining the honey in 60 and insert them in 53 before the blessing. From **انهار اربع** through **للشاربين** the inventory and typed 60 are identical, 133 letters. Compare the combinations with the other two versions using ordinary letter edits.

| Starting text | Distance to 14 | Distance to 64 |
|---|---:|---:|
| 60 | 49 | 82 |
| 60 with the milk interval from 53 | **5** | 39 |
| 53 | 27 | 46 |
| 53 with the honey interval from 60 | 23 | **17** |

Both recover the four interpretations. Neither reproduces a longer text exactly. In a secondary comparison, removing greetings, allowing the article before *ghayr*, equating final forms ة and ه, and adjusting the two local endings in 14 makes both combinations identical to both longer versions. [The code](read_lists.py) spells out those choices. This is an illustration after viewing the texts. The differences must remain in any edition.

## Does the association travel?

[Registered comparison](river-test-plan.md) · [Every eligible form](numbered/liquids.csv.gz) · [Nearest choices](numbered/nearest.csv.gz) · [Counts](numbered/liquid-counts.csv) · [37 blocks](numbered/review.csv) · [Reading notes](river-readings.csv)

Three texts make a particularly useful comparison. The familiar Qurʾānic order is water, milk, wine, honey. [Q 47:15](https://quran.com/47/15). These three passages place honey before wine.

* In the [Kawthar commentary](../twenty-eight-relations/water.md), water is associated with Adam and the declaration of divine unity. In a [fuller copy](https://bayanic.com/lib/scan/sacred/Point/Kowthar/ks118.jpg) milk belongs at the mission of Muḥammad. In one shorter version his mission is still mentioned but the milk is gone. The earlier study predicted the place and noun, and missed the exact longer phrase. This is a different omission from the Basmala one.
* In the [Commentary on the Cow, ¶193](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=193&lang=original) the first two associations are explicit. See [INBA 69, p. 216, lines 7–16](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=218) and [the top of 217](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=219). White water and yellow milk correspond to the heart's apprehension of oneness and the intellect's recognition of the Messenger's prophethood. Green honey accompanies the successors of the Messenger. Red wine accompanies love of the followers of the holy family. The full four explanations vary between works.
* The Basmala passage in the first table has the same first two associations in the three longer copies. In the shorter one, a reader might have concluded that the author changed his mind.

**Prior knowledge matters here.** The search recovered the Cow passage under the stated condition. [Todd Lawson, chapter on tetrads, note 447](https://bahai-library.com/lawson_quran_commentary_bab&chapter=2) had already translated and discussed this list in his 1987 thesis. The project had [already examined its colors](../reading-checks/prayer.md#checking-the-order-of-the-four-rows). The newly assembled comparison concerns the two versions of the Basmala. No claim of priority for the interpretation or of a blind replication.

The [Book of Reckoning, ¶¶341–342](https://portlandiator.github.io/PI_browser/?id=BB00004&paragraph=341&lang=original) supplies a related case. Milk precedes praise and belief concerning the Messenger. This time the drink in third place is **wine** and the Imams are associated with it. The names of the drinks alone cannot be used as a fixed dictionary. Other passages apply the same four figures to kinds of writing, as in the [Persian Bayán, ¶321](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=321&lang=original).

## Bahá’u’lláh and the numerical check

Neither of the two known four-drink lists makes the predicted identification. [Four stations](https://www.bahai.org/r/881143306) has wine, milk, water, honey. The [Súriy-i-Amr](https://www.bahai.org/r/409395414) has wine, milk, honey, water, then three further rivers described differently. The four terms alone are insufficient for determining their spiritual meaning or for placing words across other writings.

Among 6,155,977 original-language tokens in BB and BH the [search](river_words.py) flagged 2,960 potential drink words. A different drink within 80 words and a primary signal within 24 occurred at 3 of 40 qualifying milk forms for the Báb and 1 of 22 for Bahá’u’lláh. The comparable counts for honey are 5 of 32 and 0 of 5. These are overlapping neighborhoods. The named signals by themselves give no special advantage to milk. Keeping single occurrences, four BH milk candidates near a signal reduce to two mentions of Shír Muḥammad, one of Shír ʿAlí near another name, and [a prayer, ¶4](https://portlandiator.github.io/PI_browser/?id=BH01926&paragraph=4&lang=original) with the milk of bounty. In the last passage the matched verb concerns the speaker. None affirms the proposed relation to Muḥammad.

The numerical mistake is instructive. In the Cow, **milk** is at word 29 of ¶193, the word for **prophethood** at 37, the name **Muḥammad** at 48 and **honey** at 59. The name alone is closer to honey. The explicit second and third clauses put it with milk. The 19-word difference between 29 and 48 was noticed after reading the result and has no predictive status. In the shorter Basmala both the name and prophethood are closest to honey, though they *read* with water. With the fuller sentence they belong to milk.

These windows are a retrieval device. They can include parts of adjacent lists or miss occurrences in other spellings, quotations or longer explanations. The primary signals are substrings for Muḥammad, prophethood, mission or sending. The secondary ones include Messenger, which aids finding ¶341. All announced blocks, including irrelevant parts of overlapping runs, were read. The test supports a **local interpretive relationship**. It gives no new continuous text selected by a numerical rule.
