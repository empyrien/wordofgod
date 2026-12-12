# Nineteen paired assurances and the Long Healing Prayer

One passage of the Báb repeats a promise nineteen times in a remarkably regular form. Immediately afterward He refers to **the number of المقتدر** (*al-Muqtadir*, the All-Powerful). Searching for the same kind of repetition led to just one work of Bahá’u’lláh in the collection, the *Long Healing Prayer*. In the Arabic text published by the Bahá’í Reference Library, the two forms of that name, with and without the article, have numerical values equal to the lengths of two sections of the prayer.

**What holds up?** Anyone can check the arithmetic. The correspondence depends on the version and how one counts the conjunction و. We noticed it after reading the texts. Whether one author intended a link between them remains open.

A second line of inquiry led to [the Báb’s Friday prayers](friday.md). Their day and eve petitions exchange the positions of an attribute and a named letter. [Four prayers of light and five predictions](lights.md) show how we found the pattern.

## What repeats in the Báb’s text?

Compare the same starting word with the word 18, 19 or 20 places later. In [BB00116, paragraph 6](https://portlandiator.github.io/PI_browser/?id=BB00116&paragraph=6&lang=original), the counts of identical words were **2, 296 and 1**, respectively, using the same 455 starting positions. The reason is visible when the sentences are lined up by their opening words.

![Seven short pairs, a 30-token expansion and twelve more short pairs. Two highlighted columns mark the changing verbs.](pairs.svg)

The first short pair begins at word 92 of the paragraph. Read the two verbs **حفظناك** and **لنحفظنك** as “We have protected thee” and “We will surely protect thee” in a working English gloss. The same assurance looks back and then forward. The action changes with each row.

- All nineteen occurrences of و انا قد in this paragraph start a pair of 19 tokens. Fourteen positions stay fixed. Positions **4 and 13** each have nineteen distinct verbs. Three other positions have two readings each.
- The first seven pairs end at word 224. Words 225–254 contain a longer assurance with a different opening. The remaining twelve short pairs run from word 255 through 482. An earlier, less regular assurance also precedes the span. The manuscript is running prose. The square arrangement of the 361 regular tokens is ours.
- Here and throughout, a token is a space-separated unit after normalization. Counting each of four isolated **و** with the following word gives 15 per pair. The parallel verbs remain. [Check the manuscript at Princeton, 87v–88r](witness.md) or [inspect the positions and verb forms](square.json).

A mechanical change to the past verb gives the exact second verb in 6 of the first 7 and 7 of the last 12 rows. The rule removes ناك, adds نك and puts لن at the start. All forms were visible before the test. This describes a grammatical regularity with exceptions.

## How the search reached Bahá’u’lláh

We [recorded the search rule](https://github.com/empyrien/wordofgod/commit/89e6362) after finding the passage and before the comparison. Look for 19 occurrences of the same three opening words, at intervals of 19 tokens with one longer gap allowed. Require at least half the columns to stay fixed and at least two to change every time, with no repeated entry in either.

Among 651 Báb and 11,658 Bahá’u’lláh records with normalized text, only the original example met the strict single-paragraph rule. Allowing successive occurrences across paragraph breaks and overlapping runs gave these results.

| Record | Overlapping alignments at size 19 | What the repetitions mark |
| --- | ---: | --- |
| [Báb, BB00116](witness.md) | 1 | Past and future assurances |
| [Báb, BB00227](lights.md) | 12 | Attributes in alphabetical order in the Prayer for the Red Light |
| [Bahá’u’lláh, BH00870](healing-editions.md) | 122 | Invocations with the same response in the Long Healing Prayer |

The 122 alignments are shifted views of one work. The search can start within a refrain. We used the prayer’s own invocations to count the sections below. No size from 20 through 40 met either rule in this collection. Sizes 17 and 18 also had no matches. None of the [three comparison texts](reproduce.md) matched at 19. The rule was designed around a particular form of repetition and can miss other structures.

## What the Báb actually says

The [next paragraph](https://portlandiator.github.io/PI_browser/?id=BB00116&paragraph=7&lang=original) includes **من تلك الآيات آيتين على عدد المقتدر**. The [manuscript on 88r, line 3](https://iiif-cloud.princeton.edu/iiif/2/26%2Fd1%2Faa%2F26d1aa5df9c542b59579704c7bc867a2%2Fintermediate_file/full/full/0/default.jpg) supports those words. A close working gloss is “two of those verses according to the number of al-Muqtadir.” The context concerns reciting verses suited to a wish. The natural reference is to the Báb’s own preceding verses. It gives no explicit direction to count another text.

Compare [a different name in BB00506 ¶47](https://portlandiator.github.io/PI_browser/?id=BB00506&paragraph=47&lang=original) and [the expression with “all things” in BB00005 ¶73](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=73&lang=original). The normalized wording علي عدد has 48 occurrences followed by 26 different words in the Báb’s records. In both authors’ records combined, the sole instance of عدد or بعدد immediately followed in the same paragraph by a word worth 744 or 775 was this one. This narrow check was chosen after the match. It omits other ways of expressing numbers.

## The two counts

In Eastern abjad, the letters of **مقتدر** have the values م 40, ق 100, ت 400, د 4 and ر 200. Their sum is **744**. Adding the definite article **ال** adds 1 + 30, giving **775**. The name itself does not occur in the [Reference Library Arabic prayer](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/583990308/1).

![The opening adds six tokens and the closing lines add 25 to the 744 in the main invocations. The total before the supplication is 775.](healing.svg)

1. Start at [بك يا علي](https://www.bahai.org/r/115631132) and include every invocation through [the last full refrain](https://www.bahai.org/r/936968019). Each ordinary call uses nine tokens and each refrain ten. [Invocation 29](https://www.bahai.org/r/963621349) uses three compound names, adding three tokens. **38 × 19 + 22 = 744**.
2. Include [the six opening words](https://www.bahai.org/r/115631131) and [the short closing calls](https://www.bahai.org/r/927992340) of 6, 5, 5, 5 and 4 words. These add **31**, exactly the value of the article. **6 + 744 + 25 = 775**.
3. Stop immediately before [سبحانك اللهم](https://www.bahai.org/r/927992345), where the supplication begins. Counting the remaining 160 tokens brings the whole prayer to **935**.

These are two boundaries of one nested observation. Once the inner count matches, the only additional fact is the size of the opening and closing combined. We did not predict either number before seeing the prayer. There is no justified discovery p-value.

## How stable is it?

The [1988 printed Arabic edition](https://reference.bahai.org/fa/t/c/NF2/nf2-19.html), the PI transcription and the Reference Library text support both totals under the stated convention. They may descend from the same source. Joining the 78 standalone conjunctions to the next word changes the totals to **666 and 697**. One parallel PDF gives **743 and 774**. A longer printed version gives **763 and 794**. Two handwritten copies examined have **36** and **40** full responses. [Edition comparison](healing-editions.md) · [Manuscript readings](healing-witness.md) · [Machine counts](healing.json)

Daniel Azim Pschaida [reported the 38 nineteen-word verses in 2020](https://wilmetteinstitute.org/wp-content/uploads/2020/07/LongHealingPrayerPresentation.pdf#page=11). His forty-verse division includes the shorter closing material. See also [his published discussion](https://bahai-library.com/pdf/p/pschaida_healing_prayer_metaphysics.pdf#page=7). We have not located a prior account of the comparison with the Báb’s use of المقتدر. Priority remains unestablished.

The evidence supports a remarkable formal resemblance in particular Arabic texts. No unknown sentence has been recovered. An earlier copy supporting the same boundaries, an explicit counting instruction or a second example predicted in advance could substantially change our assessment.

[Five letter predictions and the four prayers of light](lights.md) · [Masked prayers and distance tests](other.md) · [Word choice in Arabic and Persian](../choice/README.md) · [Reproduce the study](reproduce.md)
