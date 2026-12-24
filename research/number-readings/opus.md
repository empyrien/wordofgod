# What Claude chose before seeing the numbers

**Six of 24 proposals have a numerical source. None of the continuations passed both readers.** Two separate Claude Code sessions received numbered Arabic or Persian words and constraints on possible gaps, with no list of source sequences. Their job was to form thoughts by omission. A program then looked up every resulting sequence of distances. Other models judged the readings without knowing which were controls.

[Instructions and plan](opus-plan.md) · [Assigned paragraphs](opus-sample/targets.csv) · [Arabic proposals](opus-sample/east.psv) · [Persian proposals](opus-sample/west.psv) · [Frozen positions](opus-sample/frozen.csv) · [Search counts](opus-counts/starts.csv)

## One exact match

Starting with [BH00039 ¶30](https://portlandiator.github.io/PI_browser/?id=BH00039&paragraph=30&lang=original), Claude selected this opening.

| Selected Arabic | بکلمتک | العلیا | ارتفعت | مقامات | المقبلین |
|---|---|---|---|---|---|
| Position | 4 | 5 | 11 | 12 | 21 |
| Difference | 4 | 1 | 6 | 1 | 9 |
| Letter in the other work | د | ا | و | ا | ط |

“By Thy most exalted word the stations of those who draw near were raised.” This English rendering describes an editorial selection.

The only exact location is [BB00019 ¶133](https://portlandiator.github.io/PI_browser/?id=BB00019&paragraph=133&lang=original), beginning in word 46 at letter 5 in **محمودا و اطرح**. The next letters supply **200 8 500 30 500 1**. Continue from 21. The new word numbers are **221, 229, 729, 759, 1259, 1260**. They give **الوری و انّک اراد علی ما**. The transition from the second person to **اراد** does not form a clear clause here. Both masked readers rejected the join.

## A pair of parallel passages

Claude's Persian selection **اتّفاق ثبت شده نه نفاق** (“unity has been recorded, not discord”) in [BH00140 ¶14](https://portlandiator.github.io/PI_browser/?id=BH00140&paragraph=14&lang=original) requires **6 8 1 8 10**. Two sources continue alike for eight more steps.

* [BH00032 ¶1](https://portlandiator.github.io/PI_browser/?id=BH00032&paragraph=1&lang=original) continues with a verb for quickening.
* [BH00071 ¶56](https://portlandiator.github.io/PI_browser/?id=BH00071&paragraph=56&lang=original) addresses someone who will breathe.

The correspondences arise from **روحاً حیّاً حیواناً** and a following lām of purpose. Verb forms with different subjects then give **10** and **400**. Both routes had already supplied **گردد مقام و آثار طبیعت اتّفاق**. Neither produced a clear thought across that join. Repeated language explains the matching distances and makes the two cases dependent. [Claude's separate grammatical assessment](first-consult/parallel.md)

## How often did the rule work?

| Test | Submitted order | Reordered steps |
|---|---:|---:|
| Opening judged clear twice | 18 / 24 | 5 / 24 |
| Opening with at least one exact occurrence among letters | 6 / 24 | 2 / 24 |
| Opening with at least one occurrence among full word totals | 0 / 24 | 0 / 24 |
| Whole reading clear twice after six additional steps | 0 / 44 | 0 / 44 |
| Whole reading clear twice after twelve additional steps | 0 / 49 | 0 / 49 |

The six matches comprised four five-word and two six-word selections. Four matched at least one BB record. Their 49 sources yielded 44 different continuations at six extra steps and 49 at twelve. In the last two rows the control changes only the added steps. No supplied continuation received even two “clear or uncertain” judgments. The same two readers accepted 16/18 and 18/18 intact examples at the two lengths. [Every comparison](opus-counts/pairs.csv) · [Summary](opus-counts/summary.csv) · [Independent archive check](opus-crosscheck.csv)

## Claude’s other assignments in this series

Claude Code was asked for Opus 5.6 at maximum effort. Its local CLI emitted an unrecognized-model diagnostic on this installation. The successful response metadata identified **claude-opus-5-6**. This identifies what the service reported. It cannot verify the underlying weights. No private workspace, application access or repository credentials were required for the assignments. The plain prompts, positions, output records and hashes are retained. Session metadata stays out of the repository.

| Role | Returned | Where to check |
|---|---:|---|
| Compose the first 24 selections | 2 | [Checks](opus-sample/checks.csv) |
| Examine statistical comparisons, parallel expressions and whose words are being counted | 4 | [Questions, answers and status](first-consult/) |
| Compose 48 more selections for two different counting rules | 4 | [Checks](land-sample/checks.csv) |
| Read Arabic and Persian candidates for grammar | 2 | [Masked items and answers](land-opus/) |
| Propose 54 openings in nine further passages | 3 | [Checks](return-sample/checks.csv) |
| Review six framed candidates, controls and the effect of a missing verb | 3 | [Follow-up assessments](return-opus/) |
| Assess five repetitions of the Persian pronoun خود in context | 1 | [Persian contexts](land-pronoun/violet.md) |
| Read seventeen isolated endings and twelve controls | 1 | [Isolated readings](tail-answers/terrace.psv) |
| Read the complete five-term example, its comparison and the next six words separately | 2 | [First example](lists-opus/) |
| Assess the strongest new list readings in either order and their continuations | 2 | [Independent grammar assessments](lists-grammar/) |
| Review the distinct seven-word endings alongside control readings | 1 | [Grammar check](orders-grammar/reed.md) |
| Read three contexts for علم and audit the paired acceptance counts separately | 2 | [Language and arithmetic reviews](orders-consult/) |
| Compare the two programs for the reverse lookup | 1 | [Code review](orders-consult/coverage.md) |

That is **28 completed assignments** in these studies, including nine composition sessions for 126 proposed openings. The code review reports both Opus 5.6 and 4.8 in its usage metadata. One [additional design request](orders-consult/README.md) returned only a partial proposal. Four additional earlier assignments returned no answer, recorded as refusals. Neither the partial design nor the missing judgments count as evidence. Separate sessions using one model family can share errors. None of these reviews is a substitute for a qualified human reader.

[Compare the first editor](first.md) · [Try common whole-word values](whole-words.md) · [Switch to letter positions](land.md) · [Repeat the calculations](first-reproduce.md)
