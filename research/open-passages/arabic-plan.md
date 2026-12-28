# When the object acts next

Opus review 1572 proposed following a change of grammatical person from verb to verb across paragraphs, testing whether it says something intelligible in Arabic. A single finite verb and an attached pronoun can already convey a whole clause. [Earlier work on exchanges](../formula-readings/exchange-plan.md) addressed changes of possessor. Here the question is whether **a sequence of actions** carries a sustained thought on its own. No target wording. The [standing rule](../../READING.md) applies.

The proposal is broader than this first test. I restrict it to three plural roles for which there are relatively unambiguous written forms (first person, second masculine and third masculine). Singular subjects are often not identifiable from undiacritized words without extensive interpretation. I have looked at the frequency and vocabulary of plural endings across the collection, not their order within any text or the number of handoffs. This test has no bearing on the remaining persons.

## An upper bound before manual judgments

Search all original BB and BH records in the [prepared inventory](../number-readings/prepare.py), all paragraphs even where language is mixed. Preserve the written words. Use a deliberately overinclusive set of possible spellings in this stage. A suffix here includes many non-verbs. A chain is a subsequence with at most one selection from each paragraph, such that the last object's role is the new subject's role.

| From | To | Written ending or form |
|---|---|---|
| we | them | ناهم |
| we | you | ناكم |
| you | us | تمونا or ت…وننا |
| they | us | ونا or ي…وننا |
| you | them | تموهم or ت…ونهم |
| they | you | ي…ونكم |

For the upper bound, allow **every** matching suffix, even without the named prefix, including ambiguous matches in both roles. Permit any starting verb and any later match. Compute the maximum possible length in each record. This cannot miss a path under the specified grammar because it removes constraints. Count groups of eight verbs followed by at least four more. Stop and log the opportunity failure if even this bound is too short. Keep the longest length even on a miss.

If there is room, use all records passing the bound. Before releasing any chain, have readers examine eligible forms in shuffled sentence contexts. Drop nonverbs, negatives, borrowed quotations where detectable, overt separate subjects, non-Arabic passages and ambiguous judgments. Retain fully expressed subject and object person with no repairs. Start at the first accepted form in each work and each time take the first matching later form **in a later paragraph**. Count works from one family only once. Read eight plus the next four with no insertions. Compare the nearest eligible unused form in the same work with a different root and identical subject, object, tense and mood, ties earlier. Keep shuffles and real prose controls separate. An unresolved comparison does not validate a reading. No replacement by predicted verbs.
