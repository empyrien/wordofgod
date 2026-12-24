# Reproduce the Arabic and Persian selections

The short route needs Python 3.9 or later and the [pinned PI collection](../partial-inventory/snapshot.json). Use a checkout of the research branch and leave Python assertions on. All the numerical work and the review tables run offline once the inputs are present. No account or model calls are required. Do not add the cache, the source volumes or the private reading packets to Git.

## Prepare the text

From the repository root, in one shell, create a new private directory. To reuse an existing collection, set `PI` to its absolute path and omit `--fetch`. If you already completed the [search from position 97](after-reproduce.md), reuse its `D`, `PI` and `VOL` and continue at the next section.

```sh
D=$(mktemp -d)
PI="$D/collection"
python3 -B scripts/check_research.py --collection "$PI" --fetch
cd research/number-readings
python3 -B prepare.py "$PI" "$D/raw"
```

## Follow the five terms into the Íqán

```sh
python3 -B lists_show.py "$D/raw" --site 13
python3 -B lists_show.py "$D/raw" --site 13 --reverse
python3 -B lists_show.py "$D/raw" --path 16
python3 -B lists_show.py "$D/raw" --path 236 --reverse --radius 4
```

The [five-term example](lists.md) is site 13. It had already been seen, so it has no new path number. Check the seven values before the list first. They sum to 267. Adding 1,046 gives 1,313. The next conjunction adds 6. In the reversed order every such conjunction stays in place. The ninth and subsequent word numbers must agree. Read the bracketed words first and the neighboring words next. For example, examine why word 2,055 can mean a banner.

A **site** specifies one occurrence in a source. A **path** represents all the sites in the same test that produce the same destination positions. The program names those sites and uses the first for the continuation. Inspect any other occurrence with `--site`. Coordinates separated by a dot mean paragraph and word, numbered from 1. Append `--json` for structured output. [Sites](lists-lookup/sites.csv.gz) · [Paths](lists-lookup/cases.csv) · [Paired decisions](lists-review/paired.csv) · [Second readings](lists-follow-review/assessments.csv)

## Start with chosen words

```sh
python3 -B first_show.py "$D/raw" first 607 --radius 2
python3 -B first_show.py "$D/raw" first 125 --extra 18
python3 -B first_show.py "$D/raw" first 1685 --extra 18
python3 -B first_show.py "$D/raw" first 1607 --extra 18
python3 -B first_show.py "$D/raw" opus 1 --radius 2
python3 -B first_show.py "$D/raw" whole 1498 --extra 18
python3 -B first_show.py "$D/raw" whole 1614
python3 -B first_show.py "$D/raw" whole 1658
```

The site numbers restart in each study. In `first`, 607 is the [named bāʾ](first-letter.md) and the other three are the [disputed joins](joins.md). In `opus`, site 1 is [Claude’s first Arabic selection](opus.md). In `whole`, 1498 shows the earlier [six-word ending](tails.md) with its preceding words. The last two show the [four-word openings](whole-words.md). The editor chose the opening. A program found the supplying numbers and kept counting without changing the spelling or word order. [First sites](first-lookup/locations.csv.gz) · [Claude sites](opus-lookup/locations.csv.gz) · [Whole-word sites](whole-lookup/locations.csv.gz)

## Count letters in the destination

Here and for the complete checks below, place the three other Reference Library volumes in a folder named `volumes` next to the additional Tablets. Their expected checksums are in [the volume manifest](../alignments/volumes.json).

```sh
library=https://www.bahai.org/fa/library/authoritative-texts/bahaullah
VOL="$D/additional-tablets-bahaullah.xhtml"
curl -fLsS "$library/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml" -o "$VOL"
mkdir -p "$D/volumes" "$D/alternate"
for name in kitab-i-iqan gems-divine-mysteries call-divine-beloved
do
  curl -fLsS "$library/$name/$name.xhtml" -o "$D/volumes/$name.xhtml"
done
python3 -B land_trace.py "$D/raw" "$VOL" 433 --extra 6
python3 -B land_trace.py "$D/raw" "$VOL" 986 --extra 6
python3 -B land_trace.py "$D/raw" "$VOL" 486 --rival --extra 6
python3 -B land_trace.py "$D/raw" "$VOL" 3521 --frame --rival --extra 6
```

For the [Arabic example](land-reading.md), 433, inspect steps 18 and 19. Both reach word 435. Only the first can be read. Lines from the first repeated word onward are diagnostic and never counted as a continuation. In the first three commands the argument is a [path through a selected opening](land-reading/paths.csv.gz). With `--frame` it is a [path between two occurrences of فاعلم](land-return/paths.csv.gz). The three-part source coordinate adds the letter number within the word. For `--rival` compare the supplied and applied values. Add `--json` for a complete machine-readable trace.

## Optional second transcriptions

```sh
curl -fLsS https://oceanoflights.org/bahaullah-st-115-ar/ -o "$D/alternate/fad.html"
curl -fLsS https://oceanoflights.org/bahaullah-st-197-06-fa/ -o "$D/alternate/kimi.html"
curl -fLsS https://oceanoflights.org/bahaullah-pub05-085-ar/ -o "$D/alternate/zay.html"
```

## Replay the results

```sh
python3 -B -m unittest test_land test_lists test_restart test_repeated_positions
python3 -B after_replay.py "$D/raw" "$VOL" "$PI"
python3 -B first_replay.py "$D/raw" "$VOL" "$PI" --editions "$D/alternate"
python3 -B land_replay.py "$D/raw" "$VOL" "$PI" --editions "$D/alternate"
python3 -B lists_replay.py "$D/raw" "$D/volumes" "$PI"
python3 -B orders_replay.py "$D/raw" --verify "$D/volumes" "$PI"
python3 -B orders-consult/verify.py
```

The five checks cover 119, 162, 111, 56 and 26 files respectively with the recorded inputs. The list check also verifies all 724 permitted traces, including the known example and the reversed orders. Remove both `--editions` arguments and their paths to omit the optional second transcriptions. Record any changed input as a new witness. Keep the original results.

To see how much depends on the order and which other occurrences of the words work, use these shorter commands. Only the prepared text is needed.

```sh
python3 -B orders_replay.py "$D/raw" --order 12345
python3 -B orders_replay.py "$D/raw" --order 21345
python3 -B orders_replay.py "$D/raw" --sites
```

The first two commands differ only in the order of the first two terms. The last displays every preceding word, the proposed readings and all eighteen subsequent words for each of the [four exact-string searches](restart.md). The independent archive result in [restart-audit.csv](restart-audit.csv) must match [the search from the middle](restart-results/expected.csv) exactly. A [separate test](test_repeated_positions.py) compares the search with checking all possible starts in 250 small examples with repeated words and invalid steps.

The programs regenerate the positions, comparison orders and masked assignments, then use the recorded decisions to check the tables. They compare the contents of compressed files after decompression. The reader responses, editorial proposals and manuscript inspections are evidence to review separately. A matching replay verifies the calculation. It cannot adjudicate an ambiguous sentence. [Original study](reproduce.md) · [All later readings](README.md) · [Reading protocol](../../READING.md)
