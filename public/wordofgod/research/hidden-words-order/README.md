# Can repeated words restore the order of two Hidden Words?

In the published Arabic and Persian *Hidden Words*, repeated written words recovered the order of the middle two sayings in **23 of 31 decided cases**. There were **8 losses and 6 ties** across 37 quartets. Matching differently spelled words by their abjad sums produced **8 wins, 8 losses and 21 ties**. The word result crossed its prespecified threshold. It was sensitive to where the groups of four began. [Original edition](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/) · [Frozen protocol](protocol.md) · [All scores and omissions](results.json)

## What the reader can reconstruct

Keep sayings 9 and 12 of the Arabic part in place. Present 10 and 11 in unknown order. The word **حصنی** (“My stronghold”) connects 9 to 10. The word **خلقتک** (“I created thee”) connects 11 to 12. Swapping 10 and 11 loses both links. These matches come from the bodies after removing the salutations. The computer used no glosses. The first link is more than a shared subject. In 9, divine love is called a stronghold. In 10, the person addressed is called a stronghold. George Townshend discussed this local group of sayings in his 1954 introduction. [Arabic 9](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/2#801311140) · [Arabic 10](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/2#406441936) · [Arabic 11](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/2#186678244) · [Arabic 12](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/2#272950320) · [Townshend’s introduction](https://bahai-library.com/townshend_introduction_hidden_words)

| Prediction and sample | Correct | Reversed | Tied | One-sided p |
| --- | ---: | ---: | ---: | ---: |
| Repeated words, Arabic | 10 | 3 | 4 | .0461 |
| Repeated words, Persian | 13 | 5 | 2 | .0481 |
| **Repeated words, pooled primary test** | **23** | **8** | **6** | **.00534** |
| Different words of equal abjad, Arabic | 2 | 2 | 13 | .6875 |
| Different words of equal abjad, Persian | 6 | 6 | 8 | .6128 |
| **Different words of equal abjad, pooled primary test** | **8** | **8** | **21** | **.5982** |

The original-language edition has 71 Arabic and 82 Persian sayings. Starting with saying 1 in each part gave 17 and 20 complete groups. The last three Arabic sayings and the last two Persian sayings were set aside. For each group the computer compared the two ways to place its middle pair. The lexical rule gave greater weight to words occurring in fewer sayings. The numerical rule used identical values and written lengths, excluding identical words and anagrams. Six of 37 lexical comparisons gave no ordering preference, as did 21 of 37 numerical comparisons. The lexical rule therefore supplied a correct choice for 23 of all 37 groups, or 74% of the 31 it could decide. [Scoring code](score.py)

Under the comparison model, each middle pair can be flipped independently while its endpoints and pool of nearby vocabulary remain fixed. For 23 or more successes in 31 decisions the exact upper-tail probability is .005337. The threshold was .00833 for each pooled rule, reserving a third of the .05 budget for this branch and splitting it between two rules. The language-specific figures describe contributions to the pooled result. Both languages were previously available to the project. The new element was the prediction about the ordering of these previously available texts.

## How much does the partition matter?

The preselected groups began at saying 1. After scoring, we tested the other three starts descriptively and kept the original rule. With groups beginning at 2, 3 and 4, the pooled word scores were respectively **13 wins to 12 losses**, **16 to 11**, and **14 to 11**. The Arabic direction stayed positive at all four starts. The Persian direction reversed in two of the three shifts. Removing the ten most widely distributed eligible words in each language at the original start left **16 wins, 9 losses and 12 ties**. Pairing sayings by length alone gave **11 wins, 8 losses and 18 ties**. These overlapping views give little basis for assigning a special significance to groups of four or for reconstructing the order of the entire book. [Follow-up specification](sensitivity.md) · [All sensitivity results](sensitivity.json)

## What was previously known?

Townshend had already drawn attention to consecutive thematic groups. A 1949 letter written on behalf of Shoghi Effendi describes the sayings as having “no sequence.” Moojan Momen reports that Zayn-al-Muqarrabín arranged the sayings under Bahá’u’lláh’s instructions and describes differences among Persian editions. Our question concerns local word echoes in this edition. It cannot settle the sequence of revelation, the existence of an ordered argument, or what belonged in the middle of an otherwise unknown text. We found no earlier report of this precise numerical comparison in the sources checked. It extracts no additional sentence. [Townshend, 1954](https://bahai-library.com/townshend_introduction_hidden_words) · [Letter on behalf of Shoghi Effendi, §1633](https://bahai-library.com/hornby_lights_guidance_2&chapter=4) · [Momen on the manuscript and editions](https://www.iranicaonline.org/articles/kalemat-e-maknuna/)

## Reproduce

From the repository root, with Python 3.10 or later, download the official original-language XHTML. The shared parser verifies its SHA-256 digest before reading the two parts. Both commands read only that file. An independent implementation reproduced all 37 lexical and numerical score comparisons to a tolerance of 1e-12.

```sh
curl -fsSL https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/hidden-words.xhtml -o hidden-words.xhtml
python3 research/hidden-words-order/score.py hidden-words.xhtml > order-results.json
python3 research/hidden-words-order/sensitivity.py hidden-words.xhtml > order-sensitivity.json
diff -u research/hidden-words-order/results.json order-results.json
diff -u research/hidden-words-order/sensitivity.json order-sensitivity.json
```
