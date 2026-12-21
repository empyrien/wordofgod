# Independent check of the four sums

The divisor check reproduces the published arithmetic. With the four observed three-figure totals supplied, **three of 330** four-base subsets admit a different total for each base. **One of the six** four-term arithmetic progressions admits all four. The quartet is unique within that progression test. If any one total is withheld and the recurrence requirement is dropped, the other three totals leave several possible completions even when both factors must be multiples of four. [Four-sums plan](four-sums-plan.md) · [Independent check](independent.py)

## What the full set forces

For each observed product I enumerated its divisor pairs and looked up their sums in the eleven opening bases. The number of subsets is `11 choose 4`, and the opening word sums admit six progressions. The four target totals each occur in one three-figure run in both the printed and word-sum grids, starting at figures 1, 2, 4 and 8 respectively.

| Supplied product | Divisor pairs whose sum is an opening base |
| ---: | --- |
| 96 | 4 × 24, sum 28 |
| 144 | 4 × 36, sum 40 |
| 240 | 12 × 20, sum 32 |
| 320 | 16 × 20, sum 36 · 8 × 40, sum 48 · 4 × 80, sum 84 |

The three matched sets are **28, 32, 36, 40**, **28, 32, 40, 48**, and **28, 32, 40, 84**. Each has one assignment and only the first is an arithmetic progression. For a fixed sum and product there can be only one unordered factor pair, since the factors are the roots of the same quadratic. Replacing 32 with the literal 33 leaves 330 subsets, reduces the progression count to five, and removes every complete match even with the four printed totals supplied. No complete match survives the requirement that both operands of every product be single-letter abjad values.

Both factors being divisible by four adds no independent restriction **once these four sums and products are supplied**. A sum divisible by four forces the two factors to have the same parity. They cannot both be odd when the product is a multiple of sixteen. If either even factor is 2 modulo 4, the other is too and their product is 4 modulo 16. Both factors must therefore be multiples of four. The separate claim that a factor must be exactly 4 or 8 is more restrictive and fails for 12 × 20 at sum 32 and 16 × 20 at sum 36. Describing the products as four or eight times unspecified integers also gives no new evidence, since all are multiples of sixteen.

At sum 48 the only single-letter abjad pair is 8 and 40, which gives 320. That arithmetic can recover 320 **if** the two specified letters are assigned multiplication. In the progression assignment the same product instead comes from sum 36 and the factors 16 and 20. The numerical agreement does not choose between the two constructions or supply a change of operation. [Table instructions and witnesses](sources.md)

## Withholding one total at a time

I fixed the proposed quartet and kept three supplied totals. For the fourth I allowed any distinct positive-integer product with the required sum. The table gives the stricter version with both factors divisible by four. The final column applies a further condition that the value must occur somewhere in the printed table. It leaves all cell positions available.

| Withheld total | Unrestricted choice with four-multiple factors | Also occurs somewhere in the printed table |
| ---: | --- | --- |
| 96 | 96, 160, 192 | 96, 160, 192 |
| 144 | 144, 256, 336, 384, 400 | 144, 256, 336, 384, 400 |
| 240 | 112, 192, 240, 256 | 192, 240, 256 |
| 320 | 128, 224, 288, 320 | 128, 224, 288, 320 |

With none of the totals supplied, the fixed quartet allows **79,207** distinct ordered assignments of integer products and **208** with four-multiple factors. A presence-anywhere condition in the printed grid leaves 1,433 and 148 respectively. Admitting adjacent-figure matches gives six assignments for the fixed quartet. For example, 224 can replace 320 because 8 × 28 = 224 at sum 36 and the value is present in figures 7 and 8. That substitution fails the three-figure rule. Restricting attention to the four values that actually recur in triples therefore does substantive work. The one-at-a-time test is already favorable to the proposal because it supplies the quartet and three correct totals. In the published summary, the unrestricted comparison enumerates only the fixed quartet, and the presence-anywhere comparison enumerates the progressions. The denominator of 330 belongs to the matching tests using adjacent figures or triples and to the test supplied with all four targets.

## Position and the ninth figure

I also withheld the middle cell of each known three-figure run. I kept both outside figures and removed any totals already visible elsewhere in the middle figure.

| Withheld run value | Masked figure and line | Values capable of completing a triple |
| ---: | --- | --- |
| 96 | 2, line 6 | 84, 96 |
| 144 | 3, line 6 | 144, 192 |
| 240 | 5, line 6 | 192, 240, 288 |
| 320 | 9, line 5 | 320 |

The two outside figures pick out 320 in the printed grid once the question asks for a triple there. They give 320 or 480 using pure opening-base products with 32, and 480 alone using pure products with 33. The pure numerical derivation of the masked cell is 9 × 36 = 324 in both models, so it loses the printed triple. The earlier eight printed figures give four zero shifts and four shifts of −4 along line five, a tie between 324 and 320. The earlier eight word-sum figures favor 324 on that line. A mode that includes later figures uses later evidence.

If the position is also unknown, placing 320 on any of the eleven lines by replacing that line’s entry would complete the local triple. Under the additional rule of minimizing absolute change from the ideal ninth figure, line five is the unique closest place for a supplied 320, four units below 324. Continuing the middle-line placement of the first three runs instead puts it on line six, where the ideal value is 432. The placement rules give different answers because they use different information. No instruction in the evidence specifies the minimum-change rule. [Printed placement and textual readings](sources.md)

Run `python3 -B independent.py` from this directory. The check reads the two underlying grid files independently and verifies the published recurrence and assignment counts in all five comparisons. Counts describe the choices admitted by the exploratory filters. The fixed targets, the progression and the minimum-change criterion were examined with the outcome already visible.
