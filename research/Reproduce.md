# Reproducing the abjad and layout checks

## Search the Partial Inventory originals

The [source guide](partial-inventory/README.md) identifies the catalogue IDs. From this research directory, use the public [PI Browser repository](https://github.com/portlandiator/PI_browser) at the commit below. The commands assume a checkout named PI_browser beside the Word of God repository. Set the collection path to the folder containing the tar files if using a separate checkout.

```sh
git clone https://github.com/portlandiator/PI_browser.git ../../PI_browser
git -C ../../PI_browser switch --detach c6ce6b98de1e26023a5470980303ed132289d5c9
python3 partial-inventory/inventory.py ../../PI_browser/data/collection 'راس كل عشرة' --author BB
python3 partial-inventory/compare.py ../../PI_browser/data/collection pi-reproduction
diff partial-inventory/results.json pi-reproduction/results.json
diff partial-inventory/coverage.csv pi-reproduction/coverage.csv
```

The search returns the catalogue ID, one-based paragraph number and a link to each matching original paragraph. Use `--author BH` for Bahá’u’lláh, `--author BB` for the Báb, or omit that option to include both. The example returns BB00421 ¶1. Queries use the project’s [Arabic-script normalizer](blind/predict.py) and whole words within one paragraph. The text reader checks the [pinned hashes](partial-inventory/snapshot.json) and reads tar members in memory. A changed input requires review before comparing results.

The [comparison script](partial-inventory/compare.py) reuses the earlier [word-form scanner](names-transfer/transfer.py) and [three-name window rule](sequence-echo/other_tablets.py). Source paragraphs follow the browser’s blank-line convention. Word offsets in the results count normalized tokens from one within each paragraph. The quotation alignment joins BB00365 ¶¶1–3 only for the follow-up comparison with BH00004 ¶128.

## Earlier studies

The [blind identity test](blind/README.md) provides the exact source editions, commitments, two reproducible prediction files, and the separate passage-by-passage adjudication.

Four more experiments each link their exact source editions, code, and results. The [Temple letter study](bab-clue/README.md) checks four explicit addresses. The [Arabic-to-Persian word extraction](bilingual/README.md) checks the words, all failed pointers and the shuffle score. The [sun-and-mirrors trial](mirrors/README.md) checks every block against alternative passages of comparable vocabulary size. The [Arabic quotation search](switches/README.md) compares three phrases against a pinned transcription of the Báb and a pinned Qur’án edition.

For experiments that output possible Arabic text, see the [Hidden Words recording of three full streams](plaintext/README.md) and the [frozen key comparison in a second work](plaintext/haykal-result.md). The [opening-letter reconstruction](headers-review.md) includes a separate script and manuscript links.

The original-language tests count the Báb’s Arabic invocations, compare the paragraph sums of Bahá’u’lláh’s *Aqdas* and *Súriy-i-Haykal*, and check reading paths through the Arabic prose. The source editions and commands below reproduce those counts. For the manuscript tests, the circle and star studies give the exact photographs, pages and measurement procedures.

Run the commands from the directory containing this file. The textual experiments use Python 3.9 or newer and the standard library. The scripts write results beside their source files.

## Rebuild from the archived editions

The following commands obtain the public sources in a separate directory. The Hidden Words script checks the hashes of the Arabic and English XHTML automatically. The grid, paragraph rotation, and transcription results record hashes for the inputs used in this investigation. If a publisher updates its files, check the paragraph identifiers, boundaries and sample sizes against the report. An online reader's page HTML and its downloadable full-book XHTML are different inputs.

```sh
mkdir -p sources
curl -fsSL 'https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/kitab-i-aqdas.xhtml' -o sources/aqdas-ar.xhtml
curl -fsSL 'https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/kitab-i-aqdas.xhtml' -o sources/aqdas-en.xhtml
curl -fsSL 'https://www.bahai.org/fa/library/authoritative-texts/the-bab/selections-writings-bab/3' -o sources/qayyum-ar.html
curl -fsSL 'https://www.bahai.org/library/authoritative-texts/the-bab/selections-writings-bab/3' -o sources/qayyum-en.html
curl -fsSL 'https://www.bahai.org/fa/library/authoritative-texts/bahaullah/summons-lord-hosts/3' -o sources/haykal-core.html
curl -fsSL 'https://www.datocms-assets.com/74307/1662988693-inba_typed-bwc-029.doc' -o sources/inba-29.doc

python3 aqdas/original.py sources/aqdas-ar.xhtml
python3 aqdas/transfer.py sources/haykal-core.html
python3 geometry/grids.py sources/aqdas-ar.xhtml sources/qayyum-ar.html
python3 audit/aqdas_control.py
python3 paired/hidden_words.py --download
python3 bab/test_bab.py --rebuild sources/qayyum-ar.html sources/qayyum-en.html
python3 geometry/english_trace.py sources/aqdas-en.xhtml sources/qayyum-en.html
```

The Báb’s *Book of Names* archive file is a legacy Word document. The recount used the UTF-8 export produced by macOS `textutil` and retained the transcription's line divisions. Page marks in the CSV refer to the preceding printed page marker. A match refers to the first four written tokens of a line beginning with the invocation, even when that line continues. This makes the published count reproducible and admits occasional false starts or longer phrases. [Afnan Library’s catalogue record](https://afnanlibrary.org/inba-volume-29/)

```sh
textutil -convert txt -encoding UTF-8 -stdout sources/inba-29.doc > sources/inba-29.txt
python3 invocations/recount.py sources/inba-29.txt --doc sources/inba-29.doc
```

## Inspect the photographs and diagrams

The [circle analysis](geometry/circle/README.md) gives the scan, page number, rendering resolution, thresholds and optional script for unwrapping the rings. It uses Poppler, NumPy and Pillow. The [star analysis](geometry/manuscript/README.md) gives the unannotated and annotated plates, manually identified word coordinates and a script using pypdf and Pillow. These procedures reproduce a geometric measurement and the marked locations. Identification of a handwritten word or sign still calls for inspecting the photograph.

With Pillow installed, the side-by-side schematic can be regenerated with `python3 geometry/illustrate.py sources/aqdas-ar.xhtml`. On systems other than macOS, use its `--latin-font` and `--arabic-font` options to supply locally installed TrueType fonts.

## Repeat the translation comparisons offline

The two paired studies can run from the included per-passage measurements.

```sh
python3 paired/hidden_words.py
python3 bab/test_bab.py
```

## Scope of the statistical comparisons

* The Arabic paragraph tests apply every circular whole-word shift to the chosen sequence of paragraph lengths. They preserve the sequence of words, including contiguous phrases, up to one wrap. Their reference distribution describes other placements of those same boundaries.
* The square-grid tests choose among actual word starts in each passage. They keep a continuous sequence of real letters even in the comparison grids. The three endpoints, three sizes and two sources form one family of 18 tests. The three target words contribute to one pooled endpoint. The seven English traces were read only after the Arabic hits fixed their coordinates.
* The translation tests shuffle whole English passages within bands defined by Arabic length. This retains the vocabulary and observed residue frequencies of the editions. They ask whether the correct translation pairing performs better than comparable alternatives.
* A p-value here is the upper-tail fraction under the specific comparison. It is not a probability that the author intended a code. The manuscript instructions, explanations in the writings and observed text features are independent kinds of evidence.
