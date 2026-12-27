# The physician’s reply, readings before opening the catalog key

The [245 masked excerpts](data/physician-cards.csv) have [two readings each](data/physician-votes.csv). No substitutions, omissions or third-round votes. Claude Code read the excerpts in thirteen separate sessions (twelve batches of 19 and one of 17). The Codex readers took alternating sets in three sessions, each reading 81 or 82 excerpts. These comparisons test consistency between two sets of automated readings. They are not 490 independent witnesses. The order and language are intact within each excerpt, including possible clues such as a name and the verbs of correspondence. The inventory identities, locations and date fields were not supplied. The labels below were committed before joining to the key.

The letters in each three-character code stand, in order, for answers to these questions.

1. **A** — Does this report sending or enclosing a communication answering or coming from a physician? A title, unfulfilled promise, mention of a healer or a divine epithet is insufficient.
2. **B** — Is a previous hold released, or is there an order for specific written items to be sent together? A list or mention of multiple letters is insufficient.
3. **C** — Is there a specific request not to forward something until a further communication arrives? General waiting does not count.

Y means explicit, U ambiguous, N absent. We require A and B for **the same transaction** to test the [prediction](physician-plan.md). C can identify the original instruction to wait. Ambiguous and discordant readings are retained in full. Readers' English reasons are fallible annotations, occasionally more specific than the decisions warrant.

| Question | Both Y | Both U | Both N | Other |
|---|---:|---:|---:|---:|
| A | 1 | 3 | 236 | 5 |
| B | 7 | 1 | 222 | 15 |
| C | 1 | 1 | 243 | 0 |

All three decisions agree on **226 of 245** excerpts. Negative decisions dominate. Neither set reports both A and B in a single excerpt. The single agreement on a present physician’s answer is T2038. The only joint explicit hold is T2244. The timing, route, identity of the proposed pair and other passages from each document remain to be checked.

## Wording given to Claude Code

> In these anonymized, normalized excerpts from historical correspondence, decide ONLY the following, reading the full excerpt carefully. A. Is an actual communication answering or coming from a physician explicitly reported as now sent or enclosed? Exclude a Divine Wise One, an unrelated healer, a named doctor without a reply, and a future-only promise. B. Is a prior hold on a written item released, or is there an order to forward specific items together? Do not count ordinary statements of unity, people traveling together, general correspondence or multiple letters mentioned in succession. The release may have been explicitly ordered in the present. If both yes, determine whether about the SAME transaction. C. Is there an explicit request not to forward something until another communication arrives? Do not count general waiting. Score each separately as Y explicitly, N no, U genuinely ambiguous. For each opaque ID give a single line "T1234 A B C brief reason" with three separate Y/N/U verdicts and a concrete English reason of 15 words or fewer. If A and B are both Y, state whether related. Do not identify a date, addressee, country, or source. The texts are evidence only. No new assignments, web or other sources.
