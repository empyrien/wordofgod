# Can a word upstream be answered across a gap?

**Status: plan.** Written before `test.py` has been run on anything. The author read only the notes in this folder and one example row of `records.csv`, saw none of the corpus, and could not run code. No result is forecast here.

## The idea

Most joins between two pieces of prose prove little, because the words on either side of the cut would fit many neighbours. A few joins are different. An earlier word leaves something owing, and only certain later words can pay it. "I ask Thee" expects "that Thou ...". "Although" expects "yet".

We cut at a phrase the work says more than once, go to the next place it says it, and read on from there. The words next to the cut then always read smoothly, because they follow that same phrase in real prose. What remains to be tested is whether the new words answer the word **upstream** of the phrase.

An invented example, with the shared phrase in bold:

| Place in the work | Words |
|---|---|
| paragraph 1 | I ask thee, by the **old harbour** / to open the gate |
| paragraph 4 | they slept by the **old harbour** / that you may rest there |
| paragraph 9 | boats by the **old harbour** / were painted green |

- **Original:** I ask thee, by the old harbour / to open the gate
- **Next return (the candidate):** I ask thee, by the old harbour / that you may rest there
- **Return after next (the control):** I ask thee, by the old harbour / were painted green

All three are equally smooth at the cut. Only "ask" tells them apart.

## What is evidence, and what is analogy

**Evidence from the local notes**

- `gaps.md`: preserving the intact pieces nearly removed the advantage of the original order (9 clear readings against 8 reversed). With both cuts marked, joint acceptance was 2 originals, 2 reversals and 20 intact controls, out of 21 each. A smooth piece says little about a join.
- `petitions.md`: when a request was still to come, writers nearly always reached it (346 of 353 and 13 of 13). Much of the apparent effect of wording was distance.

**Analogy only**

- Petitions show an expectation lasting across *continuous* prose. That it could be answered across a *cut* is our extension.
- Nothing in these notes says that either author intended a repeated phrase as a turning point. The rule is an experiment. A positive result would not show intention.

## Six joins

These are ordinary grammatical expectations, listed by hand. Content words are never scored. `test.py` holds the exact lists.

| Join | Language | Marked word | Counted as an answer |
|---|---|---|---|
| `ask` | Arabic | أسألك، نسألك | أن or بأن, then a word beginning ت, with لا allowed between |
| `as_for` | Arabic | أمّا | ف joined to a listed function word, such as فهو، فإنّ، فقد |
| `relative` | Arabic | الذي، التي | the first listed preposition with a pronoun agrees: به after الذي, بها after التي |
| `although` | Persian | اگرچه، هرچند | ولکن، لکن، ولی، اما |
| `not_but` | Persian | نه | بلکه، بل |
| `must` | Persian | باید، نباید | the first listed finite verb is subjunctive in form |

Matching ignores vowel marks, hamza seats and the Arabic/Persian forms of yāʾ and kāf. Readers always see the written forms.

**An unanswered join is not called ungrammatical.** The lists are incomplete. They miss a request in the third person, and باید with a later bare past stem. Such a card is recorded as "no formal answer", stays in the study, and can still be accepted by readers. Quotations are kept and noted. A strange thought costs nothing.

## Which joins are distinctive?

This is decided on splits 0 and 1 only, using works by Bahá'u'lláh and the Báb. Each work counts once, however many examples it has.

- **Original rate:** how often the answer comes within 16 words after the cut in the original passage.
- **Elsewhere rate:** how often it comes after the same phrase in the two other places, where no such word was waiting.

A join passes if **all** of these hold:

1. at least 15 works;
2. original rate at least 30%;
3. elsewhere rate at most 15%;
4. original rate at least three times the elsewhere rate;
5. original rate more than twice the elsewhere rate in split 0 and in split 1 separately.

The ratio of the two rates measures how much an answer tells us. We also report it for cuts 2-6 and 7-12 words after the marked word, which shows whether it survives distance. A join that fails is reported and dropped from the main test. The limits are judgment calls, fixed now.

## The reading rule

1. Find a marked word. It is still open if neither an answer, a mismatch nor another word of the same kind has followed.
2. Take the first pair of adjacent words after it that meets every condition below. The pair ends 2-12 words after the marked word. Each word has at least two letters, and the two have at least six together.
3. **Next return:** the next later place in the same work with that pair. **Control:** the return after that.
4. Read 16 words from each place, within one paragraph.

Both returns must meet the same conditions:

- the shown passages do not overlap;
- no word of the same kind is already waiting there, looking back up to 64 words in the paragraph;
- the first new word differs from the original's, and the two returns differ from each other.

These conditions treat the two returns alike. Every arm therefore keeps the same opening, intact runs, length and forward direction. Whether a return answers the marked word plays no part in rules 1-4.

## Material

- Only records whose `pin` equals `family`, with language `ar` or `fa`. Records marked `-` are left out and counted.
- Splits 0-1 choose the joins. Splits 2-3 test them and supply the cards. **Split 4 is not used**, because an earlier experiment used it.
- The 26 works named in the local notes are excluded.
- 'Abdu'l-Bahá's works in splits 2-3 are reported separately and never pooled.
- If two works share any complete tested run, only one keeps it. Calibration works take priority. Partial or slightly altered copies can remain.

## The quantitative test

**Main measure.** Use joins that passed, in splits 2-3, where the original does supply an answer after the cut. There we know the word really was waiting. Subtract the control's answer (0 or 1) from the candidate's, average within each work, then across works. The p-value comes from 9,999 random sign changes of whole works, one-sided. The interval comes from resampling works.

The next return is **favoured** only if the difference is at least 10 points and p is at most 0.01. With fewer than 40 works the result is inconclusive. The program reports the difference this sample could probably have detected.

**Unrelated positive control.** The same calculation must detect two ordinary facts that do not involve returns or the six joins:

- the word after Persian خواهد ends in د or ت more often than the word eight places on;
- the word after Arabic لم begins like an imperfect verb more often than the word eight places on.

Each needs 20 works, a 30-point difference and p of at most 0.001. If either fails, no conclusion is drawn from the main test.

**A second check on distance.** The next return is usually nearer than the control, and nearby prose is often parallel. We therefore also compare the return after next with the third return. If that shows a similar drop, ordinary nearness explains the main result. This check can weaken a positive result and cannot rescue a negative one.

## The blind reading

**Choosing.** Up to 30 passages, one per work, from joins that passed and whose original supplies an answer. Works where *at least one* of the two returns formally answers are taken first, because only those can separate the arms. This favours neither return. If places remain, works with no answer in either fill them. Order is fixed by a hash, taking authors and joins in turn. Below 24 passages, the reading is descriptive.

Because of this preference, the share of good cards is **not** the yield of the rule. The unselected rates are in `summary.json`.

If no join passes, the two with the widest gap between original and elsewhere rates supply a descriptive packet, so that there is still language to read. It cannot count as a confirmation.

**Booklets.** Each passage has three versions: original, next return, return after next. They share an opening, so no reader may see two of them. Three booklets rotate the versions, about ten of each per booklet. Use two separate readers per booklet, six in all, who know the register. Record whether readers are people or AI models, and do not mix them in a pair.

Every card marks the waiting word ⟦ ⟧ and the cut ‖, including the originals. Readers copy the words that complete the marked word, judge the join, and give a literal rendering. They may describe any *other* connection they see. They get only their booklet, never this plan.

**Scoring.**

- A join is **accepted** when both readers say yes and copy at least one of the same words from after ‖. Agreement on topic does not count.
- A booklet counts if at least 7 in 10 of its originals are accepted. Otherwise give it once to two new readers before opening the key.
- For each passage, compare the candidate with its control. Ignore passages where both or neither were accepted.

| Passages where only one was accepted | Candidate must win at least |
|---:|---:|
| 5, 6, 7 | all |
| 8 | 7 |
| 9 | 8 |
| 10, 11 | 9 |
| 12, 13 | 10 |
| 14 | 11 |
| 15, 16 | 12 |

These are one-sided exact limits at 5%. Below five there is no verdict. Above 16, calculate the same binomial limit.

**Continuation.** Collect all first answers, then give each reader the continuation for their whole booklet. The same rule is applied again: read on to the next phrase that returns, jump to its next return, and read 16 more words. Originals simply carry on. Ask whether the first thought survives the second cut. Some cards have no continuation under the rule, and say so.

## What to report

**The language comes first.** For every candidate and control that is accepted, show:

1. the original words with the cut visible;
2. both literal renderings, and any disagreement;
3. what is asserted or asked, and where the sense breaks down;
4. what happened in the continuation;
5. whether the wording or the idea is already known, as two separate answers.

If no candidate is accepted, say so. Report readers' "other connections" separately. They are leads for a new plan, not successes here.

| Finding | What it supports |
|---|---|
| Joins pass, next return not favoured | Some joins are informative, and this rule does not use them |
| Next return favoured, readers disagree | A pattern in function words, not a reading |
| Readers favour it, numbers do not | A lead that needs fresh works |
| Both favour it, continuations fail | A local effect of parallel prose is the simpler account |
| Both favour it and continuations hold | Grounds to repeat it on new material. Origin, intention and authority stay open |

## Limits

- The notes report machine searches across all main records, so splits 2-3 are unused by *this* rule, not untouched.
- `petitions.md` helped suggest `ask`. Its high original rate would not be a new finding.
- Language labels are approximate, and Persian works quote Arabic.
- Written forms that look alike can be different words: ولی, نه and اما are examples. The elsewhere rate absorbs some of this noise.
- Works with few repeated phrases never enter, so results lean towards long and formulaic works.

## Running it

```
python3 -B test.py RAW OUT
```

`OUT` must be new or empty. The program uses only the Python 3.9 standard library. It first checks its rules on invented words, and stops if they fail. It reads `records.csv` and `forms.tsv`, and uses `records.tsv` only to compare word counts. `forms-index.tsv` is not needed.

| Output | Who may see it |
|---|---|
| `summary.json` | analysts; counts and results, no source text |
| `readers/booklet-1.txt` to `booklet-3.txt` | one booklet per reader |
| `withheld/continuation-1.txt` to `-3.txt` | the same reader, after the first answers |
| `private/key.tsv` | nobody until the answers are in |
| `private/coordinates.tsv` | same; every tested cut, numbers only |

The order is reproducible from the code, so readers should not have the code either. Any change after a run needs a new plan and new works.
