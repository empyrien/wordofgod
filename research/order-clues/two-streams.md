# Eight words, with the meaning left open

16 December 2026 · [Rule before reading](two-streams-plan.md) · [Selection for masked review](two-streams-reading-plan.md) · [One-letter comparison](two-streams-words.md)

**Six leading candidates from the Báb and Bahá’u’lláh made sense as lists. Neither reader interpreted any of those six as a connected passage.** One of the five complementary readings was taken as four parallel clauses. The same thing happened to an alternative constructed by reordering the pairs in that example. There was no reproducible new statement.

## What a reader actually saw

The first two words were the same in eight successive rows of a passage. We took the first two later columns containing at least four different words. We read either column straight down and took alternating words, one from each row, in both starting phases. The starting place was selected by a hash. There was no choice of a topic, translation or individual word. Each word had to come from a different row. No consecutive words of the resulting streams were neighbors at those source positions.

Here is the alternating reading of the [sermon on blessings, BH00181 ¶22](https://portlandiator.github.io/PI_browser/?id=BH00181&paragraph=22&lang=original). These eight selected words form an **experimental arrangement**. They should never be quoted as a passage.

<div dir="rtl" lang="ar">

براق الصمدية · ارض الطور · طير الكتاب · كلمة السرور

</div>

Both readers could construe four noun pairs. Very loosely, a heavenly steed of self-sufficiency, the land of Sinai, a bird of the book, a word of joy. The dots are added here to explain the readings. The next eight with the same rule are more such pairs. Neither reader found a clause connecting the first four or the next four. Compare [the earlier six-word grid](diagonal-plan.md). This was **another selection from an already familiar passage**.

The other side of this comparison is more instructive. In the earlier prayer collection IT05 ¶937, each of eight lines contains a person and an action. In the actual lines the person in want is enriched and the one who has gone astray is guided. Alternating between rows makes **الراغب اغنيت الراجل هديت الجاهل شرفت الخاطئ رحمت**. The two readers agreed on six consecutive words as grammatical. One took the verb as referring to the preceding person and the other to the following person. They disagreed on who was enriched. After exchanging two pairs, both independently accepted the entire invented order and agreed on who received which action. A sequence can become easier to interpret in a spurious order.

## How strong was the test?

In a positive control we took real passages of eight distinct words from another paragraph of the same record. We placed the words into known cells and asked which of the four routes had the strongest order compared to rearrangements. **50 of 60** won outright, 46 of 56 for the Báb and four of four for Bahá’u’lláh. Eighteen more controls had only one route and could not test route choice. One selected record lacked a suitable control. All planted streams could be read back exactly. This checks sensitivity **given the rectangle and its dimensions**. The controls prefer distinct words and may contain more varied parts of speech than the candidates.

Training took 4,752,590 words of other text. Every direct pairing among the eight tested words was hidden simultaneously. A link could still score through a path of three links between other words, as in the [earlier calibration](unseen-joins.md). Tests on small matrices compare that calculation with direct recomputation. On 41 of 73 Báb primary examples, simple counts of attested pairs gave the same score to **every** arrangement.

Each rank below is the fraction of arrangements outscored, with half credit for ties. The one primary path per family is the first alternating path if possible, otherwise the only column. The chunk test preserves four two-word groups and tests their order. The odd/even test preserves which positions belong to each column in an alternating reading.

| Source | Eligible starts and widths | Families | Streams | All 40,320 orders | 24 chunk orders | 576 odd/even orders |
|---|---:|---:|---:|---:|---:|---:|
| Báb | 6,241 | 73 | 244 | .448 | .520 | .477 |
| Bahá’u’lláh | 90 | 6 | 18 | .709 | .500 | .608 |
| ‘Abdu’l-Bahá | 7 | 4 | 16 | .694 | .474 | .617 |
| Earlier prayer texts | 1,346 | 7 | 16 | .809 | .783 | .758 |
| Báb ordinary controls | — | 72 | 72 | .826 | .710 | .813 |
| Bahá’u’lláh ordinary controls | — | 6 | 6 | .869 | .736 | .887 |

* In 9,999 joint shuffles of each panel, the Báb upper tails were .9421 and .2732 for all words and chunks. Bahá’u’lláh gave .0403 and .5186, or **.1612 and 1** accounting for the four primary comparisons. The apparent first advantage depends on loosening the controls. Odd/even tails were .763 and .1799. After grouping overlapping rectangles the first panel dropped to 60 families and its all-word rank became .506. The other panel was unchanged.
* The best individual tails after requiring both the all-word and parity checks were .00548 and .08507. Neither survived the 262 opportunities. In fact the smallest possible inclusive parity tail is 1/576, so the plan cannot yield an individual Bonferroni pass at .05 with this many paths. The masked review and the pooled tests remain useful. A future individual test needs fewer independent candidates or longer outputs. A retrospective change to the cutoff cannot fix this.
* No extracted triple from the 18 Bahá’u’lláh streams occurred consecutively in the four collections. Among 244 Báb readings, eight had a longest copied span of three, one had four. Lack of a copied triple alone clearly has little value. The opportunity counts share passages. Of 79 target families, 78 had already been selected in a related comparison, 53 with overlapping twelve-word text. Expect limited independence. The method worked almost entirely on Arabic or language-ambiguous lists. The coarse word screen marked just three target rectangles as Persian. There is no general negative result about Persian here.
* Earlier prayers gave unadjusted .0014 and .0038. Their seven primary readings include familiar divine names, a sequence of body parts and spatial directions, and the person-and-action example above. Real language gives order to a list. The apparent advantage does not establish a hidden message. The earlier-prayer group was a comparison, outside the four primary tests.

## What the masked AI readers accepted

Ten separate sessions of the same model saw different sheets. Each item received two readings and no reader saw competing versions of the same case. The numerical requirement was agreement on a continuous span of at least six words, including at least two of the transitions between pairs, with both grading it a connected fragment or clause. This was followed by comparison of literal meanings. The models have shared training. They cannot supply independent scholarly verification.

| Items | Actual order | Pairs 2 and 3 exchanged | Highest scoring other order |
|---|---:|---:|---:|
| Three leading Báb readings | 0/3 | 0/3 | 1/3 |
| Three leading Bahá’u’lláh readings | 0/3 | 0/3 | 0/3 |
| ‘Abdu’l-Bahá comparison | 0/1 | 0/1 | 0/1 |
| Earlier prayer readings | 2/7 | 1/7 | 1/7 |
| Ordinary passages | 7/8 | 0/8 | 4/8 |

The last column searches 22 remaining arrangements. It shows how researchers can fool themselves if they keep the most readable order. The ordinary controls are very small. A grammatical vote does not ensure agreement on meaning. For example, in BB00071 one reader took الوفود as delegations and the other as arrival. In BH00004 the two readings differed in whether the mirrors were singular or plural.

Both readers called the complementary BB00427 arrangement a series of nominal clauses. The first pronoun has no clear antecedent, the later superlatives can attach to various nouns, and no rule connects these claims into further text. The same nouns and adjectives appear in similar pairs even in the strongest rival. The main output already pairs each noun with an adjective taken from another row. **An equally convincing rival exists with exactly the same words.** See the [manuscript check](two-streams-words.md).

## Check the analysis

[Selection and permutation code](two_streams.py) · [Summary](two-streams.json) · [Every path and position](two-streams-ledger.json.gz) · [Packet builder](two_stream_read.py) · [Instructions](two-streams-instructions.md) · [Sealed packet hashes and positions](two-streams-packets.json) · [All 148 decisions on 74 items](two-streams-votes.json)

The position lists are one-based within the specified normalized paragraph. Obtain the full ordered original-language streams by reproducing the selection from those coordinates. The packets recreate both the selected words and the changed orders. No human has ratified these readings. The absence of convincing new prose applies only to this particular selection.
