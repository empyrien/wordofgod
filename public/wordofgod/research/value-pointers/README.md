# How the Báb uses a name or letter to specify a number

In the *Persian Bayán*, the Báb sometimes tells readers how to check a number encoded by a word. In Váḥid VII, Báb 10, he gives an arithmetic check on **مستغاث** (*Mustagháth*), and then spells out the number in the prescription itself. In VIII.14, the named letter **ذ** gives the number in a daily recitation prescription. Both work as positive controls for a proposed numerical reading. [VII.10, INBA 62, printed pp. 252–253](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=256) · [VIII.14, printed p. 296](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=300)

## VII.10 and the name Mustagháth

The Persian directs the reader to cast out the number of **اللّهم** one unit at a time. The number of the bare name falls short by **احد**. With alif and lám included, the number exceeds the multiple by **حيّ**. On the following page the Báb says that writing **دوهزار و يك اسم**, “two thousand and one names,” in the talisman suffices. Page 252 includes the wording **و اگر با الف و لام حساب كنى اسم مستغاث را عدد اسم حيّ زائد ميايد**. The arithmetic works on the written letters, with shadda left unexpanded. [Persian comparison, p. 252](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=256) · [Explicit count, p. 253](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=257)

| Spelling | Value | Role |
|---|---:|---|
| اللهم | 106 | Number repeatedly subtracted |
| احد | 13 | Deficit from the next multiple |
| حي | 18 | Excess with the article added |
| ال | 31 | Value added by the article |
| مستغاث | 2001 | 19 × 106 − 13 |
| المستغاث | 2032 | 19 × 106 + 18 |

The deficit and excess describe the same possible values, since 13 + 18 equals 31. Without the written-out count, the arithmetic identifies numbers congruent to 93 modulo 106. The separate word **غياث**, another timing term in the *Bayán*, has value 1511 and fails the arithmetic check. The 720 permutations of the six letters of **مستغاث** all pass. Their shared value cannot establish their order.

The text calls the target an **اسم** (“name”). To test what that context adds, we masked the name in the comparison and withheld pages 252, 253 and 296 when forming the candidate list. There are 65 distinct spellings immediately following standalone **اسم** elsewhere in the same transcription under the specified normalization. One meets either arithmetic clause, **مستغاث**, and the revealed name and the written-out count both agree. Across all 6,365 eligible spellings in those pages, without the grammatical restriction, 40 satisfy the arithmetic. The literal count of 2001 or the highest value in the residue class each independently select **مستغاث** in this corpus. Requiring the bare name to be above every candidate, regardless of residue, fails because the corpus includes **المستغاث** with its article. These outcomes describe this witness and its candidate vocabulary.

## VIII.14 and the letter dhál

In VIII.14, the opening Arabic prescription and the Persian explanation each state a number of verses to recite or, if the reader is unable, a number of repetitions of the prescribed invocation. The explanation names **ذال**, the letter dhál. A reader who takes that as a letter reference predicts **ذ = 700**. Adding the letters in its written-out name would instead give **ذال = 731**. The masked check recovered all four written counts, twice **سبعماة** in Arabic and twice **هفتصد** in Persian. These are four expressions of one prescription. [Arabic and Persian text, printed p. 296](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=300)

## Reproduce the masked checks

The passages were known during selection. The procedure and candidate set were fixed before the scorer exposed the masked answers. The arithmetic can be checked independently of the written-out totals, and the wording provides a way to choose a candidate class or letter referent before doing the arithmetic. Both tests concern explicit prescriptions. [Procedure](protocol.md) · [Frozen predictions](predictions.json) · [Unmasked score](score.json) · [Full vocabulary comparison](context.json) · [Code](check.py)

Save the [Afnan Library Word transcription](https://www.datocms-assets.com/74307/1662999340-inba_typed-bwc-062.doc) as `INBA062.doc`. From the site directory on macOS, run the following. The first Python invocation creates the prediction file and prints its SHA-256. The second verifies that file against the fixed procedure and scores it against the withheld pages.

```sh
textutil -convert txt -stdout INBA062.doc > INBA062.txt
python3 research/value-pointers/check.py INBA062.txt predictions.json
python3 research/value-pointers/check.py INBA062.txt predictions.json --score
python3 research/value-pointers/check.py INBA062.txt predictions.json --compare-context
```
