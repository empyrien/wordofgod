# Can an Arabic address point to a second reading in Persian?

Two forms of address recur in both parts of Bahá’u’lláh’s *Hidden Words*. We used those addresses and the Arabic passage numbers to select words from the Persian part. The rule returned **25 words**. Their order scored below the average of shuffled versions containing exactly the same words and copied phrases (one-sided **p = 0.8415**). We found no sustained reading that conveys an additional instruction.

## What connects the two parts?

The official edition contains 71 Arabic and 82 Persian numbered passages by Bahá’u’lláh. The two parts contain different sayings. We compared their opening addresses directly in the original languages. We accepted the singular Arabic *yā ibn* and Persian *ey pesar* (“O son of”) followed by the same written noun after removal of the Arabic definite article. This accepts common Arabic vocabulary used in Persian. It excludes a synonymous address written with a different noun. Neither shared vocabulary nor similarity of meaning establishes a cipher. [Arabic part](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/2) · [Persian part](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/3)

| Shared noun | Arabic passages | Persian passages | Persian body words available | Successful pointers |
|---|---:|---|---:|---:|
| روح (*rūḥ*, spirit) | 11 | 2, 15, 38 | 104 | 11 |
| انسان (*insān*, human being) | 29 | 61 | 42 | 14 |

For each noun, we placed the bodies of the matching Persian passages in edition order. The number of each matching Arabic passage selected one word from that noun’s list. For example, Arabic 1 and 2 selected the first two body words of Persian 2. Arabic 3 and 4 selected the third and fourth body words of Persian 61. Arabic 46 requested word 46 from a 42-word list, so it contributed no word. We recorded all 15 such misses. Only Persian 2 and 61 ultimately supplied words. The edition attests the salutations and their numbering. We have no manuscript authority for grouping passages this way or using Arabic numbers as Persian word positions. [Persian 2](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/3#505643717) · [Persian 61](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/3#388871114)

## The complete output

> هر طیری ژرف دریای هر گل مقبل که که فانی شده بماء باقی اقبال و از از گلهای فانی قانع شدهاند ما هم به یقنعون

These are the normalized written forms in output order. Two of the new joins repeat a word, *keh keh* and *az az*. The final four words occur consecutively in the Arabic-language ending of Persian 61. Counting that closing phrase as something the method had deciphered would give it credit for copying. The [coordinate list](coordinates.csv) identifies the Persian passage and body-word position for every word. Its run numbers mark the phrases copied intact.

## Does the ordering resemble ordinary prose?

The output contains 17 runs of consecutive source words. We scored **only the 16 joins between runs** with word-pair frequencies from 200 paragraphs of Bahá’u’lláh’s *Kitáb-i-Íqán*. The training text contains 24,825 adjacent word pairs and includes Arabic quotations in its Persian prose. Of the 16 new joins, only *va az* (و از, “and from”) occurs as a word pair in that sample. Unseen pairs also receive a score through smoothing. The method and the upper-tail test were fixed after examining the source headings and before extracting the candidate. [Protocol](protocol.md) · [Íqán edition](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-iqan)

| Comparison | Result |
|---|---:|
| Candidate, average word-pair score at new joins | −2.3202 bits |
| Mean over 9,999 shuffles of complete runs | −1.8191 bits |
| Middle 95% of shuffled scores | −2.8188 to −0.7721 bits |
| Shuffles scoring at least as highly as the candidate | 8,414 of 9,999 |
| Upper-tail permutation p, with plus-one correction | 0.8415 |
| Held-out Íqán prose passages recognized at p < 0.05 | 16 of 20 |

The controls used the first 25 words of each eligible held-out passage, split into the same run lengths. Four ordinary passages also missed the threshold. The 16/20 measures sensitivity on this particular author, work and sample. Rare vocabulary, literary constructions, embedded Arabic or an instruction unlike this prose could all defeat the test. The permutation result concerns the **order of this extraction**. It does not test the historical origin of the addresses or estimate the probability that the wider writings contain a second message.

## Reproduce

Run `python3 shared_addresses.py` in this directory with Python 3.8 or newer. The program downloads the official XHTML editions, verifies their SHA-256 hashes, and regenerates [all word coordinates](coordinates.csv) and [the scores, controls and complete candidate](results.json). For a local copy of each edition, use `python3 shared_addresses.py --hidden-words /path/to/hidden-words.xhtml --iqan /path/to/kitab-i-iqan.xhtml`. The source files and hashes are also recorded in [the script](shared_addresses.py).
