# When a reused passage changes its addressee, which words differ?

**This guide is a reconstruction, and there are no results in it.** The original was not in the folder, and [choice.py](choice.py) calls it `choice.md` (line 6). I rebuilt the rules from the code on 25 December 2026. They are exact where a line is cited. Reasons the code does not state are marked *inferred*. The script has not been changed, and neither script has been run here.

## Question

A passage appears in two texts by the same author. In one it speaks to a different person, for example لك (to you, singular) against لكم (to you, plural). Are the words found in **only one** version more often words of address than the words both versions keep?

A yes would describe how passages were adapted. It would not show who adapted them, when, or why.

## The known case

The Tablet of Wisdom, BH00223 ¶16, is compared with BH00653 ¶11 and BH00475 ¶11. This trio suggested the question, so it cannot help answer it. The script reports it separately. It leaves those three families, and passages sharing more than 10% of their wording with them, out of both tests.

[third.md](../two-recitations/third.md) names the same three texts and says the recitation was reported to its author and not checked. Nothing in this folder explains why ¶16 was chosen.

## The frozen rule

| Step | Rule | Setting |
|---|---|---|
| Spelling | Letters only. Vowel signs and hamza dropped, letter variants merged, separate و not counted | `norm` |
| Locate | Five equal words in a row, in 2 to 12 families, once in each text | `GRAM`, `MAX_FAMILIES` |
| Compare | Same author, different families, at least 8 shared runs, gaps up to 25 words | `MIN_SEEDS`, `MAX_GAP` |
| Keep | At least 40 surviving words, 5 words in one version only, 3 surviving address words | `MIN_KEPT`, `MIN_LOOSE`, `MIN_OPEN` |
| Independence | Each family used once, at most 10% wording shared with an earlier case, most-changed first | `pick`, `REUSED` |
| Address word | Ends in "you/your", is a free "you", is a call (يا, أيها), or follows a call | `address` |
| Change of address | A surviving word changes person with "you" on at least one side, or the word after a shared call is replaced | `examine` |

Two tests decide, each at .025:

1. **Across passages.** The outcome is the share of address words among one-version words, minus their share among survivors. Passages with and without a change of address are compared by 9,999 shuffles within four groups. The groups are split at the medians of address share and amount of change. Each side needs 8 passages.
2. **Within trios.** Two versions of one stretch are compared, where only one changes the address. A sign test asks whether that version's own additions and omissions contain more address words. It needs 6 trios with a difference, and at least 3 such words in each version.

| Answer | What may be said |
|---|---|
| `COULD_NOT_TEST` | The self-check failed or the known case was not found. Read nothing else |
| `TOO_FEW` | Neither test had enough material |
| `NOT_SHOWN` | No reliable tendency. See the biases below before calling it absence |
| `ADDRESS_HELPS` | At least one test found more address words where the address changes |
| `OPPOSITE` | At least one test found fewer |
| `MIXED` | The two tests point in opposite directions |

The .05 total covers one direction. Counting `ADDRESS_HELPS` and `OPPOSITE` together, the chance of a false signal is up to .10.

## What a close reading of the code shows

These are limits to report beside the result. **None is a reason to edit the script after seeing it.**

| Finding | Line | Effect |
|---|---:|---|
| No split is held back. Splits are only printed | 298, 1055 | A full run opens every holdout |
| A whole call added in one version is not a "change of address" | 516–523 | Real changes sit in the "no change" group. Works against the prediction |
| If a called name is replaced, any words added beside it count as replaced, not added | 516–521 | Address words are lost mainly from the changed group. Works against the prediction |
| A surviving word counts as address if *either* side is | 508 | Raises the baseline when "you" becomes "he". Works against the prediction, and favours `OPPOSITE` |
| Replaced words never enter either outcome | 516–523, 634–648 | The tests concern additions and omissions, **not lexical substitution** |
| `person` ignores the list of words whose ك belongs to the word | 169–185 | ذلك against ذلكم (both "that") counts as a change of address |
| Outside records labelled `ar`, يا is a call only before a listed word | 102–104, 326 | A changed name after يا can be missed in a Persian or mixed letter |
| Hamza is dropped but its carrier letter stays | 50–65 | مسئول and مسؤول (one word, two spellings) count as different. ماء (water) and ما (what) count as the same |
| Words with a shared opening and another ending count as surviving | 204–222 | "Survives" does not mean "identical" |
| The known case has easier limits: 3 runs and 15 words, against 8 and 40 | 571–577 | Finding it does not show that the tests could find such a case |
| "Located" needs only 10 words, and no change of address | 920, 1064 | A weak gate. Hence the separate check |
| A changed name is listed at the call, so both words may read يا | 520, 948 | Look for the name itself in `pilot.tsv` |
| In a trio, "changed" means the odd one out | 654–661 | Not the later text |

Passage length is not controlled. Longer passages have more chances to contain a change. Genre and recipient are controlled only through the four groups and the comparison without prayer words.

## Checking the known case

[check.py](check.py) starts again from the written words. It opens only the three named texts.

| | choice.py | check.py |
|---|---|---|
| Finds the passage by | Shared five-word runs | Best alignment of ¶16 against each **whole** text, with no seeds |
| Second opinion | None | Python's own `difflib`. A place is `firm` when both methods agree on the equal words around it |
| Spelling | One merged form | Separate levels, from identical writing to different words |
| Outside opinion | None | The dataset's own word numbers in `records.tsv` |
| Control | None | The same text with its word order reversed |

**How independent is it?** The code, alignment and word lists are separate. The data are the same, and I had read choice.py before writing it. It can catch errors of method. It cannot catch an error in the electronic text.

### Spelling or a different word?

| `kind` in changes.tsv | Meaning | Treat as |
|---|---|---|
| `marks` | Vowel signs, joiners or punctuation. `vowels_clash` marks conflicting signs | Editorial, unless they clash |
| `letter_code` | The same letter with another character code | Digital only |
| `spelling` | Hamza, final ya or ta marbuta | Usually editorial. The words are shown because grammar can depend on them |
| `division` | Word spacing | Editorial |
| `conjunction` | و or ف added, dropped or exchanged | A small textual variant |
| `ending` | Same stem, another ending. `address` says if "you" is involved | Grammatical |
| `added`, `omitted` | Words with no counterpart | Lexical |
| `replaced` | Different words in one place. `similar` means they look alike | Lexical, but check `similar` for misprints |

`address` is `person`, `called` (the word after a call is replaced) or `possible`. The last needs a reader, since a plural verb can be a command or a past tense. `called` can be wrong in Persian, where يا often means "or".

### Rules fixed in advance

* `CHECKED` requires, for each version, 10 equal words in its named paragraph and at least twice the score of the reversed text. Otherwise the answer is `CANNOT_CHECK`.
* With choice.py's output as a third argument, the result is `AGREES` only if there is no dispute over word placement, address changes, or words that stand alone. Otherwise it is `DIFFERS`, with every disputed coordinate.
* Three lists do not affect that verdict: `one_word_for_choice_two_here`, `address_for_a_reader` and `pairs_beyond_the_other_range`. The last covers words at the edges, where one method simply starts or stops sooner.
* A disagreement is settled by reading the place. Neither script is presumed right.

## How far do the historical inferences go?

| Claim | Support from these scripts |
|---|---|
| The electronic texts differ at a given place | **Good**, if the place is `firm` and the difference is lexical |
| The passage is shared, not chance similarity | **Good**, if the score is far above the reversed text |
| One version speaks to someone else | **Moderate.** Needs a reading of the sentence, and the recipient from another source |
| One text depends on the other | **Weak.** Both may draw on a third text or a lost version |
| BH00223 came first | **None.** choice.py reads no dates. "Hub" and "changed" are labels |
| The author made the change | **None.** A secretary, copyist or editor could have |
| The change was meant as guidance for reading | **None** |

**Three texts cannot show direction by themselves.** `threeway.tsv` says which one stands alone at each place. It cannot say which one moved. Direction needs a dated witness, or a statement in the text. [two.md](../one-volume/README.md) reports that BH00653 contains an explicit instruction to recite again. If confirmed at a coordinate, that sentence is better evidence of dependence than any count here.

`check.json` copies the catalogue's dates as given. An absent or estimated date leaves the order open.

### Keep three explanations apart

Each has a prediction fixed now and a result that would count against it.

| Explanation | Prediction | Against it |
|---|---|---|
| **Literary dependence**: both later texts recite BH00223 separately | No `firm` lexical place where BH00223 stands alone | Any such place that is `firm` in `changes.tsv` for both versions. It suggests a common intermediate, another version, or an error in the BH00223 file. One small shared word is weak evidence, a shared phrase is strong |
| **Editorial convention** | The difference is `marks`, `letter_code`, `spelling` or `division`, or it disappears in the official Library text or a manuscript | It remains, as a different word, in a separately made witness |
| **Novelty** | Added wording has no parallel in the rest of the collection | Any parallel, including in ‘Abdu’l-Bahá’s texts. No parallel means only "not found here" |

The trio is **one case**. Its places are not independent of each other, so no p-value should be attached to them. two.md also shows that the Inventory and the Library divide paragraphs differently. A coordinate therefore belongs to this edition.

## Holdouts: a decision needed before choice.py runs

A full run leaves no unseen material for confirmation. Choose one and record it first:

1. **Reserve a split (recommended).** Give the script a RAW folder whose `records.csv` leaves out the held families but keeps the three known ones. The code skips text not listed there (line 243). Two costs follow. Passages shared with a held family are lost. The 12-family limit also counts only visible families, so more formulae may pass.
2. **Run everything once.** The result is then exploratory. Confirmation would need other material.

check.py can run now. It reads only the known case, and it prints that case's split numbers.

If a split is reserved, run the unchanged script on it once. Success means the same answer as the first run. `TOO_FEW` is not a replication.

## Running

```sh
python3 -B check.py  RAW OUT_CHECK
python3 -B choice.py RAW OUT_CHOICE
python3 -B check.py  RAW OUT_COMPARE OUT_CHOICE
```

For choice.py, RAW is the reduced folder if a split is reserved. check.py needs a new or empty output folder. It begins with an invented case worked out by hand and stops if any answer differs. Time and memory have not been measured.

| File | Contents | Wording |
|---|---|---|
| `check.json` | Status, texts, catalogue fields, counts, comparison | None from the passages |
| `changes.tsv` | Every difference between ¶16 and each version | Differing words only, up to six, or four from a longer run |
| `threeway.tsv` | Every place where the three are not all alike, and which stands alone | The same |

**choice.py exports more.** `pilot.tsv` holds all of ¶16, and `sites.tsv` and `reading.tsv` include surrounding words. Share `choice.json`, `cases.csv` and `trios.csv` instead. `choice.json` contains single words from the known case.

Places are `paragraph:column`, starting at 1, in both scripts. A separate و takes a column but is joined to the next word for comparison.

## Reading order

1. In `check.json`: `status`, `families_distinct`, then `hub_words_before_range` and `hub_words_after_range`. Words outside the range were not matched, which is not the same as omitted.
2. `three_way.places`. Look first at `words` where BH00223 stands alone.
3. The `firm` lexical rows in `changes.tsv`, read in their sentences.
4. Only then the answer in `choice.json`.

## Limits

* Paraphrase, moved wording and a second recitation of ¶16 elsewhere in the same text are missed. check.py reports one best stretch per version.
* Quotation between the Báb and Bahá’u’lláh is outside choice.py, which compares only within one author (line 561).
* Many second-person verbs carry no visible "you" and are missed by both scripts.
* The language labels are approximate, and they decide how يا and ای are read in choice.py.
* A rule changed after these results needs new material.
