# After "and by Thy…", how much longer is the wait?

This follows the last suggestion in `review.md`. It was written before any result was seen. **I could not run code, so `run.py` is untested, including its own checks.**

## What can be answered

أسألك برحمتك **و بجودك** أن تغفر لي · "I ask Thee by Thy mercy **and by Thy bounty** to forgive me"
أسألك برحمتك **و جودك** أن تغفر لي · "I ask Thee by Thy mercy **and Thy bounty** to forgive me"

These sentences are mine, not quotations. They share the same verb, the same "and" and the same number of words before it. They part at the next word, where one repeats the preposition بـ.

- **Can be estimated:** having read that far, how many more words should a reader expect before the request? Does the repeated "by" change the number?
- **Cannot be identified:** whether the by-phrase *keeps* the request open. A writer who has planned a long petition has more room for by-phrases. A text in which the phrase adds five words can be identical, word for word, to one in which the writer had already planned five more. No count from these files can separate the two.

So this is a description of what readers meet, measured in words.

## The comparison

For each asking verb with its own by-phrase, find the **first "and"** (و or ثم, written as a separate word) within 64 words, before any request or returning verb. Then look at the next word.

- **Case:** it is a by-word, as in "and by Thy bounty".
- **Comparator:** it is any other word, as in "and Thy bounty".

In the main comparison, a case and its comparators must agree on four things:

1. the number of words from the verb to the "and", exactly
2. which "and" it is
3. the kind of noun: "Thy…", "the…" or "who…", with any بـ removed
4. whether a relative word such as الذي has already appeared

**The wait** runs from the word after "and" to the start of the request. It is followed for 32 words. If no request comes in that time, or another asking verb or the paragraph's end comes first, it counts as 32.

**The result** is the average, over matched cases, of the case's wait minus the mean wait of its comparators. The waits on both sides are reported with it. A positive number means that the request comes later after "and by".

I use the wait because *whether* a request comes hardly varies. `review.md` found that 346 of 353 carried joins that were still open reached one.

## The four concerns

| Concern | What is done | What remains |
|---|---|---|
| Conditioning on the future | A verb enters on the words up to the one after "and". By-words are recognised from that word alone, although `study.py` also looks at the next. Comparators may add a by-phrase later. | None in who is compared. Recognising a request needs the word after أن, but that is the outcome. |
| Choice of distance | Exact distance, with no bands. Cases without a comparator are counted, and their mean wait is given. | The result describes matched cases only. |
| Several looks at one act | Each verb is looked at once, at its first "and". Intervals resample whole works. | One work can supply several verbs, so each work is also left out in turn. |
| Different lexical material | Matching on kind of noun and relative clause. Each word is left out in turn, together with its بـ form. The commonest words on each side are listed. | Two nouns of the same kind can still lead to different phrases. |

## What the comparison group changes

The same cases are set against four groups:

| Group | What it shows |
|---|---|
| Any petition still open at the same distance, with no by-phrase added yet | The literal suggestion in `review.md`. Many of these are in mid-phrase, so like is not compared with like. One verb may serve at several distances. |
| "And" + another word, any distance | The unadjusted difference |
| The same, at the same distance | What distance accounted for |
| The same, with kind and clause also equal (**main**) | What the choice of words accounted for |

If the first group shows a longer wait and the main one does not, continuing with "and" is what goes with the wait, and repeating "by" tells a reader nothing more. If the first shows no longer wait either, the idea in `review.md` fails in its own terms.

## Reading the result

The unit of interest is **three words**, the length of one more short by-phrase such as و بنور وجهك. The rule is applied once per author, to both parts together. Bahá'u'lláh is the main case, because the earlier tables show few added by-phrases for the Báb and very few for 'Abdu'l-Bahá.

| Main difference and its 95% interval | Reading |
|---|---|
| under 30 looks or 10 works on either side | too few to say |
| 3 words or more, interval above zero | longer wait after "and by" |
| −3 words or less, interval below zero | shorter wait: against the idea |
| interval wholly between −3 and +3 | no difference as large as three words |
| anything else | unclear |

No p-value is calculated. Six variations are reported and do not alter the reading: 16 or 64 words of follow-up, letting a returning verb pass, stopping at the paragraph's end, the cell weights of `study.py`, and every kind of word matched on distance only.

If leaving out one work or one word would change the reading, the result should be described as belonging to that work or formula.

## Evidence and analogy

- **Evidence:** word positions, spellings, counts and waits in these transcriptions.
- **Analogy:** "open", "waiting" and "at risk". They come from studies of how long things last. A petition does not literally wait, and the figures do not show what a writer intended or a listener felt.
- This is a study of ordinary grammar. It produces no new reading and says nothing about doctrine.

## Checks on invented text

`run.py` stops before opening the collection if any of these fails.

**Reading.** Ten constructed sentences must be read as expected, along with the nine in `study.py`.

**Six petitions by hand.** The "and" at issue comes two words after the verb.

| Petition | Wait from word 3 | Role |
|---|---:|---|
| "and by Thy bounty" at word 2 | 3 | the matched case |
| "and Thy bounty" at word 2 | 2 | its comparator; also still open |
| "and by" later, at word 4 | 3 | still open at word 2, so it must be kept |
| no "and", request at word 6 | 3 | still open |
| no "and", request at word 10 | 7 | still open |
| request at word 2 | – | already complete, so excluded |

The main difference must be 3 − 2 = **1**. Against any open petition it must be 3 − (2+3+3+7)/4 = **−0.75**. Dropping the third petition because of what it does later would give −1.

**A larger set with a known effect.** Here "and by" tends to come early and to prefer "the" to "Thy". An early "and" adds 8 words to the wait and "the" adds 4. "And by" has each of these features in 3/4 of petitions, and the comparators in 1/4.

| Difference | "And by" adds nothing | "And by" adds five |
|---|---:|---:|
| any distance: 8×½ + 4×½ | 6 | 11 |
| same distance: 4×½ | 2 | 7 |
| main | **0** | **5** |

These answers come from the recipe, not from a run. They test the arithmetic and the matching. They do not test the intervals, or whether the spelling rules suit real prose.

## Known material and a later test

**Everything in this collection is now known material.** The split into initial and reserved parts was used up by the earlier test. Before writing this I had read `study.py`, `plan.md`, `review.md`, both summaries, the first 329 rows of the initial positions and the first 199 of the reserved. Those rows show how soon requests follow added by-phrases. They do not show the comparators' waits. I may also have met published prayers in training. The two parts are reported separately only to show whether they agree, and that agreement is not a replication.

An independent test needs works from outside this collection:

1. Run this program on the known material. Record any later change of rule in a new file, and leave this one as it is.
2. Before opening new text, write a dated prediction: author, direction, expected difference in words, and what would count against it.
3. List the new works from a published edition by a rule that does not depend on their wording. Exclude anything with a record or a parallel passage here. The six set-aside works do not qualify, because they were discussed as examples.
4. Judge the size needed from this run. The interval narrows roughly with the square root of the number of matched cases, and should reach no more than about three words either side.
5. Put the new works in the same two-file format, in any of splits 0–4, and run the same `run.py` once. Its `status` line and earlier verb counts refer to this collection and should be ignored there.

Independent copies of one prayer, with and without the repeated بـ, would be a different and closer kind of evidence. I have not seen any in these files.

## Running it

    python3 -B run.py RAW OUT

It uses Python 3.9 or later, the standard library and the local `study.py`. OUT must be new or empty.

| File | Contents |
|---|---|
| `summary.json` | all results, the fate of every asking verb, unmatched cases, fingerprints of the two source files |
| `verbs.csv` | one row per asking verb by coordinates, including those never compared |
| `examples.csv` | up to six matched pairs per author, chosen by hash, by coordinates only |
| `checks.json` | expected and found values for the invented text |

The number of asking verbs is compared with the earlier runs (3,118 and 2,233 for Bahá'u'lláh). A mismatch is reported and would mean that the source files or the reading differ. Passages found in both parts are counted once here.

## Limits

- The rules read spelling. A request made by an imperative or a noun is missed, and some verbs ending in ك will pass as "Thy…" nouns.
- "And by" written as one word is set aside and counted, because a joined و cannot be told safely from a root letter in other words. This affects the Báb more. In both of Bahá'u'lláh's summaries, the thirty commonest added by-phrases all have a separate و.
- By-words such as و بنور, whose noun is neither "the…" nor "Thy…", are left out of the main comparison and reported under "other".
- Only the first "and" is studied. Later additions in long series need a separate question.
- Exact matching may leave few pairs at long distances. The counts will show this.
