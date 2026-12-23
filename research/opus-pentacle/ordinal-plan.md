# What is “second” counting?

The inventory and the photographed copies at [Princeton, right side, lines 1–2](https://iiif-cloud.princeton.edu/iiif/2/c9%2Fcf%2Faa%2Fc9cfaac094004b94a5062bfdd0229eeb%2Fintermediate_file/full/full/0/default.jpg) and [INBA 3, p. 50, lines 12–13](https://www.datocms-assets.com/74307/1659043985-inba_v003.pdf#page=54) put من between الميم and الثاني. The literal sequence was expected and the stronger prediction of adjacency failed. A [reader's Persian notes, p. 35](https://oceanoflights.org/file/bab-tafasir1-02-1-fa-notes.pdf#page=35) identify the second letter of Muḥammad, ḥāʾ. These are explicitly personal study notes. Bahá’u’lláh's [separate passage](center-plan.md) distinguishes the two mīms. Neither interpretation will be assumed in the comparison.

## Competing readings to check

With the spelling محمد, the **second letter** is ح and the **second occurrence of م** is letter three. The words could instead point to some other station or referent. A decisive control would have an explicitly named, fully written sequence, the same syntax and a letter where counting by position and by occurrence are incompatible. Require a legible witness before attaching weight to any such reading. Do not infer an occurrence merely because that would produce a match to another author.

## Scope fixed before the new ordinal queries

1. Search both authors separately, retaining the same 12,312 original-script texts, normalization, 28 written letter names and boundaries as [center.py](center.py). Include all Arabic ordinals 1–10 with definite article, with the common masculine, feminine and short forms. Do not infer ordinals from phrases like اولئك. For each hit keep the paragraph and word offset, spelling, immediately preceding word, and any following letter or name cue. Review four sets separately.
   - A written letter name immediately before من + ordinal. Preserve homographs and variants, including suffixes. Split off cases where من + حرف or حروف or حروفات follows the ordinal.
   - An ordinal immediately preceded by a written letter name without من, with the same split.
   - Any من + ordinal + من + حرف or حروف or حروفات, irrespective of the first word.
   - All occurrences of ordinal + من + حرف or حروف or حروفات where اسم or an inflection is among the next three words.
2. Inspect all forms of مركز immediately followed by a named letter, and any named letter followed by مركز at distance one or two, as a separate context check using the saved [pairs](center-pairs.csv). Do not pool them with the ordinal searches. For BB00002 also give all occurrence-versus-position contrasts by looking for محمد near these forms irrespective of the word مركز.
3. The natural negative result is **indeterminate**. Ordinary “letter the second of the letters of X” can show how position is specified. It cannot on its own settle a different construction. A spelling or punctuation change that permits an alternate reading belongs in the notes. Do not count it as an observed confirmation. Treat the manuscript appearances as textual evidence for a reading, not independent observations of literary design. No post hoc significance tests.
4. Request separate transcriptions of both photographs, under anonymous names and without giving a reader the candidate phrase or the grammatical question. Use original-resolution windows preserving line ends. Include comparison lines as feasible. Report doubtful words, refusals and corrections explicitly. This check is also a test of how far machine reading of these particular witnesses can be trusted. It does not replace a reader trained in these texts.

The author of this plan has seen the earlier [mīm concordance](mim-plan.md) including a selection of earlier and later contexts, other repository projects involving the two books, and the passages already named above. This is an exploratory disambiguation, with new comparisons fixed in advance of a targeted census.
