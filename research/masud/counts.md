# Checks and reproduction

The [test plan](https://github.com/empyrien/wordofgod/blob/3e3cff34d10a318cff3d4fb06834b9bd57944a3b/research/masud/plan.md) was recorded **after** identifying 19:2 and the failure of the reverse direction. There were also earlier searches in the same large archives. The new tests ask about generality under a fixed rule.

## Qur’an

The [opening inventory](openings.csv) has 29 numbered chapters, 14 distinct strings. Of those there are three strings of one letter, four of two, three of three, two of four and two of five. Chapters 19 and 42 are the only pair of length five. The choice of a second five-letter group is therefore automatic. The value of that group need not have matched the word pair.

[The scan](openings.py) excludes the three single-letter openings as sources. Words after an opening in its own numbered verse take priority. If the opening fills a verse, use the following verse, with the two numbered components at 42 treated as one opening. The basic window never crosses a verse boundary.

| Window | Candidate pairs | Have the two endings | Have a different same-length opening’s total | Both |
|---|---:|---:|---:|---:|
| First ordinary verse | 137 | 1 | 1 | 1 |
| Same, excluding chapters 19 and 42 | 124 | 0 | 0 | 0 |
| First 19 ordinary words, within verses | 416 | 3 | 2 | 1 |
| Same, excluding chapters 19 and 42 | 383 | 2 | 1 | 0 |

[All comparisons](tests.csv) · [Summary](counts.csv) · [Move the two fixed rules to every first ordinary verse](first-verses.csv)

Allowing pairs across the verse breaks in the longer window adds 52 eligible positions and no same-length match. Extending the window **and** accepting other lengths **and** folding forms of alif yields [2:4](https://quran.com/2/4), بما أنزل. The ends are alif and lām. بم and أنز give 42 + 58 = 100, the value of ق, a one-letter opening. Neither part of that cut is a pair of possessive endings. This fails the preselected rule.

The [whole-book count](verse-counts.json) includes 43,713 distinct pairs at 71,190 places. Of the distinct pairs, 70 have the two endings ك then ه and 37 have the required remaining total 278. [All cases meeting a suffix or sum check](verse-control.csv) include the auxiliary reversed orders and the 195 comparison. A second [implementation](spellings.py) with a separate letter table checks the decisive result from the raw text. Its [nine orthographic comparisons](spellings.csv) include cases that break the result. When the miniature wāw is promoted to a full letter, the last letter changes and the mechanical result is 283. When every marked shadda adds a letter, the two-word result is 280. Neither yields a hit.

### The near miss in 42:3

Among the 29 chapters with initials, the two first ordinary verses with pairs ending **ك then ه** are 19:2 and 42:3. Moving the first rule unchanged to all 114 chapters finds three more, 63:1, 64:1 and 66:1. At 42:3 it is **قبلك الله**. Even ignoring that 42 begins ح م instead of ك ه, the result after removing the two endings is 132 + 61 = **193**, two short of 195. The kāf is a pronoun but the hā is an integral part of the name Alláh.

We looked for a textual reason to reconsider. [British Library Or 2165, f. 117r](https://bl.digirati.io/images/ark:/81055/vdc_100166064026.0x0000e9/350,4350,4100,1050/1700,/0/default.jpg) and the [diplomatic transcription of BnF Arabe 335, f. 8r, line 11](https://corpuscoranicum.org/en/manuscripts/37/page/8r?sura=41&verse=43) support the pair. [Al-Qurṭubí](https://quran.ksu.edu.sa/tafseer/qortobi/sura42-aya3.html) discusses a different reading of the earlier verb. It does not supply two missing units here. We retain the miss.

## Other writings

The [later comparison](later.py) counts a complete opening as a word or several consecutive words in one paragraph, allowing one attached ب or و. A separate preceding conjunction is not counted as a second occurrence. A cue may be followed by a paragraph break. The pair itself must remain in one paragraph. Each eligible word must have at least two letters. A location table preserves surface spellings and both search windows. Counts use the same broad inventory normalization for Arabic and Persian, with the miniature signs removed. We keep word spaces in the later texts, including independent conjunctions. The Qur’an reader uses the project’s existing text of its verses.

| Collection | كهيعص | حم عسق | Candidate pairs within 5 words | Candidate pairs within 19 words | Any double match |
|---|---:|---:|---:|---:|---:|
| Shaykh Aḥmad | 3 | 2 | 20 | 90 | 0 |
| Siyyid Káẓim | 47 | 14 | 232 | 1,060 | 0 |
| The Báb | 10 | 5 | 48 | 206 | 0 |
| Bahá’u’lláh | 0 | 0 | 0 | 0 | No test |
| ‘Abdu’l-Bahá | 0 | 0 | 0 | 0 | No test |

[All 81 locations](cues.csv) · [Counts by author and opening](transfer.csv) · [All text, no cue required](background.csv) · [Every background hit, including controls](all-pairs.csv)

| Broad comparison, no cue | Eligible pairs | ك then ه with 278 | Exact ربك عبده | ه then ك with 278 |
|---|---:|---:|---:|---:|
| Shaykh Aḥmad | 1,923,133 | 1 | 0 | 1 |
| Siyyid Káẓim | 2,321,835 | 1 | 0 | 3 |
| The Báb | 1,341,555 | 2 | 1 | 0 |
| Bahá’u’lláh | 3,419,181 | 14 | 13 | 4 |
| ‘Abdu’l-Bahá | 1,593,360 | 0 | 0 | 1 |

The numerical sums use the table in [the code](openings.py). In the table above respectively 2, 0, 252, 58 and 278 otherwise eligible pairs had at least one unrecognized character in a part that needed scoring. These were omitted and counted in the output, without giving any unrecognized character a guessed value. The 13 copies of the same wording carry the same arithmetic by necessity. They cannot establish that the arithmetic caused the wording.

### Does removing wāw help?

The [form test](waw-counts.csv) allows a bare form, initial و, initial ال or both, with a maximum of 19 word positions including both ends. **مفقد, the second predicted short form, is absent in all five collections** under this definition. Short forms موجد and مقصد occur 134 and 215 times respectively in Bahá’u’lláh. No two different predicted short forms occur within this span there. The [unshortened words](related.csv) do form seven triples in all orders combined. Two are in the Báb and five in Bahá’u’lláh. The original sequence occurs in the source, in [BB00514 ¶¶2–3](https://portlandiator.github.io/PI_browser/?id=BB00514&paragraph=2&lang=original), and in [BH01145 ¶¶6–7](https://portlandiator.github.io/PI_browser/?id=BH01145&paragraph=6&lang=original). In the last two it stretches across a paragraph break. In [BH00205 ¶27](https://portlandiator.github.io/PI_browser/?id=BH00205&paragraph=27&lang=original) the long forms occur in the opposite order. This is also the work with هناك كبّره four paragraphs earlier. We had no prior criterion connecting those locations. The prose can be read normally in each case.

## Reproduce

Use a complete repository checkout, Python 3.12 without third-party packages, [the inventory archives at their recorded commit](../partial-inventory/snapshot.json), [the 299 DOCX files](../points-and-direction/school-sources.json) by their last URL components, and [quran-json 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json). See the [previous methods](../the-four-birds/reproduction.md) for checksums, book boundaries and edition limits. The scripts also rely on the checked-in representative lists.

```sh
python3 -B verify.py /path/to/PI_browser/data/collection /path/to/docx /path/to/quran.json
```

[Verification](verify.py) repeats the counts in a temporary directory, compares all 13 data files byte for byte, and re-reads the cue and matching-pair coordinates by constructing the openings from their final token. This checks the numbers and the ordering. It cannot decide whether the author intended any relationship.
