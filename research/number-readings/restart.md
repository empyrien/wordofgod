# Could the same words come from a different numerical source?

**We found just one passage. It is the passage that suggested the question.** We allowed different occurrences of the Persian words anywhere in the *Kitáb-i-Íqán* and checked every supplying record in the pinned BB and BH collection outside the destination family. We found no second source that could carry the reading forward differently.

[The seven-word fragment](orders.md) · [Plan](restart-plan.md) · [Original readings](lists.md)

## Work backwards without choosing the positions

In this edition of the *Íqán*, **میان** occurs 24 times, **خلق** 30 times, **ظهور** 129 times, **حقیقت** 13 times, **و** 3,578 times, **علم** 121 times and **کتاب** 53 times under the agreed spelling convention. The search allows every one of them. The choice at one step determines which numbers could take us to the next word.

For example, start at **any** occurrence of ظهور. In the source text, take the value of any word. If counting that many more words in the *Íqán* reaches حقیقت, try the value of the next source word. Check the earlier words in the same way, backwards. A second program starts with the first two words of each target string and works forwards from the original archives. Both produce the identical four rows. Each row below covers part of **one** passage in [BH10307 ¶2](https://portlandiator.github.io/PI_browser/?id=BH10307&paragraph=2&lang=original).

| Portion tested | First destination | Consecutive internal distances | Matches among full word values | Other sources |
|---|---:|---|---:|---:|
| Five, from ظهور | 1,703 | 6, 340, 6, 64 | 1 | 0 |
| Six, from میان to علم | 1,584 | 6, 113, 6, 340, 6 | 1 | 0 |
| Seven, including کتاب | 1,584 | 6, 113, 6, 340, 6, 64 | 1 | 0 |
| Complete nine | 1,313 | 6, 265, 6, 113, 6, 340, 6, 64 | 1 | 0 |

A distance of six selects the sixth following word. There are five intervening words. **No source supplied the first position as a single advance immediately before any of the four matches.** We therefore checked whether a longer series immediately preceding the first internal distance would add exactly to the required starting position. All four led back to word 5 in the supplying record, paragraph 2 word 2. Counting begins before the first word of the destination, four words into the supplying record. The source start is a result of the lookup. With positive values there can be at most one such start for each occurrence.

## Keep the whole reading visible

The complete route to the seven includes these words before and after them. Every step remains in order.

* Before — جمیع ظهورات ربّ و و چون جمیع کاذباً صادقاً
* Selected — **میان خلق ظهور حقیقت و علم کتاب**
* Next six — نیامد عهدها هست تزولان آسمان بما

The selection is readable in isolation. The first block contains two consecutive standalone conjunctions and ends with the pair taken from two separate conditions. In the next block, the dual verb **تزولان** lacks a clear pair. The omitted words of the original [*Íqán*](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-iqan/2) supply heaven and earth. A cut chosen after seeing those problems would not be a solution. With no different continuation, no new language assessment was called for.

## Could individual letters do it?

Even before we look at a supplying text, the values available to a single letter constrain which words can be reached. Allow **any** sequence of valid letter values. Start at all 24 occurrences of میان. Four occurrences of خلق are reachable, then one of ظهور, then none of حقیقت. Starting at all 129 occurrences of ظهور instead gives four possible positions for حقیقت, twenty for و, one for علم and none for کتاب. These are counts of distinct possible positions at each step. The [archive scan](audit_restart.py) confirms zero letter matches for all four strings.

## Scope of the negative result

The scan includes 651 BB and 11,660 BH records, 6,120,224 words in total. Blank records supply no steps. It preserves duplicate copies and excludes the family of the destination. All four earlier selections, every preceding position and the eighteen following addresses agree in normalized spelling with the Reference Library text. This is a result about these particular strings, editions, value table, forward direction and counting units. It does not exclude other procedures or unknown words.

The [outside code review](orders-consult/coverage.md) raised two checks on shared conventions. The [replay](orders_replay.py) confirms that both implementations agree on the family assignments for all 12,312 records before exclusion and on all 37 letter values. The first implementation rules out the letter readings by checking all possible letter values. The second scans the archived letters directly.

[Coverage](restart-results/coverage.csv) · [All locations and further steps](restart-results/sites.csv) · [Letter possibilities](restart-results/letters.csv) · [Independent table](restart-audit.csv) · [Reproduce or inspect](first-reproduce.md)
