# Protocol: do the lines of a poem or the paragraphs of a tablet spell a name?

Written on 14 December 2026, before any line or paragraph letter was compared with the list of names below.

## Question

In Persian and Arabic verse the usual acrostic is a short one: the first letters of the lines spell a person’s name. The earlier studies could not see this. The [acrostic study](../acrostics/README.md) looked for stretches that read like language and would usually miss anything under about 16 letters. The [recipient study](../recipient-names/README.md) looked only for a text’s own recipient, only forward, and said that a single tablet with a name in it would not be noticed. Here every name of a fixed list is looked for in every text with at least four lines or paragraphs.

A null result is expected.

**Seen beforehand.** The acrostic study’s report, with the string from couplets 45 to 28 of BH01380, the remark that the first twelve couplets of that poem nearly all begin with ع, and the alphabetical verses of one visitation. The layout of 24 texts was looked at with every letter replaced by x. No other stream of initials has been looked at in this session.

## Material

Every original text of the pinned Partial Inventory collection with at least four units. A unit is a paragraph of the typed file that has at least one letter. Texts with the same stream of first letters and the same first ten words of the second unit count once, under the lowest ID.

**Line texts.** Texts whose units are short like lines of verse: median length 5 to 18 words and at least 70% of units of 5 to 20 words; or at least half of the units typed in two halves. Some of these are rhymed prose and not poems. **Half-lines** are the parts of a unit separated by a line break or by five or more spaces.

**Spelling.** The 28 letters of the abjad, as in [`streams.py`](../acrostics/streams.py).

## Names

[`names.py`](names.py): the spellings in the recipient study’s [`names.json`](../recipient-names/names.json), and a fixed list of names and titles of the Báb, Bahá’u’lláh and their circle, including درويش and درويش محمد, the name Bahá’u’lláh used in Kurdistan. Only names of four letters or more count. Shorter ones fall together by chance too often.

**Control names.** Each name with its letters in another fixed random order (seed 20261214) that is not itself a name of the list. They have the same letters and so the same chance.

## Streams and places

| Test | Texts | Letters | Where the name may stand |
| --- | --- | --- | --- |
| 1 | Line texts | First letter of each unit | Anywhere, without gaps, downward or upward |
| 2 | Line texts with half-lines | First letters of all half-lines in order; of the first halves; of the second halves | The same |
| 3 | All texts | First letter of each unit | Downward from unit 1, 2 or 3, or upward from the last unit or the last but one |
| 4 | All texts | Last letter of each unit | The same |
| 5 | Texts with a recipient in the recipient study’s table | First and last letters of units | The recipient’s own name (three letters or more), in the places of tests 3 and 4 |

Units 2 and 3 are allowed as a start because many texts open with a heading and an invocation.

## Score

For a name of L letters in a stream of n units, E is the number of times it is expected in the allowed places when the units stand in random order, worked out exactly from the letters of that stream. A hit scores −ln E, and nothing if E is 1 or more. The statistic of tests 1 to 4 is the sum over all texts and names. It is compared with 9,999 random orders of the units of every text.

In test 5 the statistic is the same sum over each text’s own recipient. It is compared with 9,999 deals of the recipients among texts of the same author, language, length group and sex, as in the recipient study.

**Holm’s correction** over the five tests. **Hit:** adjusted p of .05 or less, and the control names not below .05 unadjusted in the same test (tests 1 to 4).

## Single texts

A single text can stand out where the total does not. For each text and test, the p-value of its best hit is bounded by the sum, over all names of the list, of the smaller of E and the E of that hit. Holm’s correction over all texts and all of tests 1 to 4. A text passes at .05.

## Reading

Every text that passes, and every hit of six letters or more whether it passes or not, is printed with its units and looked at. A stream that repeats a formula is not a hidden name. A hit in test 1 to 5 that survives is checked for the order of lines in a second source or a photograph if there is one, and is called a lead until then.

## Power, measured before the real streams are scored

1. **Totals.** In shuffled streams, names drawn at random from the list are planted in k texts in an allowed place, 200 times for each k. The smallest k that gives p ≤ .01 in 80% of trials is reported.
2. **Single texts.** For names of 4 to 10 letters, the share of planted names that make their text pass.

## What will not be concluded

Nothing is said about names not on the list, names of three letters or fewer, gaps, sentence or clause initials, or initials of words. Paragraph divisions may be an editor’s. The order of couplets differs between copies of a poem, and an editor’s order could destroy an acrostic. A hit would show a name set in the initials and not a message.

## Addendum: single texts, changed before any real stream was scored

The first power run ([`power-first.json`](power-first.json)) used shuffled streams only. It showed that one correction over all 15,186 streams leaves little chance for a single poem, although a poem is the likeliest place. The threshold of .05 for single texts is therefore divided: .025 for the streams of tests 1 and 2, with Holm’s correction over those, and .025 for tests 3 and 4, with Holm’s correction over those. This is written as a doubled number of streams against .05. Nothing else changes.
