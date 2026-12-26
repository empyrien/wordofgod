# Why the six-petition control failed

`study.py` missed the six names because it looked for the cue with Arabic kaf (ك, U+0643). In `example.tsv` the cue is written with Persian kaf (ک, U+06A9). The petitions themselves are in the text and agree with `six.json`.

This was checked by reading the files and searching them by code point. `repair.py` has not been run. The recorded failure in `summary.json` stands.

## What the written paragraph shows

BB00038 ¶27 in `example.tsv` has the cue **34** times. Every one is written اسألک: hamza on the second alif, Persian kaf. The row has no Arabic kaf, no Arabic yeh (U+064A) and no alif maqsura.

| Compared with | Result |
|---|---|
| `six.py`, `six.json` | The 34 following words match the recorded list in order, once marks are removed and kaf and yeh are written the Arabic way. The second letters reduce to the same nineteen. |
| `marks.py` | Its table already folds Persian kaf and yeh, and its pattern accepts all 34 cues. It lists BB00038 among the works set aside, so it never read this paragraph. |
| Protocol §3 | The rule finds the sequence: cue, next word, second letter, collapse repeats. The normalization in §11 omits Persian kaf and yeh. |

## Where it breaks

`study.py` tests for Arabic kaf twice, first in a quick filter and then in the normalized comparison. Correcting either one alone changes nothing. Yeh is a separate problem that appears only when the letters are compared with the six names.

These are the results expected on the example paragraph, traced by hand:

| Stage | Change | Cues | Reduced letters that differ from the target |
|---|---|---:|---|
| 0 | None, frozen code | 0 | No string |
| 1 | Quick filter admits Persian kaf | 0 | No string |
| 1x | Normalizer folds kaf, quick filter left frozen | 0 | No string |
| 2 | Both corrected, for the cue only | 34 | Positions 5, 7 and 11 (ی, ی, ک) |
| 3 | Kaf also folded in the carried letters | 34 | Positions 5 and 7 |
| 4 | Persian yeh folded as well | 34 | None |
| 5 | Other hamza seats admitted, **not adopted** | 34 | None |

At stage 2 the detector is right and the comparison still fails, but only because the same letters have different code points.

## Alif and hamza

They did not cause this failure. The frozen code already treats أ, إ, آ and ٱ as plain alif. It does not accept hamza on a yeh (اسئلک) or standing alone (اسءلک). `marks.py` includes اسئلک in a constructed sentence, which shows that the spelling was anticipated. It does not show how often the spelling occurs in the collection.

`repair.py` counts each spelling separately, by the kaf used. A form without the second alif (اسلک) can be a different verb, so it is listed and never counted as a cue.

## Effect on the other controls

- **Planted names.** They were typed into the script and never passed through the cue detector. They could test readers, but could not reveal this fault.
- **Appearance of the cards.** Planted cards use Arabic kaf and yeh. Cards taken from the texts keep the source letters. Where those are Persian, the letter shapes could hint at a card's origin. How often this happened is unknown here.
- **Word screen.** It has the same gap. A string with Persian letters cannot match an index word written with Arabic ones. `repair.py` counts both kinds in the index and the texts.
- **The warning sign.** The protocol expected a mismatch to give zero cues. The run gave 21 across 22,942 main records, fewer than the 34 that `six.md` reports in this one paragraph.

## Correction or tuning?

Folding kaf in the cue corrects the detector. The written cue and the count of 21 are enough to justify it, without looking at any output. It applies to every record.

Folding yeh needs more care. It cannot change which cues are found, only whether the result equals the known names. The reason for it is that `marks.py` already treats the two as one letter, and `six.json` records these same words with Arabic yeh. A match with the target would not be a sufficient reason.

Accepting other hamza seats would widen the frozen cue, so it stays outside the repair whatever its count.

All of this was written after the failure, with the answer known. A match at stage 4 would show that the tool can now read a documented example. It would not be independent confirmation, and it would say nothing about new language. Protocol §13 says a missed reproduction is reported, not repaired, so the later stages sit beside the failed result and do not replace it.

## What `repair.py` records

    python3 -B repair.py RAW OUT

- `diagnostics.json`: the frozen counts beside the recorded ones, every stage, the comparison with `six.json`, and letter encodings by author panel. It also compares cue counts with the collection's own normalized words in `records.tsv`.
- `stages.tsv`: the cumulative table for all main records and for ¶27.
- `variants.tsv`: alif and hamza spellings, separately.
- `petitions.tsv`: the 34 petitions, word by word.

It stops before reading RAW if its constructed examples are misread. Any check that fails is printed as `NO` and kept. It makes no cards and scores no strings. Runs in other records are only counted, apart from the location of any that spells the same six names.

## Limits

- The Princeton half of `six.py` is a hand transcription and cannot be reproduced from RAW. `six.md` now notes disagreement among readers in groups 4, 5 and 10.
- `six.py` imports a normalizer from `read`, which is not in this folder. Its behaviour is inferred from `six.json`. `format.csv` is also absent.
- Only the frozen detector counts are replayed. The card totals and screen results are not.
- Whether RAW matches `example.tsv`, where the 21 cues are, and how many runs the correction adds are unknown until the script runs.

Four smaller points would matter if anyone rebuilt the packet:

- The protocol allows one run per work, and `study.py` does not enforce it.
- The minimum of six counts usable next words in the code, and cues in the protocol.
- `coordinates.tsv` counts words from zero, while the source files count from one.
- The mapping of ۀ to ه never takes effect, because the letter is decomposed first.
