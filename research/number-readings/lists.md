# What happens if the source is a complete list of attributes?

**One original and two reversed readings passed the first review in 344 comparisons.** None of the three sustained another six words. The most interesting fragment that motivated the trial helps explain why both the source and the destination need to be read in context.

## Why the jumps come in pairs

One [six-word fragment](tails.md) was accepted by every reader who saw it in three different contexts. Claude also recognized a reading without seeing the original context. The supplying words are in an Arabic list in [BH10307 ¶2](https://portlandiator.github.io/PI_browser/?id=BH10307&paragraph=2&lang=original). The destination is the Persian *Kitáb-i-Íqán*. Starting at the second word in that source paragraph and adding each whole-word value brings the count to **267** just before the list.

| Source | Add | Word number in the Íqán | Word selected |
|---|---:|---:|---|
| العظمة | 1,046 | 1,313 | کاذباً |
| و | 6 | 1,319 | صادقاً |
| الکبریآء | 265 | 1,584 | میان |
| و | 6 | 1,590 | خلق |
| العزّة | 113 | 1,703 | ظهور |
| و | 6 | 1,709 | حقیقت |
| القدرة | 340 | 2,049 | و |
| و | 6 | 2,055 | علم |
| الآلآء | 64 | 2,119 | کتاب |

The last seven words could be heard as **میان خلق ظهور حقیقت و علم کتاب**, approximately “among the people, the manifestation of truth and knowledge of the Book.” We first saw six of those words **inside** an unsuccessful longer reading. The five main terms together with their conjunctions give nine words, including **کاذباً صادقاً**. Reading just the appealing seven would discard the first term and its conjunction.

The first two words look like a remarkable pairing, a liar and a truthful person. They come from parallel clauses in a single [quotation from Qur’án 40:28 in the Íqán](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-iqan/2#589105169). The source's **و** always adds six. Here it spans the five words between those two terms. The opposition is already present in the quotation. The shortened string has no connective to explain how the opposites relate. Near the end, **علم** in its own sentence means a banner. Reading it as knowledge changes the meaning without changing the letters. [Original context](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-iqan/2#482633815) · [Published English](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-iqan/2)

Claude could account for the Persian after the first pair but found the whole uncertain. A different session rejected the extension. We count this example only as the reason to test other lists. [Nine words, item 1](lists-opus/dawn.md) · [Fifteen words, item 5](lists-opus/noon.md) · [Key and positions](lists-opus/key.csv)

Two follow-ups examined [all 120 orders and the other uses of علم کتاب](orders.md) and [every possible position of the same words](restart.md). They separate three questions. Can the Persian be read? Which part depends on the order? Does any other source give the same words and a new continuation?

## Give other lists the same chance

We fixed two procedures before reading the new selections. Both take every word in a maximal run of definite forms alternating with the standalone conjunction **و**. “Definite” here means a normalized token of at least four letters beginning alif-lām. A spelling test can miss joined words and can include ordinary prose or a non-noun. It does not establish that every term is a divine attribute.

* **From the invocation.** Start summing from the same preceding **الله انه لا** in the source paragraph, taking the nearest occurrence within 64 words. Read only the positions corresponding to the entire list. Minimum four terms, seven selected words.
* **From the list.** Begin the running total at zero immediately before each complete list. Minimum five terms, nine selected words.

For each reading we reversed the order of the main terms while leaving every conjunction in place. That preserves every six-word advance and the last address. We also shuffled the resulting words as a separate control.

| Procedure | Destination | Distinct readings | Original clear twice | Reverse clear twice | Shuffled clear twice |
|---|---|---:|---:|---:|---:|
| Invocation | *Gems of Divine Mysteries* | 10 | 1 | 0 | 0 |
| Invocation | *Kitáb-i-Íqán* | 11 | 0 | 1 | 0 |
| List | *Gems of Divine Mysteries* | 158 | 0 | 1 | 0 |
| List | *Kitáb-i-Íqán* | 165 | 0 | 0 | 0 |

Two independent implementations agreed on all 370 combinations of source, method and book before exclusions. Four used the already known source. Three belonged to the destination family and five ran past the end. The other 358 gave 344 different comparisons. Fifteen masked readers provided 2,232 judgments including 42 ordinary passages and their shuffles. Both readers accepted 37 ordinary passages and no shuffles. Neither counting procedure met the stated test for a new finding. The two books and multiple readings per source are dependent.

[Plan](lists-plan.md) · [Counts](lists-lookup/counts.csv) · [All positions](lists-lookup/expected.csv) · [Direct archive check](lists-crosscheck.csv) · [Paired verdicts](lists-review/paired.csv)

## The Arabic case and the missing space

The only original with two initial approvals, path 16, came from [BH02875 ¶2](https://portlandiator.github.io/PI_browser/?id=BH02875&paragraph=2&lang=original), **الملک و الملکوت و العظمة و الجبروت**. The same lead-in totaled 267. Add **121, 6, 527, 6, 1,046, 6, 642** to reach words **388, 394, 921, 927, 1,973, 1,979, 2,621** in [BH00012](https://portlandiator.github.io/PI_browser/?id=BH00012&lang=original).

**و الأرض و ما تکلّمت فاعلموا شأنهم**

One reading is “And the earth and what it uttered, so know their affair.” Others heard “what I spoke” or “what you spoke.” The original verb has the Spirit as its subject. The imperative is plural. **شأنهم** has no secure antecedent in the selection. Two of three fresh readers accepted it. Claude called the join uncertain. None of the three or Claude accepted **لمن العالمین الاشارات هم ذلک ینبغی** after it.

All seven words changed at the identical word numbers in the [Reference Library version](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/gems-divine-mysteries/). Instead of attributing seven independent errors, we checked the whole book. PI words 95 and 96 are **بنور اللّه**. The Library uses **بنوراللّه** at 95. Splitting that single token in a comparison copy restores **every normalized word in order**. Each of the seven selected words is at the preceding number in the unsplit edition. This explains the disagreement. It does not select one convention as historically intended, and restoring the spacing does not restore the missing grammatical links.

The strongest reversed example, path 236, was accepted by all three fresh readers. It can sound like an address to a dignitary about command, fire, beginning and day. Claude questioned the repeated **الأمر**. No original or reversed case among the six given extra review received three clear readings through the extension.

[Fresh readings](lists-follow-review/assessments.csv) · [Claude on the original lengths](lists-grammar/river.md) · [Longer readings](lists-grammar/field.md) · [Key](lists-grammar/key.csv) · [Edition check](lists-editions/volumes.csv) · [Every address](lists-editions/addresses.csv) · [Reproduce](first-reproduce.md)
