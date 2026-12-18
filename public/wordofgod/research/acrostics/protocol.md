# Protocol: is there readable language in the first or last letters of any text?

Written on 14 December 2026, before any stream of letters was extracted or scored. Seen beforehand: the number of texts, paragraphs and words by each author, that the typed texts have hardly any punctuation, and the results of earlier studies named below.

## Question

An acrostic is the simplest way to put a second text into a first one. Earlier studies looked for names of recipients, for phrases that also occur elsewhere, and for language at thirteen chosen places. None asked of every text whether its first or last letters, read in order, look like Arabic or Persian. This study does. A null result is expected. It is useful only with a measured power, so that it says how long a hidden sentence would have to be to be noticed.

## Material

All originals of the Báb (BB) and Bahá’u’lláh (BH) in the pinned Partial Inventory collection, in one spelling: the 28 letters of the abjad. Marks and hamza are dropped, ة counts as ه, ى and ئ as ي, ؤ as و, and پ چ ژ گ as ب ج ز ك. Paragraphs are those of the typed file.

Words of a single letter are left out of the word streams. They are mostly the word و, which some typists join to the next word, and letters that the author calls openly.

## Streams

| Family | Letters read in order |
| --- | --- |
| A | First letter of each word |
| B | Last letter of each word |
| C | First letter of each paragraph |
| D | Last letter of each paragraph |
| E | First letter of each ten letters, counted through the whole text and again from the start of each paragraph. Also the first of each nineteen, through the whole text. The Báb writes «فخذ من راس كل عشرة حرف الاول» (BB00421 ¶1). |
| F | First letter of the word after each occurrence of one marker word. Every word that occurs at least 12 times in a text serves as a marker once. |
| G | First letter of the word before such a marker |

Each stream is read forward and backward, as it stands (“plain”) and after two decodings used in an [earlier study](../plaintext/README.md) (“keyed”): the abjad order reversed, and the Báb’s word قيوم as a repeating key in its four starting positions.

## Score

Two models give each letter a probability from the letters before it.

- **Text model.** Running text of both authors without spaces, up to four letters of context, Witten–Bell smoothing.
- **Stream model.** Streams of the same kind and direction, two letters of context, same smoothing.

The collection is split in two halves by odd and even catalogue number. Each text is scored with models made from the other half. The score of a stretch is the sum of log(text probability / stream probability). The best stretch of each stream is found by adding letter by letter and starting again, with an empty context, whenever the sum falls to zero.

If a stream behaves as its stream model says, the chance that a stretch starting at a given place ever reaches the score t is at most e^−t. With N starting places the chance that any does is at most N·e^−t. There are 14 groups, seven families plain and keyed. The adjusted p of a group is 14·N·e^−t for its best stretch, with N counted over both authors, both directions, and all keys and streams in the group.

## Test 1: a readable stretch anywhere

**Hit:** a stretch with adjusted p below .05.

**Controls.** The same is done with letters that nobody would use for an acrostic: the second and the last but one letter of words and paragraphs, the sixth of each ten letters, the tenth of each nineteen, and the second letter of the words beside a marker. If a control group has a stretch that passes, the bound does not hold there, and a stretch of the matching family must also score higher than the best control.

**Reading.** Stretches that pass are listed in full. One that repeats itself with a period of eight letters or less, or that runs along the alphabet, or whose words are themselves spelled-out letters, is a known kind of pattern and not a message. Any other goes to two blind readers, mixed with equal numbers of control stretches, who are asked to write out the words. It counts as a message only if both read at least three words in a row and the same ones.

## Test 2: short acrostics in many texts

Most texts have few paragraphs, so a word of four to eight letters could never pass Test 1. If many texts had one, the order of paragraphs would matter. For every text with at least five paragraphs the text model scores the first letters of paragraphs 2 to the last (the first is usually an opening formula). The statistic is the sum over texts of the mean log probability per letter. It is compared with 1,999 random orders of the same paragraphs within each text. Eight tests: two authors, first and last letters, forward and backward, with Holm’s correction. Second letters are scored as a control and are not a test.

A significant result would first be checked against the control, since neighbouring paragraphs that begin with the same word also make the order matter.

## Power

Before the real streams are scored, phrases from other texts of the same half are planted at random places in 400 streams of each of the families A, C, E (tens, whole text) and F, at lengths of 12, 16, 20, 25, 30, 40 and 60 letters, and the share that passes Test 1 is recorded. The same is done with one letter in ten replaced at random. For Test 2, words of the length of the stream are planted in 2, 5, 10 and 20% of texts.

## What will not be concluded

A null result does not exclude a shorter phrase, another unit such as lines of a manuscript or rhymed clauses that the typed text does not mark, another key, or a text that is not in the collection. A hit would be a pattern in a typed text until it is checked in a manuscript.

## Addendum, after Test 1 was scored and before the steps below

Test 1 gives stretches that pass. Most repeat a formula or run along the alphabet. Several control groups have such stretches too, so the bound e^−t fails where a text repeats itself, and the rule about the best control applies. One survivor is of another kind: 18 letters in BH01380, read backward. That text is a Persian poem in couplets, and the stream model for paragraphs learned mostly from Arabic prose. The model is therefore the wrong comparison for it.

1. **Shuffled order.** For every stretch that passes and beats the controls, the units of its own stream are put in 9,999 random orders. The best score of the stream, in both directions and with the same decoding, is compared with the best scores of these orders. This keeps the letters of the text and needs no stream model to be right. It was not planned. The chance is not corrected for the choice of the text, so a value that stays above .05 after multiplying by the number of stretches tried counts against the stretch.
2. **All poems.** The first letters of couplets are the usual place for an acrostic in Persian verse. Every text whose paragraphs look like couplets (at least ten paragraphs, median length 8 to 16 words, at least 60% of them of 8 to 16 words) is tested in the same way, and its whole stream of first letters is printed. Number of texts not known beforehand. Holm's correction over the texts.
3. **Blind reading** as planned, for the survivors that are not repetitions, alphabets or spelled letters. The controls are the best stretches of the control streams that are not repetitions, and the best stretches of random orders of BH01380.

## Second addendum, before the blind reading

The first twelve couplets of BH01380 nearly all begin with ع, “love”. When all couplets are shuffled these letters are scattered over the poem and interrupt any chance reading. A fairer comparison keeps couplets 1 to 12 in place and shuffles couplets 13 to 53. It is reported beside the first.

The blind readers get the ten survivors that are not repetitions or alphabets, ten controls and four pieces of real text of 18 letters from the collection, in random order. Five of the controls are the highest-scoring stretches of 15 to 22 letters from shuffled orders of couplets 13 to 53, so they look as good to the model as the real one can. Five are from the control streams. Alphabets in BH01570 are left out, since the [earlier study of three visitations](../letter-streams/visits.md) explains them.

## Third addendum, while the blind reading was under way

A p-value for BH01380 alone does not count the other texts in which a like string could have turned up. So every text with 10 to 400 paragraphs is now compared with 1,999 random orders of its own paragraphs, for first and for last letters, as it stands and in both directions. The question is how many texts reach p = .001, against one in a thousand by chance, and whether any passes Holm's correction over all of them. Texts that repeat a formula are expected to pass. **Test 2** follows as planned.
