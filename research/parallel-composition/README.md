# Does the address predict the sound of the next phrase?

**The echo is unusual under shuffling and appears in about one opening in eight.** In 93 reserved openings from records attributed to Bahá’u’lláh, 11 paired the address with a different word sharing its last two letters. Permuting addresses within the same opening formulas gives an average of 2.25. Four additional cases repeated the entire word. Most of the 93 gave neither kind of match.

For example, compare [يا نذير يذكرك الخبير](https://portlandiator.github.io/PI_browser/?id=BH09709&lang=original). *Nadhír* and *Khabír* share the final **ير**. [يا مير يذكرك الاسير](https://portlandiator.github.io/PI_browser/?id=BH09707&lang=original) gives *Mír* and *Asír* instead. Both use the same verb. The writing supports a sound pattern and leaves the choice of words open. The inventory numbers are close because the records are arranged partly by length. Their proximity tells us nothing about when they were written.

[What was already known and six Javád examples](sources.md) · [Predictions fixed before the split was scored](https://github.com/empyrien/wordofgod/commit/3b89533) · [Complete reserved set](test.csv)

## The test

After inspecting originals with IDs ending in 0 through 6, we fixed [seven formula classes](protocol.md). In records with IDs ending in 7, 8 or 9, use the first يا in the first fourteen words. Extract the address with the stated rules for عبد, قبل and بعد. Look for the first word beginning ال with at least five letters in the first eight tokens of the phrase that follows. Remove that article and compare the final two letters. Record direct repeats separately. This is a spelling test. Some addresses are titles or letter names. An initial ال need not be the grammatical article.

| Sample | Ending matches | Expected from shuffling | One-sided probability |
| --- | ---: | ---: | ---: |
| Development | 34/190 | 5.18 | Exploratory |
| Reserved records | 11/93 | 2.25 | .00000106 |
| Same exact preceding phrase after the address | 11/93 | 4.61 | .00000244 |
| First record for each distinct address | 8/46 | 1.37 | .00000655 |
| Require the portions before the last two letters to share no letters | 8/93 | 1.51 | .0000170 |

Of 3,504 reserved records, 105 met the opening and length rules. Twelve of these had no target meeting the spelling filter. The 11 successes in the remaining 93 used 10 distinct address–target pairs. In 82 records with an additional comparison word later in the same text, 10 earlier and 4 later words matched. That smaller difference does not establish that the first position is unique. [All counts](test.txt)

The advance rule required a one-sided probability at most .01 and five distinct pairs. No shuffle in 19,999 reached the observed primary count, giving a simulation result of .00005 with the plus-one convention. We then computed the probabilities in the table exactly. [An independent calculation](exact.py) counts the ways of assigning the labels within each group, using inclusion-exclusion, and enumerates the permutations directly for groups of up to eight. [Exact fractions](exact.json) include the unrounded tails. The last row is an additional sensitivity check chosen afterward. Each row is another analysis of the same material.

## Does this predict a whole word?

We took the most frequent target in the development sample for each address, without seeing the target in the reserved record. On the 65 examples where both predictions were available, the address gave **15** correct targets and the opening formula alone gave **12**. Among the disagreements, the address won 14 and lost 11 (one-sided paired p = .345). Comparing with other addresses that have the same ending gave 14 versus 12 on 56 common examples, with only four disagreements and p = .313. The exact-word test offers no convincing improvement.

All six Javád examples in development use مالك الايجاد. The only reserved example, [BH09117](https://portlandiator.github.io/PI_browser/?id=BH09117&lang=original), gives **الجواد** instead. This is why an apparently complete rule needs a check outside the examples that suggested it.

## Could an invocation before the address do the same thing?

A [separate plan](../continuation/before-plan.md) considered second-paragraph addresses after short invocations. We shuffled within catalogue language and the form of address. In 792 reserved records the ending test gave 22 matches against 14.50 expected, p = .02895. The threshold for each of the four comparisons was .0025. Exact match gave .1998, common beginnings .7928 and equal abjad values between different words .5635. None passed. This is a separate sample definition with different opportunities for a match. [Code](../continuation/before.py) · [Results](../continuation/before.json)

The tested spelling association is compatible with familiar rhymed prose and play on names. A permutation probability describes the particular comparison with shuffled labels. It does not measure the likelihood of a hidden message. Shared recipients, textual families, copying, chronology, grammar and nonrandom formula choices can all matter. The split separates studies of this rule by inventory ID, and earlier work has used the entire corpus. We have no evidence here of a new way to read an unknown sentence.

## Replay

Run from the repository root with the [pinned originals](../partial-inventory/snapshot.json). The two scripts that analyze the address and its target use only the Python standard library, tested with Python 3.9. The earlier-word comparison uses NumPy. After scoring we changed CSV line endings to LF for portability. Replaying the script reproduces all the stored values.

```sh
collection=../PI_browser/data/collection
dir=research/parallel-composition
out=$(mktemp -d)
python3 -B "$dir/test_address.py" "$collection" train --csv "$out/train.csv"
python3 -B "$dir/test_address.py" "$collection" test --csv "$out/test.csv" > "$out/test.txt"
python3 -B "$dir/exact.py" > "$out/exact.json"
for f in train.csv test.csv test.txt exact.json
do
  cmp "$out/$f" "$dir/$f"
done
python3 -B research/continuation/before.py "$collection"
```
