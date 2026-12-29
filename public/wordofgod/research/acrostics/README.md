# Is there readable language in the first or last letters of any text?

An acrostic is the simplest way to hide one text in another. The first letters of lines, words or paragraphs, read in order, spell a second text. Earlier studies of this project looked for [names of recipients](../recipient-names/README.md), for [phrases that occur elsewhere](../letter-streams/README.md) and for language at [thirteen chosen places](../hidden-claims/README.md). None asked of every text whether its first or last letters look like Arabic or Persian. This study does that for all 12,309 texts of the Báb and Bahá’u’lláh in the collection.

**Result: no hidden text was found. A phrase of about 25 letters in the first letters of words, or 16 in the first letters of paragraphs, would very probably have been found.**

- **What the search finds is what the authors show openly.** The stretches that pass are alphabets, formulas repeated many times, and the alphabetical verses of one of Bahá’u’lláh’s visitations. The search found them without being told about them.
- **One string looked like Persian.** In a Persian poem of Bahá’u’lláh’s, BH01380, the first letters of couplets 45 back to 28 give «كهستندصبرالتربكوبن». Against random orders of its own couplets this has p = .0002. But among 3,720 such streams, 4 reach p = .001 where chance gives 3.7. Two blind readers found one or two words in it, as in the controls, and no phrase.
- **No short acrostics in many texts either.** If one text in twenty had a word in the first letters of its paragraphs, the test would have seen it in Bahá’u’lláh’s texts. It did not.

This is a null result with a measured reach. It closes the plain acrostic, the device a reader would try first, and two simple keys. It says nothing about rules that need a key the reader does not have.

## What was searched

The [protocol](protocol.md) was fixed before any stream was taken out. All letters were reduced to the 28 of the abjad. Words of one letter were left out, since they are mostly the word و, which some typists join to the next word.

| Family | Letters read in order |
| --- | --- |
| A | First letter of each word |
| B | Last letter of each word |
| C | First letter of each paragraph (in poems, each couplet) |
| D | Last letter of each paragraph |
| E | First letter of each ten letters, as the Báb puts it in BB00421 ¶1, through the text and from each paragraph. Also the first of each nineteen. |
| F | First letter of the word after a word that occurs at least 12 times in the text |
| G | First letter of the word before such a word |

Each stream was read forward and backward, as it stands, and after two decodings from an [earlier study](../plaintext/README.md): the abjad order reversed, and the Báb’s word قيوم as a repeating key.

**The score.** A letter model of the running text of both authors scores each letter of a stream against a model of streams of the same kind. The best stretch of each stream is kept. If a stream is no more than its kind, the chance that any stretch reaches the score t is at most N·e^−t, with N the number of starting places. The collection was split in two halves, and each text was scored with models from the other half. [`streams.py`](streams.py) has the streams and models, [`run.py`](run.py) the scan.

**Controls.** The same was done with letters nobody would use for an acrostic: the second and the last but one letter of words and paragraphs, the sixth of each ten letters, and the second letter of the words beside a marker.

## How long a hidden phrase would have to be

Before the real streams were scored, pieces of other texts were planted in 400 streams of each kind ([`power.json`](power.json)).

| Planted letters | 12 | 16 | 20 | 25 | 30 | 40 | 60 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First letters of words | 16% | 47% | 71% | 88% | 95% | 99% | 100% |
| First letters of paragraphs | 70% | 94% | 98% | 99% | 100% | 100% | 100% |
| First of each ten letters | 2% | 20% | 40% | 65% | 83% | 92% | 98% |
| Word after a marker | 22% | 61% | 80% | 92% | 97% | 98% | 100% |

With one letter in ten wrong, as from a copyist’s slips, the shares are about half as high. A phrase of 25 letters is four to six words.

## Test 1: a readable stretch anywhere

[`result.json`](result.json) has the counts and [`stretches.csv`](stretches.csv) every stretch that scored 14 or more.

Every group but one had a stretch that passed. So did most control groups, with readings such as «قبلقبلقبل…». **The bound does not hold where a text repeats a formula,** because the stream model knows nothing of that text. The protocol therefore also asked a stretch to score higher than the best control stretch of its group. 21 stretches did. All but one are a known kind.

| Kind | Example | Where |
| --- | --- | --- |
| Formula repeated | «انكانكانك…», 128 letters, last letters of words | BB00005 ¶1313 |
| Formula repeated, with a changing letter | «اسكلابكلايكلاحكلا…» after the key | BB00038 ¶77 |
| Repeated every nineteen letters | «ماللهاعلم…» | BB00266 |
| The alphabetical verses of a visitation | last letters of paragraphs after the key | BH01570, explained in an [earlier study](../letter-streams/visits.md) |
| Four to eight letters at the end of a long book | «اججعلهج», «قوحقهبا», «غواز» | BB00001, BB00003, BB00005 |
| Persian letters in a poem | «كهستندصبرالتربكوبن» | BH01380, couplets 45 to 28 |

The alphabets that the Báb builds into his prayers, with a letter after each word such as «ذات» or «ينسب», were found in families F and G without being looked for. They score below the best control there, and an earlier study has [described them](../nineteen/lights.md).

### The poem BH01380

The text is a *mathnaví* of 53 couplets on love and on Bahá’u’lláh’s sufferings. The catalogue gives it to him and lists one manuscript ([original](https://portlandiator.github.io/PI_browser/?id=BH01380&paragraph=1&lang=original)). The first twelve couplets nearly all begin with ع, for «عشق», love.

Read backward from couplet 45, the first letters give ك ه س ت ن د ص ب ر ا ل ت ر ب ك و ب ن. The model sees «كه هستند صبر», “who are … patience”. The stream model was made mostly from Arabic prose, so it is the wrong comparison for Persian verse. Further checks were added for that reason ([addenda in the protocol](protocol.md)).

| Check | Result |
| --- | --- |
| Against 9,999 random orders of all couplets | p = .0008 |
| Couplets 1 to 12 kept, 13 to 53 in random order | p = .0002 |
| Among all 32 texts in couplets, Holm’s correction | adjusted p = .026 |
| Among all 3,720 paragraph streams of texts with 10 to 400 paragraphs | 4 reach p = .001 where chance gives 3.7. BH01380 has p = .0015 there, adjusted 1 |
| Two blind readers | One word, and two words |

The last two rows decide. The first three give the string its own chance without counting the thousands of other texts where a like string could have turned up. When they are counted, there are as many low p-values as chance gives ([`paragraphs.csv`](paragraphs.csv)). The readers got the string among 23 others, without being told where any came from ([instructions](reader-instructions.md), [sheet](reader-sheet.csv), [key](sheet-key.csv)).

| What the readers saw | Strings | Both readers judged “connected” or better |
| --- | ---: | ---: |
| Pieces of real text, 18 letters | 4 | 3 |
| BH01380 | 1 | 0. One reader found «هستند», the other «كه هستند» |
| The best stretches from random orders of the same couplets | 5 | 0 |
| Other survivors and control stretches | 14 | 0 |

So the planned rule, three words in a row read alike by both readers, is not met. The string is a chance arrangement in an unusual stream.

## Test 2: short acrostics in many texts

Most texts have too few paragraphs for Test 1. If many had a word in the first or last letters of paragraphs 2 onward, the order of paragraphs would fit the letter model better than random orders do ([`paragraphs.json`](paragraphs.json)).

| Author | Texts | First letters, forward | backward | Last letters, forward | backward |
| --- | ---: | ---: | ---: | ---: | ---: |
| The Báb | 546 | p = 1 | 1 | 1 | 1 |
| Bahá’u’lláh | 5,454 | 1 | 1 | 1 | 1 |

The real order fits *worse* than random orders, by 0.03 to 0.17 nats a letter. Neighbouring paragraphs often begin with the same word, such as «قل» or «يا», and give runs of one letter. The control letters show the same. Planted words were found in 10 of 10 trials when 5% of Bahá’u’lláh’s texts had one, and in none when 2% had. For the Báb, with fewer texts, it was 6 of 10 at 10% and 10 of 10 at 20%.

## What this means for the search

- **The plain acrostic is closed for this collection.** No text spells a phrase of the lengths above in the first or last letters of its words or paragraphs, or in the Báb’s first of each ten letters.
- **The two simple keys find nothing new either.** Under the reversed alphabet and قيوم, what passes is the same formulas, shifted.
- **The method can be used again.** A proposed reading rule can be added as a stream and given the same bound, controls and power before anyone reads its output.

## Limits

- **Typed paragraphs only.** Lines of a manuscript page, rhymed clauses and verses are not marked in the typed texts. A poem written in one paragraph was not read by its couplets. **Done since:** the [verses of the commentary on Joseph](../verse-acrostics/README.md) and the [lines of eleven manuscript volumes](../line-acrostics/README.md), with no hidden text found. [Short names](../name-acrostics/README.md) in lines and paragraphs were looked for too, and none was found.
- **The bound is not exact.** It fails where a text repeats itself. The controls and the shuffles of single texts cover this, but a hidden text in a repetitive passage could be missed.
- **Letter models.** The text model knows the language of these two authors. A hidden text in another style, such as a list of names or numbers, would score lower.
- **The collection** lacks much of the Báb, and the typists did not all spell alike.
- **Model readers.** The two readers and the investigator are the same model, Claude Opus 5.5. No person has read the strings.
- **Steps added after the first result** are marked in the protocol. They made it harder for the poem to pass, and it did not.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md). Each command takes one to two minutes on 16 processes.

```sh
python3 run.py COLLECTION --power
python3 run.py COLLECTION --score
python3 recheck.py COLLECTION
python3 readers.py COLLECTION
python3 paragraphs.py COLLECTION
```

[`frozen.sha256`](frozen.sha256) has the hashes from before each step. One file was changed after its hash was taken. `recheck.py` stopped on a poem that has no positive score at all, and the line `top = (0,)` became `top = 0.0, 1, ""`. Nothing else changed. The protocol has one hash for each of its four versions, so only the last one matches the file now. [`recheck.json`](recheck.json) has the shuffles of single texts and of all poems, [`late-shuffle.json`](late-shuffle.json) the fairer shuffle of BH01380, and [`reader-1.csv`](reader-1.csv) and [`reader-2.csv`](reader-2.csv) the readers’ answers.
