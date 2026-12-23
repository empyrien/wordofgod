# Can a written dependency be specified on one side at a time?

After seeing [the earlier results](more-context.md) I noticed that both sessions chose “grammar” on 19 long cases, all paired correctly. Their reasons included reference, person, verbal agreement and even rhyme. This is a retrospective subgroup. It does not establish that grammar can decide a new reading. A separate proposal from a Claude Code reviewer suggests testing **how often a much stricter condition can even be used** before spending a large number of sessions applying it to fresh material.

## Pilot on the already scored 64

Pick eight, four per author. Use the first by SHA-256 of `one-side-1/` plus the 64-character pair label within author. Ignore all previous grades and reasons in sampling. Each pair supplies A M, B M, M X and M Y as printed at the longer width, 32 outer words and seven common. Use eight new reader sessions, each seeing one of the four halves of each of eight different pairs. Assign both repetitions and the order by hash. No one sees alternatives. Preserve allocation, files and hashes in Git before reading. This is a feasibility exercise on known material, not confirmation. Sessions use the same Claude Code Opus 5.6 maximum effort, no tools, model switching disabled. No replacement. Record withheld or missing returns. Do not provide earlier readers' answers.

Readers independently mark the word and the class on their own side, or none, under the following fixed instruction. For a mark to count, both readers of the same half must independently give the same allowed class, identical valid word number and exact displayed word, with a reason. Missing, malformed or conflicting answers supply no link. One point connects a left and a right if both have a surviving mark in the same class. Do not adjudicate based on the explanation. This is only a necessary condition for the constructions proposed here. Two marks labelled alike might involve different particles.

Score A–X and B–Y for all eight pairs, and A–Y and B–X as controls. **Stop this approach** unless at least eight of 16 recorded connections have a point and fewer switched than recorded connections do. If it meets that minimum, carry the exact same instrument into the three-source comparison as a secondary study. Report recognition and all nonresponses. The more permissive claim about self-reported reasons is separate. This gate applies only to the three strict categories below.

## Reader instructions

### Is one side of a construction still open?

You have {n} separate pieces of Arabic or Persian. All come from public prose. A piece marked L ends with seven words shared with another text. It contains an outer portion (1–32) and then the shared words (33–39). A piece marked R starts with the shared words (1–7), then its outer portion (8–39). Use the words exactly as printed, with no outside sources or tools. The question is entirely about written syntax.

For L mark an opening in words 1–32 that still calls for its partner AFTER 39. For R mark a dependent word in 8–39 that calls for a partner BEFORE 1. An expression completed or licensed within the visible words cannot count. Report just the nearest qualifying word to the shared portion. Use one of the following codes.

* PAIR. One half of an overtly paired particle construction still needs the other particle, for instance either … or. A possible link through an ordinary conjunction is insufficient.
* EXCEPT. The negation and the exceptive in a construction that specifically needs both. Negation that could mean a complete denial and an ordinary self-contained exception do not count.
* GOVERN. A governing particle and a verb whose written form requires its effect. A possible unwritten case ending is insufficient.
* NONE. No visible word meets the definition. This is a normal full answer. When in doubt choose NONE.

Report no other kinds of links. Topic, pronouns, rhyme, quotation, a verb merely waiting for a subject or a conditional waiting for its main clause cannot be used here. Give one short reason in English. Do not supply any of the unseen wording or use remembered material.

Only UTF-8 CSV with the supplied header, one row per piece in the supplied order. Double-quote data cells, double any internal double quotes. No new lines inside cells, no fences, no extra prose. Use the code in capitals. For PAIR, EXCEPT or GOVERN give the single decimal word position and copy the exact corresponding word. For NONE leave position and word empty. Recognition is yes if you recognize a passage, no otherwise.
