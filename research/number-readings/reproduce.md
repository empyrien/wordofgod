# Reproduce the readings

For the later work, see [all sources for the six jumps](after-reproduce.md) and [new openings, letter counts and the five-term list](first-reproduce.md).

Start from a checkout of this research branch. The complete run uses Python 3.9 or newer, a C++17 compiler, several GB of working space and about half an hour on the machine used here. The small lookups need only Python and the source collection. No third-party Python packages, translation engine, API keys or model calls. Leave Python assertions enabled.

Two clean archive runs checked the work in stages. [Revision 2cc48859](https://github.com/empyrien/wordofgod/commit/2cc48859) matched 187 reference files. [Revision 67c40d8c](https://github.com/empyrien/wordofgod/commit/67c40d8c) matched 103 across readers, setup, paragraphs, details and editions, including the new Library work. Accounting for overlaps gives 227 distinct reference files. [Coverage by stage](replay-coverage.csv). The comparison covers deterministic outputs, not new model calls.

## Short route to the Arabic

From the repository root, use a new private workspace. If you already have the [pinned PI collection](../partial-inventory/snapshot.json), use its absolute path as `PI` and omit `--fetch`. The download and optional Library requests below are the only network steps.

```sh
D=$(mktemp -d)
PI="$D/collection"
python3 -B scripts/check_research.py --collection "$PI" --fetch
cd research/number-readings
python3 -B prepare.py "$PI" "$D/raw"
python3 -B show_words.py "$D/raw" moses
```

The final command shows the [Moses selection](moses.md) with original words on either side of each position. To inspect the actual exercises and other selections, continue in this same directory.

```sh
python3 -B show_words.py "$D/raw" exercise B01
python3 -B show_words.py "$D/raw" exercise B01 --control
python3 -B show_words.py "$D/raw" exercise all
python3 -B show_words.py "$D/raw" keep 3 5 11 15 25
python3 -B show_words.py "$D/raw" keep 14 5 11 18 26 35 45 65 95
python3 -B show_words.py "$D/raw" section 42
python3 -B show_words.py "$D/raw" section 655
python3 -B show_words.py "$D/raw" paragraph 1855
python3 -B show_words.py "$D/raw" band 56
```

* **exercise** prints deliberately shortened material. Treat the results as editing exercises. Use `--control` for the comparison at the same rank.
* **keep** takes a numbered Aqdas section and an increasing list of one-based positions. It computes the first position and successive differences, searches all other BB and BH records for consecutive full word values and prints every occurrence and what the procedure would actually keep. For short lists this can be a very long report. It does not make any statistical claim.
* **section** takes the **site ID**, the final column of [paths.csv](sections/paths.csv), not a section number. **paragraph** takes a site ID in [the 12-word search](paragraphs/sites.csv.gz). **band** takes a one-based row counting only the `bands` entries of [band-results.csv](space/band-results.csv). The primary positions reset at the end of each target paragraph and consume any overrun. The alternative shown separately counts through the boundary.

## Optional edition checks

Save the Library pages locally under these names. The web pages are live. The [counts and digests](nearby/editions.csv) and [per-section comparisons](editions/paragraphs.csv) help locate subsequent changes. Keep previous versions when investigating a mismatch.

```sh
library=https://www.bahai.org/fa/library/authoritative-texts/bahaullah
HTML="$D/aqdas-reference.html"
curl -fLsS "$library/kitab-i-aqdas/6" -o "$HTML"
for source in bh00031/138668289 bh00431/138668778 bh00746/138668794 bh02222/138668753
do
  curl -fLsS "$library/additional-tablets-bahaullah/${source#*/}/1" -o "$D/${source%/*}.html"
done
VOL="$D/additional-tablets-bahaullah.xhtml"
curl -fLsS "$library/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml" -o "$VOL"
python3 -B library_view.py "$VOL" 765819249
python3 -B library_view.py "$VOL" revisit
python3 -B show_words.py "$D/raw" moses --reference "$HTML"
python3 -B show_words.py "$D/raw" section 42 --reference "$HTML"
```

For the volume experiment, [library.py](library.py) checks the complete file against the [pinned digest](../alignments/volumes.json). The [matched orders](neighbors-plan.md) and all three fixed selections use this same volume. The first command for this file shows the Moses case. The second prints all original twelve-word selections graded clear or uncertain and everything that follows under the same rule. You can substitute any anchor in [openings.csv](library/openings.csv).

## Full numerical check

Use a **fresh output folder** on each run. In the same shell, choose one of these commands.

```sh
python3 -B replay.py "$PI" "$D/run"
python3 -B replay.py "$PI" "$D/run-with-library" --reference "$HTML"
```

The [replay driver](replay.py) compiles the scans, generates fresh outputs and compares them byte for byte, comparing decompressed CSV content for gzip. It exits at the first mismatch. It uses the committed study plans, fixed selections, rating texts and screening notes as inputs. The selection of an editorial exercise, a reading judgment or a manuscript transcription is not made deterministic by this procedure. Later stages can use published outputs checked by earlier stages. The file count measures reproduction of artifacts, not independent replications.

For a narrower review, run just the needed stages. The first example below verifies the saved responses and summaries without any collection. Each subsequent example has its own directory.

```sh
python3 -B replay.py . "$D/reviews" readers
python3 -B replay.py "$PI" "$D/reverse" setup reverse
python3 -B replay.py "$PI" "$D/parts" setup sections paragraphs details editions --reference "$HTML"
```

| Stage | Evidence |
|---|---|
| readers | Fixed answers, eligibility, common spans and missing data |
| setup | Source digests, streams, training and synthetic checks |
| reverse | Fifty edits, alternatives, minimum distances, variants, short selections |
| opening | Eight position rules, continuation comparisons and planted material |
| weighted | Three methods counting target words by value and their continuations |
| whole, transfer | 38 successive jumps into the whole Aqdas or a different work |
| reduced, divisions | Smaller counts and alternate division of final hamzas |
| phrases | Nineteen fixed expressions and their controls |
| sections, paragraphs | All 190 sections, the other inventory paragraphs and reading sheets |
| details | Origins, direction and ending counts for the six words |
| editions | Published word and paragraph divisions and the twelve and eighteen-word comparisons in the Library volume |

**What stays local.** `raw`, unmasked packets, unabridged source text, Library pages and temporary outputs belong outside version control. The public record includes coordinates, hashes, analyses and the answers used for judgments. The [source project](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9) supplies original texts with its own provenance and limitations. BB and BH are inventory categories. The catalogue includes related versions, quotations, headings and editorial material. Neither the category nor a match in it authenticates a text.
