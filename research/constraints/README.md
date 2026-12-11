# Can a number and its neighbors recover a name?

**Yes, when the text actually supplies a number in place of a name.** We covered the explanations beside written numerals in Arabic and Persian records. Sometimes dozens of words fit the number, and dozens fit the sentence, but only one fits both. In passages without a supplied explanation the same test was much less productive. We have yet to recover a previously unknown sentence.

[Letters inside numbers and the Long Healing Prayer](letters.md) · [Bahá’u’lláh’s explanation of the nineteen figures](commentary.md) · [Earlier test using a supplied value and rhyme](../fourteen/transfer.md)

## Try it with the same two words

The expression **سیّد ___ علیه** gives a title before the gap and the beginning of a blessing after it. Imagine seeing only “Siyyid ___, upon him …”. In the reference records 50 different one- or two-word expressions fit. The most frequent, by number of records, is ‘Alí. We now uncover the numerals in three passages, keeping the editors’ readings covered.

| Passage | Numerals in the gap | Choices by number alone | Choices fitting both | Result |
| --- | --- | ---: | ---: | --- |
| [BH00059 ¶19](https://portlandiator.github.io/PI_browser/?id=BH00059&paragraph=19&lang=original) | 14 | 52 | 1 | جواد · Jawád |
| [BH00275 ¶23](https://portlandiator.github.io/PI_browser/?id=BH00275&paragraph=23&lang=original) | 92 | 125 | 1 | محمد · Muḥammad |
| [BH02136 ¶5](https://portlandiator.github.io/PI_browser/?id=BH02136&paragraph=5&lang=original) | 110 then 223 | 4 | 1 | علي اكبر · ‘Alí Akbar |

The reference supplies the words fully written in [BH00897 ¶4](https://portlandiator.github.io/PI_browser/?id=BH00897&paragraph=4&lang=original), [BH00603 ¶22](https://portlandiator.github.io/PI_browser/?id=BH00603&paragraph=22&lang=original) and [BH00825 ¶13](https://portlandiator.github.io/PI_browser/?id=BH00825&paragraph=13&lang=original), respectively. In the [INBA 31 copy, p. 81, first line](https://www.datocms-assets.com/74307/1659043611-inba_v031.pdf#page=44), 92 appears above the line by the title. Its presence does not identify the hand that added it.

**Why 92 is instructive.** Muḥammad gives 40 + 8 + 40 + 4 = 92. Nabíl gives 50 + 2 + 10 + 30 = 92 too. Only Muḥammad occurs in this exact position in the comparison texts. Among all 34 individual spellings between those two words, **no two have the same abjad value**. This is a property of this particular vocabulary. We inspected it after noticing the successful examples. It does not make the number 92 a universal identifier.

The third case has a further variation. Two passages give a single 333, the sum of 110 and 223. Our original rule missed both. Allowing a sum across two words recovered them, but made two earlier answers ambiguous and added two errors overall. [All changes and comparison frequencies](alternatives.json) · [All 34 forms and their sources](partials.json)

## How much did the clues help?

The [pinned Partial Inventory](../partial-inventory/README.md) contains 11,659 nonempty BH records and 651 nonempty BB records. BH designates catalogue material associated with Bahá’u’lláh. It includes reports, secretarial language, quotations and repeated formulas. Each occurrence is a textual location, and cannot automatically be attributed to the author’s own hand or voice.

We took every group of numerals immediately followed by a square-bracketed reading in BH, including dates and possible notes. This gave **1,401 locations in 505 records**. The program removed the readings from the clues. It sought one- and two-word candidates in 10,874 other BH records, excluding records with these target patterns or any run of exactly three digits. It used the [existing abjad values](../fourteen/counts.py), with the [rules for separate values, joined values and individual digits](follow-up.md). It retained only spellings attested with the immediate neighbors on each available side. It gave no answer if the resulting list was empty or ambiguous.

The [prediction fingerprint](https://github.com/empyrien/wordofgod/commit/17a44f5) was committed before scoring. Several conventions and examples were already familiar. This was computer masking of the editorial answers, with separate prediction and scoring steps. There was no independent blinded reader. The score compares normalized spellings with spaces removed. Editorial agreement by itself does not establish the historical reading.

| Information used | Agreed | Disagreed | No single answer |
| --- | ---: | ---: | ---: |
| Number alone | 0 | 1 | 1,400 |
| Neighbors alone, require uniqueness | 138 | 44 | 1,219 |
| Neighbors alone, choose most widely attested | 697 | 444 | 260 |
| **Number and neighbors** | **1,064** | **6** | **331** |
| Also require an address marker | 23 | 0 | 1,378 |
| Always guess the most common editorial reading | 1,107 | 294 | 0 |

In 927 of the 1,064 agreements, the surrounding words by themselves admitted multiple choices. Of the 331 abstentions, 315 had no candidate and 16 had several. Four disagreements concern the spelling of hamza, one a date and one an empty normalized answer. All six count against the procedure. The constant answer is a comparison selected from the answer key. Guessing it indiscriminately gives more total agreements at a much larger cost in mistakes.

**The repetitions dominate.** Of the 1,064 agreements, 887 give بهاء الله, 91 give الله and 71 give بهاء. That leaves just 15 others. Nine of those are the same Jawád example in the same surroundings. Of **36 distinct number and answer pairs** in the entire set, just **eight** were successfully recovered at least once. These counts do not justify a significance claim about unusual messages.

A separate, less exposed group excluded all cases with a three-digit component or a component equal to 9 or 66. Of 42 cases, the combined rule gave **11 agreements, one disagreement and 30 abstentions**. Those 11 agreements were nine Jawáds and two Muḥammads. Requiring a marker of address removed the error. No more than two distinct readings were recovered in this group.

[Masked predictions](predictions.json) · [Scores and every miss](score.json) · [Alternative test](alternatives.md) · [All comparisons](alternatives.json)

## Testing numbers without an adjacent explanation

The [strict procedure](transfer-plan.md) required a unique contextual answer, an address marker, evidence of that use elsewhere and stability when two-word sums were allowed. We searched 1,672 BH and 237 BB number groups. **81 of 1,909 had a unique local fit, 12 had an address marker and zero passed all the requirements.** Most numbers were never known to be names. This result applies to the specified filters and the available reference texts.

As an exploratory follow-up, we dropped the right-hand neighbor and reused only the combinations of title and number that had yielded a uniquely correct answer in the masked benchmark. We had seen the immediate neighbors. We [recorded three predictions](https://github.com/empyrien/wordofgod/commit/34dd7bf) before checking the longer passages and sources. The other nine marked locations received no prediction.

| Passage from the Báb’s records | Prediction | Source review |
| --- | --- | --- |
| [BB00685 ¶6](https://portlandiator.github.io/PI_browser/?id=BB00685&paragraph=6&lang=original) | Siyyid 92 → Muḥammad | An editorial identification supports the name, with a numerical discrepancy. |
| [BB00410 ¶7](https://portlandiator.github.io/PI_browser/?id=BB00410&paragraph=7&lang=original) | Siyyid 14 → Jawád | [INBA 58, p. 169](https://www.datocms-assets.com/74307/1659042403-inba_v058.pdf#page=171) shows 14 above the line. A Mírzá Jawád appears earlier, under a different title. Unverified. |
| [BB00468 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00468&paragraph=11&lang=original) | Siyyid 92 → Muḥammad | The [typed text](https://www.datocms-assets.com/74307/1662988736-inba_typed-bwc-040.doc) retains 92. The [scan near p. 221](https://www.datocms-assets.com/74307/1659043373-inba_v040.pdf#page=223) could not be aligned securely. Unverified. |

The [family letter](https://oceanoflights.org/bab-pub03-23-1-fa/) is worth reading. In [*ʿAhd-i Aʿlá*, printed p. 274](https://oceanoflights.org/file/ahdeh-aala_fa.pdf#page=149), the body gives 92 and 110. [Note 8 on p. 306](https://oceanoflights.org/file/ahdeh-aala_fa.pdf#page=165) identifies Muḥammad, the eldest maternal uncle, and ‘Alí, but prints **91** and 110. The main text and the calculation agree on 92. The note supports the identity while differing on the numeral. It could rely on the same calculation. We found no independent witness spelling the predicted name out at that place.

There is another warning about 92. With the left title alone the reference admits both انام and محمد for this number. The preference for محمد comes from the earlier editorial cases. This is why the follow-up is weaker evidence than an independently verified recovery.

[Every unexpanded number](transfer.json) · [Changed rule](return.md) · [All twelve marked cases](return.json)

## Why we removed the brackets

[Adib Masumian’s introduction to the Bahá’í religiolect](https://bahai-library.com/pdf/m/masumian_bahai_religiolect.pdf#page=13) discusses numerical conventions including 152 and 669. Reading 152 from the right as 2, 5, 1 yields بها. Reading 669 as the blocks 9 and 66 yields بهاء and الله. These use different units. We started with all 417 three-digit runs, of which 274 were 152 and 79 were 669.

The [first procedure](protocol.md) left editorial explanations in the neighbors. Every 669 had an expansion, one with a word intervening. The resulting artificial context defeated all 79 attempts. The [corrected procedure](follow-up.md) removed bracketed material and kept the targets. With a reference of 11,321 BH records free of three-digit runs, 669 gave **61 agreements, zero disagreements and 18 abstentions**. Counting each distinct immediate context once gives 38 of 53. Reversing the block order gave zero agreements. Using the 628 qualifying BB records as the reference gave 11 agreements. The broader bracket benchmark above covers 78 immediately glossed instances and uses a smaller reference, hence its 60 agreements for 669.

For 152, the BH reference gave five formal agreements, 42 disagreements and 227 abstentions. The short spelling بها can also be a pronoun with a preposition. The number appears in the last paragraph 241 times. Signatures and formulaic endings can have very different neighbors from the same name in prose.

When asked simply to choose between the two known readings without the number, the BH reference chose the right class 35 times for 152 and 59 times for 669, with two mistakes in each class and 255 ties overall. Always choosing 152 gets 274 of 353 right. All variants, including longer contexts and the Báb-only reference, are preserved in the [first run](raw.json) and [corrected run](clean.json).

## Reproduce the results

Use the [specified PI Browser revision](../partial-inventory/snapshot.json) as a sibling of the research repository. Run from the repository root with Python 3. The predictions must match the [saved SHA-256](prediction.sha256) before scoring. The last command checks the fingerprint, examples, counts and table arithmetic. Source judgments about manuscript readings remain human checks.

```sh
cd research/constraints
collection=../../../PI_browser/data/collection
python3 -B context.py "$collection" raw.json
python3 -B context.py "$collection" clean.json --clean
python3 -B gloss.py "$collection" predictions.json
python3 -B gloss.py "$collection" predictions.json --score score.json
python3 -B alternatives.py "$collection" predictions.json score.json alternatives.json
python3 -B partials.py "$collection" partials.json
python3 -B transfer.py "$collection" transfer.json
python3 -B return_test.py "$collection" return.json
python3 -B initials.py "$collection" initials.json
python3 -B illness.py "$collection" illness.json
python3 -B check.py
```

[Three-digit test](context.py) · [Masking and scoring](gloss.py) · [Comparisons](alternatives.py) · [Letter values](partials.py) · [Unexplained numerals](transfer.py) · [Transfer by title](return_test.py) · [Initials](initials.py) · [Prayer ending](illness.py) · [Verification](check.py)
