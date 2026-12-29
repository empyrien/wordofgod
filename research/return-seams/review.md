# Review: broken sentences resumed elsewhere

Written before any result was seen. I had READING.md, seam.md and seam.py, and no source text, so I tried no reading myself. [hard.py](hard.py) has not been run.

## Conclusion

The fixed study can show that **wording around a repeated phrase tends to return to an earlier subject**. It cannot show that a sentence was broken, because nothing in it tests whether the text stops making sense at the first copy. A separate check is warranted.

    A | phrase | D1 ... D2 | phrase | B

The proposed reading joins A to B. That join is always fluent, since both sides are the author's own words beside the same phrase. So is joining D2 to D1, which runs backwards and cannot be a resumption.

## What the fixed study leaves open

1. **The break is never measured.** The score compares A–B with A–D2 and D1–B (`seam.py:318-326`). It ignores A–D1, the words that really come next. If A runs on well into D1, nothing was interrupted.
2. **A simple reversal looks like a return.** Suppose a word stands before the phrase once and after it the next time. That raises A–B, but it raises D1–D2 just as often. D1–D2 is never scored.
3. **The estimate of accidental listings uses the wrong pairs.** A–D2 and D1–B (`seam.py:475`) lie on the same side of the phrase, so they detect parallel phrasing.
4. **Stock phrases are not an otherwise identical control**, as seam.md says. They probably come from different genres, such as prayers. A control inside the same passage avoids this.
5. **The verdict concerns a habit.** If one seam in twenty were a real return, the average could be about a twentieth of the planted effect, and the verdict could be “not supported” (`seam.py:758`). That would not rule out individual cases.
6. **Planted interruptions may be too easy.** They come from anywhere in the record. A real digression is often about a neighbouring subject.
7. **The best-known grammatical form is excluded.** Arabic can repeat an opening word after a long clause and only then complete it. Qur’an 2:89 (ولما جاءهم … فلما جاءهم) is a standard example, with roughly 14 words between. I cite it from memory, so check it. The study needs four repeated words and a gap of 40. A null result says nothing about this form.

**Holdout.** One run of seam.py scores both parts. Until the holdout is opened, show only the fields named `part_one`, the “part one” rows of `grid.csv`, and the rows of `returns.csv` marked `one`. The overall decision, pooled figures and `witnesses.csv` include part two, and `packet.csv` is drawn entirely from it.

## The hard control: the author's real next words

Give a reader the opening, A plus the phrase, and two continuations in random order. One is what the author actually wrote next (D1). The other is what follows the second copy (B). Using the invented example in seam.md:

> The ferry was tied below the mill, and the old rope held fast …
> **X** Taxes on bridges were high that year.
> **Y** though the ferry pulled at it all night.

A resumption has to beat the real text. If both continuations seem acceptable, the fluency came from the phrase.

One bias remains. Cases are listed because A and B share words, which could draw a reader to B. So the packet includes **loop** cases chosen by the mirror-image rule: the opening is D2 plus the phrase, the real next words are B, and the tempting rival is D1. The attraction of shared words is the same, but resumption is impossible.

## What hard.py measures

`python3 -B hard.py RAW OUT` scores splits 0–2 only. Adding `open-holdout` scores splits 3–4 only. OUT must be new or empty.

| Measure | A real return predicts |
|---|---|
| `going_back`: A–B overlap minus D1–D2 overlap | Above ordinary places in the same record |
| `going_on`: overlap of each copy's left side with its real next words | Below ordinary places |
| `cases`: seams where only one splice shares words | More returns than loops |

**Check on known prose.** Continuous passages by the same authors are cut open and interrupted by the passage right beside them. If these are not recognized on both measures, the verdict is “too weak”.

| Verdict | What may be said |
|---|---|
| Return across a weak join | On average the subject returns and the text is less continuous at the phrase. Broken sentences are possible |
| Return without a break | A subject is taken up again. No evidence of broken sentences |
| Boundary only | The phrase tends to stand where the subject changes |
| No habit detected | Quote the upper limit of `share_like_known_returns`. Individual cases remain possible |
| Too weak, or could not test | Nothing either way |

Before anyone reads the list, check `estimated_accidental_share`. At 0.5 or more, treat `cases.csv` as passages to sample, not as finds.

## Reader test

Someone who will not judge extracts the written forms from `packet.csv`. Two readers of Arabic and Persian work separately, without `cases.csv` or the key.

1. Seeing only the opening: is its last sentence finished?
2. Seeing X and Y: which carries it on? X, Y, both or neither. Give a literal reading and the reason.

Count an item only when both readers agree.

* **Can readers do it?** They should choose the real next words in at least 15 of 20 `plain` items. Guessing between two would do that about 2% of the time.
* **Is there a return?** Compare how often the rival is chosen in `return` and `loop` items, by Fisher's exact test at 5%. With 20 of each, 12 against 4 would pass and 8 against 4 would not. With fewer than 15 usable items in either group, report the readings and draw no conclusion.
* **What counts against it?** Similar rates in both groups. Readers are then following shared words.

A single passage deserves follow-up when both readers call the opening unfinished, reject the real next words and choose B.

## Keeping three questions apart

| Question | Evidence | What it cannot settle |
|---|---|---|
| Literary dependence | Shorter copies in `witnesses.csv`, compared with its loop joins. Whether the phrase occurs in other families | Which version came first. An eye-skip and a later insertion leave the same trace |
| Editorial convention | `paragraph_end_at_phrase`. A paragraph end there suggests that an editor saw a pause | What the manuscript shows. A phrase copied twice by mistake also fits |
| Novelty | Whether A–phrase–B already exists as continuous text | All the words are already published. At most the **connection** is new |

None of this bears on authority or on a hidden text.

## Limits of the check

* A phrase may naturally fall at a pause. A weak join is therefore not proof of an unfinished sentence. Only readers can judge that.
* A passage deliberately framed by a repeated phrase looks the same as a return.
* D1 and D2 are closer together than A and B, which favours loops. The averages correct for this. The case count does not, so it leans against the theory.
* Loops run backwards, and a reader may reject one because a pronoun has no antecedent. That is why reasons are recorded.
* `share_like_known_returns` assumes that real returns are as cohesive as continuous prose. If they are looser, the true share is higher.
* The phrase rule and the reduction of words to base forms follow seam.py, so errors there are shared. The code is separate. The shortest gap is 60 words, not 40, so that D1 and D2 never touch.
* Word and phrase frequencies use all splits. No holdout seam is scored or listed until requested.

## Order of work

1. Run both scripts and release part one only.
2. Fix the interpretation in writing.
3. Open the holdout once, with no changes. A habit is supported only if hard.py gives “return across a weak join” in both parts.
4. Treat the short grammatical form in point 7 as a new study with its own plan.
