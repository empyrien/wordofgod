# Does a near pair continue in its own direction?

Claude proposed this follow-up from the first BH report. It saw the top three speech candidates and aggregate results but none of the comparison passages. I have seen the previous route statistics, including the ablations and the unsuccessful follow-up requiring four names. This is a test of the mechanism on the same data.

## Primary diagnostic from Claude

In the 6,461 **other** passages, take the recognized forms in the manuscript's word order with no intervening recognized form omitted. Find consecutive names A and B on unique rows, A before B by one to six list positions. Try the immediately preceding name and then the immediately following one, without peeking at the result to choose an order. Discard multirow spellings and any triple with a traditional near pair in either direction, using the union of the two enumerations. Do not cross a piece boundary.

* **Continue.** The third name comes 1–6 places before A if on the left, or 1–6 places after B if on the right.
* **Mirror.** It comes 1–6 places after B if on the left, or 1–6 places before A if on the right.
* All other cases abstain. Give each family only its first eligible occurrence in input order. Give only one vote to an unordered triple of rows. If a family's first occurrence has already been used, the family loses its vote. The reason to merge cyclic rearrangements is that all three names have the same proximity in either orientation. Do not count a successful triple twice for its two possible pairs.
* Abstain below 40 votes. The stated test is the upper tail against one half at .01. Also count the other author's material and speech as descriptive comparisons and sensitivity to family order. Keep no votes merely because their wording looks good.

## A qualification to the coin comparison

If all six orders of three distinct rows are equally likely, a fully ascending triple admits **two** choices of the first pair. Two different cyclic orders admit one mirror each. These can give proportions near one third rather than one half after deduplication. The initial binomial calculation is a reference only. As a check explicitly count one vote per unordered trio in the first eligible family with the three names in any order, with neighboring sorted gaps each 1–6. Tabulate **all six orders** without privileging the observed direction. Neither reference model captures the normal topical ordering of language.

## Earlier sources and local phrases

Look for these short links in the preceding [prayer controls](../five-attributes/README.md). Include each of the two archived public recensions of the *Jawshan al-Kabīr* separately. Consider only the initial word of a **يا** address, both bare and with the article, in its own section, report intact formulas separately. Report what happens in the Báb outside BB00003, BB00016 and BB00352, in BH and in AB. For the highest-impact pair **أعلى → رفيع**, record the words in between in ordinary prose (including unqualified passages). The most suspicious explanation is two different nouns taking appropriate adjectives. Keep each direction and each actual spelling. There is no forecast here of a particular new phrase.
