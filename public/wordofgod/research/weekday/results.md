# Checks and reproduction

The questions began with a calendar and ended with the voices in several prayers and tablets. The principal observations are [the Báb’s sixteen pairings](README.md), [two placements of a seven-day cycle](days.md), [a manuscript problem in the letter sermon](letters-results.md) and [Bahá’u’lláh’s changes of speaker](voices.md). No test recovered a new passage beyond ordinary formulas in independent texts. The source controls identified one reason an apparent confirmation can be illusory. A new inventory ID can start the same composition again and end at a printed page break.

## What was fixed when

The identifiers refer to local Git history. The notes preserve the forecasts as originally made, including a counting error. An answer concealed in one comparison may have been visible in an earlier study.

| Commit and protocol | Known at that point | Result |
| --- | --- | --- |
| 4ad346e [days](protocol.md), [letters](letters.md), 3ecf9c6 scoring code | Short cycle, sermon, long headings, catalogue opening | Neither profile passes. The letter and day lists disagree. |
| 3cc0e13 [domains](domains.md) | Partial co-occurrences in PI paragraphs | No full domain week or effective stage mapping |
| 1c84a68 [petitions](twenty-four.md) | First list in two texts and the longer record’s second list | Eight of twelve predicted nouns in place. Two more in the target. Combined overlap threshold passes. |
| 7fe1f85 [pairs](pairs.md) | Both PI versions read, including a damaged heading | Complete inventory in the print. Differing order in Princeton 13. No count of 64. |
| ea337f3 [rotations](rotations.md) | Short Sabbath contexts | 5/6 new actions in V.2. One letter of affirmation unclear. |
| f5f007e [name](name.md) | Three initials, not the remaining four in this comparison | Four matched, with the name already explained in the text |
| 55b4403 [bridges](bridge.md) | Pair locations in both authors, including the complete fourth pair in one | Familiar saying recovered in one. A different final word in the other. |
| 1cdbb63 [stations](stations.md) | First two explanations and the start of the third | Right label, wrong words |
| 894d8e8 [profession](first.md) | The first three-form match, count of a second and known saying locations | Right membership, wrong order and no profession after the second. Neither complete quotation has the profession nearby. |
| 15dca7b [broader declarations](useroles.md) | Three illustrative BH pairs, including part of the Sūriy-i-Dhibḥ opening | Only one four-way set. No exact order. Closest additional BB and BH pairs have different verbs. |
| 66bd3f7 [testimony](chiasm.md) | First two pairs in BH00367 | Correct noun. Wrong verb, suffix pattern and ending. |
| 3490dc7 [response](echo.md) | Complete second paragraph | Call returned in first person, different prepositions and order |
| edd5f17 [transfer](second.md) | One other occurrence of the three-word construction plus its position and lack of exact response | No opening run, two isolated matches, no exchange of speakers |

## Reproduce the searches

Use Python 3.9 or later, the public [PI Browser collection](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) and the full repository. The [reader](../attestations/quotations.py) checks the [pinned archive hashes](../partial-inventory/snapshot.json) and omits withheld IDs and records without a listed source. This covers 651 records with original text attributed to the Báb and 11,661 to Bahá’u’lláh, including Persian and mixed texts. The search vocabulary is Arabic. The code does not detect Persian paraphrases. Record counts do not measure the number of distinct works.

```sh
for study in matching domains pairs stations useroles chiasm reply
do
  python3 "research/weekday/$study.py" ../PI_browser/data/collection || exit 1
done
```

By default each command compares the complete serialized result with its saved file. Pass --write to regenerate. The [source list](witnesses.csv) gives page or canvas, public URL and SHA-256 of the source file. The Berlin file retains its download alias in the first column. Its data are PNG. Image numbers are one-based. The survey combines machine searches with direct reading of photographs. A script cannot certify the handwriting.

| Program and output | Interpretation and limitations |
| --- | --- |
| [matching.py](matching.py) and [matching.json](matching.json) | Saturday through Friday, probes in rows, target blocks in columns. All 5,040 permutations include the observed one. Tail counts include ties. The two Bonferroni-adjusted results are both 1. In the opening matrix −1 means absent. The initial basmala is removed for this check. The action fragments can occur in other words. |
| [domains.py](domains.py) and [domains.json](domains.json) | Zero-based domain and stage indices. A leading conjunction, preposition, article or suffix may be present. Paragraph units, first-occurrence order, distances and adjacency retained. For each of 5,040 mappings, count distinct qualifying records and best paragraph score for each direction. The readings for the seven weekday rotations are hand-entered from the cited passages. A missing day scores zero. |
| [pairs.py](pairs.py) and [pairs.json](pairs.json) | Zero-based pair starts, then pair name and one-based marker number, zero for no marker. Count distinct pair types. An attached pair is permitted as one complete token. Further attached words are excluded. Ordered second-noun searches ignore spaces and allow unrelated material between words. The five series are the long first group, the frozen prediction, the actual long second group, then the two short groups. Only the respective source IDs matched. |
| [stations.py](stations.py) and [stations.json](stations.json) | Spaceless matching uses literal letter sequences, so an attached preposition qualifies and a longer word can trigger a hit. Only records with mixed hits, multiple forms in a window, station or saying candidates, or the two prompts are listed individually. The distribution counts records by their best result. |
| [useroles.py](useroles.py) and [useroles.json](useroles.json) | Start at a word boundary, allow common prefixes and optional repetition of the person with or without الله, then require a whole terminal word. The single-person introduction is also allowed. “two” keeps only first and third persons. “all” also admits the second. Windows count successive qualifying starts, not independent texts. The profession field contains the exact incipit, loose verb starts and the continuation check at quotation ends. |
| [chiasm.py](chiasm.py) and [chiasm.json](chiasm.json) | The two successive witness verb forms give 657 BB and 499 BH candidate pairs. Matched stems repeated twice in both halves occur in 17 and 4 respectively. These are permissive string counts. For instance the final ه in الله can trigger a false possessive. Only BH00367 shows both suffixes exchanged. |
| [reply.py](reply.py) and [reply.json](reply.json) | Three distinct prepositions on one repeated stem and one suffix in each run. Require a common stem across the runs and different suffixes. Four BB and eleven BH runs. BH00367 has overlapping windows on one reply. BH00434 repeats the same order. The comparison of “above my head” with “above his head” finds one close pair. |

For the overlap measure, remove the two central groups from each text, use the short item as the first argument of Python’s SequenceMatcher with autojunk disabled and sum only returned matching blocks at least 30 letters long. This gives one exact, reproducible alignment, not a claim to optimal alignment. Normalization folds alif and Persian kāf and yá, removes marks and punctuation, and in this overlap comparison also folds hamza-related letters and tāʾ marbūṭa as in [clean](../attestations/quotations.py). The score of the forecast nouns retains differences in written letters after ordinary normalization.

Independent AI readings were limited to the assigned images. Two covered the sermon, one each the calligraphic sheet and Princeton 3, and one the opening in Berlin. Agreement on a photograph does not make a second witness. Priority searches included the inventory and its references, H-Bahai’s description, Lambden’s studies, the published saying, Arabic and Persian fragments, and English searches on sixteen pairs, the addressee and both tablet titles. These are incomplete, especially for manuscript catalogues. No finding here meets the [project threshold](../continuation/README.md).
