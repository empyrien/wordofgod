# Reproduce the equal-name tests

The [pinned inventory manifest](../partial-inventory/snapshot.json) records the PI Browser revision and SHA-256 digests. Obtain the public [collection at that revision](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) following the [project guide](../partial-inventory/README.md). The reader checks the digests and exclusions. It does not use the translations. Use Python 3.9 or later with NumPy (tested with 3.9.6 and NumPy 1.26.4). Run from this directory, supplying the location of the collection.

```sh
collection=/path/to/PI_browser/data/collection
out=$(mktemp -d)
python3 checks.py
python3 corpus.py "$collection" "$out/cache.tsv"
python3 partners.py "$out/cache.tsv" "$out"
python3 chains.py "$collection" "$out/cache.tsv" "$out/chains.json"
python3 steps.py "$collection" "$out/steps.json"
python3 address.py "$collection" "$out/address.json"
for file in results.json equal.csv chains.json steps.json address.json
do
    cmp "$file" "$out/$file" || exit 1
done
python3 contexts_check.py "$collection"
```

The cache contains normalized text. Keep it and the local context display out of the archive. The five saved datasets were regenerated from scratch and compared byte for byte.

* [Primary protocol](protocol.md) · [corpus.py](corpus.py) removes the first paragraph, excluded records and duplicate normalized paragraphs. The cache has 65,901 rows. BB precedes BH and training precedes reserve within each. The inventory is a set of available transcriptions with varying provenance. A catalogue number ending in 8 or 9 is a reproducible partition, not a guarantee of independence or a fresh manuscript.
* [partners.py](partners.py) gives the alphabet and 49 mappings. The normalization in [predict.py](../blind/predict.py) folds orthographic variants, removes marks and replaces non-Arabic characters with spaces. A leading ال is a mechanical test for the article. [equal.csv](equal.csv) reports the first location of a pair of spellings. Article and free-conjunction counts aggregate all its occurrences in that partition. Word positions in the saved results are one-based, with the pair column giving the left token. In a run with successive prefixed conjunctions the pair parser keeps the prefix on the left token. The later chain parser also allows such a run to start immediately after an attached conjunction.
* [chains.py](chains.py) implements the [list follow-up](followup.md). Equalities between words with identical letter-count vectors after combining variants hold for every key. The separate constraint count further merges proportional difference vectors. The list and proximity scans restore all inventory records and retain first or best paragraph locations. The proximity check counts distinct terms, accepting at most one initial و and one ال. It does not split all Arabic clitics.
* [steps.py](steps.py) implements the [progression follow-up](steps.md), including a different treatment of ئ. It reports the actual next token and the next qualifying qāf token in the same uninterrupted run of article forms. Null means there is no eligible continuation. A list is a sequence of forms, not necessarily a grammatical list. Punctuation is discarded. [address.py](address.py) uses that step key for repeated calls and the primary key for the [121 audit](address.md). [contexts_check.py](contexts_check.py) displays the alternative forms and the catalogue recipient for the [namesake check](namesake.md).
* All shuffled comparisons use the same 9,999 seeded alternatives. Enumerate a row for the real alphabet and one for each alternative. The one-sided fraction is the number of rows scoring at least as high as the real key divided by 10,000, including the real row. All dot products stay within the exact integer range of single precision. The tests use counts of distinct types. Neither editions nor repeated expressions are independent samples.
