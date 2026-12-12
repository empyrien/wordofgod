# Four prayers of light and five predicted letters

The Báb’s prayers for the Red, Green, Yellow and White Lights each have a passage in which the attributes of God follow the Eastern abjad alphabet. A reader can recover that alphabet without using a single numerical value. The same method led us to a fifth prayer in which we predicted **five explicit letter names** in places where the attributes broke the pattern.

[The five predictions before the check](https://github.com/empyrien/wordofgod/commit/10212c4) · [The Friday prayers that followed](friday.md) · [All measurements](reproduce.md)

## A letter just before “all”

Look for the endings **كله** and **كلها**. Take the second letter of the preceding word at the first 28 such endings. For example, **بجمالك** supplies **ج**, the initial of the attribute after the prefixed ب. In the first position we expect alif, then báʾ, jím, dál and so on through ghayn. Every row stays in the order of the original. The rule works across paragraph breaks.

| Prayer | Correct letters | Deviations in the transcription |
| --- | ---: | --- |
| [Red, BB00227 ¶¶3–30](https://portlandiator.github.io/PI_browser/?id=BB00227&paragraph=3&lang=original) | 27/28 | At 17, بتفردك gives ت in place of ف |
| [Green, BB00181 ¶¶2–29](https://portlandiator.github.io/PI_browser/?id=BB00181&paragraph=2&lang=original) | 27/28 | At 20, رحمتك has no prefixed ب, so the rule reads ح in place of ر |
| [Yellow, BB00212 ¶¶2–29](https://portlandiator.github.io/PI_browser/?id=BB00212&paragraph=2&lang=original) | 27/28 | At 6, اسئلك gives س in place of و |
| [White, BB00254 ¶¶2–29](https://portlandiator.github.io/PI_browser/?id=BB00254&paragraph=2&lang=original) | 28/28 | None |

The total is **109 of 112**. Taking the majority at every place gives all 28 letters. The prayers often use the same word. In positions 1, 3, 11 and 16 at least three different written forms give the expected letter. At 16 these include بعلوك, بعظمتك and بعزتك. [All 112 source words](anchor.json)

This is a description of a known alphabet found in related prayers. Because the four texts helped us choose the method, a probability based on 112 independent random letters would be misleading. We have not established who first described the alphabetical arrangement.

## What transferred and what failed?

1. The [repeated-row search](README.md) found the Red prayer. Of 28 petitions, 27 have 19 tokens and the seventeenth has 20. The first character of word five gives 27 of the alphabet’s 28 letters. The second character of the next-to-last word also gives 27. The first misses position 7 and the second misses 17. Together they supply every expected letter. One needs the reference order to choose between them when they differ.
2. We [fixed these positions](https://github.com/empyrien/wordofgod/commit/4479cd5) and looked for two matching sequences **without specifying the alphabet**. We required 17 agreements over 19 successive paragraphs and at least ten distinct agreeing characters. Among 7,467 windows elsewhere in the Báb’s records, ten overlapping matches all came from Green. There the two positions miss 13 and 20 respectively. None of 8,173 Bahá’u’lláh windows or 36 external windows passed. A broader search of the first and last five words returned 76 overlapping comparisons in the [summary of the Book of Names](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=47&lang=original), four forms of agreement in each of 19 blocks. Their final words often share a root. [All comparisons meeting the rule](double.json)
3. We [predicted](https://github.com/empyrien/wordofgod/commit/6af977f) that Yellow and White would start their alphabetical passages with اللهم اني اسئلك. **Both predictions failed.** They begin with سبحانك اللهم يا الهي. Reading the endings afterward gave the results in the table. [Original scores](colors.json)
4. We [specified the ending rule and a wider search](https://github.com/empyrien/wordofgod/commit/cb8fd93). In other works of the Báb, none of the 221 eligible windows using the two endings came close. No Bahá’u’lláh record contained enough such endings for this comparison. Using each recurring single word as a possible marker instead yielded 702,598 comparisons in other Báb texts and 412,733 in Bahá’u’lláh’s. No window reached the required 26 of 28. Neither of the two nineteen-letter formulas reached 17 of 19. The strongest alphabet match was **23** in BB00681. Across both authors the next best was 10. [Search distributions](anchor.json)

## The five places where the attribute led us astray

In the Báb’s [Prayer of Affirmation](https://portlandiator.github.io/PI_browser/?id=BB00681&paragraph=2&lang=original), read the second character before each **التي**, meaning the second character of the word immediately preceding it. The inventory opening also shows that the phrase **كل ذات الف** names alif. If the underlying sequence really is the alphabet, we should know the letter named later in each petition even when the attribute gives a different one.

After seeing the 23-letter result, the words around التي and the catalogue opening, we [recorded these five answers](affirmation-plan.md) before consulting the remaining explicit names for this comparison. The records had been used for other searches. This was a targeted check on another part of each row in a known work.

| Row | Attribute | Extracted | Prediction | Word found after ذات |
| ---: | --- | --- | --- | --- |
| [9](https://portlandiator.github.io/PI_browser/?id=BB00681&paragraph=10&lang=original) | بظاهريتك | ظ | ط | طاء |
| [12](https://portlandiator.github.io/PI_browser/?id=BB00681&paragraph=13&lang=original) | بسلطانيتك | س | ل | لام |
| [16](https://portlandiator.github.io/PI_browser/?id=BB00681&paragraph=17&lang=original) | بقدميتك | ق | ع | عين |
| [18](https://portlandiator.github.io/PI_browser/?id=BB00681&paragraph=19&lang=original) | بعبدانيتك | ع | ص | صاد |
| [26](https://portlandiator.github.io/PI_browser/?id=BB00681&paragraph=27&lang=original) | بعنانيتك | ع | ض | ضاد |

**All five matched.** All 28 explicit names follow the alphabet. The test verifies the order of the named letters. It does not prove that any attribute is erroneous. The five answers follow from a single ordered list, so multiplying five probabilities of 1/28 would greatly overstate the evidence.

## Does the title determine the direction?

The [same prediction record](affirmation-plan.md) specified abjad order for six other affirmation prayers and its reverse for eight negation prayers. **None of the fourteen** reached 26/28 in the predicted direction under the exact extraction rule. A missing or differently spelled name can shift the remainder of a series. [BB00664](https://portlandiator.github.io/PI_browser/?id=BB00664&paragraph=3&lang=original), a negation prayer, gives the full forward abjad alphabet. [BB00127](https://portlandiator.github.io/PI_browser/?id=BB00127&paragraph=2&lang=original) instead follows a different Arabic letter order beginning ا ب ت ث. [All readings](affirmation.json)

Using the first التي **or** الذي before the named letter gave a better local description. Across the 15 prayers, taking up to the first 28 marked paragraphs in each, the attribute agreed with the explicit letter in **323 of 351** cases, including six without a usable initial in the denominator. Thirteen prayers supplied marked paragraphs. Two had none. We selected that rule after inspection, then [tested it in the other works](friday.md). The result gives a way to study which words a letter constrains and how the order can change within a petition.
