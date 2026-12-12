# Can scattered words be read as part of a longer sentence?

The [follow-up on variable distances](../word-steps/README.md) lets the numerical value of each selected word determine the next step.

**The program recovered 94 of 115 deliberately hidden 25-word continuations. In the unaltered Writings, we found no reliable evidence for either of the two reading rules we tested.** The most useful distinction was between finding words that sound right once and predicting where the next words will be.

[First protocol](protocol.md) · [Continuation protocol](continuation.md) · [Reproduce both tests](reproduce.md) · [Results for individual rules](continuations.json)

## Two endings for the same thought

Take the first 95 words of [BB00272, attributed to the Báb](https://portlandiator.github.io/PI_browser/?id=BB00272&paragraph=3&lang=original). Start counting at the first word of the record, including the heading. Pick words 6, 32, 42 and 61, then try either 80 or 83. Both paths preserve the order on the page. Both earned the highest possible score.

| Positions | Words selected in order | Approximate sense of the ending |
| --- | --- | --- |
| 6, 32, 42, 61, 80 | الملك والملكوت ولك القوة والامتناع | …and Thine are power and inviolability… |
| 6, 32, 42, 61, 83 | الملك والملكوت ولك القوة والارتفاع | …and Thine are power and exaltation… |

**These are our constructions from nonconsecutive words.** The printed passage contains a sequence of praises. It gives the reader several plausible ways to join them. The first path even picks its first word from the heading. In a [count of all ties](ambiguity.json) after scoring, 14 paths produced three distinct readings at the maximum. The program chose the earliest positions by convention. That decision gives no reason to prefer one meaning.

Repeat that first path exactly 95 words later. Positions 101, 127, 137, 156 and 175 give **كنت مرتفعا دائما تزل تحول**. The attractive opening does not provide an obvious way to join those words. This example suggested testing continuations across many works.

We found this example by taking the highest score in the Arabic group under a rule that could change with each opening. Even after shuffling within blocks, the same search reached the same maximum in this record. Across the 258 Arabic openings the unshuffled version won 82 times, tied 61 and lost 115. In the 92 Persian-classified openings the counts were 24, 24 and 44. The leading example in that group comes from [an Arabic opening to a mixed text](https://portlandiator.github.io/PI_browser/?id=BH00278&paragraph=2&lang=original).

## How we guessed without knowing the sentence

We allowed missing context at both ends. The program learned how often one word follows another from other records. It could skip words but could never change their order or supply a missing word. It did not look up sentences, interpret their theology or look for references to technology.

Each guess picked one word from each of five successive groups of 19, leaving at least nine unselected words between picks. Those restrictions leave **1,125,199** possible patterns. We chose this family to make the problem testable. We have no independent instruction that establishes this particular spacing. The score measures how familiar neighboring word pairs are in the training material. It cannot establish the grammar or meaning of a longer reading.

### One pattern for a whole language

The program learned one pattern from 242 Arabic-classified records and another from 88 Persian-classified records. We [recorded the predictions](https://github.com/empyrien/wordofgod/commit/64b269ef28fdc7b1e7df71af29c7350779d8fb0b) before testing 350 other records. Each pattern repeats every 95 words.

| Group | One-based positions within 95 words | Validation records | p against shifted starts |
| --- | --- | ---: | ---: |
| Arabic | 3, 26, 39, 63, 88 | 258 | .5649 |
| Persian | 16, 26, 57, 73, 85 | 92 | .4686 |

For comparison, a separate agent made altered copies and concealed fragments using a secret pattern for each language. The program recovered both patterns exactly. Those two successes gave all **1,290 Arabic and 460 Persian** five-word fragments on the validation copies. The fragments share two keys, so the count is not 1,750 independent successes. [Predictions](forecast.json) · [Scores and shuffled examples](results.json)

### A different pattern for every work

We then let 115 longer works each have a separate pattern. We used words 1 through 475 to choose it. We [froze the positions](https://github.com/empyrien/wordofgod/commit/c041e20cbe85e5ea8efb8af0690cd1a66b3c92ed), skipped 95 words and began again at word 571. This time we scored the full 25 words, including the four places where one fragment joins the next.

| Group | Unaltered records | p against shifted starts | Exact 25-word recoveries in altered copies |
| --- | ---: | ---: | ---: |
| Arabic | 91 | .2006 | 81 of 91 |
| Persian | 24 | .9453 | 13 of 24 |

Each comparison asks how often moving the start while keeping the gaps fixed does at least as well as the prediction. We drew 9,999 sets of shifted starts. All four p-values for unaltered texts exceeded the planned threshold of .025 and the stricter .0125 across both studies. A later check of the single strongest work in each group also gave no reliable advantage after allowing for the number searched. [All positions](local-forecast.json) · [Scores](continuations.json) · [Follow-up checks](audit.json)

## Did the program have to recognize an existing sentence?

In the second control, a separate agent hid 60 consecutive words from another paragraph in each copy. The method had to infer the spacing from the first 25 selections and predict selections 31 through 55. It had no access to a list of candidate sentences.

For example, in an **altered copy** of BB00046 the program took words 587, 601, 622, 633 and 649. It read **يتكلم و يقول طوبي لي**, roughly “speaks and says, ‘Blessed am I…’” The subject is outside this fragment. The next 20 words also matched the [donor text, BH06940 ¶2, starting at word 38](https://portlandiator.github.io/PI_browser/?id=BH06940&paragraph=2&lang=original). This demonstrates recovery from the artificial copy only.

In a Persian control the first five selections were **و انچه سزاوار اليومست بان**, roughly “and that which is fitting today, by it…” The rest of the construction follows in the [donor text, BH03265 ¶3, starting at word 97](https://portlandiator.github.io/PI_browser/?id=BH03265&paragraph=3&lang=original).

We checked every overlapping run of five words in each target continuation against both training languages. **In 30 cases none of the 21 runs had appeared in any eligible training paragraph. The program still recovered 20 of those continuations exactly**, 15 of 20 Arabic and 5 of 10 Persian. This was a follow-up check. Familiar pairs can help recover a longer sequence that never occurred in training.

## What remains open

A strong, uninterrupted rule of this kind left a detectable trace in our controls. The method was less sensitive in Persian, and some works change language partway through. This result leaves open rarer insertions, different units of counting and keys that vary with the text. It gives no evidence for additional guidance or a prediction of AI.

A useful next constraint would identify **which of two equally plausible words to take** before seeing either continuation. A reader proposing such a clue can specify the manuscript, starting point, counting convention and tie-break, then reserve another stretch of text to test it.

[Methods already tested](../methods.md) · [Earlier experiment on imagery and word order](../imagery/README.md)
