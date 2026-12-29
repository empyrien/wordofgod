# Do the lines of a poem or the paragraphs of a tablet spell a name?

In Persian and Arabic verse the usual acrostic is short: the first letters of the lines spell a person’s name. Earlier studies here could not see that. The [acrostic study](../acrostics/README.md) looked for stretches that read like language, and would usually miss a name. The [recipient study](../recipient-names/README.md) looked only for a text’s own recipient and only forward. This study looks for 281 names, downward and upward, in all 7,546 texts of the Báb and Bahá’u’lláh that have at least four lines or paragraphs.

**Result: no name was found.**

- **Verse.** In 73 texts typed in short lines one name of four letters turns up, where chance gives about as much (p = .36). Three poems with a name in them would very probably have shown.
- **All texts.** The first letters of paragraphs (p = .30) and the last letters (p = .49) hold no more names than the same paragraphs in random order.
- **The recipient’s own name.** It stands there in two of 4,330 texts, adjusted p = .11. Both are short names, امين and علي.
- **No single text stands out.** Every adjusted p is 1.
- **The poems do carry a name, in the open.** Eight of 18 poems by Bahá’u’lláh have his pen name درويش, Darvísh, in the last couplet or the one before. This was noticed afterwards. It is the ordinary way for a Persian poet to sign.

## The tests

The [protocol](protocol.md) and the [list of names](names.py) were fixed before any letter was compared with a name. The list has the names of recipients in the catalogue, and names and titles of the Báb, Bahá’u’lláh and their circle. Names of three letters fall together by chance too often and count only in test 5.

| Test | Streams | Hits | Score | By chance | p | Adjusted p | The same names with letters scrambled, p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. First letters of lines, 73 line texts, any place | 73 | 1 | 4.1 | 3.1 | .36 | .90 | 1 |
| 2. First letters of half-lines, seven texts typed that way | 21 | 3 | 13.7 | 5.7 | .10 | .39 | 1 |
| 3. First letters of paragraphs, at the beginning or end | 7,546 | 19 | 88.0 | 78.8 | .30 | .90 | .99 |
| 4. Last letters of paragraphs, the same | 7,546 | 36 | 162.9 | 163.2 | .49 | .90 | .98 |
| 5. The recipient’s own name in these places | 4,330 texts | 2 | 14.6 | 3.5 | .02 | .11 | |

A hit counts more the less likely it is. Chance is 9,999 random orders of each text’s own lines or paragraphs, and in test 5 as many deals of the recipients among similar texts. No hit is longer than five letters. The two of five letters are قاييم in BH01234, with an unusual spelling, and ايران, “Iran”, in the last letters of BH01675. The second is the least likely of all. One such hit or a less likely one is expected in any given text with a chance of 1 in 6,000, and 7,546 texts were read in two ways. [`hits.csv`](hits.csv) has every hit.

## What would have been found

Names were planted in shuffled texts.

| Planted | Found |
| --- | --- |
| A name in each of 3 line texts, total of test 1 | 93 times in 100 |
| In 3 of the half-line streams, test 2 | 97 in 100 |
| In each of 8 texts by first letters of paragraphs, test 3 | 86 in 100 |
| In each of 15 texts by last letters, test 4 | 97 in 100 |
| One line text only, name of 4, 6 or 8 letters | 11, 59 or 93 in 100 |
| One prose text only, first letters, name of 6, 8 or 10 letters | 3, 37 or 71 in 100 |

So a habit of hiding names would have shown. A single short name such as محمد in one text would not. It could not be told from chance by this method or by any reader.

## Reading the initials

[`line-texts.csv`](line-texts.csv) prints the first letters of all 73 line texts, so that anyone can look for names that are not on the list. I read those of the poems after the tests, knowing what they were, and saw none. Many line texts are not poems. In the Báb’s, most lines begin with و or with the same word.

## The name in the last couplet

Persian poets usually name themselves near the end of a poem. Bahá’u’lláh used the name Darvísh Muḥammad in Kurdistan. Of the 18 texts I took to be poems, eight name a Darvísh in the last couplet or the one before it, and no poem does so anywhere else ([`pen-name.json`](pen-name.json)): BH01838, BH02406, BH02479, BH02846, BH02867, BH03242, BH03843 and BH05338. For example, [BH01838](https://portlandiator.github.io/PI_browser/?id=BH01838&paragraph=40&lang=original) ends, in my translation: “Enough, O Darvísh, say no more than this: the secret of God is better hidden.”

This is an open signature, known to readers of his poems. The choice of the 18 poems is mine, and the count was made after the endings had been seen. It may help with authorship: a Persian poem ascribed to him without this name is no less his, since ten here lack it.

## Limits

- **Only the names on the list.** Only names of four letters or more count, without gaps. Initials of words, sentences and clauses were not read.
- **Poems typed in fewer than four paragraphs are missing,** among them BH10988, BH11851 and BH04287, whose couplets are not marked.
- **The order of couplets can differ between copies.** The typed order was used, and no manuscript was consulted. In prose the paragraphs may be an editor’s.
- **Two steps ran out of order.** The check that the scan finds planted names crashed on a file-name clash, and the second power run was skipped with it. The scoring ran before both were repeated. The check then found 281 of 281 names in each test. The scoring code and the rules were not changed after the scoring. The way single texts are corrected was changed before it, as the protocol’s addendum says.
- **The scrambled names** do worse than chance (p = .98 to 1). Random orders are therefore not a perfect model of real texts. This does not help the names, whose totals are ordinary.
- The investigator is a language model, Claude Opus 5.5. No person has checked the list of names or the translation.

## What to check next

1. A photograph of a poem in Bahá’u’lláh’s own hand would settle the order of its couplets. [INBA 30](https://afnanlibrary.org/d/inba_v030/?page=84), where several of these poems stand together, gives a second source for the typed order.
2. The plain acrostic has now been tried on words, paragraphs, verses, manuscript lines and names. It should not be tried again on this collection without a statement by an author that points to it.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 selfcheck.py COLLECTION
python3 run.py COLLECTION power
python3 run.py COLLECTION score
python3 after.py COLLECTION
python3 pen_name.py COLLECTION
```

[`result.json`](result.json) has the totals, [`power.json`](power.json) the planted names and [`power-first.json`](power-first.json) the power before the correction was divided. [`frozen.sha256`](frozen.sha256) has the hashes: the first three lines from before the first power run, the next four from after the addendum, and the last three from after the result.
