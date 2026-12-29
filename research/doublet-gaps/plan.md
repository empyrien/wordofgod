# Does a doublet of the Báb specify what Bahá’u’lláh puts between its words?

Written before `study.py`. Nothing has been run. No outcome is known for the new totals.

## Evidence and corrections

- BB00052 ¶11 has **two** words in each expression: العليّ الأعلى and البهيّ الأبهى. The runs with an inserted
  middle word (العالي, الباهي; order 123) are Bahá’u’lláh’s. The Báb has 213, العالي العلي الأعلى
  (`openings.md`, `six-orders.md`).
- `draft.md` attributes the three-form runs to the Báb. It also predicts a word *after* a pair, picks it by
  frequency in a corpus that includes the targets, and uses controls for which the rule makes no prediction.
  I use none of its design. It was never run.
- Adjacent triples in all six orders are already done. **New totals here start at two intervening words.**
  One-word gaps are reported separately as earlier territory.

## Hypothesis and grammar

A source doublet is two adjacent definite words in the Báb, of one root, that are two of three degrees:
P (فعيل, فعول or the plain three letters), A (فاعل), E (أفعل, feminine فعلى). In Bahá’u’lláh, find the same two
words in the same order with 2–12 words between them. The prediction is **one exact word**:

1. Grammar of degree: the missing one of P, A, E, from the same root.
2. Agreement: the article, the gender of the pair, and و if the visible last word has و.
3. Spelling: the commonest form in **the Báb** that meets 1 and 2. If he has none, the rule abstains.

Agreement can only narrow the choice. So I also ask: when some agreeing word of the root does stand in the gap,
is it the predicted one more often than a uniform or Báb-frequency choice would give? Wrong gender, wrong
conjunction and missing article are counted as well.

## Tests (six primary p-values, Holm corrected)

| | Question | Control in which the same outcome could occur |
|---|---|---|
| P1 | Is the predicted word inside the gap? | Equal-length windows just before and just after the same pair |
| P2 | Does the Báb’s doublet matter? | Same-root pairs in Bahá’u’lláh whose words the Báb has but never puts side by side; same rule |
| P3 | Does the wording continue? Ordered overlap of content words in the 15 words after the pair, against the Báb’s 15 | Equal numbers of continuations of his *other* doublets, from the same work where possible |
| P4 | Is it the order that continues? | The same words reversed, compared with the same reversal for other doublets |
| P5 | Any roots: he has *x y*, Bahá’u’lláh has *x m y*. Is *m* the best link in the Báb’s word-to-word transitions? | *x y* never adjacent in the Báb but linkable, matched on link strength and number of candidates |
| P6 | As P5 with **two** exact words in order | As P5 |

P5 and P6 drop any pair for which the Báb himself has wording of that length between the two words. That would be
recall. Also reported, not primary: reversed pairs, ‘Abdu’l-Bahá as target, predictions swapped between roots
(whole-corpus chance), and whether two successive doublets keep the Báb’s order.

## Safeguards

- Vocabulary, frequencies, stop words and predictions come from the Báb only.
- Roots علي, بهي and طهر are out of all new same-root totals (P1–P4). They are listed as recovery tests:
  BB00052 ¶11, five triples of the first kind and two of the second should reappear.
- **Copies:** a site is dropped if a seven-word string touching it is also in the Báb. For P3 and P4 only
  wording up to the pair decides this; seven-word runs in the continuation score zero in both arms.
- **Repetition:** identical surroundings count once. Roots, not occurrences, are the unit for P1–P4; pair types
  for P5 and P6. The largest share of hits from one root and one work is shown.
- **Spelling:** main folding; the index spelling as supplied; a looser one (final ا/ى in أفعل, و ignored); all
  languages instead of Arabic only. Hits are also compared with the Báb’s written letters in `forms.tsv`.
- **Reserve:** Bahá’u’lláh and ‘Abdu’l-Bahá families in split 4 are counted for eligibility, never scored. The
  one exception is the recovery list, which covers every split for the three known roots. Earlier studies used the whole collection, so this is unscored for these tests, not unseen material.

## Reading the result

- The specific claim needs **both** P1 and P2 at corrected p < .05. P1 alone shows only that words of one root
  cluster. The sustained claim needs both P3 and P4. P5 or P6 alone would show a general link in phrasing, not a key.
- Fewer than 20 sites or 8 roots (20 pair types per arm for P5 and P6) is reported as **insufficient** and
  enters Holm as p = 1.
- Zero hits is a failure of the rule and will be stated as one.

## Limits

Roots are matched by letter pattern, without a parser, so some pairs will be accidental (nisba adjectives, nouns
such as العالم). This affects both arms. Indefinite pairs are left out because verbs would flood them. There is no
Qur’án file here, so shared Qur’ánic wording is caught only if the Báb also has it.

## Output

Up to 40 cards in original script: 10 doublets, 8 same-root pairs without a doublet, 4 reversed, 4 + 4 two-word
links, 5 + 5 continuations. The first 30 are drawn by hash without regard to hits. The continuation cards are the
**highest-scoring** real and control cases, chosen the same way, so they illustrate and do not measure.
Files: `summary.json`, `coordinates.csv` (no text), `cards.md`, `withheld.json`, `private-key.json`.
