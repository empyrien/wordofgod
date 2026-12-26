# Does a letter belong with the words in its own sector?

**Status: plan only.** Nothing here has been run. The rule uses the shared sectors of the drawing. It does not use letter values, distances or the steps 30 30 5 1 30 1.

## Why the source suggests it

**Evidence.** The bands of the BB00381 design share nineteen sectors, so each separate letter lies on the same radius as a group of words in the outer prayer (`circles.md:55, 64`). In the Cambridge design, the second band has names "with initials related to the invocation" that appears in separate letters farther in (`circle.md:33`). There, a letter and the initial of a word in another band are reported to be related.

**Analogy.** This plan asks whether the same kind of relation holds between the letter rings and the *outer prayer* of BB00381. No source says that it does. The Cambridge relation concerns names, and the outer prayer is continuous prose.

**The question.** If each letter is used to pick a word beginning with that letter from its own sector, does the drawing's alignment work better than the same ring turned to another position? If so, do the picked words read as connected Arabic?

## Already seen

- All three letter rows ([bands.tsv](https://portlandiator.github.io/PI_browser/?id=BB00381&paragraph=8&lang=original)).
- The first two words of the outer prayer, لله ملكوت. Under the rule below they begin with ل and م. If both stand in sector 1, they give no match there for ¶8 (ب), ¶9 (و) or ¶10 (ا).
- Reported totals for the outer band: 91 space-separated units, or 77 with the detached conjunction joined. Sectors range from 1 to 8 words and 3 to 37 letters (`circles.md:64`).

The rest of the outer prayer, its division into sectors, the names in the second band and the list of insecure letters have not been seen for this plan. No expected number of matches is given, because nothing here allows one to be calculated.

The files here do not show an earlier test of this rule. The full register is not in the folder. **Check series 57–59 and 63 first.** If the test exists, call this a replication.

## Fixed inputs

1. **Letters.** Tokens 1–19 of each row in `bands.tsv`. Never use the joined words that follow, which are editorial.
2. **Outer prayer.** The written words, divided into nineteen sectors from an image. Two people mark the divisions separately with the inner bands covered. A word crossing a line belongs to the sector where it begins. If the two divisions differ, run both and report both.
3. **Initials.** One person parses each word before seeing any letter ring beside it. Save the parse before alignment.
4. **Insecure letters.** The positions flagged in `sectors.md`.

If the image does not allow all nineteen divisions to be marked, stop and report that the test could not be made.

## The rule

- **Start and direction.** Sector 1 near twelve o'clock, then counterclockwise, for the outer prayer and the rings alike. This is the project's observed reading order, not a quoted instruction.
- **Units.** Space-separated words, with a detached و joined to the word after it.
- **Initial.** Remove one conjunction و or ف where the saved parse marks it as a conjunction, then the article ال. Keep the prepositions ب, ل and ك as initials. لله therefore begins with ل.
- **Spelling.** Treat أ إ آ ا as one letter, and ى as ي. Make no other changes. Keep the written forms for readers.
- **Selection.** In sector *k*, take the first word whose initial equals ring letter *k*. Record any others, but do not use them.
- **Gaps.** If no word qualifies, write a dash. Do not borrow from a neighboring sector.
- **End.** Stop at sector 19. Do not wrap around or continue into another ring.

Each ring gives one output of nineteen places.

### Example on invented material

| Sector | Words | Initials | Ring letter | Selected |
|---:|---|---|---|---|
| 1 | الكتاب على الطاولة | ك ع ط | ك | الكتاب |
| 2 | في البيت نور | ف ب ن | ن | نور |
| 3 | والقمر طالع | ق ط | ق | والقمر |

Three of three sectors are filled. Turning the ring by one place gives the letters ن ق ك and fills none. Turning it by two gives ق ك ن and also fills none.

## Part one: does the alignment matter?

Count the filled sectors at the drawing's own alignment. Then turn the ring through its other eighteen positions and count again. After a turn of *r*, sector *k* receives the letter that stood *r* places later, counting around the circle.

Turning keeps the same prayer, sector sizes, letters and cyclic order of letters. It changes only which letter faces which words, and that is the claim under test. Nineteen is prime and none of the rows is a single repeated letter, so all nineteen positions are distinct.

| Stage | Material | Comparison | Smallest possible proportion |
|---|---|---|---|
| Primary | ¶8, the invocation ring, because the Cambridge relation involves the invocation | 19 positions | 1/19, about 0.053 |
| Confirmation | ¶9 and ¶10, sum of filled sectors, each ring turned independently | 19 × 19 = 361 pairs | 1/361, about 0.003 |

The proportion is the share of positions, including the true one, that fill at least as many sectors as the true one. Ties count against the proposal.

**The primary stage cannot reach 0.05 by itself.** A first place there is only a reason to look at the confirmation. Run and report the confirmation whatever the primary result.

These proportions describe a comparison with turned rings. No one is known to have chosen the alignment at random, so they are not probabilities that the design is meaningful.

### Two checks from the Cambridge design

- **A relation that should be found.** Apply the same scoring to the Cambridge names and invocation. Remove their prefixed words by a rule written down first. The true position should rank first. If it does not, the scoring cannot detect even the reported relation, and a null result for BB00381 would mean little.
- **A text not written for the ring.** Apply it to the Throne Verse, using the nineteen field lengths at `circle.md:30`, with the Cambridge invocation. The verse is older than the design. If its true position also ranks first, a high rank for BB00381 needs an ordinary explanation, such as where a scribe placed the divisions.

I have not worked out either check.

## Part two: is there anything to read?

Look at the ¶8 output first. Find the longest run of consecutive filled sectors, without wrapping. If two runs are equally long, take the earlier.

**If the run is shorter than eight words, stop.** Report the words and gaps, and state that the rule produced no passage. Eight is the threshold already used in [plan.md](../unbroken-steps/plan.md).

If it reaches eight, prepare a shuffled packet containing:

- the selected run
- eighteen versions from *the same sectors*, with each selected word replaced by another word of its sector chosen by a saved digest rule (a sector with one word keeps it)
- the longest runs from turned rings that also reach eight words
- genuine excerpts of the same length from comparable prayers
- the same excerpts with their words shuffled.

The same-sector versions matter most. All the words come in order from one continuous prayer, so almost any selection may sound devotional and partly connected.

Three readers work separately, without knowing the rule or which item is which. Each gives a literal rendering, explains every join, marks unresolved words and says whether the prayer is recognized. Joins between words already adjacent in the prayer do not count. A connected reading needs two readers to agree on what is asserted, with at least two joins across omitted words.

Apply the same steps to ¶9 and ¶10 without changes. They are the reserved continuation.

## How it fails

| Failure | Observation | Conclusion |
|---|---|---|
| **Alignment** | ¶8 is not alone in first place, or more than 18 of the 361 confirmation pairs do as well as the true pair | No support for a relation between letters and words by sector. This is the main test. |
| **Production** | No run of eight filled sectors in ¶8 | The rule yields no passage, whatever the alignment result. |
| **Reading** | Same-sector versions are judged connected as often as the selected run | Any sense comes from the prayer, not from the letters. |
| **Source** | The result changes when insecure letters are treated as gaps at every position, or between the two sector divisions | Unsettled until a better image is available. |
| **Method** | The Cambridge names check fails | The test is uninformative. Do not count it as evidence against the proposal. |

The proposal has something definite to lose. If letters belong with the words in their sectors, turning the ring should do harm. If turning does no harm, the shared radius is a matter of layout for this purpose.

After a failure, do not switch to words *containing* the letter, another starting sector, the opposite direction, last letters or a different treatment of the article. Each would be a new proposal needing new material.

## What success would and would not show

Passing part one alone would be a finding about composition: the outer prayer and the letters are coordinated by sector. It would not be a message. Passing both parts would justify a check on another drawing of independent provenance with a different outer text. Neither result would establish authorship, intention or religious authority.

My expectation is a null result. The outer prayer is continuous prose in very unequal sectors, and the motivating relation comes from a band of names. The test is worth making because the drawing itself supplies the alignment, and because the answer can be no.

## Record to keep

Save the sector divisions, parsed initials, insecure positions and this plan before any alignment is scored. Then save all nineteen counts for each ring, all 361 confirmation sums, every selected word with its sector, all gaps, and all reader responses before unmasking. If a script is written later, it should use only the Python 3.9 standard library, read only these saved files and reproduce the invented example first.
