# How much does the numerical match tell us?

[Read the six titles](six-titles.md) · [The order and transfer to other lists](title-order.md) · [Copies](title-copies.md) · [Rebuild](replay.md)

The observations suggest two different questions. **Given the known passage, how many other sets have these properties?** Very few. **Do these properties guide us to the right reading on other occasions?** So far, no reliable evidence. The arithmetic and the geometry were noticed with the example open. This is a study of their specificity and transfer.

## All possible omissions

Values in this section exclude the common article. A group consists of all selected cells reachable from one another by steps along shared sides. Sizes sum to six. The name at position two in the standalone reading is the only title whose absence satisfies either rule, even if we allow a choice at either end. See [the seven tests](results/chart.json.gz) and [all spelling variants](results/repeat-titles.json.gz).

| Removed | Sizes of groups | Total | Mean | Mean equals any retained value |
|---|---|---:|---:|---|
| أرفع | 5 + 1 | 476 | 79⅓ | No |
| أمنع | 6 | 666 | 111 | Yes, أعلى |
| أعزّ | 2 + 3 + 1 | 749 | 124⅚ | No |
| أجلّ | 1 + 4 + 1 | 793 | 132⅙ | No |
| أجمل | 3 + 1 + 2 | 753 | 125½ | No |
| أعلى | 4 + 1 + 1 | 716 | 119⅓ | No |
| أبهى | 5 + 1 | 809 | 134⅚ | No |

Write the residual as the total less six times the value of the next-to-last word. The observed value is zero. Restoring every article or giving every initial hamza an extra point leaves it unchanged. Counting a second ز and ل for the two doubled consonants gives **+37**. Reading only the final yāʾ shape of أعلى as alif gives **+45**, changing only أبهى gives **−9**, and changing both gives **+36**. Doing both and doubling the consonants gives **+73**. Removing أمنع still gives the smallest absolute residual for the next-to-last constraint in all 32 variants. Allowing any member and minimizing the distance instead can select أرفع. Exact and approximate agreement are different tests.

## What the grid contributes

There are 355 spellings in 361 numbered places. Six spellings occur twice, leaving 349 unambiguous addresses. [One calculation](chart.py) grows groups and checks which are simple paths. An [independent implementation](chart_audit.py) repeats the count and checks all sixes in a small rectangle by direct enumeration, plus all 278,460 choices with the observed row counts. Both give the following under our regular spelling conventions.

| Six distinct unambiguous places | Connected | Simple paths | Same shape including reflections and rotations | Sum 666 | Mean equals any member |
|---|---:|---:|---:|---:|---:|
| Whole table | 50,986 | 19,169 | 1,834 | 5 | 68 |
| Also start with alif, with two three-letter and four four-letter names | 95 | 55 | 7 | 1 | 1 |
| Original all-four-letter comparison | 48,077 | 18,041 | 1,721 | 4 | 60 |

The last two columns count among connected sets. In the whole chart two of the five sets totaling 666 have the same shape as the quotation. Three retain a word of value 111. Only one retains **أعلى**. Changing the treatment of a standalone or seated hamza changes the five to as many as six. The 95-group result is stable. The first comparison plan mistakenly described أعز and أجل as four written letters. [The correction](spelling-correction.md) preceded the counts, after we had seen the spellings and addresses. The original all-four-letter test excludes the very case under study.

| What is supplied besides connectivity and a mean equal to the penultimate word? | Sets left | Orders left |
|---|---:|---:|
| Only the length, six | 68 | 8,520 |
| Only the length and the last word أبهى | 2 | 48 |
| Only the length and penultimate word أعلى | 1 | 120 |
| Length and last two words | 1 | 24 |

Three of the 68 sets have two possible words at the mean. The alternative with last word أبهى occupies I.5–7 and II.4–6, and gives **أعدل** at the mean. Hiding each single title in the original while giving the other five in place leaves one answer each time when connectivity and the mean are both required. Six heavily overlapping checks of one known text do not constitute six forecasts. [Full ambiguity results](results/title-order.json.gz)

**How often is uniqueness automatic?** Among 349 possible words at the mean, 295 give no solution, 41 give one, 10 give two, two give three and one gives four. Once a solution exists, uniqueness is common. Out of 658 connected groups containing أعلى, only the quotation is within five points of 666. Using every cell including duplicate addresses gives 59,922 connected groups with distinct spellings, or 60,068 if the same name may occur twice. Only one qualifying group remains for أعلى in either case. Permitting diagonals instead gives **five exact solutions** among 9,619 groups containing أعلى with unambiguous addresses. Joining the ends of each row does not change the 658. [Checks from the anchor](repeat-plan.md)

### Keep the two rows and spelling lengths

The first row contributes two three-letter and two four-letter names. All names in the second row have four letters **in the observed group**. For seven allow removing any one and ask about the remaining six. For “both” the same removal must pass both tests.

| Starting choices | Total | Connected | Sum 666 | Both |
|---|---:|---:|---:|---:|
| Any four from I and two from II | 278,460 | 81 | 236 | 1 |
| Match the lengths within each row and initial alif | 53,856 | 18 | 69 | 1 |
| Also keep the final pair | 1,056 | 4 | 2 | 1 |
| Four and three with lengths, then one omission | 269,280 | 345 | 2,005 | 15 |
| Also keep the pair in the seven | 7,920 | 81 | 78 | 15 |

The 15 are extensions of the same six. A much closer comparison preserves the two actual blocks within their rows. Rotating the two rows independently yields **78 of 361** connected, 30 of those simple paths. Rotating both together yields **15 of 19** connected. The choice of alternatives matters greatly.

Two missing corners each complete a square around a turn in the path. **I.10 أعظم** resembles the word in the Persian introduction. **II.8 أكثر** works just as well geometrically. Neither is implied as a next word. [Geometry plan](connected-plan.md)

### How much could arithmetic do alone?

For each vocabulary, fix أعلى and أبهى, require the observed mixture of written lengths and initial alif, and choose four distinct other titles, ignoring order. The two fixed titles have values 111 and 18. The total for the remaining four must be 537. [All vocabularies and hidden-word alternatives](results/mean.json.gz)

| Source of candidates | Ways to choose four | Ways to make the sum | All six true words available? |
|---|---:|---:|---|
| Spellings in the chart | 1,246,140 | 1,089 | Yes |
| Earlier 191-title list | 1,050 | 2 | No, missing أجل and أجمل |
| Báb, outside the two sources | 647,782,695 | 447,125 | Yes |
| Báb, restricting to article runs | 19,164,483 | 12,974 | Yes |
| Bahá’u’lláh, outside the two sources | 34,358,688 | 21,961 | Yes |
| Bahá’u’lláh, restricting to article runs | 714,630 | 513 | Yes |

From the chart with only أعلى fixed and no adjacency, 68,846 of 143,721,480 choices hit the sum. Hide one title at a time and require only the mean and the right length. The numbers of possible chart spellings in quotation order are **2, 1, 1, 1, 6, 1**. The first title can be أرفع or أعرف.

## Can it predict a deletion elsewhere?

The [plan](mean-plan.md) uses maximal sequences beginning with the letters ال and [stops for common grammatical words](nineteen-titles-plan.md). They are mechanical surrogates for lists. A longer sequence of 4 to 19 distinct words and the result of removing exactly one interior word must both occur in different works. Exclude the two original readings and their families, and the summary supplying the chart. These are comparisons of strings. A common formula need never have been copied or edited from the other occurrence.

**No other seven in the Báb led to a six in Bahá’u’lláh.** All 43 comparisons in that direction begin with four or five words. Across both inventories, including within each, there are 2,357 comparisons and 1,225 longer sequences with a single attested interior difference. Only four of these have length seven. The 420 unambiguous cases involving ‘Abdu’l-Bahá or the Qur’án yield no numerical calls.

| Rule on 1,225 unambiguous cases | Correct | Incorrect | Remaining cases |
|---|---:|---:|---:|
| Mean equals next-to-last | 0 | 1 | 1,224 |
| Mean fixed at 111 | 2 | 1 | 1,222 |
| Mean equals any member | 0 | 3 | 1,222 |
| Remove the second word | 774 | 451 | 0 |
| Connected, or connected plus mean | 0 | 0 | 1,225 including 20 with all addresses |

Repeatedly removing the second word is a useful benchmark for ordinary syntax. Of 22 additional six-word windows in BB and BH with unique addresses, none is connected or balanced. In 15 other seven-word windows the numerical and geometric rules make no selection. No shorter result from the positional rule appeared as a full run elsewhere. [All omission results](results/omissions.json.gz)

### The boundary at الله

Removing the initial ال mechanically from الله leaves له. This is poor morphology. [Making الله a boundary](position-plan.md) leaves 1,017 unambiguous comparisons. The next-to-last mean chose only twice.

- In [BH03453 ¶5](https://portlandiator.github.io/PI_browser/?id=BH03453&paragraph=5&lang=original) the second word is the difference from [BH01663 ¶4](https://portlandiator.github.io/PI_browser/?id=BH01663&paragraph=4&lang=original). **الملك العزيز المحمود** gives 121, 125, 129 without articles.
- In [BH00402 ¶4](https://portlandiator.github.io/PI_browser/?id=BH00402&paragraph=4&lang=original) the rule chose the third. [BH00056 ¶32](https://portlandiator.github.io/PI_browser/?id=BH00056&paragraph=32&lang=original) differs at the second.

Removing the second word got both right, and 678 of 1,017 overall. Restricting to the 191-title list, allowing a first conjunction, or taking only uniquely addressed chart titles gave 1/2, 1/2 and zero numerical decisions respectively. Allowing any position gave 51 pairs differing by الأمنع and only seven unambiguous cases. Two other pairs ending in الأعلى الأبهى lost الأمنع first among epithets.

A family split gave 5,167 training and 1,569 held-out **distinct sequences**. Among four-word trials, choosing the more familiar ending succeeded on 156 of 173 decisions, versus 139 for always dropping word two. Excluding even a training occurrence of either shorter answer left ten cases. The endings tied the simple rule at six of eight decisions. Choosing the more familiar beginning got four of nine. [Details](results/title-place.json.gz)

## Why the small tail areas need caution

A comparison kept the texts and orders fixed and reassigned abjad values within their numerical ranges, preserving alif and lām. Of 100,000 tables including the real one, 102 give the equality for the quoted penultimate word. The original formulation was chosen with the quotation visible. This comparison answers only what the chosen arithmetic does to these very words.

Among 256 six-word sequences with distinct words in BB and BH, 29 from BB and 227 from BH, four have a member at the mean. All four place it next to last. **Three are rearrangements of the same invocation.** They preserve the total automatically. Only six of the 100,000 grouped tables reached four hits. Counting each set and penultimate word once leaves two hits in 252, with 38 of 100,000 tables reaching two. Omitting sequences with الله leaves one in 177, with 1,437 tables reaching one. These figures do not account for the discovery process. [Deduplication plan](two-means-plan.md) · [Alternative alphabets](results/two-means.json.gz)

The three versions occur at [BH00778](https://portlandiator.github.io/PI_browser/?id=BH00778&paragraph=1&lang=original), [BH00696](https://portlandiator.github.io/PI_browser/?id=BH00696&paragraph=1&lang=original) and [BH05930](https://portlandiator.github.io/PI_browser/?id=BH05930&paragraph=1&lang=original). Count the six complete words after بسم. One order gives **الله الأقدس الأمنع الأعزّ العليّ الأعلى**. The total 846 is six times the value 141 of العلي. Excluding الله yields 780 for five, including بسم yields 948 for seven. [Copies differ](title-copies.md). The other three permutations were absent. The one additional qualifying opening, [BH01036](https://portlandiator.github.io/PI_browser/?id=BH01036&paragraph=1&lang=original), gives 1,840 in place of 846. Its five- and seven-word counts fail as well. There was no eligible opening ending البهي الأبهى or further example in the reserve texts. [The wider test](title-order.md) found no general advantage outside length six.
