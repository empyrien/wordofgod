# Can one of two alternating voices be read by itself?

Written before any result. I have seen the guide and the notes in this directory. I have not seen the corpus, and the program has not been run.

## The idea

Some passages take turns. A repeated phrase opens one kind of statement, a second repeated phrase opens another, and the first returns. Take away both repeated phrases and all of the second voice. Do the words of the first voice, in the order written, carry one thought across the gaps?

**My best insight is a warning about what will look like success.** Every piece of one voice fills the same place in the same frame. Pieces like that tend to form a list, and a list stays readable in any order. A thought has to need its order. So the test must separate “these are items in a series” from “this word is the subject of that verb”. It must also compare the voice with a path that crosses between voices at the same boundaries. I expect mostly lists. A voice that reads as statements, and only in its own order, would be the surprising result.

## Why these sources suggest it

- [interruptions.md](../inserted-words/README.md) reads what a longer passage adds to a shorter one. For Bahá’u’lláh, “Every one still stopped at three.” Alternation inside one work supplies its own later gaps, so a continuation can be tested.
- The same page describes BB00678 ¶25, where blessings and addresses take turns: “Each address repeats the name just blessed.” Its pieces were accepted forward and reversed, because the surrounding series supplied the sense. That is the false success described above.
- [tablets.md](../parallel-tablets/README.md) sets two forms of one address side by side: “As the listener follows the two addresses, the scriptural references part company.” One frame can hold two lines that are each followed separately. Applying this to two voices within one work is my interpretation. Neither author is said to prescribe it.

**What is different.** Series 282 read insertions found by comparing two works. Series 87 and 124 read replacement words. Neither used a second voice as the thing that decides what to skip. The nearest relative is series 225, on returns of a refrain. I have only its one-line entry in [map.md](../landscape/map.md) and cannot see its exact rule.

## The rule

```
A  s1  B  t1  A  s2  B  t2  A  s3  B  t3  A  s4  B  t4  A ...
   ^^           ^^           ^^           ^^               read s1 s2 s3 s4
```

1. **Material.** Main records only (pin equals family), one passage per family, all three panels. Matching uses the normalized words. Readers see the written forms at the same positions.
2. **Two frames.** A pair of adjacent words and a second word must alternate strictly for eight full rounds, with 7 to 40 words from one return of the pair to the next. Each frame then grows outward as far as all eight rounds agree. A frame that is still one word long is rejected if it is among the 20 commonest words of that language group.
3. **Two real voices.** What remains must vary in both places. Every piece has at most ten words and at least two besides a standalone “and” or “O”. No piece repeats within its voice. Each group of four pieces has at least eight different words.
4. **No lists of titles.** In each group of four, at most one piece may consist only of words with the article. This is a rough test of form, applied to both voices.
5. **Which voice, which direction.** Read the voice whose frame opens the earliest complete stretch, forward. If a work has several stretches, take the one with the longest frames, then the earliest.
6. **Output.** The opening is pieces 1–4: at least eight words over three jumps. Each jump skips a frame, a whole piece of the other voice, and the other frame. The continuation is pieces 5–8 and is withheld.

Nothing in the selection looks at whether the pieces join well. Families named in the supplied notes are excluded. So is an opening already found consecutively in the corpus, or one sharing two pieces with a source already chosen. Up to 36 sources are taken, alternating between panels in a fixed hash order.

**Reserve.** Split 4 supplies no cards. The program reports only how many of its families qualify, and uses its text to check whether a selected string or join already occurs consecutively.

**Too little material.** With fewer than 24 sources, the program says so. Any cards may still be read one by one, but no conclusion about the rule will be drawn.

## Comparisons

All keep whole pieces and show the same cut marks. Each applies its own order again to pieces 5–8.

| Kind | Opening | What it tests |
|---|---|---|
| voice | s1 s2 s3 s4 | The proposal |
| backward | s4 s3 s2 s1 | Same words, direction reversed |
| shuffled | s2 s4 s1 s3 | Same words, no original neighbours |
| crossing | s1 t2 s3 t4 | Same boundaries, still forward, but the voice changes each time |
| prose | consecutive words from the same work, cut to the lengths of s1–s4 | Can readers recognize real connections? |

The first four share words, so each goes into a different one of four decks. Kinds are balanced across the decks. No reader sees more than one deck.

## Reading

Two separate readers per deck receive only that deck and `instructions.txt`. They mark each of the three joins:

- **C**: the two sides belong to one construction or statement
- **S**: they are only items in a series or repeated pattern
- **N**: they do not connect
- **U**: cannot decide

They also give a literal reading, unclear words and any source they recognize. They are not told what kinds of card exist.

**A card passes when both readers mark C at all three joins.** Before the key is opened, someone compares the two literal readings and records whether they make the same connections. That is an analyst’s summary call and stays in its own column.

Every passing card **of any kind** then goes with its continuation to two fresh readers, who judge all seven joins.

## What will count

1. **Can the task be done?** At least three quarters of the prose cards must pass. Otherwise the result is inconclusive.
2. **Does the rule work?** For each source, compare voice with each of the other three orders. Count sources where only voice passes against those where only the other passes. The rule is supported only if voice wins all three comparisons, each at p ≤ 0.05 on a one-sided exact sign test (for example 5–0 or 7–1).
3. **Is there a passage to show?** The voice opening passes, the two literal readings agree, none of its three rivals passes, the continuation passes, and it is not an existing quotation. One such passage is a lead. It will be reported beside the number of backward, shuffled and crossing cards that reach the same bar.

If voice and any rival both pass, that is a **tie**: the pieces explain the reading. Ties, disagreements, U marks and S marks will all be reported. Mostly S on voice cards would mean that removing the frame leaves a list, which counts against the idea. No result here bears on intention, authorship or authority.

## Files

`python3 -B study.py RAW OUT` writes:

- `cards/`: four decks and the instructions, the only folder readers receive
- `withheld/`: openings with their continuations
- `private/`: the key and the wording of the frames
- `coordinates.tsv`: every piece by paragraph and word, without text
- `summary.json`: counts at each stage, input hashes, distances skipped, and how many joins already occur as adjacent words

The program rebuilds every card from the key and coordinates and stops if one differs. The `unknown` column in records.csv is copied to the key but not used.

**Known limits.** Eight rounds and the size limits are my choices, and they favour liturgical texts. Written punctuation is left in place and may hint at sentence ends on any kind of card. The title filter will miss names without the article. Related works in different families may still share shorter wording.
