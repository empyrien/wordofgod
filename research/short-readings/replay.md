# Reproduce the short readings

[Results](README.md) · [Source conventions](sources.md) · [Prepare the earlier Arabic and Persian trials](../two-openings/replay.md)

Use Python 3.12, the standard library and the repository root. Use a fresh directory. No model credentials are needed. The inventory revision is [pinned here](../partial-inventory/snapshot.json). The Qur’án file is used only to locate textual parallels. The code checks its digest before use.

```sh
set -eu
V=$(mktemp -d)
S=research/short-readings
python3 -B scripts/check_research.py --collection "$V/collection" --fetch
python3 -B research/number-readings/prepare.py "$V/collection" "$V/indexed"
curl -fLsS 'https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json' -o "$V/quran.json"
python3 -B "$S/reproduce.py" "$V/indexed" "$V/quran.json" "$V/run"
python3 -B "$S/test_readings.py"
python3 -B "$S/reader.py" "$V/run/decks" "$V/readers"
```

With the pinned inventory and Qur’án already on disk, pass the prepared directory and Qur’án path directly to [reproduce.py](reproduce.py). Preserve the rest of the repository. The scripts use helpers and exclusion lists from earlier studies. Keep assertions enabled. The [twelve small tests](test_readings.py) also run without either collection.

## What can be checked

The replay reconstructs the selections, search maxima, reserved extensions, exposure lists, display order, paragraph matches, overlap with source text and paired totals. It compares **64 CSV files** byte for byte, including the stored inputs. It stops on any missing, additional or different table. Use `--positions` to skip grading checks and the outcome summary.

* Verbal tags and model judgments are **saved observations**. Replay copies them from the repository. It does not ask a model to repeat them. For each scored packet [verification](verify.py) checks the two labels per display, source coordinates, text and reconstructed prompt digests against the [rubric](../open-passages/continuation.txt) and saved session records. An output digest does not certify the accuracy of a judgment.
* [Main readings](data/outcomes.csv) pair the short stage with its full extension. Look up each identifier in the corresponding `*-key.csv`. Positions are one-based in the indicated inventory record. The first components of the filenames are `places` for the Temple and quotations, `marks` for the first unranked sample, `trail` for raw ranking and `gain` for ranking relative to all orders. A row marked `late` starts one word later. In ranked tests it is the best displaced candidate under its own search. It can come from another work.
* The order tests use 999 searches of equal size. [Raw counts](trails.py) and [order advantages](difference.py) use the same draws. [Four-piece comparisons](last.py) keep piece eight fixed for all 24 permutations. For the 361 diagnostic, average within each record before comparing records. Repeated displays, related passages and reuse of the same works across different procedures limit independence.
* Text and paragraph boundaries come from the [Partial Inventory](../partial-inventory/snapshot.json). Editorial headings, reported speech, variants and quoted material can matter. Arabic and Persian are selected by a paragraph heuristic. The search compares exact prepared forms, without supplying missing letters.

## Claude contributions

Two [design calls](data/design-sessions.csv) proposed new directions. A third design call failed and supplied no judgment. Eight [tagging calls](data/morph-sessions.csv) covered the twelve addresses. There were 96 completed masked scoring calls, 372 rows and 744 grades across the two lengths. The model reported in the receipts was `claude-opus-5-6`. Claude Code also warned that it did not recognize the name. The two panels are separate calls to the same requested model and can share systematic errors. Opening and full readings went to fresh calls. The scoring sessions did not receive source identifiers, method names or the alternative from the same group in the same packet.

## Arrange a human reading

The [reader utility](reader.py) creates four folders, two for the short readings and two for the full readings. It keeps **174 distinct texts at each length** from the 186 appearances. Only the organizer sees the mapping to repeated appearances. Keep the local source texts and organizer key separate from the public record.

1. Give each reader one folder or one CSV with its instructions. Do not send scores, interpretations or the key. A reader may leave material in an unfamiliar language blank.
2. Record the opening judgments before giving the longer texts to different readers. Require a literal reading through the cuts without rearranging, fixing or supplying words.
3. Check that the interpretations agree on a specific thought. If they do, examine attribution, recognizable quotations, prior context, grammatical templates and independent copies. Record disagreements as well as agreements.
4. To prepare the earlier cross-work Arabic selection, first complete the [previous replay](../two-openings/replay.md). In the same shell use `python3 -B research/short-readings/reader.py "$OUT/decks" "$OUT/independent" --petitions`. Its opening sheet has 125 distinct texts and its full sheet has 94.
