# Three literary devices named by Bahá’u’lláh

An [Arabic tablet addressed to Nabíl](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/886206003/1) contains unusually specific language about the craft of writing. Search for **يا معشر الأدباء**. Bahá’u’lláh tells men of letters that their verses in two special forms, their riddles and their reversible compositions will be of no benefit to them today. He directs them to use their pens with restraint and their tongues for praise, warning against invective. A later reference to tongues as keys to treasures and to wisdom and mysteries belongs to this same discussion.

There is wordplay in the address itself. Compare **البليغ** with **بلغ** and **الفصيح** with **أفصح**. The praise of a poet who perceives and the warning to one who levels a spear of satire use closely related sounds in **شاعر استشعر** and **شاعر أشرع**. These are observations about the rhetoric. The tablet gives no numerical extraction instructions here. Nor does advice to poets settle what literary forms can occur elsewhere.

[Vahíd Ra’fatí, Yádnámiy-i-Miṣbáḥ-i-Munír, p. 296](https://bahai-library.com/bahailib/326.pdf#page=304), under شعر و ادب, prints an extract. Material addressed to other audiences separates the opening lines from the address to writers in the full text. The print appears to have بمنزل where the Reference Library reads لمنزل. The comparison uses [BH00564 ¶¶5–6](https://portlandiator.github.io/PI_browser/?id=BH00564&paragraph=5&lang=original). No claim about the first translation or first discussion of this passage is implied.

## What the technical terms mean

- [Khayfāʾ](https://books.rafed.net/view/1992/page/487) alternates words composed entirely of dotted letters and words composed entirely of undotted ones.
- [Raqṭāʾ](https://books.rafed.net/view/1992/page/497) alternates the two types of letters within words. The example from al-Ḥarīrī in Aḥmad Maṭlūb’s dictionary can be scanned by treating lām-alif as one graphic unit.
- [Al-maqlūb al-mustawī](https://thahabi.org/book/4879/read/420) reads the same in reverse letter order. The short examples [كل في فلك and ربك فكبر](https://www.islamarchive.cc/ketab_content/97090/p-403) pass the software check.

The earlier [dotless prayer](../prayer-witness/dotless.md) exemplifies a different constraint, avoiding dotted letters throughout.

## How long are the runs?

The [plan](plan.md) tests whole words inside paragraphs. Lengths count normalized letters. In parentheses are the counts out of 99 shuffled texts with a maximum at least this large, first shuffling words and then shuffling two-word blocks within each paragraph.

| Kind | BB | BH | Address to writers |
| --- | ---: | ---: | ---: |
| Alternating words | 21 (64, 96) | 21 (51, 86) | 6 |
| Alternating within words | 32 (48, 45) | 39 (1, 0) | 5 |
| Alternating across joins too | 25 (12, 4) | 36 (0, 0) | 5 |
| Reversible | 11 (85, 71) | 9 (99, 99) | None qualifying |

All six BH maxima of 36 are the same ninefold invocation **ای ربّ**. Repetition also accounts for both 39-letter cases, with a further three-letter word. Treating final yā as undotted drops the maxima to 22 and 29 respectively. The smallest adjusted comparison is .08. More importantly the two shuffles break the repeated prayer. They cannot serve as a convincing comparison for a new message.

The 21-letter BH run in [BH02826 ¶4](https://portlandiator.github.io/PI_browser/?id=BH02826&paragraph=4&lang=original) is **لا تخيبني عما ينبغي لسماء**. Both dotted words end in yā. The corresponding BB maximum is part of an enumeration of letters in [BB00047 ¶23](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=23&lang=original). The longest reversal is a repeated noun with a prefix between its two occurrences in [BB00311 ¶7](https://portlandiator.github.io/PI_browser/?id=BB00311&paragraph=7&lang=original).

A useful complication appeared in the BB runs of 32. Two separate records use a related address to the branches. One contains visible ellipses that disappear under normalization. Its measured length cannot establish an uninterrupted sequence in a manuscript. This prompted a [separate experiment on omitted words](../parallel-gaps/README.md).

## Reproduce

[Python scan](scan.py) · [Independent maxima and shuffled controls](shuffle.cpp) · [Examples, counts and all simulated maxima](results.json). The examples give identifier, paragraph, first and last word in that paragraph, and normalized reading. All indices start at one.

```
c++ -O3 -std=c++17 research/dotted-verse/shuffle.cpp -o shuffle
python3 research/dotted-verse/scan.py ../PI_browser/data/collection ./shuffle
```

The checks require the same 6,155,977 words in the [pinned inventory](../partial-inventory/snapshot.json). The two spelling alternatives are descriptive. Modern normalization collapses distinctions in manuscript hands and in how Persian and Arabic yā are written.
