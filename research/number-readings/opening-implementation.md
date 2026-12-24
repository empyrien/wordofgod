# Replaying the opening search

[Plan](opening-plan.md) · [Inputs](prepared.json) · [Direct implementation and checks](positions.py). The same procedure and comparison opportunities apply to every order. The score is used solely to select what to read.

From this directory with the pinned 17-file collection available as `$PI`, Python 3.9+ and a C++17 compiler, choose an empty workspace outside the checkout. The local cache includes original texts. Do not publish it.

```sh
D=$(mktemp -d)
python3 -B prepare.py "$PI" "$D/raw"
python3 -B layout.py "$D/raw"
c++ -std=c++17 -O3 train.cpp -o "$D/train"
c++ -std=c++17 -O3 -pthread opening.cpp -o "$D/opening"
python3 -B test_opening.py "$D"
"$D/train" "$D/raw"
mkdir "$D/full"
"$D/opening" "$D/raw" "$D/full" 200 4
python3 -B positions.py "$D/raw" "$D/full" "$D/full"
```

* The first trial is the observed order. Sort the zero-based indices j of a twelve-unit block by SHA-256 of the UTF-8 string `ordinary-instructions-24-v1/t/j` with decimal trial t from 1 to 199 and decimal j. No leading zeros or trailing newline. Repeat the same permutation in every block of the trial. Keep only indices present in a short last block. Pairs in choice stay together. There are 200 distinct orders. [Generator](layout.py)
* `records.tsv` contains the end position of each paragraph and each token ID. The local vocabulary maps ID to word and value. The compiled scan reads numeric IDs and values only. [Order model](train.cpp) · [score](order.hpp) · [search](opening.cpp). A block with m occurrences of one word and n of another has expected adjacent count mn/12 in a random order, or m(m−1)/12 for the same word. The six counts are accumulated separately before rounding. A two-letter view uses both letters of a two-letter word and the sole letter of a one-letter word.
* The search keeps a maximum of three sources per destination, then three destinations per source for each language, before choosing the two language slots. At most two previous selections can exclude a source or target. A fourth-place choice in either list always has an eligible better alternative when its counterpart is eligible. The name stream is separate. Trials, slots and methods are retained even when a slot has no eligible result.
* [Tests](test_opening.py) use an invented numerical collection with duplicates, empty records, a paragraph without words, an unvalued token, truncated blocks, and a name list. A direct Python implementation recomputed **20,400** combinations across ten trial orders. All counts, chosen identifiers and scores agreed. Single-thread and four-thread output was byte-identical. The independent score check in [positions.py](positions.py) uses no compiled language scores and retrains just the needed transitions. It also verifies the coordinates for each winning row.
* Address traces are one-based. Instruction consumption in choice is counted in pairs. Within each procedure the sum of attempts is (617 + 1) × 11,417. Book families, destinations and controls recur. The counts measure search opportunities, not independent observations.

The initial peer request about the general method stopped at the provider before any reviews. No advice from it entered this design. The successful blind language exercise is separate. The program, training inputs and comparison generator were recorded before searching real pairs.
