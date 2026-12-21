# “Every” and two ways of saying “before”

[Candidate rule](reversal-plan.md) · [Predictions around the words](eight-plan.md) · [Actual positions](evidence.json)

## The candidate that broke at a sentence boundary

In the [second paragraph of BH01697](https://portlandiator.github.io/PI_browser/?id=BH01697&paragraph=2&lang=original)
the forward-order filter found **hearts, intellects, souls, bodies**.
The earlier verb ينزلن refers to descriptions returning to their
places in human hearts. A question and an oath intervene before the
parallel clauses. Joining the earlier heart to the later three words
creates a false four-term list.

Here is the full shape of the later sequence. The English column is
a guide to the nouns, not an authorized translation. The coordinates
use normalized words, counting the conjunction و as a separate word
when it stands alone in PI.

| Word | Subject following كلّ | Gloss | Word after the predicate |
|---:|---|---|---|
| 43 | العيون | eyes | عن |
| 52 | اللسان | tongue | عند |
| 60 | الآذان | ears | لدى |
| 69 | العقول | intellects | عند |
| 77 | النفوس | souls | لدى |
| 85 | الأجساد | bodies | عند |
| 93 | العظام | bones | لدى |

[INBA 92, image 62, p. 117, right column, lines 11–17](https://afnanlibrary.org/d/inba_v092-dark/?page=62)
shows the order and alternating prepositions. The work starts on
p. 116. The preceding heart word and later seven subjects can be
checked on the same page. The last word in each parallel clause
addresses the same “Thou” with a final kāf.

The predicted continuation **failed**. Positions 69, 77 and 85
looked evenly spaced. Only the two immediately preceding tokens
و كل are the same in all three contexts, below the fixed threshold
of four of seven. Word 61 is صميم. The ears are one token earlier.
Word 93 continues the list past the predicted end. Joining standalone
wāw gives the last four heads at 64, 71, 78, 85. The step changes
from eight to seven. The repeated grammatical structure survives.

A different short case, [BH06432 ¶3](https://portlandiator.github.io/PI_browser/?id=BH06432&paragraph=3&lang=original),
has فؤادك before a command to ascend and then نفسك، قلبك، جسدك، عقلك.
Neither order predicted by “All Food” fits, even retaining both heart
words. Keywords can make a paragraph appear closer to the model than
the full construction does.

## Does the alternation recur?

[Plan excluding BH01697](alternation-plan.md) · [Code](alternation.py) · [All blocks including discovery](particle-blocks.csv) · [Tests and sensitivities](particles.json)

The last six clauses have alternating عند and لدى. Both can express
being in someone's presence. In all other records one other run of six
appears under the main 18-position gap rule. [BH00305 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00305&paragraph=3&lang=original)
has **كل ذي**, “everyone possessed of”, with knowledge, wealth, might,
power, permanence and radiance. The [Bahá’í Reference Library](https://www.bahai.org/r/578303202)
also has the six in order. **Another clause intervenes after the
fourth**, with في ساحة قدسه. Keeping only the two prepositions
conceals it. A 12-position limit breaks the run. The two prayers
share a rhetorical device, with different frames. There is no other
case of six under the narrower كل plus two tokens and preposition
test. The search includes لدي when it has another grammatical use.

For the comparison take the first eligible block in each work, even
when it is all one word. Hold the number of each word and the occupied
positions fixed. Count the switches between adjacent members. Under
random order in a block with counts a and b the mean is 2ab/(a+b).
The exact distribution counts compositions into alternating runs and
convolves over works. Exhaustive enumeration through 11 entries checks
the calculation. The test is one-sided for more switches, with Holm
correction over the two authors.

| Other works | First blocks | Constant | Switches | Null mean | Raw p | Adjusted p |
|---|---:|---:|---:|---:|---:|---:|
| Báb | 28 | 26 | 3 | 2.67 | .556 | .556 |
| Bahá’u’lláh | 57 | 21 | 60 | 55.13 | .103 | .206 |

Only two BB blocks have variable scores. Taking the first mixed block
gives 4 and 37 works respectively, with raw p of .407 and .123.
Removing identical seven-token context tuples leaves the BB
comparison unchanged and reduces BH to 56 works with raw p = .085.
At gap 24, and with single wāw joined, there is
still one other six in BH. No six appears in BB. These nulls model
permutations of words, not an author's full grammar. The exact
comparisons give **no reliable general excess** of switching.
