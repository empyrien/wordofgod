# Protocol: rhyme at paragraph ends across the five modes

Written on 16 December 2026, before any paragraph ending of BB00005 was counted or read for this study.

## What I had seen before writing this

To fix the segmentation I listed the short paragraphs of BB00005 (the Partial Inventory text of the Book of Five Modes), the paragraphs that begin «بسم الله», the first 45 characters of the paragraph after each heading, and the first 60 characters of ¶¶1561–1584. I did not print or count any paragraph's last word. Earlier studies of this work ([panj-forms](../panj-forms/README.md), [word-chains](../word-chains/README.md), [day-register](../day-register/README.md)) read parts of ¶¶1194–1304 and the register in ¶¶1576–1584; none measured endings by mode.

## Question

[Frontier 2](../frontiers.md) asks for a catalogue of the groups of five in each accessible witness and for a fixed measure, such as rhyme at the ends of verses, compared across the modes within each group. The practical point for the project is a baseline: before anyone reads a pattern in line endings or rhyme letters as a code, it should be known how much of that pattern the mode alone accounts for.

## Text and segmentation

- Text: BB00005 as pinned in the Partial Inventory collection, split into paragraphs as the [inventory reader](../partial-inventory/inventory.py) does.
- A **day** begins at a paragraph of the form «( name )». There are twelve: الإله, الاوحد, الإحد, الاحیی, الاقوم, الابهی, الاجلل, الاجمل, الانور, الاقدم, الاقرب, الاعلم.
- Within a day, a **section** begins at a heading paragraph «بسم الله X X» (one word repeated), or «بسم اله X X». Each day has five such headings. The section runs to the next heading, the next day, or ¶1566.
- Sections are numbered 1 to 5 in order. By their openings they are: 1 verses (formulas and «اننی انا الله»), 2 prayers («سبحانک اللهم»), 3 homilies («الحمد لله الذی قد …»), 4 the fourth mode («الحمد لله الذی لا اله الا هو X X وانما …»), 5 Persian. In day 1 the third heading names الارفع instead of الإله, and the fourth section opens with «اننی انا الله … وانما»; the sections are still taken in order.
- Section 1 of a day starts at the paragraph after the day marker. In days 2–12 that paragraph is a bare heading; in day 1 it is ¶2, which carries text after the formula. Each later bare heading starts the next section. Heading paragraphs that are only the formula are not measured.
- Excluded: ¶¶1567–1584 (a fragment headed الاظهر, an editor's Persian afterword on missing days, and the register), which belong to no complete day.

## Measure

For every paragraph, normalize with the project's `normalize` (marks removed, Persian kāf and yā' folded), fold ة to ه and ى to ي, and take the last letter of the last word. Paragraphs of one word or fewer than 15 letters are dropped.

- **R** for a section: the share of adjacent pairs of retained paragraphs whose last letters agree. This is the plain sense of rhyme in sajʿ: consecutive verses ending alike.
- **R2**, secondary: the same with the last two letters.
- Descriptive only: the entropy of the last letters, the most common last letter and its share, paragraph count, words per paragraph.

Paragraph breaks are the editor's, not necessarily verse ends. This is a limit of the measure and is reported, not repaired.

## Planned tests

Within each day rank the five sections by R, 1 = highest, ties at average rank.

1. **Verses rhyme most.** The mean rank of section 1 over the twelve days is lower than chance gives. The null shuffles the five R values among the five sections within each day, independently across days (100,000 shuffles, seed 20261216), which keeps ties as observed. One-sided p.
2. **Persian rhymes least.** The mean rank of section 5 is higher than chance gives, same null.

Each test is judged at α = .025 (Bonferroni over two). A test that misses is reported as a miss. R2 and the overall Friedman statistic (with the same within-day permutation) are reported as description, not as tests.

## Catalogue

For each day and section record the paragraph range, paragraph count, word count and the first words, and compare the number of complete days with the 12 groups (60 sections) of the printed compilation and the 17 groups (85) described by MacEoin and Lambden. The editor's afterword is summarized only for what it says about missing days and copies.

## What would count against the use of rhyme as a signal

If the mode accounts for most of the variation in R (section 1 high, section 5 low in nearly every day), then a run of like endings in a passage is first evidence of its mode and genre, and any claim that rhyme letters carry a message must compare against the same mode in other days.

## Addendum, written after the first run stopped on an empty section and before any ending was printed

The first run stopped because day 1 did not fall into five sections. Two repairs to the segmentation were made, and nothing else was changed:

- ¶55 «بسم الله الإله الإله» and ¶56 «بسم الله الارفع الارفع» are consecutive headings with no text between them. They start one section, the third.
- ¶107 «بسم الله الإله الإل» is a heading cut short in the typed text. It starts the fifth section, which is Persian.
