# Can the surrounding words identify a written number?

December 11, 2026. This experiment concerns actual strings of numerals in original BH records of the [pinned Partial Inventory](../partial-inventory/snapshot.json). [Published scholarship](https://bahai-library.com/pdf/m/masumian_bahai_religiolect.pdf#page=13) identifies 152 with Bahá and 669 with Bahá’u’lláh. We know these interpretations and a benediction example. A preliminary scan counted 274 and 79 occurrences respectively, including repeated records. It gave frequencies for all other three-digit runs. No individual contexts were inspected for this new test. Earlier studies have used these records for other questions. English translations and inventory explanations are excluded from scoring.

## Masking

Select every maximal run of exactly three decimal digits, including Arabic and Persian glyphs, and keep leading zeros. Work within each original paragraph, counting the runs from one. Split at any other digit run and at paragraph boundaries. Apply the project [normalizer](../blind/predict.py) to the text segments. Give the decoder up to two words immediately on either side of the gap. A number by itself has no context. Retain attached text, editorial material, tables, possible page numbers and repeated contexts. Report them as a limitation.

The main reference consists of all BH records without any three-digit run. Use the Báb’s BB records without any three-digit run as an independent vocabulary comparison, scored separately. Never link across paragraph or digit boundaries. Count exact normalized spellings. No selection of names, roots, particles or synonyms.

## Test 1. Predict a digit string without seeing it

For the known pair, compare the normalized readings بها or بهاء against بها الله or بهاء الله. Pool the two spellings per class. Count support in the reference for **all available** immediate neighbors of the gap, one from each side when both exist. Compute both the raw number of matching occurrences and the number of distinct supporting records. Predict the class with more supporting records. Abstain on a tie or when both sides are empty. No fallback. This is an externally specified two-choice recognition test. The two readings may occur in longer phrases. The short spelling can also represent a pronoun. Numerical label agreement cannot establish the intended reading of an individual occurrence.

Report both labels separately, with correct, wrong and abstained counts, as well as a comparison on distinct (left neighbor, right neighbor, label) triples. No boundary symbol as a clue. Compare to always choosing the more frequent number. Reserve all other three-digit runs for descriptive inspection. This is a census of a digital edition, with no assumption that occurrences are independent.

## Test 2. Can numbers plus context select a phrase in an open vocabulary?

Now give the number. Include all attested sequences of one to three normalized words whose **whole-word abjad values** spell its digits, concatenating decimal values in reverse word order without reversing the digits within each value. Thus 669 allows 669, (9, 66), (69, 6), (9, 6, 6). Use the [previously fixed arithmetic](../fourteen/counts.py). Also include the single word formed by taking each digit as a separate Eastern abjad letter in reverse order when possible. This gives بها for 152. Keep it only when attested. Do not append a hamza, remove an article, or combine a letter with a word. Report the forward direction under the identical rules as a comparison.

Retain a phrase only if all available immediate neighbors also match around it somewhere in the reference. If there are no neighbors, abstain. Require a unique spelling sequence, with no frequency tie-break. Score against the same two published reading families, retaining other outcomes. Also count how often the number alone or the neighbors alone would leave just that one phrase. For the latter comparison allow every intervening sequence of one to three words, even if its values would not fit any three-digit string. For one-sided gaps require only the known neighbor. Record whether the successful candidate was attested in at least two different records. Evaluate a stricter two-word context on each available side as a sensitivity result. Keep every numerical form and label any promising case found by inspection exploratory.

## Limits

These are tests of how well a fixed procedure recovers the **published interpretation** or numeric class. A repeated formula could supply all predictive power. The tests cannot establish an additional sentence. Check promising cases in a separate witness when available, report the provenance of any editorial readings, and do not recast unrecognized numerals as plaintext merely because a phrase fits.
