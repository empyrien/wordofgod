# Can the order of the names supply words from another text?

In [X.4, ¶4091](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4091&lang=original) the Báb explains the ascription of *asaf* to God by reference to His proof or representative, then turns to divine retribution. The roots of the two names at X.4 and X.5 occur together in just that order in [Qurʾān 43.55, words 2–3](https://corpus.quran.com/wordbyword.jsp?chapter=43&verse=55). There is a substantial precedent even for the interpretation. The report attributed to Imam Ṣádiq in [al-Kāfī I, no. 6 on this verse](https://www.islam4u.com/sites/default/files/maktabah/alkafi_1.pdf#page=144) distinguishes human feeling from its attribution to God by way of His chosen ones. This is an existing exegetical connection. Direct borrowing from a particular book remains unproved.

We asked two separate questions. Do consecutive names elsewhere often share a source verse in the right order? If so, can the verse predict **other words** in the longer text?

## The order test

The [plan](roots-plan.md) excluded the entire tenth unit, including both the example above and the pairing of command and prohibition at X.18–19. We used the [short series](../last-gate/README.md) for the names because it has all 361 positions. We took the last three letters of each four-letter name beginning with alif, folding hamza forms to alif. This is deliberately mechanical. It can miss a real root or produce the wrong one. The comparison uses the [Quranic Arabic Corpus, morphology 0.4](https://corpus.quran.com/download/default.jsp), with word positions intact across 6,236 verses. A pair of positions gets at most one point even when it occurs in many verses.

| Match within a verse | Forward | Reverse | Independent shuffle p | Common shuffle p | Reversal p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Two adjacent words | 15 | 11 | .00380 | .00346 | .216 |
| Two words in order at any distance | 48 | 45 | .07274 | .05907 | .378 |
| Three adjacent words | 1 | 0 | .00811 | .00914 | .500 |

Each shuffle preserves membership of every unit. One rearranges positions independently and the other uses the same permutation in every unit. The first line gives about twice the mean count of 7.42 under either control. The two small probabilities come from the same 15 instances. Neither clears the fixed family threshold of .01 divided by six. The more important control keeps each neighbourhood together and reverses its order, enumerating all 262,144 choices for the 18 units. None meets .01 divided by three. Ordinary associations between adjacent names remain a sufficient concern.

The one triple is **witness, bearer of good news, warner** at VIII.4–6, with the same sequence in [33.45](https://corpus.quran.com/wordbyword.jsp?chapter=33&verse=45) and [48.8](https://corpus.quran.com/wordbyword.jsp?chapter=48&verse=8). Its overlapping pairs already contribute two of the 15. The same problem arises with natural companions, such as joining and separating in [21.30](https://corpus.quran.com/wordbyword.jsp?chapter=21&verse=30) or extending and shade in [25.45](https://corpus.quran.com/wordbyword.jsp?chapter=25&verse=45). The prior religious vocabulary is highly structured. The shuffled lists lose those associations.

## Could we predict additional language?

We [fixed ten phrases](contexts.md) from the unique pair sources and the common opening before the triple. We then searched BB00003 by its [recorded headings](../last-gate/key.json), recording each occurrence elsewhere in the same book and in the other original texts. Each tested gate is a stretch between two inventory headings. This is a test against a related corpus already searched for other questions. The tenth unit remains development material.

| First gate | Verse | Phrases at target | Elsewhere in book | Other BB | BH |
| --- | --- | ---: | ---: | ---: | ---: |
| III.15 | 7.155 | 0 | 1 | 5 | 0 |
| V.16 | 64.11 | 0 | 0 | 1 | 0 |
| VI.7 | 9.128 | 0 | 0 | 1 | 0 |
| VII.15 | 59.24 | Unavailable | 18 | 27 | 10 |
| VIII.4–6 | 33.45 and 48.8 | 0 | 0 | 2 | 0 |
| IX.17 | 21.30 | 0 in IX.18 only | 0 | 3 | 5 |
| X.4 | 43.55 | 0 | 0 | 0 | 0 |
| XI.13 | 25.45 | 0 | 0 | 4 | 0 |
| XIII.10 | 44.15 | Unavailable | 0 | 0 | 0 |
| XVI.11 | 2.106 | Unavailable | 0 | 2 | 0 |

There were five complete tests beyond the discovery unit, one partial and three unavailable. No hit. Deleting spaces and allowing prefixes in the search did not change that. The normal spellings in the forecast differ from the vocalized [Qurʾān JSON 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) after stripping marks in three places because a superscript alif disappears. A later spelling check added الغفرين, ارسلنك and فاغرقنهم and the book’s frequent شيىء in the water phrase. It found one more BB occurrence of the last phrase outside the target book. These are sensitivity checks only.

The result rules against this particular way of recovering a verse fragment. It does not measure paraphrase or exhaust the possible reasons for the ordering. No extraction or predicted continuation has been demonstrated.

[Root positions and statistics](roots.json) · [Every phrase match](contexts.json) · [Reproduction](road.md)
