# Protocol: do the letters of a name give the four elements in order?

Written on 13 December 2026, before any of the screened passages was read. Only the seven development paragraphs below and counts of the others had been seen.

## Where the rule comes from

In the Book of Names, [BB00003 ¶¶228–229](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=228&lang=original), the Báb tells a maker of elixirs not to leave “the measures of the names”. He works two cases.

- For واحد: fire six, air one, water eight, earth four. These are the values of و, ا, ح, د in order.
- For رحيم: the earth part is the number of Mím, after the water element has been taken as the number of Yá’. These are the fourth and the third letter.

**The rule.** In a name of four written letters, the first letter is fire, the second air, the third water and the fourth earth. The amount of each is the value of its letter.

This differs from the older table in which a letter has the same element in every word. In that table (ا fire, ب air, ج water, د earth, and so on through the abjad order) و is air, ا is fire, ح is earth and د is earth. Only د agrees with the Báb’s case.

BB00003 ¶¶226–232 are the development sample. They are shown to the readers with the rest, to see whether the readers find the two cases, and are not scored.

## Sample

[`screen.py`](screen.py) takes every paragraph by either author that names all four elements, or three within 150 letters, or two beside a letter, or has the word “element” and a letter. It gives 155 paragraphs in 90 texts, 86 by the Báb and 69 by Bahá’u’lláh ([`screen.csv`](screen.csv)).

Two model readers read each half. They are not told the rule, the expected order, the authors or the source, and passages carry code numbers in shuffled order. They list every place where an element is tied to a letter, a word or an amount ([instructions](reader-instructions.md)). An assignment counts if both readers give it. I then check each counted case in the typed text.

## Tests

One passage is one text with one word. A repetition in the same text is dropped.

1. **Order.** Passages that give elements to at least two letters of one four-letter word. If the written word has four letters it is used as it is, otherwise without the article. A hit is a passage where every assigned letter has the element the rule gives. Chance is the share of all ways to give those elements to those letters that would fit, and the passages are combined exactly.
2. **Position or table.** In the same passages, the number of letters that agree with the rule against the number that agree with the older table. One-sided sign test over passages.
3. **Amounts in Bahá’u’lláh.** Passages by him that give an amount for at least three elements. A hit is a four-letter divine name whose letter values are those amounts in the rule’s order. Chance is the share of the orders of the amounts that fit a name from the list of words that follow “the name” in the Báb’s texts, used in the [number riddles](../number-riddles/README.md).

Holm correction over the three. The rule counts as confirmed for the Báb only if test 1 has an adjusted p below .05 with at least three passages in at least two texts. It counts as shared by Bahá’u’lláh only if his own passages alone reach p below .05 in test 1, or if test 3 passes. A test with no eligible passage is recorded as one that could not be made.

## Known beforehand

- Fire, air, water, earth is the usual order of the elements from the highest to the lowest. A writer who lists the letters of a word beside the elements will often use it. Success in test 1 would show a habit and not a secret.
- The project has already discussed [BB00421 ¶1](../groups-of-ten/README.md), where elements go with divine names, and BH00020, which lists the four elements. I have seen those summaries and not their full text.
- Everything else found by reading, such as elements tied to whole words, is described and has no p-value.

## Addendum, 13 December 2026, after the readings were scored

No passage met the frozen conditions for test 1, because where the letters of a word are shared out the word itself is named in another paragraph. Tests 1 and 2 could not be made. What was then read is described as noticed afterwards.

One new prediction was written down before any photograph of the page was looked for. The gate of BB00003 on the name الرحيم (II.14) has four sections. The first takes “the number of Rá’ from the element fire” (¶206). The fourth takes “the number of Mím” for earth, after “the number of Yá’” for water (¶228). The second (¶215) is typed «من عنصر الهواء عدد الماء», “from the element air the number of water”. **By the rule it should read «عدد الحاء», “the number of Ḥá’”.** If a manuscript has الماء or another letter, the prediction has failed. The third section (¶¶216–220) should mention Yá’ with water. It has no such line in the typed text.
