# The four works and their own answers

[Study](README.md) · [Original plan](links-plan.md) · [Follow-up](echo-plan.md) · [All coordinates](data/available.csv) · [Scores](data/checked.csv)

**The joined reading is a research construction.** Each passage originally had its own condition and answer. The glosses below aim to show where the connection changes. Spelling in the table follows the digital inventory. We checked the handwriting for the disputed words separately.

## First read the four pieces

| Sequence | From | Arabic | Working sense |
|---|---|---|---|
| 1 | BB00012 ¶45, 3348–3351 | و من اقترنه بوصف | Whoever couples Him with a description |
| 2 | BB00019 ¶75, 4208–4212 | فقد ضاد الله في حكمه | has opposed God in His judgment. |
| 3 | BB00088 ¶6, 299–304 | و من اراد ان ينعته بوصفٍ | And whoever wishes to describe Him with an attribute |
| 4 | BB00104 ¶13, 1003–1007 | فقد ضادّ الله فی حکمه | has opposed God in His judgment. |

Taken together, a possible development is from doing something to intending to do it. Both masked readings found the first part clear (3, 3 for `0d76ceff`). For the full 20 words, one gave 3 and the other gave 2 (`a57be98b`). The second reader found no clear progression beyond restatement. The longest contiguous match is seven words and every adjacent word pair is attested in the comparison corpus. A much older [sermon attributed to ‘Alí](https://al-islam.org/nahjul-balagha-part-1-sermons/sermon-1-praise-due-allah-whose-worth-cannot-be-described) also connects attributing qualities with association. That parallel offers context without proving a borrowing.

## Now put each piece back

* **1.** In the Epistle of Ja‘far, the answer concerns being taken outside the sovereignty of unity (فقد اخرج من سلطان وحدته). See [INBA 60 p. 73, lines 14–15, PDF 75](https://www.datocms-assets.com/74307/1659042283-inba_v060.pdf#page=75). The word before بوصف is difficult. The image can be read as اقرنه while the digital text gives اقترنه. The numerical join out of this part uses بوصف.
* **2.** In the Epistle between the Two Sanctuaries, the claim was that created beings have a way to know **them**. There is a gap just where the verb should appear in [INBA 6007C p. 370, left, line 8, PDF 186](https://bluefin.live/wp-content/uploads/2023/05/INBA.6007C.pdf#page=186). Two image readings independently flagged it. In [Princeton, Third Series 4, f. 133r, image 137, left, lines 10–11](https://iiif-cloud.princeton.edu/iiif/2/65%2Fae%2F45%2F65ae45034eaf4f71bab1f14eec7c03ba%2Fintermediate_file/full/full/0/default.jpg), ضادّ الله appears crowded above the writing near the left margin. A [typeset text, p. 19](https://oceanoflights.org/file/Bab-BKW-04.pdf#page=19) also supports the verb. An empty space cannot establish what an earlier exemplar read. Removing ضاد would remove the numerical link.
* **3.** In the Answer to Navváb-i-Hindí, the original consequence begins with making the description a mirror of His beauty. See [Princeton, Third Series 2, f. 164r, image 172, lines 11–12](https://iiif-cloud.princeton.edu/iiif/2/d4%2F64%2F8e%2Fd4648eebbd2f449cb444e54cc3276c54%2Fintermediate_file/full/full/0/default.jpg).
* **4.** In the Visitation of Ḥusayn, the claim concerns making **your judgment** like that of other people. See [Princeton, Third Series 2, f. 174v, image 183, right, lines 13–14](https://iiif-cloud.princeton.edu/iiif/2/9a%2F35%2F7e%2F9a357e9b62fc47f7ba5efe6f9ee3182e%2Fintermediate_file/full/full/0/default.jpg). The two digital responses also share the following words و نازعه في سلطانه, about contesting His sovereignty. The repeated wording continues beyond our cut.

The words **do** recur across works. The original questions and pronouns differ. We cannot assume that every “Him” refers to the same subject. These images support local readings and do not establish an original writing order, an autograph or independent transmission.

## What nineteen does

A condition begins with و من, a response with فقد. For each join compare the current last word to the first word **after** the next marker. Read the earliest eligible passage in the next eligible catalogue work by the same author. The procedure counts written letters under the project's normalization and includes prefixes. The shadda is a mark here.

| Outgoing word | Incoming word | Remainders on division by 19 | Difference |
|---|---|---|---|
| بوصف = 178 | ضاد = 805 | 7 and 7 | 627 = 33 × 19 |
| حكمه = 73 | اراد = 206 | 16 and 16 | 133 = 7 × 19 |
| بوصف = 178 | ضاد = 805 | 7 and 7 | 627 = 33 × 19 |

For example بوصف contributes 2 + 6 + 90 + 80. ضاد contributes 800 + 1 + 4. The first and third equations are identical. The greatest common divisor of the two distinct differences is 19. Choosing the repeated words first and then treating all three matches as independent would exaggerate the evidence.

## How much depends on modern order?

After seeing the reading, we asked for two conditions ending in the same normalized word and identical normalized responses. No particular word was required. The pool holds 60 complete condition–response units from the Báb and 32 from Bahá’u’lláh.

* Only [two tuples](data/echo-tuples.csv) can satisfy the three numerical joins and this repetition under **any** order. They swap the sources of the same answer. No BH tuple qualifies. For the exposed remainder sequence in catalogue order, [four tuples](data/possible-echo.csv) are possible before enforcing “first”, one with this repetition.
* Only eight works can supply a necessary part or intervene as an earlier eligible choice. Permuting those eight preserves the order of passages within each work. [Exactly 520 of 40,320](data/exact-orders.csv) arrangements yield an echo. Reordering every work within each author gave [129 hits in 9,999 shuffles](data/shuffled-books.csv). Across all 19 offsets in fixed order there were [119 complete routes](data/offsets.csv) and one such echo.
* The numerical rule preceded the search. The **definition of the echo** followed it. We explored many other patterns. These frequencies cannot measure the chance of finding *something* striking. Catalogue numbers are modern identifiers. Shuffled orders are hypothetical controls.

## The fifth condition and the change of author

Continuing from حكمه = 73 leads to اقر = 301, again remainder 16. We get **و من اقر لديه بغير وصف الله لنفسه**, roughly “And whoever affirms before Him something other than God's own description of Himself …” (BB00205 ¶9, 506–513, [INBA 91 p. 39, PDF 41, line 6](https://www.datocms-assets.com/74307/1659041036-inba_v091.pdf#page=41)). The last word لنفسه = 225 leaves 16. **None** of the 60 eligible responses from the Báb enters at 16. In the original, the next words accuse someone of fabricating a lie against God. Our rule does not select them.

We then [allowed a single change of author](handoff-plan.md), having already seen that three BH responses have this remainder. The first eligible one (BH00316 ¶21, 1919–1921) is **فقد اقرّ بسلطانی**, “has acknowledged My sovereignty”. In the source it follows an affirmative condition about acknowledging him. The preceding negative qualification in our assembly makes that conclusion difficult. Both readers gave 2 (`98f3b10c`). Without a numerical entry condition, `7ed09fa0` instead says the person has deviated in the Cause of God. Both readers gave that 3. BH00012 already contains an almost equivalent condition about affirming something else.

The numerical route next reaches BH01401 ¶7, 413–416, **و من اعترف بظهوری**, “and whoever has acknowledged My manifestation …” and stops. The original line immediately before this one also speaks of acknowledging sovereignty. The next words are a complete answer in the original. Moving to another work as required leaves it unanswered.

Of 171 entries (nine origins times 19 entry offsets), just one reaches eight parts, by adding **13** at this transfer. The extra offset has no independent justification. We counted its reach only. [Full table](data/handoff-counts.csv)

## The most readable alternative

The single conditional sequence with top scores at both lengths came from the **one-higher comparison**, `94bea6f7`. It moves from asking “where?” of God to approaching the gate of His sanctuary while pointing to another. This first pair already occurs together in BB00075 ¶48, words 2439 onward, including the question from BB00012 ¶47. The second condition is from BB00205 ¶9 and the second answer from BB00247 ¶57. The longest continuous match is nine of the nineteen words.

At the change of author, two readers also accepted the local extension (`536f05c3`) about someone claiming knowledge of “this station”. In BH00922 the station has just been described. BH01326 already has a similar antecedent about claiming knowledge. The local rating covers the last pair and the added pair, rather than an independent rating of the entire run. Once again the next condition from BH01401 is stranded. Of seven distinct local transfer readings, the two above with top scores came from the +1 route and from an unfiltered entry. [Transfer labels](data/handoff-map.csv) · [Grades](data/handoff-grades.csv)
