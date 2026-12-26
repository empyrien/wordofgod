# Each letter once

**Question.** The Báb counts the letters that open the suras once each and passes over the repeats. If words are kept the same way, only when they bring a letter not yet counted, do the kept words read as connected Arabic or Persian?

Status on 24 December 2026: plan and script written, nothing run. I read only the eight Markdown pages in this folder and saw none of the supplied text files. `format.csv` was not in the folder, so [`study.py`](study.py) takes the layout from the request and stops if a heading or a record does not fit it.

## The rule

1. Start at the first word of a text with no letters counted.
2. Go forward one word at a time. Keep a word if it has at least one letter not yet counted. Then count all its letters.
3. Otherwise pass over it.
4. Stop at the word that completes the 28 letters, or at the end of the text.
5. Read the kept words in the order in which they stand.

There is one starting point, one direction and one reading per text. The letters already counted decide which word comes next, so no outside key, name or number has to be chosen.

**On unrelated material.** *The cat sat on the mat and then slept.* The second “the” and “then” bring nothing new. The rest is kept: *the cat sat on mat and slept*. This also shows the main danger. Ordinary prose can stay readable after words are dropped, so a readable result is not enough.

## What is evidence and what is analogy

| | In the source | Here | Standing |
| --- | --- | --- | --- |
| What is counted | letters, each once | letters, each once | stated by the author |
| What carries them | the groups of letters that open the suras | the words of a text | analogy |
| A repeat | adds nothing | the word is passed over | analogy |
| End | the last opening | the 28th letter, or the end of the text | my choice |
| Result | a sum, 693, the number of المتكبر | words in order | analogy |

The source is BB00005 ¶1530, cited in [instructions.md](../letter-instructions/README.md) and [table.md](../fourteen/table.md). The second also cites ¶1421 for counting without repeats. Neither page says that the words which bring new letters should be read, and `instructions.md` finds no general rule of that kind in either author. The rule is therefore a trial suggested by an example and not an instruction from the Báb. [README.md](README.md) and [letters.md](letters.md) also give no ground for assuming that Bahá’u’lláh took over his letter methods.

**The example worked through.** Going through the openings in the order of the Qur’an, nine groups bring a new letter:

الم · المص · الر · كهيعص · طه · طسم · حم · عسق · ن

Their fourteen letters add up to 693. After the first three the sum is 361. The pages give the total and the number of letters. The list of openings and its order are from general knowledge. The script checks this example first and stops if it fails.

**Why read the words and not the sum.** Once all 28 letters are in, the sum is 5,995 for every text, so it says nothing about any one of them. What can differ is which words brought the letters, and in what order.

## Has it been done?

[map.md](../landscape/map.md) has the counting but not this use of it.

- Series 45 and 46 count letters or groups without repeats and compare the totals.
- Series 246 looks at the order in which letters first appear.
- Series 13, 43, 137 and 280 choose words by distances or letter values. Series 110 to 113 read initials.

The map has one line for each series, so a similar trial inside one of them could have escaped me.

## Texts

- **Reference:** splits 0, 1 and 2, all records. They only show which pairs of words stand side by side somewhere.
- **First look:** split 3. **Held:** split 4. Nothing is adjusted between them.
- One text per family, the longest, with at least 200 words. Texts with the same first twelve words count once.
- The Báb (BB) and Bahá’u’lláh (BH) are tested. ‘Abdu’l-Bahá (AB) is shown for comparison only.
- Letters come from the normalized words. پ چ ژ گ count as ب ج ز ك, ة as ه, ى as ي, and hamza seats as their letter. A lone hamza and all marks are ignored. The script reports how often this agrees with the supplied abjad values.

## Signals

The score is the share of joins found side by side in the reference. Only joins that skip at least one word count, since the others are the source’s own phrases. Each text has equal weight.

| Comparison, 199 runs each | What it asks |
| --- | --- |
| **Borrowed letters.** Every word takes the letters of another word of like frequency and with as many different letters. The path is worked out again. | Do the real letters matter? |
| **Borrowed positions.** The text is read at the positions found in another text of the same panel and language. | Do this text’s own positions matter? |
| **Mixed order.** The same kept words in random order. | Does the order matter? |

The third is easy to beat, because words from the same stretch of prose tend to follow in a natural order. It is necessary and never sufficient.

**Decision.** For each author the largest of the three p-values counts, corrected for two authors (Holm, .05). The first look must lie on the same side. With fewer than 30 measured texts there is no decision, which may well happen for the Báb.

**Could it see anything?** The script also puts real neighbouring words into 10%, 25%, 50% and all of the joins. If 50% is not detected, a null result says little.

**Coverage.** `coverage.csv` gives families, texts, words read and kept, texts that reach all 28 letters, the usual stopping point, joins with and without a gap, and how many words the borrowed letters keep as well. If that last share is high, the first comparison is weak.

## Held words

`held.tsv` has the full reading of every held BB and BH text in its written forms, with paragraph and word positions, the new letters and the type of each join. A text is left out, and listed in `result.json`, if its word count differs between the two files or if fewer than 80% of the words checked have the same letters in both. The last column gives the normalized words, which decide what is kept.

**Please read the four sheets before opening `held.tsv` or `sheet-key.tsv`.** They use up to 20 held texts per author, picked by a hash of the pin and not by score. Each text appears once on each sheet, as one of four kinds:

- the last eight words kept by the rule, where the gaps are usually widest
- the last eight kept with borrowed letters
- the rule’s eight words in random order
- eight consecutive words of the source, ending at the same place

Two people read each sheet, and nobody reads two sheets. For each item they give a literal reading, explain the joins, and note any quotation or unresolved word. An item is **connected** if both readers join at least six of the eight words in the given order and agree on what is said.

- The source prose must be connected in at least three quarters of the texts. Otherwise the reading test is too weak to use.
- The rule must be connected where the borrowed letters are not more often than the reverse (one-sided sign test, .05, for each author).
- For any connected item, read the earlier kept words of that text next. Does the thought hold there too?

## What would count against it

**The rule fails as a way of reading if, in the held texts, its joins are no better attested than those from borrowed letters or borrowed positions, and its items are connected no more often than the borrowed ones.** In that case I would not try other starting points, stopping points or letter lists on the same texts.

If only the score passes, we have a fact about word choice and no message. Even a readable passage would leave intention, origin and authority open.

## Limits

- The score sees pairs of words only. It can miss rare wording and reward stock phrases.
- Kept words always differ in letters from what came before. Borrowed letters do not copy this exactly, so a small difference could come from word forms alone.
- The first kept words are mostly the text’s own opening. The new information lies in the later joins.
- Other spellings or editions can change which word brings a letter, and everything after it.

## Run

```sh
python3 -B study.py RAW OUT
```

Python 3.9, standard library only, offline. It writes `result.json`, `coverage.csv`, `signals.csv`, `held.tsv`, `sheet-1.tsv` to `sheet-4.tsv` and `sheet-key.tsv` to OUT and never replaces an existing file.
