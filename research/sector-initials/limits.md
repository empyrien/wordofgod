# Limits of the sector and word test

**Status: script written, not run.** `initial.tsv` was not in the folder when this was written, and the author could not run code. There is no result to report. The invented example in `alternatives.md` was traced by hand and gives 3, 0, 0. The script repeats that check, and a second invented case, before it reads any study file.

## What a result could mean

This is one exploratory run on one guided reading of the image. No independent reader has divided the outer band. The plan calls the ¶9 and ¶10 stage "confirmation". The script calls it `pair_9_10`, because nothing here can confirm anything.

- **Evidence available here.** The normalized outer line, the three letter rows, one saved set of sector ends, and flags for difficult letters.
- **Analogy only.** The idea that a ring letter should match a word initial in its sector. The plan takes it from a reported relation among names in the Cambridge design. No source in this folder says it holds for the outer prayer of BB00381.

A high rank would be a lead about layout or composition. It would not show a message, an intention or an author. A low rank would also be weak evidence, because the check that the scoring can detect the Cambridge relation has not been made.

## Parts of the plan not carried out

| Part | Reason |
|---|---|
| Second sector division | Only one is saved. The plan's comparison of two divisions cannot be made. |
| Cambridge names check | The second-band names and their wording are not in this folder. |
| Throne Verse check | The nineteen field lengths are not in this folder. |
| Reader packet | Not built. If a run reaches eight, the script reports that and goes no further. |
| Search for an earlier test (series 57–59, 63) | The register is not in this folder. This may be a replication. |

## Choices the script makes

These were fixed before any output existed. None should be changed after seeing one.

1. **Written forms.** Words are kept as written. Only the compared initial is folded: أ إ آ to ا, and ى to ي, as the plan says.
2. **Tatweel.** Two ring letters are written هـ. The stroke is dropped for comparison, along with vowel marks and shadda. The plan does not mention it. Without this step those two letters could never match.
3. **Detached conjunction.** It has its own row in `initial.tsv`, marked as a conjunction with article 0. The next row has a dash. The script stops if the parse is marked another way.
4. **Eighteen pairs.** The plan's limit of 18 in 361 is read as including the drawing's own pair.
5. **Insecure letters.** The run is repeated with flagged letters as gaps wherever they are turned. The flags come from `placements.json`. They agree with the † marks in `sectors.md` in all three rings.
6. **Saved counts.** Only `outer_end` sets the boundaries. The saved word, joined-word and letter counts are used to check the input. A mismatch stops the script.

## Unresolved ambiguities

- **Where the cuts fall.** `sectors.md` calls them guided readings of the illustrations. This folder does not say who made them, or whether the inner bands were covered. Moving one cut by one word could change a match. That sensitivity is not measured.
- **Sector 1 and direction.** The start near twelve o'clock and the counterclockwise order are the project's convention. The whole comparison depends on the prayer and the rings sharing that start.
- **The parse.** The results depend on one reader's decisions. The script can reject a marked conjunction or article that is not written there. It cannot know that one was missed. `parse_review` lists tokens to look at again. Ordinary words beginning with those letters will appear there, and a listing is not an error.
- **Whether the parse was made blind.** The plan asks for it to be finished before the reader sees the rings. The reader should record whether that was so.
- **لله (tokens 1 and 89).** The article is contracted after the preposition and ال is not written in full. Under the instructions this is article 0 and initial ل. Another analysis is possible, but it would be another rule.
- **Token 46, أرد.** It is kept as written. Its spelling could not be checked against an edition here.
- **Text and drawing.** The words and letters come from a normalized transcription. This folder cannot show whether the drawing has the same spelling at every place.

## Limits of the comparison

- With nineteen positions, the first stage cannot give a proportion below 1/19, about 0.053.
- Ten of the nineteen letters in ¶8 are ا or ل. Several turns may therefore face similar letters, and ties are to be expected.
- The two rings in the second stage face the same words. The 361 pairs are not 361 independent observations.
- Sectors hold from 1 to 8 joined words. The larger ones have more chances to match and may dominate a count.
- The proportions compare the drawing with turned rings. They are not probabilities that the design is meaningful.
- All selected words come in order from one prayer, so a devotional or partly connected impression is expected whatever the ring.

## Exposure

The script's author read the outer line, the rings and the sector table together before writing it. No matches were tallied. The rule comes from `alternatives.md`, but this is not a blind implementation.

## Running it

`python3 -B test.py RAW OUT`

`OUT` is taken to be a folder. It receives `summary.json`, which has indices and statistics only, and `private.tsv`, which has the written words and should stay local. The script stops if either file already exists there, so a first result is not replaced.
