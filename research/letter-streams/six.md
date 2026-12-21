# Six prayer headings written into the third prayer

**Update, 21 December 2026.** [Two more independent readings of the same page](https://github.com/empyrien/wordofgod/blob/8b57691a60ba1b95778d1e38ce27ac309f321825/research/paired-petitions/manuscript.md) agree on 19 groups. They differ on at least one initial in groups 4, 5 and 10. The six names below are the leading reading. The certainty expressed in the original image report needs that qualification.

The Báb’s *Ṣaḥīfiy-i-Váviyyih* has six prayers. In the copy at Princeton each has a heading beginning with **يا**, “O”, and a divine name. Inside the third prayer, nineteen pairs of petitions reproduce the names of **all six prayers in order**, including the three still to come.

Here is how to read it. In the [third prayer](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=27&lang=original), the petitioner asks by a series of divine attributes. Each begins with the prefix **بـ**, here “by”. In the first three petitions the words begin **بف**, **بر**, **بد**. Read the letter just after that prefix. The three letters ف ر د spell **فرد**, the name in the first heading. Continue without changing the rule.

| Prayer and heading | Petition numbers | Letters after بـ | Digital forms in reading order |
|---|---|---|---|
| 1 · [فرد](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=4&lang=original) | 1–3 | ف ر د | بفردانيتك · بربانيتك · بديموميتك |
| 2 · [حي](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=16&lang=original) | 4–5 | ح ي | بحماديتك · بياقوتيتك |
| 3 · [قيوم](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=25&lang=original) | 6–9 | ق ي و م | بقدوسيتك · بيمينك · بوصافيتك · بمجاديتك |
| 4 · [حكم](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=32&lang=original) | 10–12 | ح ك م | بحقك · بكافوريتك · بملاكيتك |
| 5 · [عدل](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=49&lang=original) | 13–15 | ع د ل | بعظاميتك · بديانيتك · بلاهوتيتك |
| 6 · [قدوس](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=75&lang=original) | 16–19 | ق د و س | بقيوميتك · بديهوريتك · بوحدانيتك · بسبوحيتك |

The headings supply the word breaks. Each name belongs to the sequence **فرد حي قيوم حكم عدل قدوس**. For example, it is the spelling **ق ي و م** that emerges from positions 6–9, even though the attribute beginning with “by Thy self-subsistence” occurs later, at position 16. The individual attribute is not simply a paraphrase of its heading.

## What the manuscript test got right and wrong

A [computer search](README.md) recovered the sequence in the digital text by taking the second letter of the word after each occurrence of اسالك (“I ask Thee”) and reducing consecutive identical letters to one. That search used many possible readings and an existing Arabic phrase as a reference. Only afterwards did we connect the result with the six headings.

The electronic paragraph has **34** instances of the verb. Fifteen attributes occur twice and four occur once. The single ones are at positions 1, 2, 12 and 13. We [recorded a forecast](https://github.com/empyrien/wordofgod/commit/2db3d60) before looking at the image. We predicted two missing transitions in the digital text. Each should complete one petition and start the next.

| Prediction | Reading of the [Princeton spread](https://iiif-cloud.princeton.edu/iiif/2/af%2Fb6%2F36%2Fafb636c4884f4173a4d6b6ea1fda6127%2Fintermediate_file/full/full/0/default.jpg) |
|---|---|
| A second بفردانيتك with كلها and a full first petition for بربانيتك | Both present in 194v, lines 11–12. We guessed باربها. The next word appears to be باظهرها. |
| A second م attribute with كلها, then بعظاميتك باعظمها | The م word recurs across lines 23–24. The exact medial spelling is less clear. The predicted ع phrase is visible. |
| 38 written instances of اسالك | **Miss.** We count 37 including one written above the line. At the first ع petition the text appears to go straight from اللهم to بعظاميتك. |
| Identical 19-letter sequences from alternating written verbs | **Partial.** The odd positions give 19 correct letters. The even positions give 18, lacking ع. |
| 19 pairs of attribute initials | **All 19** are visible when read as paired petitions. The first and second **subjects** both carry the complete sequence. |

[Full forecast](six-plan.md) · [Letter-by-letter record](six.json) · [Checking code](six.py)

The distinction matters. An automatic reader following only the written verb misses a letter on the second pass. A reader following the two-part petitions can recover it. This is a reading of one witness, checked by a second model given the image region without our predictions or the digital text. Both readings agree on all 38 initials and the absent verb. They differ on some complete spellings, including the tenth attribute. The second reading checks transcription of the same witness. The two halves share the same words and count as one structural example.

## How to check the copy

Use the [Princeton catalogue](https://catalog.princeton.edu/catalog/99131595489406421) and [IIIF manifest](https://figgy.princeton.edu/iiif/lookup/ark:/88435/f7623h70m), canvas **202**, zero-based index 201. On the right read folio 194v from the lighter heading on line 9 through the bottom. On 195r at left read the first four lines. Count from the first full line of body text, ignoring catchwords. At 2500 × 1703 pixels the relevant regions are approximately x=1345–2145, y=588–1553 and x=480–1280, y=183–461. SHA-256 of the linked full JPEG is `3a2250f0cb9e63b4c12c70ac8973c416b7f1c63edbf55a2e85e35aa0e25db72e`.

The lighter headings can be located on [193r](https://iiif-cloud.princeton.edu/iiif/2/d9%2F19%2Fb8%2Fd919b86219124db2937ebe86c1b0afa1%2Fintermediate_file/full/full/0/default.jpg), [194r](https://iiif-cloud.princeton.edu/iiif/2/c0%2F2c%2Fa8%2Fc02ca8c42b6c46b4b9b2f4be48a78c16%2Fintermediate_file/full/full/0/default.jpg), [194v and 195r](https://iiif-cloud.princeton.edu/iiif/2/af%2Fb6%2F36%2Fafb636c4884f4173a4d6b6ea1fda6127%2Fintermediate_file/full/full/0/default.jpg), [196v](https://iiif-cloud.princeton.edu/iiif/2/f1%2F90%2Fa7%2Ff190a79531a846d0bad433aee15fe2a2%2Fintermediate_file/full/full/0/default.jpg) and [198v](https://iiif-cloud.princeton.edu/iiif/2/21%2F36%2F7f%2F21367ff2671b44d8b4d4d13c084b7e67%2Fintermediate_file/full/full/0/default.jpg). Their presence in this copy does not establish who supplied them or when. A heading could have been added by someone who recognized the existing pattern.

## What was already known?

The six names and their use as nineteen letters are well documented. See the Báb’s [commentary on al-Ḥamd, ¶¶71–73](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=71&lang=original), [Stephen Lambden’s translation of the prayer of need](https://hurqalya.ucmerced.edu/node/811/) and [Denis MacEoin on the six names and their ritual use](https://bahai-library.com/pdf/m/maceoin_rituals_babism_bahaism.pdf#page=120). Our [earlier work](../name-fragments/README.md) also discussed them.

What caught our attention here is the correspondence of a whole book’s six headings to the internal order of one prayer. Searches by title and variants in English, Arabic and Persian, and by the six names, have not established priority for that observation. Both headings and prayer could independently draw on a familiar sequence. This example gives us a concrete way to look for an ordered reading without guessing words, inventing a numerical key or translating the text. It does not reveal an unknown sentence.
