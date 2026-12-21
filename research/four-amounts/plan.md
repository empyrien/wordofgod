# Can the four amounts choose four connected words?

## Source and limits

Read [the source study](../letter-recipes/README.md) and the
specific example of [the name al-Raḥím](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=195&lang=original).
The Báb links four amounts, in order, to the four letters of a name.
He also gives **واحد** in paragraph 229. These are real numerical
assignments. Using them as addresses in prose is our hypothesis. The
source does not give that instruction. Two letter explanations occur
in the fourth section, so there is no claim of a demonstrated bijection.
The question arose after reading PR 9 and examining the section rules,
some headings, words, endings, and name patterns. Those are known material.
No words have been selected with this rule in this study.

## One route

Take BB00003, original PI, pinned as in the source study. Start with the
112 ordered, nonempty four-section units of the ending study. Exclude
the example at ¶194. Require an explicit name following معرفة اسم
in the first two paragraphs after the square-bracketed gate label,
before the first section. Fold as in names-modes-rhyme. Strip one
initial ال. Keep exactly four letters, each with a positive fixed Eastern
abjad value. No guessed names from the label, roots or variants.
Count normalized words, including attached particles, in each section
as segmented by the existing code. Ignore stand-alone section rubrics,
headings and square-bracket paragraphs as in the submitted segmentation.
Use **all** remaining paragraphs, including short ones. Keep the
original script, the normalized reading, paragraph and word number.

Use the first letter's value as a one-based index in section one, the
second in section two and so on, once each, with no changes in order,
wrapping, reduced digits, retries or gap filling. On a four-part dummy
text with بابا the positions would be 2, 1, 2, 1. A missing position
ends that row and breaks any continuation. Keep every exclusion. No
joining across catalogue or numerical gaps. A continuation requires
the next gate in the same váḥid and in the file. Keep all such pairs.
A four-word fragment may be part of a longer sentence.

## Comparisons and reading

Use the fraction of the three neighboring word pairs attested in at
least one **other** text from the Arabic-only BH catalogue (exclude
extracts), ignoring punctuation and folding consistently, across all
complete gates. It is a check of local grammar, not a measure of meaning.
For each of 19,999 draws, independently shuffle the four words within
each gate. Separately choose each word uniformly from existing positions
within 19 words of the selected position in the same section, excluding
itself (leave a singleton). Use Python Random(491710), one loop over
draws with gates in source order, shuffle then offsets per gate.
Compare the total over gates with both distributions, counting ties
against the proposed order. Require at least ten complete gates and
both one-sided add-one p values below .05 for a positive screen.
The alternatives must both lose. No selecting between them.

For review take the first three *nonoverlapping*, complete consecutive
pairs by source order, or the first three complete single gates if no
pairs exist. For each, mask the original among a reversal, an adjacent
middle swap, a within-gate shuffle, a nearby selection as above and
an intact same-length run starting at the first chosen word of section
one or ending at the section's end if too short afterwards. Preserve
duplicates without replacement. Record all judgments before revealing
the key. This is a single masked AI screen. No independent human
judgment is implied. Four understandable words would be a fragment.
Progress on additional text requires a coherent relationship continuing
through a join and a comparable new result on reserved material.
Compare the controls' scores even for a stopped statistical test. No
reading of a successful item in isolation from decoys or adjacent output.
