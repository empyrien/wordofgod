# Repeating the Tablet-order study

[Overview](README.md) · [Two worked paths](paths.md) · [Reading standard](../../READING.md) · [Source checks](../pitfalls.md)

The quickest substantive check is [trace_paths.py](trace_paths.py). It takes the two selected starting points and rebuilds the competing destinations, numerical witnesses and words immediately before the selected names. It uses Python’s standard library, the project’s inventory parser and the source texts. It does not read the saved answers to choose a successor. The larger [verify.py](verify.py) procedure also repeats the searches that selected the starts, null comparisons, edition comparisons and scoring of saved readings.

## Inputs

Run the following from this directory in a checkout of the research branch. Choose a new staging directory. These commands fetch public sources on request. To work offline point PI at an existing collection directory and place the official XHTML in the staging directory under the name brl.xhtml. Remove the download option to verify local files.

```sh
WORK=$(mktemp -d)
git clone https://github.com/portlandiator/PI_browser.git "$WORK/PI_browser"
git -C "$WORK/PI_browser" checkout --detach c6ce6b98de1e26023a5470980303ed132289d5c9
PI="$WORK/PI_browser/data/collection"
python3.12 -B ../order-clues/stage.py "$PI" "$WORK/original.tsv"
python3.12 -B ../order-clues/commentary.py "$PI" "$WORK/related.tsv"
python3.12 -B reproduce_inputs.py "$WORK" --download
python3.12 -B trace_paths.py "$WORK/original.tsv" "$PI" "$WORK/brl.xhtml"
```

[The PI snapshot](../partial-inventory/snapshot.json) pins the Partial Inventory browser archives, with withheld items excluded. [The official XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml) is a separate comparison source. A changed digest needs a new edition audit. Do not silently bypass these checks. The public repository contains measurements, short examples and source coordinates. Large source files, complete transcriptions and facsimiles stay with their publishers.

| Local source | Records | SHA-256 |
| --- | ---: | --- |
| original.tsv, BB and BH paragraphs | 106,976 | `a5a8c78698d513b0c87e9c62cb5a4c7f9c98c7e74b22174a22c8d02812fb60e8` |
| related.tsv, AB paragraphs | 41,578 | `1083622ee6e6818d3e84f7c383eeb854a47daeda39b7502a33271e075e4cb479` |
| brl.xhtml, Additional Tablets edition items before exclusions | 876 | `238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7` |

The minimal check should give six words from BH07509 in both versions. From BH06424 with الذينهم split it should give six before substitution and three after it. The fourth destination loses one of its two supporting names, leaving 90 tied candidates from the third source. The wider substitution of 596 eligible texts in [published.py](published.py) instead gives 89.

## Full run

Tested with CPython 3.12.14, NumPy 2.5.5, OR-Tools 9.15.6755 and a C++17 compiler available as c++. Run with Python assertions enabled. The run writes only intermediate files and regenerated evidence under the chosen output directory. Cross-platform floating-point and optimizer differences may require inspection.

```sh
python3.12 -m venv "$WORK/venv"
PY="$WORK/venv/bin/python"
"$PY" -m pip install numpy==2.5.5 ortools==9.15.6755
"$PY" -B verify.py "$WORK/original.tsv" "$PI" "$WORK/related.tsv" "$WORK/brl.xhtml" "$WORK/core-run"
```

That version omits the optional typed manuscript comparison. To run everything, use the next commands in place of the last line. The script checks the [edition digests and source URLs](edition_sources.py). For volume 49 it also checks the extracted text from the original DOC. We used macOS textutil. Other converters may give a different text. The DOCX files are read directly.

```sh
"$PY" -B reproduce_inputs.py "$WORK" --editions --download
textutil -convert txt -encoding UTF-8 -output "$WORK/editions/49.txt" "$WORK/editions/49.doc"
"$PY" -B reproduce_inputs.py "$WORK" --editions
"$PY" -B verify.py "$WORK/original.tsv" "$PI" "$WORK/related.tsv" "$WORK/brl.xhtml" "$WORK/full-run" --editions "$WORK/editions"
```

A full run checks 132 result files, including compressed JSON. The comparison is structural after decompression when bytes differ. If an identical run is interrupted, append `--resume` to skip completed steps. Use fresh directories for a different source or code version. To read a compressed record directly, for example, run `gzip -dc spacing-loci.json.gz | python3 -m json.tool`.

### What is fixed

* [Unicode folding](../blind/predict.py) removes marks, joining controls and elongation, normalizes alif forms and final ى, and maps Persian ی and ک to ي and ك. [Joined coordinates](materials.py) attach a free و to the next word within its paragraph. The source TSV retains its original normalized positions. Positions in worked tables count from one. In saved word records the six fields give ID, paragraph, joined position, first and last TSV positions and word. Internal Python offsets vary by script.
* [Abjad values](../equal-names/partners.py) follow ابجدهوزحطيكلمنسعفصقرشتثخذضظغ. The code assigns ء 1, ة 5, پ 2, چ 3, ژ 7, گ 20, ؤ 6 and ئ 10. The total uses written letters with the article unless specifically marked bare. A numeric equality between differently spelled words is distinct from two instances of the same word. The [191 forms](../order-clues/bridge-titles.txt) include ambiguous forms. Language classification operates on function words and is approximate.
* The [family map](../text-families/components.csv) limits duplicate voting. A separate filter for marked extracts explains the difference between 11,414 main inventory records and 11,117 unmarked records. A catalogued unit may include quotations or multiple compositions. Arabic and Persian are the search material. English paraphrases of fragments are interpretive aids.
* [Restricted alphabets](../order-clues/refrain_factor.py) shuffle within units, tens and hundreds, fixing ا, ل and غ. Order shuffles, alternate alphabets, direct enumeration and matched text controls test different explanations. For randomized comparisons the observed case contributes one to the numerator and denominator. Unless stated otherwise, ties are included in the upper tail. Holm corrections refer to the indicated families only. No calculated p value covers all exploratory decisions made across the project.
* Masked AI readers saw randomized strings without a key identifying the method or controls. They marked contiguous spans and explanations. Agreement on a span need not imply agreement on its meaning. These are model judgments with correlated limitations, not a human consensus. [Scoring code](grade.py) and the readings files preserve both judgments. Reproduction reconstructs the packets and scores the original judgments again. It cannot recreate a reader's judgment, verify a manuscript image or make a post hoc comparison prospective.

## Analysis map

| Question | Plans in the order relevant to that question | Report |
| --- | --- | --- |
| Does the Báb’s ordering rule transfer? | [First test](plan.md), [name series](names-plan.md), [continuation](names-check-plan.md) | [Search](search.md) |
| Can length and closing names fix a path? | [Prayer pilot](prayer-pilot.md), [length](prayer-plan.md), [audit](prayer-audit-plan.md), [mirrors](mirror-plan.md) | [Search](search.md) |
| Can two repeated names fix a ratio? | [Ratios](ratios-plan.md), [precision](ratio-audit-plan.md), [boundaries](boundaries-plan.md), [alignment](aligned-plan.md) | [Search](search.md) |
| Do real books cluster? | [Printed books](volumes-plan.md), [INBA](archive-plan.md), [position](placement-plan.md), [openings](opening-plan.md), [paired copies](opening-audit-plan.md) | [Book evidence](order.md) |
| Are substitutable names informative? | [Persian](persian-plan.md), [nineteen](nineteen-plan.md), [epistles](epistle-plan.md), [paired words](paired-plan.md) | [Arithmetic](arithmetic.md) |
| Which readings continue? | [Recitation](recitation-plan.md), [text checks](recitation-audit-plan.md), [returns](return176-plan.md), [interior](interior-plan.md), [bounty](bounty-plan.md) | [Readings](readings.md) |
| Can we recover copied order? | [Manuscripts](witness-plan.md), [spacing](spacing-plan.md), [parallel collections](concordance-plan.md), [collation](collation-plan.md), [boundaries](boundaries-copy-plan.md), [replication](external-plan.md) | [Witnesses](witnesses.md) |
| Can the order be entirely different? | [Word division](divisions-plan.md), [all search windows](fragment-plan.md), [published substitutions](published-plan.md), [NLAI BH1 limits](boundary-witness-plan.md) | [Two paths](paths.md) |

The plans are successive experiments. Several address specific observations already made. Their Git history records what was known at each step. The same corpora recur across analyses. A reserve split in one test does not make the whole study blind.
