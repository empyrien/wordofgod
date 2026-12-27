# Reading guide and research checkpoint

**Current conclusion.** There is strong evidence for the Báb’s explicit use of numerical readings of existing language. We have no independently verified passage of previously unknown Arabic or Persian recovered by a fixed rule. No evidence here establishes an inference about future events or technologies. Some work below is a record of unfinished tests, so it should stay separate from public claims.

## The best places to start

1. [A word and the chapter of Unity](tens.md). The Báb expressly links ضرب with the chapter. The next observation is ours in this investigation. العشرات in the named prayer also totals 1,002. Priority is unestablished. One transmitted form of the prayer places that chapter precisely at the stated seventeenth position.
2. [One of 114 chapters](highest.md). The named letters ṣād and qāf fit different scopes. With the chapter visible we noticed the distinction. We then asked how many whole chapters fit the limit of 100. Only one does in the tested editions. We have no evidence of a general instruction to drop an initial command.
3. [The next two parts of the old prayer](after-unity.md). The ordering of the adapted phrases is more interesting than a common stock phrase in isolation. The passage was already in view. Treat this as a proposed source relationship, with no independent prediction of the words.
4. [The diamond](page105.md) and [the incomplete subtraction](whole-phrase.md). The photographs permit direct checks of the proposed arrangements. Record the disagreements and the dependence on word boundaries.
5. [What Claude’s tests actually found](changes.md). Different texts can establish positions for a reading without anyone guessing the intended sentence. Very few substitutions had evidence of grammatical order. The [cup of water](cup.md) shows how even a change of sense can depend on the particular copy.

## Do not count these as discoveries

* [A marked phrase turning up in the other collection](other-cues.md). Only four families contributed to the difference. Even the best possible exact sign test had a one-sided tail of 1/16.
* [A plausible one-word finish](closing.md). The result was 61/63 for changed passages and 60/63 for controls. An unrestricted completion is too easy. The calibrated standard is **sustained intelligible language** without supplying missing words, reordering, or successively trying rules on a favorite specimen. A known target is appropriate for controls but is not a condition on the eventual discovery.
* [The 28-letter answer](kingdom.md). A different six-letter name fits one verse. Length did not pick that name. This does not generalize into directions for finding the next word.

## Where the current work stops

The following are **intermediate tables**. The figures describe the comparison that was run. They do not constitute a new statistical family or the final register of hypotheses.

| Comparison | Result preserved here | Remaining issue |
|---|---|---|
| [Quotations with “station” instead of “reward”](station-plan.md) | [11 full examples in the Bahá’u’lláh panel](data/station-votes.csv). Three read مقاماً and eight ثواباً. Excluding four known cases gives one versus six. Seven new examples fall short of the minimum ten. | A bereavement setting occurs with both words. The only new “station” case also has a reader disagreement. Do not infer the word from the occasion. Check possible common sources and repeated accounts about the Prophet’s sons. |
| [Order across a change of speaker](frame-plan.md) | [Primary comparison](data/frame-counts.csv) with 115 other eligible records. Only 19 gave an ordering of rare phrases, with 11 forward and 8 reverse, one-sided p ≈ 0.324. A **different** comparison allowing common phrases near the change had 53 forward and 20 reverse. | [Exchanging replies](data/frame-exchange.csv) within bands defined by the proportion of Persian function words gave 0.0106 for balance and 0.04 for the forward fraction. The salutation itself can favor the normal order. The [test excluding the salutation](frame-edge-plan.md) has not been run. |
| [A Tablet awaiting dispatch](mail-plan.md) | [Two sets of readings](data/mail-votes.csv) agreed on three affirmative examples out of sixteen, including the known cases. Revealing a text, sending it and receiving it are different events. | [A shared expression](mail-echo-plan.md) cannot identify the contents of an envelope. [The separate enclosure](mail-enclosure.md) needs independent source evidence. |
| [The moon and dates](moon-plan.md) | [Scope comparisons](data/moon-scope.csv) include 13/71,193 two-word positions at the stated written value, five also meeting the second condition in the JSON edition. [Locations](data/moon-citations.csv) preserve alternative spellings and dates. | The two results are coupled by the treatment of alif. Numerical agreement does not by itself date the text or establish an interpretation. |
| [Dawn](dawn-question.md) | [Locations](data/dawn-places.csv), [candidate readings](data/dawn-rivals.csv) and [chapter comparisons](data/dawn-orders.csv) are saved separately from [the handwriting test](dawn-tests.md). | A word in one witness cannot repair another witness by assumption. Finish the collation before interpreting the readings as an instruction. |
| [Numerical instructions](number-setting-plan.md) | [Judgments](data/advice-votes.csv) on 1,623 passages, with a second reading on 1,028. Of these 770 agree on the primary category but just 571 agree including all flags. [Instructions](advice-reader.md). | The first pass is a candidate list. Adjudication is incomplete. Neither reader’s choices are authoritative. |
| [A known vertical text](../vertical-text/fixed.md) | The [two transcriptions](../vertical-text/data/test-agreement.csv) agree on 198 of 204 fragments. The [unaided reader](../vertical-text/data/test-positions.csv) recovers six exact positions, compared with seven by geometry alone. [Limiting the possible starts to two and supplying widths](../vertical-text/data/test-aids.csv) raises recovery to 137. | This control needs real layout information. Do not promote success with position hints to an ability to recover hidden prose in an unmarked edition. |

In the [station table](data/station-votes.csv), D indicates a specific death or bereavement, G a general teaching and X unclear. The two Claude Code readings use the same identifiers in reversed presentation order. Sol judged the same masked passages. The comparison case AB12349 has a distinct ending. The [input locations](data/station-places.csv) include shorter matches. The four cases known when planning must stay separate. The two most important outstanding protocol notes are the [cities](cities-plan.md) and the [six endings](six-endings-plan.md). Do not treat their initial readings as blinded observations.

## Files for a replay

Use the [pinned original-language collection](README.md#replay) and the [Qurʾān editions](kingdom.md). Scripts give positional arguments at the top. Retain any private excerpts locally. Use separate output directories for each series so that a new trial cannot overwrite the historical paperwork.

* [Changes](changes.md#check-the-result) and [cup](cup.md#check-the-result) include shell commands and file comparisons. Both were replayed at this checkpoint.
* Run [station.py](station.py) for the location and count files. The reader votes are historical inputs. [Reader instructions](station-reader.md).
* Run [frame.py](frame.py), [frame_copy.py](frame_copy.py), [frame_exchange.py](frame_exchange.py) in this order, sharing directories. The exchange needs NumPy. Separate the opening and last windows even when they overlap.
* [mail.py](mail.py), [mail_packets.py](mail_packets.py) and [mail_echo.py](mail_echo.py) produce the searches and reading packets. Ratings and votes are archived judgments.
* [moon.py](moon.py), [moon_limits.py](moon_limits.py) and [moon_echo.py](moon_echo.py) produce the numerical and textual series. [dawn.py](dawn.py) and [dawn_numbers.py](dawn_numbers.py) use different inputs.
* [numeral_advice.py](numeral_advice.py) prepares the inventory for the number readings. Blank second-reader cells are unassessed. [Vertical text intake](../vertical-text/intake.md) distinguishes development material from held-out pages.

The preliminary studies still require integration in the main register and source review. A plan, a suggestive pair, a control and an independent replication are four different things. Keep the status of each explicit.
