# A fourteen-word test with seven intact pairs

December 11, 2026. Fixed after reading the Báb’s numerical passages and before extracting these addresses or scoring their order in Bahá’u’lláh’s records. Earlier project work has examined the same corpus and individual passages for other questions. This is a new rule on familiar material.

## Why these positions

[BB00047 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=11&lang=original) gives four place values, 1, 10, 100, 1,000. The ordinary sums of nonempty subsets give fifteen numbers. [BB00016 ¶13](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=13&lang=original) describes fourteen stages with the first excluded. [BB00067 ¶17](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=17&lang=original) gives the first seven values starting at ten. After removing one and sorting the remaining values, the fourteen positions fall into seven adjacent pairs.

| Pair | One-based addresses |
| --- | --- |
| 1 | 10, 11 |
| 2 | 100, 101 |
| 3 | 110, 111 |
| 4 | 1000, 1001 |
| 5 | 1010, 1011 |
| 6 | 1100, 1101 |
| 7 | 1110, 1111 |

We propose using them as word addresses. The passages do not direct the reader to index another work. We ask whether the order gives unusually coherent joins across the seven pairs.

## Fixed procedure

Use the [pinned collection](../partial-inventory/snapshot.json) read by the [existing reader](../partial-inventory/inventory.py). Use all public standard BH records. Apply [normalize](../blind/predict.py) separately to each PI original paragraph and split on the resulting spaces. Concatenate in reading order, retaining introductions, without restarting. All records with at least 1,111 normalized words are targets. All shorter BH records are the reference. Do not use translations or remove particles. Preserve catalogue IDs even where selections or quotations overlap. Supply all outputs and locations as PI paragraph and normalized word number within paragraph.

Count normalized adjacent word pairs in the reference within paragraphs only. For each of the six new joins between successive two-word blocks, score the last word of the earlier block and first word of the later one. Use the sum over the six joins of round(1,000,000 × log₂(1 + count of the join in the reference)). Each block’s internal phrase already occurs in the original, so it receives no credit. This simple score favors joins attested frequently elsewhere. A high score alone cannot translate the result.

## Comparisons

For each target enumerate all 5,040 permutations of the seven intact pairs in forward reading order. Count ties as at least as good. Test one overall prediction by applying each permutation to all targets simultaneously and summing their scores. This keeps duplicate and related passages together. Also test one prediction per target. Apply Holm correction to the family of the overall and all individual comparisons at .05. The comparisons assume the seven blocks are exchangeable under the reference model. Their positions are fixed and natural rhetoric or positional dependence may violate that assumption. These are conditional reference tails.

Check sensitivity by taking the first 14 consecutive words from the first paragraph of each target with at least 14 words. Cut them into seven intact pairs and test their original order in the same way. This provides an ordinary prose benchmark. Report controls separately, including skipped records, and report the number of targets where all six new joins are attested. Give the commentary BH00020 and both Hidden Words BH00386 and BH00113 explicitly. Any other reading selected after inspecting scores must be labeled exploratory. Do not shift the addresses, rearrange blocks to propose readings or supply words. Count a decoded message only after a grammatical reading and independent verification in an appropriate witness.
