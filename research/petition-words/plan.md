# Can the attribute tell us which prayer to read?

This is a new internal check on an old source. The [six headings](../letter-streams/six.md) of the Báb’s BB00038 supply nineteen letters. In the third prayer, one can read the initials of nineteen successive attributes after the prefixed bā. The fifth is بياقوتيتك, carrying the yā of حي, the second heading. The second prayer uses بالياقوتية in [¶21](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=21&lang=original). Could the whole attribute mark its own prayer too?

We have seen that example, including the other words in ¶21, some of the earlier prayer and the digital gaps in ¶27. This is an exploratory source check. Do not count ruby in the inferential score. We have also seen يَقين and ruby-related forms elsewhere. The purpose here is to test a very specific mechanism and to count alternatives that preserve the initials. We are not testing the meaning of the acrostic.

## Input fixed before counting

Use the [pinned public inventory](../partial-inventory/snapshot.json), its normalizer and one-based paragraph and token coordinates. The six headings begin at paragraphs 4, 16, 25, 32, 49 and 75. Omit each heading paragraph and the paragraph containing the acrostic, 27. Count to the next heading, or to the end of the work. Every occurrence belongs to a unique prayer. Leave the introduction out.

The heading spellings are فرد حي قيوم حكم عدل قدوس. Read the following provisional attributes in order, without the preposition and possessive ending. Use the forms in the [earlier report](../letter-streams/six.md), with variant checks from the [new collation](../paired-petitions/manuscript.md).

~~~
فردانيت ربانيت ديموميت
حماديت ياقوتيت
قدوسيت يمين وصافيت مجاديت
حق كافوريت ملاكيت
عظاميت ديانيت لاهوتيت
قيوميت ديهوريت وحدانيت سبوحيت
~~~

Allow initial و or ف or neither, followed by ب or neither. Each stem may take ك, كم, ه, ها, هم, نا or ي. For a free form, turn the final ت in يت into ة or ه, and optionally add ال, keeping the previous prefixes. For stems without يت the independent noun is unchanged, with the same optional article and prefixes. No further stemming. Preserve overlapping parses. Treat these as spellings, since a form like حق may have different senses.

## Questions

1. Count how many distinct attributes occur in each prayer. Award a point if heard at least once in the prayer whose heading its letter helps spell. Give a second, stricter count of those heard **only** there. Retain original forms and positions for adjudication. Show every row even with no match. Exclude row 5 from both scores. As a sensitivity analysis also remove all of ¶21, the exposed line. Recalculate breadth for row 10 as عقل rather than حق and for row 17 as دهوريت rather than ديهوريت, separately and together. The latter is a sensitivity to an uncertain letter, without an attested replacement. Neither is a free choice to improve a score. Both variants are confined to the internal check.
2. Compare every reassignment of the other eighteen attributes to slots with **the same initial**, including the identity. Hold the fifth attribute fixed and unscored. This keeps the entire acrostic intact, permits no reassignment of a unique initial, and tests whether the full word adds information. Report all ties. Also compare all 720 permutations of the six groups against the six prayer sections, ignoring heading letters in that weaker comparison. Condition on these counts rather than treating occurrences as independent. Require at least six non-ruby matches across at least four prayers, three unique destinations and an upper rank fraction at most .025 on the primary same-initial comparison before considering an extension. This is a screen for whether the proposal warrants another study. No claim of authorship or historical novelty follows.
3. In a separate check, carry the nineteen surface families over to all nonempty main representatives of Bahá’u’lláh and the Báb, excluding BB00038’s family. For each work with at least six distinct families, report the earliest complete order of distinct types, and length of the longest subsequence strictly following the 19 slots. Count a family only once along the subsequence and a position at most once. Record all positions and the best work even when too short. Require a complete sequence of nineteen in one work to claim a direct transfer. Also check the shorter condition of at least **two consecutive complete headings** spanning at least six attributes consecutively in the stream of hits with no skipped hit. Fixed families may not be silently replaced by other attributes of the expected initial. If a full or short match occurs, inspect its clauses in context. A recognizable list would not, on its own, establish a further message.

No attempt to translate a generated line is proposed. A new extraction from any positive result needs its own plan and comparisons under the [reading protocol](../../READING.md).
