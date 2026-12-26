# Does counting a detached waw as its own word decide the result?

Written before any joined path was generated. The folder held no source data, so nothing below reports an outcome. The [script](test.py) has not been run by its author.

This is a sensitivity check on [paths already searched and read](../unbroken-steps/README.md). It is **not a new independent test**. It uses the same instructions, the same receiving places and an inscription already chosen for study.

## The question

The original procedure counts every written token. Where the conjunction و stands alone, it uses up a count and can be selected by itself. Where it is written against the next word, it does neither. A path of hundreds of words can therefore land elsewhere because of spacing alone. If attached waw is counted consistently, which paths still have room, and do any become readable that were not, beyond what a rearrangement of the same steps gains?

## What supports this, and what does not

| Kind | Statement |
|---|---|
| Evidence in this folder | Several earlier results depended on word division (map series 17, 202, 211 and 264). The Íqán check at route 88 compared two texts "under the same tokenization", so it did not test this choice. |
| Background knowledge, not checked here | Arabic normally attaches the conjunction. Persian print normally separates it. Spacing in a transcription may be an editor's or typist's choice. |
| Convention adopted here | Attached waw is counted the same way in both languages. For Persian, including BH00002, this is a uniform treatment and not a claim about correct spelling. |
| Conjecture | That values in one text are meant to count words in another. [The earlier plan](../inscription-strips/plan.md) says this use is unattested. Nothing here bears on it. |

A receiving text that fits better under one spacing would not show that either spacing was intended.

## Already seen

* The first screen of 9,257 openings marked 29 originals and 38 rearrangements. No original opening received two clear readings.
* All 19 openings that begin 30, 30, 5, 1, 30, 1 were rejected. The six occur in 81 openings in 15 receiving works, all drawing on one inscription.
* Route 88 into BH00002 ¶29 was picked out **because** it was a near miss. It starts one letter before the six.
* The words on the joined paths have not been seen by the author of this plan. Earlier plans excluded attaching conjunctions.

## The one normalization

A detached waw is a receiving token whose `normalized_word` in the existing index is exactly و. Attach it to the next token in the same paragraph and count the two as one unit.

* Several in a row attach together to the next word. One that ends a paragraph stays as its own unit. Nothing crosses a paragraph end.
* Nothing else changes. No attached waw is split, because an initial و may belong to the word and a rule cannot tell. No other particle is joined.
* A waw named as a letter is joined too. The rule cannot recognize it.
* On the **supplying** side nothing changes: source work, paragraph, word, values and step order all stay as recorded. A detached waw there still supplies 6. The receiving work and paragraph also stay fixed.
* Joined words are shown as written, with no space between waw and the next word.

Invented example. Tokens `A و B و و C` become the units `A`, `وB`, `ووC`. Steps 2, 1 select tokens 2 and 3 (`و`, `B`) before joining and units 2 and 3 (`وB`, `ووC`) after it.

## Leaving the end

Use every row of the pinned table with room for 18 selections, 9,257 in all. First replay each original path exactly. Then recount with the original limits: twelve selections inside the paragraph, eighteen inside the work, positions saved up to 24. No wraparound, restart or shortened step.

| Outcome | Meaning |
|---|---|
| kept | Both limits still met |
| left paragraph | One of the first twelve falls beyond the paragraph. The first such step is recorded. |
| left work | Twelve fit in the paragraph but fewer than eighteen fit in the work. The first such step is recorded. |

Joining can only shorten a paragraph or the rest of a work. **Room can be lost and never gained.** The script checks this, but a zero there is arithmetic and not a finding. A lost path is untested for language. It is not a rejected reading.

For kept paths, record how many of the twelve selections still contain the original token, the first step that differs, and the shift at step twelve.

## The two tracked groups

**BH00002 ¶29.** Find the printed path by its place and its eighteen steps. Its original offsets are 1, 31, 61, 66, 67, 97, 98, 198, 202, 262, 263, 293, 294, 364, 394, 404, 506, 572. Report its joined positions or where it leaves. Coordinates of any other route into this paragraph are listed, and those routes are read only if they begin with the six.

**30, 30, 5, 1, 30, 1.** List all 81 openings containing the six, under both countings, including any that lose room. Only the 19 that begin with it go to readers. The script expects 19, 81 and 15 receiving works. If a count differs it writes no cards, and the difference must be explained first.

Steps 17 and 18 of the printed path come from a second representation of letters already used. A path starting one letter later in the same band reaches it at step 16. We keep the original sequence. Any reading that depends on those steps must say so.

## Matched comparison

Each opening keeps its [existing rival](../unbroken-steps/screen.py): the first step and all steps of one stay in place, and the other steps of the first twelve are permuted by the same digest. Order and rival have the same first and last selections, the same adjacent runs, the same continuation and the same loss of room. Neither can gain an advantage by fitting more often.

This matters because attaching waw may make any selection sound more connected. A gain for the original order counts only against the gain for its rival.

## The smallest useful read

**Selection makes old votes unusable as the baseline.** The 19 were all rejected, so against those votes a change could only look like a gain. Route 88 was chosen for a favourable reading, so a fresh reading may well be worse whatever the counting. Reader thresholds also moved: clear marks on identical six-word inputs went from 162 to 302. All four versions are therefore read afresh together.

* **Cases.** The 19 and the printed path, if still *kept*. Identical openings at one place are one case. At most 20.
* **Four versions of each.** Detached order, detached rival, joined order, joined rival. Twelve words only.
* **Two decks.** One gets the detached order and joined rival of a case, the other gets the remaining two. Alternate cases swap decks. No reader sees both decks.
* **Controls.** Eight continuous passages and eight shuffled ones per deck, from the same receiving paragraphs and in joined spelling. A passage and its shuffle go to different decks.
* **Readers.** Two per deck, working separately, given only `instructions.txt` and their deck. Four readings of at most 56 cards each. People who read both languages are preferable. If AI sessions are used, label them so.

Fewer versions would leave either the spelling change or the step order without a comparison. More sites would repeat a search already done.

A reading is usable if it marks at least six of its eight continuous controls clear and at most one of its eight shuffled controls clear. Replace a failing reader once and keep both sets. If the replacement fails, report the read as uninformative. A missing answer is missing, not a rejection.

## What will be counted

A version **passes** only if both readers mark it *clear* through word twelve. This is the only threshold used for conclusions. Publish all other marks beside it.

| Count of cases | Original order | Rival |
|---|---:|---:|
| Pass detached / joined | | |
| Gain: joined passes, detached does not | | |
| Loss: detached passes, joined does not | | |

| Joined counting only | Cases |
|---|---:|
| Order passes, rival does not | |
| Rival passes, order does not | |
| Both / neither | |

Show BH00002 ¶29 on its own line as well as in the total.

The read is small. Even if cases were independent, a two-sided sign comparison would need six differences all in one direction to fall below .05 (.031). Five give .063. If none of 20 independent cases passed, a true rate up to about 14% would remain compatible at the 95% level. These cases share an inscription and some receiving works, so both figures are optimistic. They describe the limits of the design. No significance claim will be made.

## What happens next

1. **No joined original passes.** Report that this change of counting did not rescue the tested openings. Stop.
2. **Some pass, but no more than their rivals.** Report the gain as an effect of joining or of the readers. Do not present the words as a lead.
3. **More originals than rivals pass.** Treat each passing original as a lead only if both readers agree on who does what. Then open words 13–18 for that case and give the order and rival, each with the shared continuation, to two new readers. Words 19–24 stay unread; the script gives only their positions. Check the source context, especially any omitted negative. Even a success here would need other material before supporting the procedure.

There is one run and one read. No second spelling, start, threshold or group will be added after the results. A later idea belongs in a separate plan that cites this one as prior exposure.

Conclusions apply to this normalization at these places. They do not cover other word divisions, editions, manuscripts or methods, and they say nothing about intention, authorship or authority.

## Run

```sh
python3 -B test.py RAW OUT
```

`RAW/sites.csv.gz` is required and must match the digest in [the first plan](../unbroken-steps/plan.md). `records.csv` is not used. The run stops if an original path fails to replay or if results already exist in `OUT`.

| Output | Contents |
|---|---|
| `checks.csv` | Expected and observed counts, number of waws joined |
| `paths.csv` | All 9,257 outcomes, without words |
| `counts.csv`, `exits.csv` | Losses by group and language, and the step where each path stops |
| `focus.csv` | Positions for the 81 and for BH00002 ¶29, under both countings and orders |
| `waw_forms.csv` | Written forms matched as waw, and similar forms not matched |
| `read/` | Instructions and two decks, the only files for readers |
| `hold/` | Card key and words 13–18. Keep closed until all marks are saved. |

Look at `waw_forms.csv` before the decks go out. If the index missed or wrongly matched many forms, report it as a limit. Do not adjust the rule.

## Record

| Item | Entry |
|---|---|
| Date run, input digests | |
| Checks | |
| Kept / left paragraph / left work: all, the 81, the 19, BH00002 ¶29 | |
| Cases read, readers and type, control results | |
| Gains, losses and matched counts | |
| Departures from this plan | |
