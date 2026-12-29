# Where two voices part

Plan written before any corpus output. Program: `study.py`. I could read only the files in this directory. I have not seen the corpus or run the program.

## Best insight

**The useful clue is a shared word followed by different speech.** In [dialogue.md](../two-addresses/README.md) two Tablets give the same reply, and a different place speaks next. In [older.md](../before-the-quotation/README.md) the interest lies in the words beside a shared quotation. Neither example needs a count. Both suggest one operation: find the word both voices say, then read what the other voice says after it.

This yields an alternating text. The Báb's speech calls a word, and Bahá'u'lláh's text repeats it and adds its own next word. Each pair is real prose and the calls keep the order of a real sentence, so **any** speech of the Báb may produce half-grammatical strings. The decisive comparison is therefore another real speech of the Báb read into the same text. Beating a shuffle would prove little.

## Is there a source for the rule?

**No source I could check tells a reader to do this.** The operation is my inference from two examples.

- Both dialogues in dialogue.md are by Bahá'u'lláh. The one Báb record with the same reply has it in a prayer, with neither the question nor the continuation. The local evidence does not support using a dialogue of the Báb as an explicit key.
- older.md is a warning. Words near a quotation often overlap with its source, but none of ten comparisons passed the stricter isolated-word test.
- [map.md](../landscape/map.md) summarizes earlier tests. I have not opened the studies behind it.

| Hypothesis | Decision |
|---|---|
| Lengths of turns give distances | Not used. Counting has been tried repeatedly (series 43, 275, 276, 278–281). |
| Changes of person choose words | Not used. Series 188 and 197 found address a weak or irregular guide. |
| An answer's words give positions in a question | Not used. Questions are short and leave no continuation to test. |
| A shared speech opening gives the place, and the Báb's next words give the calls | **Leading hypothesis.** It fixes the start, destination, order and unit. |

Series 225 is the nearest earlier test I found. It read the words after a refrain, and its two plausible openings failed to continue.

## The rule

1. **Turn.** A turn starts at a listed form of "say" (`SPEECH` in the program), with or without و or ف. This includes قل, which tells someone else to speak, so many turns may be commands and not conversations. Counts are reported by form.
2. **Corresponding turn.** For each turn in the Báb, find the turn in Bahá'u'lláh in the same language with the same form of "say" and the longest identical opening. At least three spoken words must match, and exactly one turn may have the longest match. "Related" means only this.
3. **Start.** Begin at the last word the two speeches share.
4. **Call and reply.** Take the Báb's words in order. Find each word's next occurrence within 100 words in Bahá'u'lláh. Keep that word and the one after it.
5. **Passing over.** If the word is absent, go to the Báb's next word. If Bahá'u'lláh's following word is the same as the Báb's, try the next occurrence, so no pair repeats the Báb's phrase. A pair may not cross a paragraph break.
6. **Moving on.** Skip at least one word after each pair. No more than two adjacent source words can stay together.
7. **Stop.** Five pairs make a ten-word card. All five calls must fall before the Báb's next speech marker. The next five pairs are withheld and may run past that marker.

Matching ignores vowel signs, punctuation and variant forms of alif, yā, kāf and final hā. A detached و or ف belongs to the following word. Cards keep the written letters and vowel signs but drop punctuation. The 100-word reach, three-word minimum and five-pair length are my choices. Each has one setting and will not be tuned.

**Invented example.** The caller has "Say: the lamp is lit in the house." The receiver has "Say: the lamp is yours. We came in the night, in haste, and the road was long." The last shared word is *is*, giving *is yours*. *Lit* is absent. The first *in* is refused because both texts continue with *the*, so the next gives *in haste*. Then *the road*. The program checks this example before reading data.

## Material

- Only records with pin equal to family are read, in Arabic or Persian.
- Sources in split 4 are reserved. The program counts their usable pairs and prints nothing else about them.
- The six Tablets discussed in the two examples cannot be receiving texts.
- The target is 30 passages. Each receiving text is used once, and each source at most three times. All sources get a first passage before any gets a second. Longer shared openings come first and a fixed hash breaks ties. Language quality plays no part.
- Fewer than 15 passages counts as **insufficient material**, and no cards are written.

## Five versions of each passage

| Label | Version | What it tests |
|---|---|---|
| R | The rule | |
| C | Another speech of the Báb, same form of "say", same receiving text and start | Does the corresponding speech matter? |
| S | R's pairs in another order, with no original neighbors | Does the order matter? |
| N | Uninterrupted prose from the same receiving text | Can readers recognize real language? |
| J | Two intact runs joined once at a repeated word | Can readers follow language across a join? |

C shares R's first pair, then follows the other speech. Among the first 20 usable speeches in hash order, the program takes the one whose path is closest in length to R's.

There are five decks. Each contains one version of every passage, so R and S never meet in a deck. Card numbers are shuffled.

## Blind reading

Use two separate readers per deck, with a fresh reader for every deck. Give them only `cards/deck-N.tsv` and say that fragments may begin or end mid-sentence. For each card they write:

1. A literal reading, without changing or adding words.
2. The longest connected stretch, quoted from first word to last.
3. What is asserted, asked or commanded, and which words do not fit.
4. No connection, list or stock phrase, connected fragment, or coherent passage.
5. Any quotation they recognize.

Lock those answers. Then give the same readers `withheld/deck-N.tsv` for **every** card and ask whether the thought continues.

A card **reads** if both readers mark a fragment or passage, their stretches share at least seven consecutive words, and their literal readings agree on who does what. Judge that agreement before opening `private/`. Seven words must cross at least three joins in R, C and S.

## What will count

- **Readers are adequate** if N reads in at least 80% of passages and J reads more often than S. Otherwise the result is inconclusive.
- **The rule is supported** only if R reads more often than C, using passages where just one of them reads and a two-sided exact sign test at 0.05. Six to none would pass. Thirty passages can detect only a large difference.
- **R against S** is reported separately. Ordinary word order could explain an advantage there.
- **A lead** is an R card that reads and whose withheld words continue the same thought for both readers. It will be shown in full with its gaps and nearest known wording, whatever the group result. C cards get the same treatment.
- **The rule fails** if R does no better than C. A different reach, length or marker list would be a new study.

All cards, misses and disagreements stay in the record. Even a success would show a readable selection. It would not show intention, authorship of a new sentence or authority.

## Files

| Output | Contents |
|---|---|
| `summary.json` | Settings, input hashes, counts at every step and reasons for loss |
| `coordinates.tsv` | Record, paragraph and token numbers without text or card numbers |
| `cards/`, `withheld/` | Numbered text for readers, with no labels |
| `private/key.tsv` | Card, passage, version, and longest run of three or more words found intact in the corpus |
| `private/bases.tsv`, `private/trace.tsv` | Pairings, path details and the words behind each step |

Run `python3 -B study.py RAW OUT`. OUT must be new or empty.
