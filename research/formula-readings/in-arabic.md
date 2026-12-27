# What does “both” refer to?

**The missing Persian changes the meaning.** Reading only the Arabic in Bahá’u’lláh's [Tablet of the World](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/tablets-bahaullah/8) puts two maxims side by side. The next Arabic fragment blesses whoever holds fast to **both**. Each of three readers considering the two orders took the two sayings as a *possible* pair. But the Persian just before “both” explicitly names **deeds and character**. It also tells us how the second maxim relates to the first.

[Design before extraction](in-arabic-plan.md) · [Original ¶14](https://portlandiator.github.io/PI_browser/?id=BH00238&paragraph=14&lang=original) · [Published translation, PDF pp. 29–30](https://www.bahai.org/library/authoritative-texts/bahaullah/tablets-bahaullah/tablets-bahaullah.pdf#page=30) · [Every piece](data/mixed-layout.csv) · [Whole sequence decisions](data/mixed-where.csv)

| Running words | Language | What the text contributes |
|---|---|---|
| 762–765 | Arabic | حبّ الوطن من الایمان. Love of country belongs to faith. |
| 766–772 | Persian | Introduces what the Tongue of Grandeur has said in this day. |
| 773–781 | Arabic | لیس الفخر لمن یحبّ الوطن بل لمن یحبّ العالم. Shifts the ground for pride from love of one's country to love of the world. |
| 782–827 | Persian | Describes the change, rejects dissension, and names **اعمال و اخلاق** together. |
| 828–834 | Arabic | طوبی لمن تمسّک بهما … The dual pronoun in **بهما** calls for two referents. |

English descriptions here are study glosses. The two maxims really are connected. The full Tablet already makes the connection. The similar-looking third link is the useful warning. Deleting the intervening language supplies a plausible different referent. It also strands **عليهما** at the very start of the reading. The [opening, ¶2](https://portlandiator.github.io/PI_browser/?id=BH00238&paragraph=2&lang=original) names two people in Persian first. This matters to any extraction that appears to generate new teaching.

## What the readers could reconstruct

Session 736 proposed taking every complete stretch of Arabic and preserving its order. Given ten such pieces at a time in shuffled order, all three readings restored the **exact visible text** in both full groups. In the second, items 12 and 18 are identical prayers of two words. The labels were interchanged each time. The same thing happened with other identical pieces in the *Gulistān* comparison. All readers of the full groups recognized the books and reported using memory. The apparent feat of reconstruction cannot establish that the pieces themselves tell a reader what comes next.

| Source | Pieces | Full groups | Mean order correlation¹ | Correct next neighbors out of 9¹ | Whole sequence called continuous |
|---|---:|---:|---:|---:|---:|
| [Lawḥ-i-Dunyā](https://portlandiator.github.io/PI_browser/?id=BH00238&lang=original), Arabic only | 23 | 2 | .756 | 7.0 | 0/3 |
| [Saʿdī, Gulistān I](https://fa.wikisource.org/w/index.php?oldid=286994), Arabic only | 19 | 1 | .822 | 4.33 | 0/3 |
| [Lawḥ-i-Burhān](https://portlandiator.github.io/PI_browser/?id=BH00336&lang=original), continuous Arabic | 23 | 2 | 1 | 9 | 3/3 |

¹ Original labels, Kendall's tau and directed adjacencies, averaged first by group. [All assignments](data/mixed-decks.csv) · [Orders](data/mixed-orders.csv) · [Scores](data/mixed-scores.csv) · [Groups](data/mixed-blocks.csv). Marginalizing over label assignments of identical strings moves the Dunyā mean to .878 and 8, and Saʿdī to .867 and 5.5. All 15 full-group readings give the original sequence of **strings**, including the negative comparison. No surprise probability for a random guess is applicable. For the nine-piece *Gulistān* remainder, none recognized the work from those pieces, none restored the order, and average tau was .019. Both three-piece tails enter the whole test only. The recorded test has only **three** possible ways to exchange whole groups. Its .01 threshold was impossible as soon as the pieces were counted. The [tails](data/mixed-exchanges.csv) were 2/3 and 1/3 for the Tablet's order and neighbors. No pass.

## Does it sustain an argument?

Three further readings per work compared **all** selected pieces in their original order with the same pieces in one scramble. Each reading got a separate permutation, alternating which side held the original. Readers judged the links across cuts with no credit for how well an isolated prayer reads. All nine recognized material. [Pair assignments](data/mixed-pairs.csv) · [Judgments](data/mixed-judgments.csv).

* **Dunyā**. All three saw local links and missing connections. Two preferred the original, one saw a tie. The most appealing link was the pair of maxims above. One reader could supply a better antecedent for a pronoun in a shuffle than in the original.
* **Gulistān**. All three saw two sets of independent fragments and gave ties. Many pieces are common formulas. This is a much shorter and less demanding control.
* **Burhān**. All three preferred the original and found it continuous. Pieces 6–8 carry a hypothetical statement, an alternative consequence and a continuation of the consequence. Here a broken order actually severs a construction. The matching program selected the first 535 words of the 1,931-word Arabic source, using 226 marked boundaries and matching 23 target lengths. Matching the number of pieces does not equate genres or lengths.

## What can be extracted reliably?

[Twenty-four Claude Code sessions and an extra independent reading](data/mixed-readers.csv) supplied [779 records](data/mixed-input.csv) of positions, including cuts and shorter fragments. The two designated Claude readings agreed exactly on the target's 23 pieces, 456 words of 2,565, passing the specified boundary check. A separate Codex reader marked 26 runs and 459 words. They shared 455 words but only **91.84% boundary agreement**. They differed over dividing an adjacent prayer, the conjunction before a question and two additional short formulas. We kept the two designated readings, which coincide, and reported the discrepancy without using it to move cuts. [Agreement by text](data/mixed-agreement.csv).

Both designated selectors marked 79 of 7,378 words in the *Gulistān*. A Persian word joined to the Arabic at position 362 travels with it. The fixed whitespace rule costs precision. In Kāshifī’s [commentary on Joseph](https://quran.inoor.ir/fa/ayah/12/1/commentary?book=153), taking Arabic stretches with a predicate recovered an ordered subsequence of **206/410** reference words. Counting the shorter quoted fragments too gives **355/410**. A longest common subsequence can use coincidental matches, and some selected words come from other material. [Calibration](data/mixed-calibration.csv).

**Limit.** This comparison tests a continuous second address made of intact Arabic stretches in one Tablet. A reading test for genuinely new language needs both a matched control and a check of what was deleted. In particular, pronouns can appear to refer to new things when their original referents are removed. The results apply to this extraction and no broader claim.

Session numbers refer to separate Claude Code calls with `claude-opus-5-6`, maximum effort, no tools, apart from the named Codex comparison. All share training within each model. The client reported an unrecognized-model warning. The requested identifier and the returned label agree but do not verify backend identity.

## Check the result

Use Python 3.12, the [prepared original-language inventory](README.md#replay) in `RAW`, [Quran JSON 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) in `QURAN` and the [Tanzil project’s](https://tanzil.net/) Simple Clean 1.1 text in `SIMPLE`. We compared [this mirror](https://raw.githubusercontent.com/brainheart/quran-contabulate/master/source_text/tanzil/quran-simple-clean.txt) byte for byte. Its SHA-256 begins `228df2a717671aeb9d2ff573002bd28d`. The script checks the complete hash of the numbered lines, so a change to a site's header is immaterial. Keep the source text and its notice unchanged. No source corpus is included here.

Use Beautiful Soup 4 (tested with 4.15.0). In `CTRL` place the [Wikisource revision](https://fa.wikisource.org/w/index.php?oldid=286994) as `gulistan-ch1.html` and the 28 public expanded commentary records from [Noor, Q 12:1](https://quran.inoor.ir/fa/ayah/12/1/commentary?book=153) through [12:28](https://quran.inoor.ir/fa/ayah/12/28/commentary?book=153) under `noor-raw/record-<Id>.json`. These are the full JSON responses for the selected commentary, book 153, NoorLib 1987, IDs 21501348–21501375. Keep the `Data.Brief` field with the source paragraph markup. Respect the service's reading limits. There is no network activity in the scripts. To replay just the order scores, copy mixed-layout.csv, mixed-pairs.csv and mixed-decks.csv to a fresh directory and give its path to mixed_results.py. Reading the saved responses cannot reproduce the original model calls.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/mixed_sources.py" "$CTRL/gulistan-ch1.html" "$CTRL/noor-raw" "$O/texts"
python3 -B "$D/in_arabic.py" "$RAW" "$O/texts" "$QURAN" "$SIMPLE" "$O" "$O/private"
python3 -B "$D/mixed_whole.py" "$O" "$O/private"
python3 -B "$D/mixed_results.py" "$O"
for f in agreement calibration decks layout pairs scores blocks exchanges where
do
    cmp "$D/data/mixed-$f.csv" "$O/mixed-$f.csv"
done
```
