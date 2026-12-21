# Which words does the Báb actually explain?

**The ruby example did not yield a general reading rule.** A search for a phrase like “which is” can join the wrong words. The Báb sometimes ends one thought by mentioning eyes and then goes on to describe God. The adjective that follows describes God. A word search can mistakenly assign it to the eyes.

That problem survived the move to the later texts. For example, two terms from one of the Báb's explanations occurred three positions apart in a text of Bahá’u’lláh. The second was the name of a Sultan. We documented why that matters and kept the near miss.

[Rules before reading](https://github.com/empyrien/wordofgod/blob/28a61485d179b428f0babbad190fb18e1b67ebd2/research/explanations/plan.md) · [The ruby example](../ruby-and-certainty/README.md) · [The eight words and the controls](fragment.md) · [Earlier, broader study of individual letter meanings](../letter-meanings/README.md)

## First read the Báb

We used only the original languages in 617 representative texts. The exact marker was a form with the definite article followed by و هو or و هي, joined or separated, then a second definite form. The screen found **236 sites, 183 different ordered pairs, 64 source texts**. This misses other ways of defining a word. Two separately shuffled groups of six AI readers judged the pronoun antecedent at every site without seeing any later prose.

| Both readers at one site | Sites |
|---|---:|
| The second term identifies or explains the first | 19 |
| A description of the same thing | 2 |
| The pronoun refers elsewhere | 195 |
| Both uncertain | 6 |
| Different decisions | 14 |

The readers agreed on the motivating [ruby passage](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=225&lang=original). After removing that and the specified related terms, 18 agreeing sites supplied 17 distinct explanation pairs. The other group of interest contains 141 distinct pairs where both readers assigned a different antecedent. We [fixed the readings and source results on GitHub](https://github.com/empyrien/wordofgod/commit/1df843ec9f21e7723ac7d9a468b4911840202d79) before running the later comparison.

### Is there a second square?

The search allowed **any** ordered substitution of two letters by two others with the same abjad sum. Both words must undergo the same substitution, retaining every other letter. The new words must occur in the vocabulary. One must occur beside the explanation and the other beside the first noun in the same work. Two programs agree.

| Screen | Word pairs | Both spellings use the 28 letters | At least one possible substitution | Positional choices | Both resulting nouns attested |
|---|---:|---:|---:|---:|---:|
| All candidates, including the example | 183 | 123 | 9 | 78 | 1 |
| All candidates outside the exclusion | 180 | 121 | 8 | 62 | 0 |
| Agreed explanations outside the exclusion | 17 | 7 | 0 | 0 | 0 |

The only full match is the one that suggested the rule. It consumes 16 of the 78 possible choices. In the same work the two upper nouns occur together in 254 paragraphs when requiring the unprefixed forms, reflecting the repeated prayer. That is one recurring pairing. We cannot call this a failure in 17 independent tries. No new approved pair even reached the arithmetic test. In a supplementary check giving ة the value 5, 14 of the 17 use assigned letters. One pair then permits six substitutions. None supplies both new nouns. Extending the vocabulary to forms with attached particles leaves the strict result unchanged.

## Do the original pairs occur together in Bahá’u’lláh?

We set aside the previously identified families and retained 11,364 nonempty representatives with 4,075,319 words. We allowed a difference of at most 19 positions in either direction within a paragraph.

For the formal comparison, five of the seventeen source pairs lost at least one endpoint in the target vocabulary. A repeated term and a final unpaired row left **five blocks of two relationships**. Each block compares the actual partners with their exchange, preserving all four words. For each relationship we counted the share of works with the first term in which the second occurs nearby. We then compared the sum of the two shares with that under exchange. This is a small lexical comparison, with strong genre and usage effects.

| Same five blocks | Actual pairs win | Exchanges win | Ties |
|---|---:|---:|---:|
| Main comparison | 1 | 2 | 2 |
| Definite forms only | 1 | 1 | 3 |
| Omit exact spans also present in the Báb | 1 | 2 | 2 |
| Earlier Shaykhí material | 4 | 1 | 0 |
| Earlier Arabic volumes | 2 | 3 | 0 |

The main sign test has only three non-tied blocks, one win and an exact upper tail of **7/8**. Our minimum was ten non-tied blocks. Earlier material also supports ordinary associations. In the different-antecedent comparison the original neighboring words won 19 blocks, lost 9 and tied 8. That exploratory upper tail is about .044, compared with .192 for definite forms. These pairs came from clauses where the pronoun referred elsewhere. Proximity can persist for reasons unrelated to a definition. No criterion for transfer was met.

### What seven close contacts actually say

Seven different pairs produced local contacts. We kept the first of each under the fixed selection, including pairs unavailable to the matched test. We gave the surrounding words to two new AI readers without the source interpretations. Neither marked an identification or a metaphor between the selected tokens at any of the seven sites. Six pairs of readers agreed on category. In the last ambiguous case one saw a loose connection and the other only proximity.

| The two search terms | Later location | What the sentence says |
|---|---|---|
| عقل · مراد | [BH00292 ¶14](https://portlandiator.github.io/PI_browser/?id=BH00292&paragraph=14&lang=original) | A report about the mind of Sultan Murád. His personal name has the spelling of the other term. |
| قطب · اصل | [BH01510 ¶10](https://portlandiator.github.io/PI_browser/?id=BH01510&paragraph=10&lang=original) | A firmly established tree and an attempt to remove it from its ancient root. |
| مدينة · جلال | [BH00125 ¶7](https://portlandiator.github.io/PI_browser/?id=BH00125&paragraph=7&lang=original) | A quotation about Jerusalem bearing the glory of God. |
| باء · عرش | [BH00048 ¶2](https://portlandiator.github.io/PI_browser/?id=BH00048&paragraph=2&lang=original) | The phrase about circling the throne is under **Jím**. The preceding Bá’ has its own clause. |
| هاء · ارادة | [BH00048 ¶2](https://portlandiator.github.io/PI_browser/?id=BH00048&paragraph=2&lang=original) | The will of God appears before the clause on Há’. |
| هاء · كلمة | [BH00027 ¶90](https://portlandiator.github.io/PI_browser/?id=BH00027&paragraph=90&lang=original) | The program allows a prefix ب. It therefore mistakes بهاء in a blessing for “by Há’”. This is the disputed loose link. |
| حسين · مظلوم | [BH00013 ¶70](https://portlandiator.github.io/PI_browser/?id=BH00013&paragraph=70&lang=original) | The person addressed is asked to listen to the Wronged One. |

The contact tables preserve the automatic scores even for mistakes. There are 795 tokens that admit more than one candidate analysis by this finite word list. Additional false splits such as بهاء can occur even with just one candidate. The grouped vocabulary does not establish dictionary senses. For the apparently strongest reading of the words between matches, see [why moving the selection back one word was equally persuasive](fragment.md).

## Reproduction

Start in this directory, using Python 3.12 and the three [source directories](../when-four-hundred/reproduction.md#replay-from-original-sources). No translation or network access is required by the analysis.

~~~sh
python3 -B verify.py "$COLLECTION" "$SCHOOL" "$HISTORY"
~~~

The verifier rebuilds positions and the two reader assignments, each arithmetic run, target selection, controls and all target scores. It checks the correspondence of each masked presentation to its reading. The qualitative judgments are inputs. They cannot be generated by the verifier.

* [Candidate extraction](collect.py), [coordinates](markers.csv), [source packets](mask.py), [instructions](instructions.md), [472 judgments](readers.csv), [distinct pairs](pairs.csv), [summary](source.json)
* [First arithmetic check](source.py), [opportunities for each pair](opportunities.csv), [actual square](squares.csv), [independent enumeration](square_b.py), [sensitivity and alternatives](square_b.json)
* [Target search](targets.py), [exclusions and counts](totals.json), [matched groups](cohorts.csv), [each relationship](edges.csv), [comparisons](differences.csv), [all locations](contacts.csv), [closest in each work](nearest.csv)
* [Seven examples](selected.csv), [context prompt](later.md), [reader mapping](context-key.csv), [judgments](context-readings.csv), [masked selection](blind.py), [replay](verify.py)

Separate assignments can share model biases. These are working readings for human review.
