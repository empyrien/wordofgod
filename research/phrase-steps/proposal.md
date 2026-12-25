# Can the words of one work call out phrases that connect in another?

Take the opening words of a work by the Báb. Look up each one, in order, at its next occurrence in a work by Bahá’u’lláh, and read the two words that follow it. Four words give four phrases. Do these phrases form a statement more often than phrases found with the same four words in a different order?

This plan was written without seeing the corpus. `study.py` has not been run. Any figure below is arithmetic or comes from a file named beside it.

## The rule

1. **Cues.** The first six words of a work by the Báb, by normalized word ID. Paragraph breaks are ignored.
2. **Lookup.** Start before the first word of a work by Bahá’u’lláh in the same language. Go forward to the first occurrence of cue one that has two more words in its paragraph.
3. **Phrase.** Read those two words. Leave out the cue.
4. **Next.** Continue forward from the end of that phrase to cue two, and so on. If a cue is not found, the pair of works gives no reading.
5. **Output.** Phrases one to four are the opening. Phrases five and six are held back.

The phrases keep the order of both works. They cannot overlap, and nothing is rearranged.

**Invented example.** The cues are *the, to, and*. The text is *open the old gate to every guest and leave the lamp lit to show the way and wait here*. The output is *old gate · every guest · leave the*. With the cues ordered *to, the, and*, it is *every guest · lamp lit · wait here*. The two outputs share *every guest*, so they could not be compared. All five other orders share a phrase here, and this pair would be passed over. The script checks both outputs before it starts.

**Why omit the cue?** Consecutive cues are already a piece of real prose. If they were shown, the original order would contain a genuine sentence at every third word and the reordered one would not.

## The comparison

The control uses **the same cues, the same destination, the same starting point and the same rule**. Only the order of the first four cues changes. Cues five and six keep their order in both arms.

| Feature | How it is held equal |
|---|---|
| Topic and access to words | One destination, one start, one set of cues |
| Ease of joining | Equal strength at each of the three opening joins, position by position |
| Location and spacing | Of the reorderings that qualify, use the one whose four phrases lie nearest the original four, by total distance in words |
| Separate words | No word position and no two-word phrase in common, across all six phrases |
| Continuation | Found by the same two cues from wherever each opening ends |

**Strength of a join** is 3 if a three-word sequence crossing it occurs in at least two families other than the destination's. It is 2 if only a two-word sequence does, and 0 otherwise. If all four words of two neighboring phrases already stand together anywhere in the collection, that opening is set aside as known text. An unfamiliar phrase is never a reason for exclusion.

The continuation is used in selection only to confirm that it exists and does not overlap. Its joins are looked up in a second pass, after the cards are fixed. They appear in the key by card and in the results as totals.

## Fixed choices

| Choice | Reason |
|---|---|
| Two words | The smallest unit larger than a word. The files give no phrase boundaries, and a parser would add choices |
| First word of each work | The only starting point that needs no selection |
| The Báb supplies cues, Bahá’u’lláh supplies words | Follows the order of composition. The reverse is not tried |
| Four phrases, then two | Matches the opening and held-back lengths in [design.md](design.md) |
| Two other families | The threshold used in `audit.py` |

Main records labelled Arabic or Persian are eligible. Each source and each destination supplies at most one item, and an opening of four cues is used once. Digests set every order of search. Split 4 is kept out of the cards for a repetition. It does count toward the familiarity of joins, along with every other record in the inventory.

## What the script does

For each destination it tries sources in a digest order and stops at the first that yields six phrases and at least one separate reordering. It looks up joins for up to 1,000 such destinations, then takes the first **24** that match. The bound of 1,000 limits computing and matters only if fewer than 24 are found.

`results.json` reports each stage: pairs tried, works reaching six phrases, works with a separate reordering, known openings, openings with no equal reordering, and matched items. It also gives join strengths, spacing by arm and language. Because the search stops at the first usable source, pairs tried is a count of attempts and not a success rate over all pairs.

**With fewer than 12 items, describe the cards and make no comparison.**

Eight unbroken 12-word excerpts from unused destinations are mixed in to check the readers. They are not items and do not enter the comparison.

## Reading

1. Give each reader one packet. The two versions of an item are always in different packets. Use two fresh readers per packet and keep `key.tsv` closed.
2. Joins fall after words two, four and six. For each opening, the reader marks the three joins, gives a literal rendering, and says whether all eight words make one statement.
3. The reader names any grammatical relation between **phrases that are not neighbors**: one and three, two and four, or one and four. This is the evidence for dependency beyond the joins.
4. Record all votes. Then give new readers the opening with `continuations.tsv`, for every card whatever its first result.

An opening passes only if both readers accept all three joins and the whole statement, and name the same relation between separated phrases. Recognized passages are reported apart and not counted as passes.

## Test

Compare passes within items using an exact two-sided sign test. Items where both versions pass or both fail do not count.

| Items won only by the reordered cues | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| Items the original order must win to reach p < 0.05 | 6 | 8 | 10 | 12 |

*Illustration.* In [score.json](score.json), one of 32 fixed constructions received two clear votes. If reordered cues passed at that rate and original cues at 30%, 24 items would detect the difference about 57% of the time, by hand calculation. The script gives exact values. **This packet can find a large effect. It can easily miss a modest one.**

| Result | Meaning |
|---|---|
| Original order passes more often | A lead. Repeat unchanged on split 4 before saying more |
| It passes more often but does not continue | The opening stands alone |
| Both versions pass at similar rates | The words combine easily. Their order in the source adds nothing visible |
| Neither passes, excerpts do | No support for this rule at the size of effect the packet can detect |
| Excerpts fail | The readings cannot be interpreted |

The continuation is a second, separate result: count openings for which both new readers accept both later joins and the same statement. It does not change the first result.

## Evidence and analogy

**Evidence** would be the counts, the matched outputs and the blind readings. **Analogy only:** an index entry or catchword sends a reader to a place in a text. That suggested the rule. Nothing here shows that either author meant one work to be read this way.

[map.md](map.md) lists studies in which numbers, letters or distances select words. I found no entry where a word is simply looked up and the phrase after it read. The map has one line per series and the linked studies are not in this folder, so its novelty needs checking against the register.

## Limits

* Cues in their original order are ordinary Arabic or Persian. The phrases that follow them may fall into a more natural order for that reason alone. Equal joins reduce this explanation but do not remove it. A positive result would not establish design.
* Equal strength means equally familiar, not equally grammatical. If most joins have strength 0, the match says little about grammar. Check the strength table before reading.
* Two consecutive words are not always a grammatical phrase. Some will end on a preposition or begin mid-construction, in both arms.
* The rule favors long destinations and common cues, because each cue must occur again. The items describe that group of works.
* The original order is fixed and the control is chosen as nearest among those that qualify. Spacing is close, not identical, and the results show both.
* Many of the Báb's works open with related formulas. Using an opening once does not make near variants independent.
* Punctuation kept in the written forms could reveal a join. It is left in place in both arms.
* Normalized spelling decides a lookup, so distinct written words can count as the same cue. Cards show the written forms.
* AI readers may share errors or know the works. Human readers would be needed to confirm a lead.

## Files

Run `python3 -B study.py RAW OUT` with a new or empty `OUT`. CPU time is printed at the end; it has not been measured.

| File | Contents |
|---|---|
| `results.json` | Settings, input hashes and counts. No source words |
| `private/key.tsv` | Card, arm, works, cue order, join strengths and positions. No source words |
| `private/openings.tsv` | First eight words of each card, with blank columns |
| `private/continuations.tsv` | Next four words. Open after the first votes |
