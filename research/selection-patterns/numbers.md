# Four cuts in an address to the birds

[What the edited Arabic says](birds.md) · [Different copies and word boundaries](copies.md) · [Full method](residue-plan.md) · [Every eligible location](data/residue-groups.csv)

The numbers in this example refer to **words removed**, not numbers found printed beside a passage. The address begins at [BH00084 ¶23, word 58](https://portlandiator.github.io/PI_browser/?id=BH00084&paragraph=23&lang=original). In the [Bahá’í Reference Library](https://www.bahai.org/r/409395414), search for ان یا طیور الفردوس. Read the original there before interpreting any edited text.

## A rule with no choice between phrases

Count from the beginning of the inventory paragraph, in disjoint groups of 57 words. This is the **second** group. Divide it into blocks of 19. In each block, leave the outer five words on each side intact. The middle nine words have 45 possible nonempty continuous intervals. A block qualifies only if exactly one interval adds to a multiple of 19 in written abjad. Remove that interval. Apply the test to all three blocks independently. We chose this procedure. We have no source directing anyone to do it.

The first three rows below came from that rule. The fourth required a separate decision to count over the paragraph boundary. All word numbers in this table count from the address, starting at 1.

| Block | Word positions removed | Removed words | Written values | Sum | Units of 209 |
|---|---:|---|---|---:|---:|
| 1–19 | 6–7 | و تغنّوا | 6 + 1,457 | 1,463 | 7 |
| 20–38 | 26 | الّذینهم | 836 | 836 | 4 |
| 39–57 | 45–49 | فی السّموات و الأرض و | 90 + 538 + 6 + 1,032 + 6 | 1,672 | 8 |
| 58–76 | 64–66 | ملأ الأرض حینئذ | 71 + 1,032 + 778 | 1,881 | 9 |

The greatest common divisor of the first two sums is **209 = 11 × 19**. The first three together give 3,971 = 19 × 209. None of these further properties was a requirement when the original three intervals and their initial grades were found. A total divisible by 19 was already guaranteed for each. The multiples of 11 and the sum **7 + 4 + 8 = 19** caught our attention after that.

## What the next block tests

Only ten words of the paragraph remain after the first 57. The [original plan](birds-plan.md) stops there. The [published text](https://www.bahai.org/r/409395414) continues without this paragraph break. We specified a [separate crossing check](nineteen-plan.md#follow-the-actual-text) after seeing some of the next words but **before computing the next sums**. This is a follow-up on a selected example. It is not an untouched manuscript test.

The fourth block has one eligible interval under 19. It also satisfies the previously noticed divisor 209. Block five has two under 19, positions 9–13 and 10–14 within the block, both worth 1,444. It has none under 209. [Block results for all compared forms](data/fourth-pages.csv)

### How rare is the fourth step?

Of the original 529 groups, 486 have another complete measured block somewhere in the same record. The original paragraph alone allows 329. Among those 329, another strict cut exists in 83. Including the crossings, 117 of the 486 have a unique fourth interval under 19. The address is one of 57 Arabic examples among those 117. [Counts](data/fourth-counts.csv) · [All fourth intervals](data/fourth-sites.csv)

The following comparisons include the address itself. Different questions have very different answers.

| Question for the 261 Arabic groups with room | Cases |
|---|---:|
| Does the fourth block have exactly one interval divisible by 209 when tested directly? | 40/261 |
| Does it have just one interval divisible by 19, and does that one also divide by 209? | 3/261 |
| Among the 57 where the original rule still gives one interval, is it a multiple of 209? | 3/57 |

The last figure, about **5.3%**, is an exact conditional comparison. It measures how often an eligible fourth interval could complete this particular observation if we exchanged the fourth blocks of those 57 Arabic rows. A fourth interval divisible by 209 alone is much easier to find. [Denominators](data/fourth-control.csv)

## What changes when all the sums are rearranged?

In a [diagnostic defined after seeing the four sums](phase-plan.md), we held fixed the 117 qualifying rows and their first amounts. We independently reassigned the second, third and fourth amounts within the two languages. A draw counts as a match if **any** row has a first-pair divisor of at least 209, the first three amounts total 19 times that unit, and the fourth is another multiple. This permits different coefficients and larger units.

The probability under that narrow comparison is between **0.02638% and 0.02639%**. The [exact bounds](data/conditional-bounds.csv) come from counting the allowed row assignments, not from fitting a curve. The 57 Arabic rows allow 18 labeled quadruples and the 60 Persian rows allow 36. Each particular quadruple occurs with probability 1 divided by the cube of the number of rows in its language. Summing these probabilities gives an upper bound. Subtracting the joint probabilities of pairs of compatible quadruples gives a lower bound. [Calculation](uncertainty.py) · [Simulation](data/phase-control.csv)

**This is not the chance of stumbling on an interesting pattern.** We chose this mathematical description *because* of the address. The comparison ignores other totals, other stories one could tell about a remarkable group and other search methods. It also treats blocks as interchangeable within a language. Formulaic language and repeated subject matter can violate that assumption. For comparison, requiring only a common divisor at least as large anywhere in the four columns gave 211/10,000 with the simulation correction. Holding the first three columns fixed leaves the much simpler 3/57 result above. None of these figures is a probability that an author intended a message.

## Can it identify another passage?

The [new rule](nineteen-plan.md) starts from the first two independent removals. Take their greatest common divisor U. Look for exactly one interval in the third block worth **19U minus the first two sums**. This allows other multiples of 19 to coexist. Keep the original stricter cases separate. These two procedures have different chances of success.

Outside the discovery family, in the paragraph grid for Bahá’u’lláh, 342 starts gave a positive target. Nine supplied the required third interval, versus an average of 5.16 when reassigning the third blocks within language. The one-sided comparison gave 0.0777, or 0.4662 after allowing for six panels. None of the nine also passed the stricter uniqueness requirement for the third block. At the vocative ان يا, one of eight positive targets matched, giving 0.0589 before and 0.3534 after adjustment. It was **one of the same nine**, not a second occurrence. [All counts](data/nineteen-summary.csv) · [Reassignments](data/nineteen-test.csv) · [Sites](data/nineteen-sites.csv)

* [BH00272 ¶21](https://www.bahai.org/r/878684678) gives another **19 × 209** through coefficients 6, 11 and 2. The third block offers seven possible multiples of 19. Only the extra requirement chooses 418. The fourth has one at 361, outside the 209 progression.
* [BH00941 ¶8](https://www.bahai.org/r/702134591) supplies the other matching vocative. It yields 3, 11 and 5 units of 76. The second removal is the same relative expression as in the song, totaling 836. The third has two possible multiples in the inventory and four in the Library rendering. Both include a single interval of 380. See [the two spellings](copies.md).

### Move the starting point

We then examined every eligible start, allowing 76 words to cross a paragraph boundary within the record. The language is the starting paragraph's. The unit U must be the greatest common divisor of the first two sums. Every block here must have **exactly one** eligible cut under 19. A further match means U is greater than 19, the first three sums total 19U and the fourth divides by U without remainder.

| Other records | Starts | Four unique cuts | All four divisible by 209 | Further match | Same 7, 4, 8, 9 |
|---|---:|---:|---:|---:|---:|
| Bahá’u’lláh | 2,690,410 | 12,812 | 0 | 2 | 0 |
| The Báb | 1,390,528 | 6,864 | 12 | 4 | 0 |
| ‘Abdu’l-Bahá | 1,177,098 | 5,704 | 0 | 5 | 0 |

These **5,258,036 starts overlap**. Both further matches in the other BH texts are the same four removals in BH00136 one position apart. The discovery itself likewise appears at two neighboring starts. All eleven further matches cross a paragraph break. Eight of the Báb's twelve 209 cases come from two places in the *Book of Names* repeating a six-word formula. The broad comparison demonstrates that repetitions and ordering can supply shared factors. The exact sequence did not recur. [Counts](data/phase-groups.csv) · [Every flagged location](data/phase-sites.csv) · [Which passages were sent to readers](data/phase-chosen.csv)

The [reading results](birds.md) address the harder question of whether any of this arithmetic produces a sustained new thought.
