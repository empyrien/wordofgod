# Can an original question locate a cited paragraph of the Aqdas?

A fixed Arabic-script character-matching method ranked the official note-linked paragraph first for 20 of 65 eligible holdout questions. The experiment tested whether each original question alone could retrieve a passage the editors of the authorized English edition had explicitly linked to that question. The retriever used the question and the 190 original Arabic paragraphs. Some questions embed Arabic formulas or citations in Persian wording. The retriever processes all this wording as Arabic-script text, and the quotation sensitivity removes only marked spans. The English notes supplied evaluation labels. [Original Questions and Answers](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/8) · [Authorized English edition](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas)

## Holdout results

| Measure | Result |
| --- | ---: |
| Eligible questions in 31–103 | 65 of 73 |
| Mean reciprocal rank of highest-ranked linked paragraph | 0.4374 |
| Mean reciprocal rank under local relabeling | 0.1076 |
| Central 95% of relabeled mean reciprocal ranks | 0.0397–0.2025 |
| One-sided permutation p-value | 0.00005 |
| Median rank | 4 |
| Ranked 1st | 20 of 65 |
| Ranked in the top 5 | 40 of 65 |
| Ranked in the top 10 | 49 of 65 |

No result from 19,999 relabelings equaled or exceeded the observed mean reciprocal rank. This met the prespecified threshold of 0.05/3. Each draw permutes labels within each block of ten paragraphs and preserves the overlap of links across questions. The inference depends on treating labels within those blocks as interchangeable under the null. Nearby paragraphs can cover different topics, so this test leaves topic similarity as one possible source of retrieval signal.

Removing marked quotations dropped mean reciprocal rank from 0.4374 to 0.3681 across all 65 questions. On the seven questions with a marked quotation removed, it dropped from 0.7162 to 0.0731. With marked quotations removed, 16 of 65 linked results ranked first and 35 of 65 ranked in the top five. Unmarked shared wording can still contribute to the remaining performance. The notes also provide only the editors’ selected links, so an unlinked result may still be relevant.

## Worked example

Question 31 quotes the clause concerning three divorces. The retriever places paragraph 68 first, which agrees with note 101. The matching phrase is **بعد طلقات ثلاث**. The lowest-ranked linked result comes from question 43, which asks about betrothal before maturity. The retriever ranks its note-linked paragraph 63 in 132nd place. [Original question 31](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/8#797848183) · [Note 101](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/14#233242957) · [Note 88](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/14#536663269)

Question 32 is the first holdout question without a marked quotation whose linked paragraph ranks first. It asks about exalting the two Houses and the sites associated with the throne. It shares **بيتين** (two Houses) and **مقامات** (sites) with paragraph 133, while its **مستقرّ عرش** echoes the passage’s **استقرّ عرش**. The runner-up, paragraph 117, shares **ارتفاع** (raising or exalting) but uses it for raising the Word. Note 154 links question 32 to paragraph 133. [Original question 32](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/8#797848186) · [Paragraph 133](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/6#878752010) · [Paragraph 117](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/6#226780678) · [Note 154](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/15#652418129)

## Reproduce

Use Python 3.10 or later from this directory. The script uses the standard library and the repository’s existing original-language question parser at `../abjad-weights/questions.py`. The official XHTML downloads can also be supplied from local files.

```sh
curl -fL 'https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/kitab-i-aqdas.xhtml' -o aqdas-original.xhtml
curl -fL 'https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/kitab-i-aqdas.xhtml' -o aqdas-english.xhtml
python3 retrieve.py aqdas-original.xhtml aqdas-english.xhtml
```

[The frozen protocol](protocol.md) defines eligibility, normalization, ranks and the null. [The result file](results.json) records source and code SHA-256 hashes, each eligible query, all linked notes, every rank with and without quotation removal, and the eight questions missing a qualifying note link. Rank arrays follow paragraph order 1–190. The protocol’s phrase “geographic position” refers to position in the sequence of paragraphs.
