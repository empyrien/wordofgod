# Methods and counts

[Prior decisions](https://github.com/empyrien/wordofgod/blob/943a008d941d3ea41391a4c35b361e80bd580d69/research/maryam/plan.md) · [Source readings](witnesses.md) · [All immediate continuations](words.csv)

## Inputs and checks

From this directory of a full project checkout run Python 3.12 with the same three inputs used for the [suffix test](../masud/counts.md). The scripts require no third-party packages. Use the [pinned archive](../partial-inventory/snapshot.json), [299 named earlier editions](../points-and-direction/school-sources.json) and [quran-json 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json).

```sh
python3 -B verify.py /path/to/PI_browser/data/collection /path/to/docx /path/to/quran.json
```

[verify.py](verify.py) runs the counts into a temporary folder and compares nine output files byte for byte. It also checks the square results independently from the raw glyphs, the 81 cues and the 14 two-word locations against the earlier study. Coordinates are one-based after standard inventory folding. The later concordance counts the digital text as divided into paragraphs in this edition, not manuscript lines.

## The square

[squares.py](squares.py) keeps the three boundaries in separate rows of [squares.csv](squares.csv). Two numbered verses is the main test. A comparison through the first ordinary verse gives the same boundary in 19, but for chapter 42 includes verse 3. The other comparison adds the basmala once, except where already included (1) or absent (9). The latter yields two other squares at 86 and 96 with roots 44 and 64, neither a [recognized first verse of initials](reference.json). Adding the invocation to 19 changes the total to 3,090. The 48² matches at any verse boundary are in [two-verses.csv](two-verses.csv).

For the later test, a separate prefixed letter on the cue does not add to its value, and split initials are treated as one unit. Every place had five subsequent words available in the work. [later-sums.csv](later-sums.csv) preserves each sequence and the signed difference from the target. The closest echo of Maryam in chapter 80 has **كهيعص ذكر رحمة ربك في مطلع**, worth **1,829**. Changing just رحمة to رحمت raises this to 2,224. Even that change leaves a difference of 80.

## The two epithets

[echo.py](echo.py) searches literal Arabic pairs under the spelling variants listed in the plan. It allows a single leading conjunction on the first word of the two epithets or of يوحي إليك. The primary near comparison requires starts no more than ten word positions apart. The three-word comparison uses ذكر رحمة ربك or ذكر رحمت ربك and the same attached conjunction treatment. ‘Abdu’l-Bahá is always separate. Related passages are often formulaic so each hit should not be regarded as an independent trial.

| Collection | Paragraphs | Occurrences of the two epithets | Occurrences of يوحي إليك | Paragraphs with both | Within ten positions | Maryam’s three words and both epithets |
|---|---:|---:|---:|---:|---:|---:|
| Báb | 27,611 | 255 | 17 | 3 | 3 | 1 |
| Bahá’u’lláh | 75,727 | 1,001 | 65 | 3 | 0 | 0 |
| ‘Abdu’l-Bahá | 41,578 | 11 | 0 | 0 | 0 | 0 |

In the [Qur’an comparison](quran-echo.csv) the specified epithets occur together in 47 verses. All 47 are verse endings. Eighteen have the standalone word الله immediately before them. Four verses have يوحي إليك with the specified writing conventions. Only 42:3 has both pairs. The Quranic expression can be embedded in a different phrase. [A comparison of longer spans](witnesses.md#which-words-are-being-echoed) explains why the shared words by themselves are insufficient.

The closer three references in the Báb are [BB00009 ¶576](https://portlandiator.github.io/PI_browser/?id=BB00009&paragraph=576&lang=original), [BB00002 ¶1836](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1836&lang=original) and [BB00002 ¶1908](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1908&lang=original). The three in Bahá’u’lláh have distances 13, 37 and 61, beyond the fixed limit. No paragraph by Bahá’u’lláh has the Maryam wording plus the two epithets under the rule.

[Totals](literary.json) · [Locations](locations.csv) · [Opening paragraphs](chapters.csv)

The Báb’s commentary on the Súrih of Joseph has 111 basmalas in this file. Chapter 1 has no preceding Joseph epigraph, and 19 has the letters on their own line. The code uses the first ordinary paragraph after the epigraph, excluding an initial token unless it is the normal opening الله or الحمد. The unusual علي and محمد at 108 and 109 are treated as headings. Only up to 30 ordinary words within the same paragraph count. The chapters with the epithets are 53, 69, 80 and 87. Five chapters start with كهيعص, namely 41, 45, 69, 80 and 102. Two of five contain both epithets by this definition. Only 80 also has the specific disclosure phrase and the Maryam wording. This last example was already known.

## The proposed number of the next word

The first **written** token after ربك عبده within the same paragraph is scored before any grammatical assessment. Every starting position from the previous comparison was recovered. The table in [next-word.md](next-word.md) gives close readings, including the evidence for the ambiguous name. This small collection tests a universal numerical expectation in one construction. It cannot exclude other uses of abjad.
