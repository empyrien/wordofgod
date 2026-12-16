# Testing a rule for the next four words

[The Báb’s two Qurʾānic endings](balance.md) can be described in four steps. Each line has four words, nineteen letters, and the same third word. The second line weighs the first plus twice the first two words. Can we predict the next four words in other writings without knowing that they are quotations?

**No exact continuation.** We omitted BB00032, BH02611 and BH00075 and removed the two original lines wherever else they appeared. We treated BB, BH, AB and the [ten historical books](prayer-sources.json) as separate collections. For each possible four-word opening, we used only candidate lines that occur in a different work in the same collection. There had to be just one solution. No judgment of fluency entered the selection. The [plan](other-balances-plan.md) and [digests of the predictions](https://github.com/empyrien/wordofgod/commit/58874a5) preceded scoring. These are automated tests in a repeatedly studied corpus. [Results](other-balance-score.json)

| Class | Opening positions | Positions with one prediction | Distinct predictions | Positions that even had the predicted length and repeated word | Exact |
|---|---:|---:|---:|---:|---:|
| Bahá’u’lláh | 290,161 | 12,097 | 9,228 | 19 | 0 |
| Báb | 83,337 | 1,763 | 1,497 | 15 | 0 |
| ‘Abdu’l-Bahá | 138,786 | 2,937 | 2,764 | 4 | 0 |
| Historical books | 70,618 | 1,019 | 735 | 7 | 0 |

The thousands of calls should not be mistaken for thousands of real paired verses. An ordinary line of prose offered the algorithm a chance to make a prediction whenever four words added up to nineteen letters. It almost always continued in a different shape. Removing all candidates sharing a record with the first line changes none of the zeroes. Neither the verbal alternatives, the number alone nor the ±1 controls predicted a four-word continuation.

## Even allowing a second line found nowhere else

We counted distinct adjacent groups of four words with the same third word, removing identical lines. The table gives how many pass the arithmetic out of those with the required shape. Each column includes the one to its left.

| Class | 19 on each side | Equal lengths from 16 to 22 | Any two lengths from 16 to 22 | Any lengths |
|---|---:|---:|---:|---:|
| BH | 0/155 | 0/1,246 | 1/5,738 | 3/20,710 |
| BB | 0/239 | 1/2,011 | 1/5,875 | 7/21,099 |
| AB | 0/139 | 0/955 | 0/4,420 | 1/11,886 |
| Earlier books | 0/112 | 1/1,158 | 2/4,562 | 13/22,033 |

The three-times-the-first-three alternative at length 17 also failed in all four. At 19 the arithmetic alone held eight times in BH, three in BB, four in AB, one in the historical set. The [most conspicuous of those BB cases](verbs.md) taught us something about working from a transcription.

## One short prayer of Bahá’u’lláh

The single BH result in the 16–22 band is [BH11071 ¶2](https://portlandiator.github.io/PI_browser/?id=BH11071&paragraph=2&lang=original), starting at word 35 after joining detached conjunctions. These are pairs of titles in a prayer after a declaration of divine unity. My gloss of the parallel is ‘the Guardian over all things’ and ‘the All-Powerful over every thing.’ The gloss is only to show the near-parallel. I have not found this construction again in the collection.

| Words in reading order | Written values | Sum | Letters |
|---|---|---:|---:|
| المهيمن · علي · كل · الاشياء | 176 + 110 + 50 + 344 | 680 | 19 |
| والمقتدر · علي · كل · شيء | 781 + 110 + 50 + 311 | 1,252 | 16 |

The increase, **572**, equals twice (176 + 110). The repeated middle words read ʿalā kull. Here علي is the normalized form of the preposition على. [INBA 15, p. 361, left, bottom](https://www.datocms-assets.com/74307/1659043742-inba_v015.pdf#page=182) and [INBA 26, p. 365, left, bottom](https://www.datocms-assets.com/74307/1659038242-inba_v026.pdf#page=183) support both titles, the plural followed by singular, and the conjunction. The editions are closely related. A raised mark at the end of the singular is consistent with hamza. Neither hand tells us to count it separately. The equation fails by one if the word is rendered شئ or شي. Making the preposition end in an alif worth one on both sides reduces the required rise by 18. The test counts the *written* ي form at ten.

### Could both names be supplied without seeing either?

Hold the other six words and the second conjunction fixed. To reproduce the numerical pattern, the value of **و followed by the second title** must equal **three times the first title plus 253**. The constant comes from 2 × 110 plus the difference between the last nouns, 344 − 311. We used 68 article-bearing forms found immediately before علي كل elsewhere in BH. This mechanical set includes some non-titles. Given either title the other is uniquely recoverable. With both hidden there are four solutions, plus four more if X can begin with و. These are tests of a case already seen. [Protocol](native-follow-plan.md) · [Candidate predictions](https://github.com/empyrien/wordofgod/commit/591d1e4) · [Results](native-checks.json)

Restricting this vocabulary after seeing the candidates produced a better-known pair of titles. [Additional test](names-without-input-plan.md) · [All combinations](native-names.json)

| Permitted terms | Distinct terms | Ordered solutions | Is the pair in the prayer among them? |
|---|---:|---:|---|
| BH frame alone | 68 | 4 | Yes |
| [Jāmiʿ al-Tirmidhī 3507](https://sunnah.com/tirmidhi:3507) alone | 99 | 4 | Yes |
| Same, also independently in the BH frame | 10 | 1 | **Yes** |
| [Ibn Mājah 3861](https://sunnah.com/ibnmajah:3861) alone | 100 | 3 | No |
| Same, also independently in the BH frame | 9 | 0 | No |
| [Báb’s 361 rows](../two-names/names.csv), all five fields with article, also in BH frame | 30 | 1 | **No** |

In the first traditional enumeration the three other pairs use الوهاب or الواجد with الرافع, and الحليم with الباعث. The other enumeration lacks المقتدر. The Báb’s table failed with each field, with or without an article, and with all the forms pooled. Both versions of the [nineteen titles](two-names-plan.md) and our separate Q 59 list failed too. Neither alternative final spelling nor prefacing X with و works in the ten-term intersection. For reproducibility [names-lists.json](names-lists.json) stores ordered hashes of the individually normalized titles, their weights and multiword flags. For the Tirmidhī enumeration I grouped مالك الملك and ذو الجلال والإكرام. In the Ibn Mājah enumeration I grouped ذو القوة and kept the series from الله through the final الصمد. It has 102 entries and two repeated names. These are comparisons of particular lists, without a claim about their authority.

**How much does ordinary usage already predict?** Outside this prayer the most common form before علي كل is المهيمن (43 occurrences), followed by الله (37) and المقتدر (17). Before علي كل شيء, المقتدر is the most common (15). The two titles already stand next to one another 62 times in this order, allowing an initial conjunction. The complete first line itself has no other occurrence in the BB and BH search. In particular, the 43 cases of المهيمن include 28 before شاهد and 14 before صغير in the larger construction. The frequency argument depends on which words of context we supply. Using the plural in the first line does **not** predict المهيمن independently. Nine other parallel positions (seven BB, two BH) use a singular twice. None offered a second plural-to-singular pair for a fresh prediction.

## A repeated term in the Báb’s Five Modes

[BB00005 ¶534](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=534&lang=original) doubles each of a series of words. A neighboring pair, starting at joined word 80, is ملاكيه ملاكيه وهي هي followed by قرابيه قرابيه وهي هي. At 17 letters each and 248 then 672, the rule amounts simply to **tripling the changing term**, 106 to 318. A [forecast of 954, or 530 by addition](native-follow-plan.md), left no plausible six-letter candidate from other BB works. The next word in the list is علائيه, **126**, and the preceding word is worth 115.

There are 22 doubled terms in the inventory paragraph. [Scanned pp. 156](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj159.jpg) [and 157](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj160.jpg), and [Ocean of Lights, PDF p. 126](https://oceanoflights.org/file/Bab-BKW-12.pdf#page=126) supply three more between طرازية and شرافية. This moves the pair from positions 15–16 to 18–19 of 25. At the usual value of five for ة, another term, كمالية, has the same letters as ملاكية rearranged. Either could precede the only 318. In a random ordering of 25 items, the chance of either qualifying adjacency is exactly 2/25. Simulation gives 8,009 of 99,999. The position and ratio are interesting to check. They did not predict the following word.

## A comparison that keeps actual letter values intact

[Uniform shuffling of letter values](native-random.json) gives seven or more hits at unrestricted lengths in BB only 1,480 times in 99,999. But it gives thirteen or more in the older books only **seven** times. If letters are shuffled within their orders of magnitude, the respective counts are 17,761 and 594. At 16–22 letters the probabilities of at least one under uniform shuffling are about .294 in BH and .285 in BB. The unrestricted tests were secondary, and the original weights interact with ordinary Arabic word formation.

We therefore kept all words and values, pairing a first line with a random second line with the same third word, inside each collection. We preserved the multiplicity of available second lines and accounted for locations with no possible alternative. This measures how unusual the actual adjacency is in that comparison. It can mix grammatically different contexts. [Plan](matched-plan.md) · [All results](matched.json)

| Class | Observed | Mean of all reassignments | Lines alone in their group | One-sided Monte Carlo p | Holm adjusted over four |
|---|---:|---:|---:|---:|---:|
| BH | 3 | 6.40 | 823 | .96507 | 1 |
| BB | 7 | 6.14 | 976 | .41841 | 1 |
| AB | 1 | 2.69 | 893 | .93533 | 1 |
| Earlier books | 13 | 7.13 | 826 | .02862 | .11448 |

The largest excess is again in the earlier books. Remove three frequent connectors of transmission chains, بن, عن and ثنا, from the shared-word position. Seven hits remain in those books against 5.15 expected (p = .25414). Among the 41 target shifts from −20 through +20, 39 meet or exceed the real BH total and 14 meet or exceed BB. These controls give no support for generalizing the rule to ordinary four-word lines.
