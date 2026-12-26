# When a quotation stops, does the stopping place matter?

**No answer yet.** The rules and `junction.py` are written, but nothing has been run. RAW was not in this folder and I have not seen any of the passages, including the known example. There are no findings about the texts here.

## Question

An author says "we revealed this before" and repeats part of an earlier address. The repeated part stops, and the earlier address goes on. Two things can be asked about that point:

1. **Relevance.** Do the next words of the *earlier* address bear on the passage that quotes it, more than other places in the same address would?
2. **Direction.** Does the author say, in words, which text to follow next?

An invented example:

> **Later letter:** The harbor is closed. *We said before:* the river remembers the rain ‖ So wait for spring.
>
> **Earlier letter:** The river remembers the rain ‖ and no harbor stays closed after the thaw.

The words after ‖ in the earlier letter answer the later one. That would be a relevant stop. Nothing in the later letter tells the reader to go and look, so there is no direction.

**What is already known.** I was told that BH00018 ¶¶56–57 repeat the opening of BH01109 after its heading, up to the first new sentence. This suggested the question. Both families, and anything sharing eight consecutive words with BH00018 ¶¶55–57, are left out of every count. The example is used only to check that the program finds the right stop, and as one uncounted block for the readers.

## Method

1. **Find shared passages** of 12 or more words between different families. Up to three differing words are passed over if the next five agree, so a spelling variant is not mistaken for a stop.
2. **Keep the announced ones.** Within the 40 words before the passage, the later text must have "before" (قبل after من, از or similar, or سابقا) within six words of a listed verb of saying or revealing. Both texts must be by the same author, the Báb or Bahá’u’lláh.
3. **Mark the stop** in both texts. If a real break lies one or two words earlier, the extra shared words are trimmed and recorded.
4. **Score the 30 words beyond the stop** in the earlier text: the total weight of rare words they share with the later author's own 60 words on each side. Words of the quotation do not score, nor do words inside a shared four-word string.
5. **Rank** that score against three to eight other places in the same earlier text, the nearest that follow the same kind of edge (paragraph end, usual sentence opener, or neither). 0.5 is no better than those places, 1 is best.

### Baseline

Text next to a quotation is often on the same subject, whatever the reason for stopping. Each announced quotation is therefore compared with up to five **ordinary reuses**: shared passages with no listed announcement, by the same author, with the same kind of edge and between half and twice the length. They go through the same steps. The single test asks how often picking one member of each set at random would do as well as the announced one.

### Direction

Only these words count, within eight words of the stop. The subject matter never counts.

| Code | Words | Side to follow |
|---|---|---|
| `TO_WORDS` | الى قوله, الى ان قال, then some words | The earlier text, up to those words. Checked by finding five of them beyond the stop |
| `TO_END` | الى آخر, تا آخر | The earlier text, to its end |
| `CLOSE` | انتهى | Back to the later text |
| `NONE` | None of these | **Not specified** |

These are ordinary conventions of quotation. A stop by itself names neither side. If the later text returns to the earlier one, that is recorded separately with both positions (`RETURNS`).

### Independent cases

Announced quotations in the same host family, or sharing eight consecutive words, count once. Strings found at more than 30 places are treated as formulas and ignored here and in the search. The longest testable one is used for relevance and the first one for direction. If several works contain the quoted passage, the one that agrees longest is the source. The relevance result must also keep its sign without the most frequent source family.

## Running it

```sh
python3 -B junction.py --check
python3 -B junction.py RAW OUT
python3 -B junction.py RAW OUT2 --holdout OUT
```

**The usual two-argument call runs development only.** It never parses the word sequence of a record in splits 3–4, except the two known ones if they are there. The third command opens the holdout, and refuses if the script or inputs have changed or the first run was not usable. Quotations whose group includes a host in splits 0–2 are dropped from it.

Each run first tests the program on invented examples and stops if they fail. OUT must be new or empty. Time and memory have not been measured.

| File | Contents |
|---|---|
| `summary.json` | Answers, checks, counts, settings, hashes. No text |
| `junctions.csv` | Every announced quotation and its comparisons, with positions as `pin:paragraph:word`, counted from 1. No text |
| `key/key.tsv` | What each reading option is. No text |
| `reading/` | The only files with text |

In `junctions.csv`, `host_last` and `source_last` are the stop, and `host_next` and `source_next` are the first words beyond it. `alternative_stops` gives the last word before each comparison window.

## Reading the result

Check these first, in the development run:

- `usable` is true. This needs the known stop to be found at the last word of BH00018 ¶57, and the score to notice relevant words when they are planted (mean rank at least 0.65 over 20 or more cases).
- `known_example.announcement_found` is true. If not, the word list misses the wording that prompted the study, and the result covers only the listed wordings.
- `listed_words_absent_from_index` is short, and `families_on_both_sides` is 0.

Changing a word list or setting after seeing any result makes a new study, which needs new material.

| `answer.stop` | What may be said |
|---|---|
| `NO_DATA` | Fewer than 8 independent cases |
| `NOT_SHOWN` | Announced stops are not shown to be more relevant than ordinary ones. **The idea fails this test** |
| `RELEVANT_NOT_PRECISE` | More relevant (p < .05), but the actual stop ranks first in under half the cases |
| `PRECISE` | More relevant, and the actual stop ranks first in at least half |

| `answer.rule` | What may be said |
|---|---|
| `NO_DATA` | Fewer than 8 independent cases |
| `NOT_STATED` | Fewer than 3 cases have a direction. No literal rule was found for choosing a side |
| `SOMETIMES_STATED` | A direction exists only where the words occur. It cannot be extended to other stops |
| `USUALLY_STATED` | At least half have a direction, and at least 80% of the `TO_WORDS` cases check out |

Compare `direction_in_ordinary_reuse` before calling a direction special to announced quotations.

## Reading the language itself

Shared vocabulary does not show that a passage makes sense. Two readers of Arabic and Persian should work separately, without the key.

1. Open `1-near.tsv`. Each block gives the later author's words just before the quotation, then up to four options of ten words. The quotation is left out, because the earlier text naturally runs on from it and that would give the answer away.
2. For each option, record in `answers.tsv` whether it connects (0 no, 1 possibly, 2 clearly), which words connect, a literal reading and any text recognized. Finish this before the next step.
3. Open `2-beyond.tsv`, which continues each option for up to 20 words, and record the same again.
4. Only then open the key.

The options are the earlier text beyond the stop, another place in that text, a place in a different text, and the later author's own continuation. Announced and ordinary cases are mixed.

**Fixed rule, applied to the second stage of the holdout packet.** A block favors the stop if both readers score `source_next` above `source_elsewhere`, and opposes it if both score it below. Other blocks are undecided. Coherence is supported only if:

- the announced blocks pass a one-sided sign test at .05 (for example, 9 of 10 decided blocks)
- a larger share of announced than ordinary blocks favor the stop
- `host_next` averages above `other_source`. If not, the reading task is too weak to use

For the known example, find the block marked `known_not_counted` in the development key. The readers' notes on it describe that one case, and its `says` value shows whether a direction is stated.

## Four things to keep apart

| Claim | Evidence here | What it does not show |
|---|---|---|
| Literary dependence | The shared words, `literal_words`, `RETURNS` | Which text came first. The announcement and catalogue dates only suggest it, and both may use a third text |
| Editorial convention | `editorial_edges`, direction phrases, paragraph breaks | That the author chose the paragraph break. Editors may have |
| Additional intelligible language | The relevance test and the readers | That a reader was meant to continue there |
| Novelty | None. Every word beyond a stop is already published | At most, that two known passages can be read together |

## Limits

- The word lists are mine and untested. An unlisted announcement is missed and may land among the ordinary reuses, which makes a real difference harder to see.
- "Before" near a verb of saying can refer to something other than the quotation. Check `cue_end` in the development cases.
- Rare shared words can miss a real answer phrased differently, or one in the other language. The word endings are cut crudely.
- An earlier text needs three comparable places outside the quotation, so short Tablets often drop out. `announced_status` shows how many.
- Development sees only pairs with both texts in splits 0–2, so it will find fewer cases than the holdout might.
- Passages by one author quoting the other are counted under `set_aside` and not tested.
