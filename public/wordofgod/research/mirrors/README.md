# The sun, its eighteen mirrors and the Hidden Words

In chapter V.3 of the *Persian Bayán*, the Báb sets apart the first month, named Bahá, for Him Whom God shall make manifest. He likens that month to the sun and the other eighteen to mirrors reflecting it. The comparison suggests a direction that counting multiples of nineteen alone cannot give. One member is the source, and each of the others could return something received from it. Applying the image to words in Bahá’u’lláh’s *Hidden Words* is our proposal. [Persian text, INBA 62, p. 153](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=157) · [Browne’s translation, chapter V.3](https://bahai-library.com/browne_abdul-baha_travellers_narrative&chapter=27)

Starting with the first saying in each language, we took complete groups of nineteen. The first saying supplied a vocabulary. In each of the next eighteen we kept the first word of at least four letters also present in the first saying. A saying with no match left a gap. For comparison, four other sayings per group, chosen for their similar vocabulary sizes, took turns as the source. We enumerated every combination of these five choices across groups. The extraction correctly recovered eighteen deliberately planted words in order and preserved a deliberately empty position. [Procedure recorded before scoring](protocol.md)

| Part | Words recovered | Mean under the comparison | Comparisons at least this high | Adjusted p |
|---|---:|---:|---:|---:|
| Arabic | 5 of 54 positions | 8.0 | 106 of 125 | .8480 |
| Persian | 26 of 72 positions | 23.8 | 247 of 625 | .7904 |

The first Persian group shows what a match sounds like. *Bulbul* (nightingale) recurs twice and *jánán* (beloved) three times among its eight recovered words. The first passage already uses both images. Across the Arabic groups, two of the five hits are the same word, *ʿalayka*. The extracted words show literary echoes. We found no connected additional instruction in either sequence. [Every word, gap, and passage position](results.json)

The table measures how many positions return a word. Shuffling the eighteen sayings around their fixed center leaves that count unchanged. Readability is a separate judgment. The comparisons match vocabulary sizes approximately, and theme and literary position can still affect the counts. Fourteen Arabic and six Persian tail passages were outside complete blocks. An exact-word test with attached particles can miss related grammatical forms, synonyms and other kinds of reflection.

To reproduce the test, save the [official Arabic/Persian XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/hidden-words.xhtml) as `hidden-words.xhtml`. From the repository root run `python3 research/mirrors/check.py hidden-words.xhtml`. The program checks the edition hash and writes the results next to the script. [Analysis code](check.py)
