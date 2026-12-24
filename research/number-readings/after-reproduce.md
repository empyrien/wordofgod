# Check the search from position 97

For the trials that began with other Arabic and Persian selections, see [reproducing the new openings, letter positions and complete lists](first-reproduce.md).

Use the [inventory preparation](reproduce.md#short-route-to-the-arabic) and [Library download](reproduce.md#optional-edition-checks) in this directory on the research branch. Those steps define `PI`, `D` and `VOL`. The only required text inputs are the pinned inventory and the one XHTML volume. No training, translation or model call is needed. For a fresh directory, the minimal setup from the repository root is

```sh
D=$(mktemp -d)
PI="$D/collection"
python3 -B scripts/check_research.py --collection "$PI" --fetch
cd research/number-readings
python3 -B prepare.py "$PI" "$D/raw"
VOL="$D/additional-tablets-bahaullah.xhtml"
curl -fLsS "https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml" -o "$VOL"
```

If a pinned text changes, keep it as a different witness. Neither the private text cache nor the original reading packets should be checked in.

## Inspect a source or a proposed reading

```sh
python3 -B after_show.py "$D/raw" "$VOL" next
python3 -B after_show.py "$D/raw" "$VOL" find 40 50 70 1 30 1
python3 -B after_show.py "$D/raw" "$VOL" site 278 --paragraph
python3 -B after_show.py "$D/raw" "$VOL" site 2341 --pi --paragraph
python3 -B after_show.py "$D/raw" "$VOL" path 12 825
python3 -B after_show.py "$D/raw" "$VOL" path 15 90
python3 -B after_show.py "$D/raw" "$VOL" context 97 137 187 257 258 288 289
```

The numbers following `find` are the advances **after** the first six. A site ID identifies an occurrence, even if the same string occurs elsewhere. Site 278 is the first paragraph of BB00094. Site 2341 is the separated inscription, followed in the transcription by its rendering as normal words. Site 2342 begins inside that rendering. To remove the duplicate, use the line marked `bands` in [the comparison](after-forms/special.csv). The main scan is literal.

A path ID identifies an ordered list of steps shared by one or more sites. The first argument to `path` specifies the total number of selected words. Each length has a different index. [Twelve](after/paths12.csv.gz) · [Fifteen](after-forms/paths.csv) · [Eighteen](after/paths18.csv.gz). For the list of known source coordinates and every further position, decompress [sites.csv.gz](after/sites.csv.gz). Here `start` counts letters in the source, `word` is one-based within its paragraph and `letter` is one-based inside that word. The `steps` and `positions` columns in this file start after the six-word selection. The end codes are end of source, unvalued letter or a jump past the end of the published Tablet.

## Offline verification

```sh
python3 -B after_replay.py "$D/raw" "$VOL" "$PI"
```

The check recomputes the positions and both competing orders, counts directly from the pinned archives, checks the source entries against the previous search, recovers the 19-letter alternatives, rebuilds the reading assignments from the original words, checks wording and order digests, searches for earlier phrasing and tabulates the stored judgments. It compares decompressed bytes for gzip files. Use `--panels` with no numbers to run only the numerical, source and assignment checks. New readers can receive new copies from the generators without seeing the assignment key.

## What to look at first

* [Exact whole-word search](after/words.csv) and [independent counts](after/archived.json). [Every possible next step](after-forms/first.csv) and [counts by length](after-forms/prefixes.csv).
* [Both paragraph divisions](after-forms/boundaries.csv). The full rows for the target itself are separate. A single path may have both a BB and a BH source. Count the union of the two source sets.
* [Study plan](after-plan.md) · [natural endings](after-follow-plan.md) · [overlap check](after-overlap-plan.md). The [first assignments](after-cards/packets12.csv) and [extensions](after-cards/packets18.csv) contain both editions. A given complete written string is read once within a panel. Number of readings, distinct numerical paths and number of source occurrences are different denominators.
* [Instructions](after-cards/instructions.txt) and [the separate formula check](after-forms/instructions.txt). Exact duplicate assignments share one recorded decision. The two fields are the sense of the words following the divider and the sense of the entire selection. Y means clear, U uncertain and N an internal break. These are judgments by AI systems. Replaying their arithmetic cannot validate their understanding of Arabic.
