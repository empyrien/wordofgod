# Replay the interruptions and the blinded reading

Use the [pinned inventory and the additional volume](../number-readings/after-reproduce.md) to create `D/raw` and `VOL`. The volume digest is fixed in [volumes.json](../alignments/volumes.json). From the repository root use a C++17 compiler and Python 3.9 or later with the standard library. The programs keep the source texts and private card packets out of the repository. No call to an AI system is required.

```sh
cd research/inserted-words
python3 -B -m unittest test_scan
c++ -std=c++17 -Wall -Wextra -O3 scan.cpp -o "$D/find"
mkdir "$D/main" "$D/copies"
"$D/find" "$D/raw/records.tsv" "$D/main"
"$D/find" "$D/raw/records.tsv" "$D/copies" --all-copies
diff -r scan "$D/main"
diff -r copies "$D/copies"
python3 -B cards.py "$D/raw" "$D/main" "$D/opening"
python3 -B cards.py "$D/raw" "$D/main" "$D/later" next
python3 -B grade.py "$D/opening" opening-answers "$D/op"
python3 -B grade.py "$D/later" next-answers "$D/lp"
cmp opening/chosen.tsv "$D/opening/chosen.tsv"
cmp opening/key.tsv "$D/opening/key.tsv"
cmp next/key.tsv "$D/later/key.tsv"
for file in counts pairs votes; do
    cmp "opening/$file.tsv" "$D/op/$file.tsv"
    cmp "next/$file.tsv" "$D/lp/$file.tsv"
done
python3 -B junctions.py "$D/opening" "$D/cuts" joins-answers
for file in counts lookup votes; do
    cmp "joins/$file.tsv" "$D/cuts/$file.tsv"
done
python3 -B witnesses.py "$D/raw" "$VOL" "$D/sources"
diff -r witnesses "$D/sources"
python3 -B coverage.py "$D/raw" "$D/main" "$D/copies" "$D/variants"
diff -r coverage "$D/variants"
```

## Read an example

Card 3 in the first review and card 447 in the second are the example about the answer. Card numbers restart for the continuations. Each packet contains one of two different presentation orders. See the scoring instructions in [instructions.txt](instructions.txt) and [junctions.py](junctions.py). The votes and English glosses are archived as the readers supplied them.

```sh
grep '^3 ' "$D/opening"/a*.txt
grep '^447 ' "$D/cuts/x.txt"
grep '^447|' joins-answers/*.psv
```

In [paths.tsv](scan/paths.tsv), `ref rp ri` are the work, paragraph and first word of the uninterrupted passage. `target tp ti` give the passage with the additions. `gaps` lists one-based first word and length, separated by a colon, for each addition in order. `shared` is the total matched length. The public keys point to all selected positions in the receiving paragraph. Both versions of each control have independent reader assignments except for identical strings, which use the same card.

[Independent reference tests](test_scan.py) compare exact output tables from C++ with a separate Python implementation on artificial cases. They include two possible returns, two possible departures, the eight-word boundary, a planted Arabic sentence, 100 artificial records built with a fixed seed and the high-frequency cutoff. This validates extraction, not interpretation.

[Witness checks](witnesses.py) find one-word differences by two disjoint exact trigrams, then directly compare every candidate. One word edit must leave at least one trigram intact within one place of its original offset. The table suppresses end-trim variants starting within one word of an exact hit. The inventory and the Reference Library can share sources. Locations are observations, not necessarily independent copies. The separate [single-letter experiment](coverage.py) applies only at the stopping point and never substitutes unseen words into the reading.
