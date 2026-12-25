# Do the other six studies share the kaf and yeh fault?

Three do not. Three have a related gap, and one of them, `written-numbers.py`, could change what its result means.

This comes from reading the programs and checking their letters by code point. `probe.py` has not been run. Whether each gap matters depends on spellings in RAW that are not in this folder. No earlier file or result was changed.

| Order | Study | Finding | Intended? | Could it change the interpretation? |
|---:|---|---|---|---|
| 1 | `written-numbers.py` | The number list is normalized. The index words it is compared with are not. | No. The comment at lines 50–51 says both are. | Yes. It decides which numbers are read, so which words are reached. |
| 2 | `open-petition.py` | A rule about على works only when it is written with alif maqsura. | Partly. The aim was probably to spare the name علي. Missing علی looks accidental. | Possibly. It adds requests, which the main measure counts. |
| 3 | `alternating-voices.py` | The list of words that are not titles lacks الي with Arabic yeh. | No. The words for "which" are listed with both yehs. | Possibly. It can reject passages, not create them. |
| – | `shared-speech.py` | Folds kaf, yeh and heh on both sides | – | No case found |
| – | `paired-leaves.py` | Same | – | No case found |
| – | `doublet-gaps.py` | Same, and regroups index words after folding | – | No case found |

## 1. Written numbers

`norm()` turns the number list into Persian kaf and yeh and keeps ة (lines 89–110). At lines 302–308 the index word goes straight to `card_value()` without passing through `norm()`. A number is found only if the index happens to use the same letters.

The list has 91 different spellings after normalization, by hand count:

| If the index writes | Spellings that can never match |
|---|---:|
| Arabic yeh for Persian yeh | 34, including ثلاثين, عشرين, يك and بيست |
| ه for ة | 19, including ثلاثة, خمسة and عشرة |
| Both | 43 |

The failure would be quiet. واحد, سبع, الف, سه and هزار still match, so the census would look reasonable.

**Why it matters.** Positions are running totals, so one missed number moves every later word. The number-based comparison cards use the same sites or words, so they remain matched to each other. But the test would concern the numbers the program recognized, not the numbers the author wrote. A null result would say little about the stated rule.

**A limit on the repair.** Joining letters also admits ordinary words. Forms such as مايه and ميتين can be numbers or something else. The probe reports results with and without five such spellings.

## 2. Open petition

The asking verb is safe. Both kafs are folded, and a constructed example with Persian letters is checked before each run.

The gap is at line 178. A request clause is ignored when على comes just before it. The comparison uses the form that keeps ى distinct, but Persian ی has already become ي (line 52). So على أن is set aside, while علی أن is counted as a request.

**Why it matters.** The main measure asks whether a request is still open at the second by-phrase. Extra requests can move it either way. If the authors' texts are typed with different yehs, part of a difference between authors could come from the typing.

**What the local counts show.** In `stages.tsv`, admitting Persian kaf raised the petition cue from 21 to 742 in the main records, so 721 of 742 use it. `note.md` reports that BB00038 ¶27 has neither Arabic yeh nor alif maqsura. That is evidence about kaf and one paragraph. Extending it to على across the collection is an analogy, which the probe replaces with counts.

## 3. Alternating voices

Words beginning with ال count as titles unless listed at line 36. The list has الی and الى but not الي. If the index writes إلى as الي, this common preposition becomes a title. A block with two pieces made only of titles is rejected (line 245), so ordinary phrases could be lost.

Existing cards would still show real alternations. The number of qualifying works, the "insufficient material" flag and the stretch chosen within a work could change.

This study also groups words by exact index spelling (line 97). If the index holds one word under two kafs or yehs, a repeated formula would be split. The probe checks this too.

Forms such as والذين and اليك also count as titles in either alphabet. That is a choice of word list, not a Unicode error, and is left alone.

## What was ruled out

- **Matching by ID.** `doublet-gaps.py` groups by folded spelling, not by the original ID. `shared-speech.py`, `paired-leaves.py` and `open-petition.py` match on the written forms and do not use the index for it.
- **Character filters.** The filters in these four keep both kafs and both yehs. Marks, tatweel and the zero-width non-joiner are removed on both sides.
- **Rare letters.** No table covers every variant. Each of ڪ, ې, ے and ۃ is missed by two or three studies. The probe counts them. Zero closes the question.
- **One small label.** In `doublet-gaps.py`, `written()` loses a hamza typed separately over Persian yeh. This affects only the "same letters" tally, not the hits.

Map series 283 appears to be `paired-leaves.py`: nine works qualified and four remained. Nothing here gives a reason to revise that.

## Reading the probe

    python3 -B probe.py RAW OUT

It uses its own letter table and search, and stops if its constructed examples fail. It writes `summary.json`, `letters.tsv` and `numerals.tsv`, with counts, code points and catalogue numbers but no words from the texts. Splits reserved by studies 2 and 3 are left out of their checks.

First compare the frozen replay with each study's own `summary.json`. If they differ, the replay is wrong and its corrected figures should not be used.

| Study | Compare first | Risk closed if | Otherwise |
|---|---|---|---|
| Written numbers | `numbers found` with `census.numeral_tokens`, and the candidate counts | `selection or path changes` is false | Treat the result as a test of recognized numbers only. A corrected run is a new experiment. |
| Open petition | No replay. Counts only. | `let through` is 0 for every author, in both kinds of paragraph | Use the bound below |
| Alternating voices | `frozen` with `families_with_a_stretch` | The replay is not needed, or no work is gained, lost or moved | Report the changed works beside the original |

**Bound for the petition study.** Let U be `asking: verbs within reach`, the most joins whose outcome could change. For each distance band in that study's summary, take the carried units n₁ and repeated units n₂, and add up n₁n₂/(n₁+n₂) to get W. The main difference cannot move by more than U/W, provided `asking: verbs with one very near` is 0. If U/W could carry the difference across 0 or 0.15, rerun the study with the one comparison corrected. The bound does not cover the resampled interval or the "parallel only" comparison. For the latter, see `call only: joins within reach`.

`written text against index` compares numbers found in the original words with those found through the index, position by position. Close agreement would mean the index itself loses little.

## Limits

- The folder has no saved results for studies 1–3, so no effect on a reported figure is claimed.
- Older spellings without the long alif, such as ثلثة, are missing from the number list in any encoding. Adding them would widen the rule, so they are not counted here.
- Bare ان can stand for two different particles. The petition study accepts it knowingly. Texts typed without hamza may therefore yield more requests, and this was not measured.
- These checks concern spelling. They do not bear on whether any reading is meaningful.
