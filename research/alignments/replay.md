# Repeating the alignment studies

Run from this directory. All locations use the 18 December 2026 research snapshot. The experiments use source languages. English descriptions and reader glosses do not enter the abjad counts.

## Fast check, no downloads

```sh
python3 -B -S quick.py
```

This reads the published tables and raw reader assignments. It checks the [six titles](six-titles.md) by trying all seven omissions and all 720 orders, enumerating every subgroup of the ten names in the longer list, and growing all 658 connected groups of six which contain أعلى. It independently recounts the paired invocations, the 93-point continuation counts, the ordinary pair-order probability, the two names, letter inventory of the fifteen-letter answer, Fāṭima alternatives, the Ankara scores from all 48 original calls, and the ten line sums of each of seven other squares. It independently checks the sentence pair and triple counts, the readable-span tally, all shuffled assignments, the supplied letters, sums and overlap intervals. It does not re-read a photograph or replace the full source check.

## See the sentences in numerical order

```sh
WORK=$(mktemp -d)
python3.12 -B sentences.py "$WORK/volumes" "$WORK/view" --fetch --show
```

Open **local-reader.tsv** in the view directory. The last column contains the actual original words for comparison. The [published index](results/units.tsv) omits this large text column. The index is sorted within panel by value and then by source position. The field same_vector_as identifies a retained earlier occurrence, follows_previous indicates an unbroken source link, and the rank is left blank for a removed copy. [Edition URLs and file fingerprints](volumes.json) are checked on every run. Reuse a local directory and omit --fetch to avoid downloads.

## All source-based checks

The verified environment used CPython 3.12.14 and NumPy 2.5.5, with macOS textutil for the legacy Word formats. The three initial volumes, the [six scans and older print](readings.json) and the other public editions can be staged separately. Files subject to change are pinned. A changed file needs an edition review before using a new hash. The additional --images flag checks large scans but has no effect on the saved visual readings.

```sh
# Reuse WORK above or create a new empty directory.
git clone https://github.com/portlandiator/PI_browser.git "$WORK/PI_browser"
git -C "$WORK/PI_browser" checkout --detach c6ce6b98de1e26023a5470980303ed132289d5c9
PI="$WORK/PI_browser/data/collection"
python3.12 -B ../order-clues/stage.py "$PI" "$WORK/original.tsv"
python3.12 -B ../order-clues/commentary.py "$PI" "$WORK/related.tsv"
python3.12 -B prepare.py "$WORK/volumes" "$WORK/legacy" "$WORK/scans" --fetch --images
```

Use the [Tanzil Project](https://tanzil.net/download/) **Simple 1.1** Arabic Qur’an with vowel marks and chapter and verse fields (one row per verse, vertical bars) for simple-full.txt in WORK. Keep the original file intact. SHA-256 of the 6,236 data lines joined by a single newline, excluding a final newline, is **244fef960ae27eb289ade46144d913041dc0944461a156ae18e471c0fe3a58d1**. The project's [earlier reference](../order-clues/kawthar.py) specifies the same input. Simple Clean and Uthmani spellings do not substitute for this file.

```sh
python3.12 -B verify.py "$WORK/volumes" "$WORK/original.tsv" "$WORK/related.tsv" "$PI" "$WORK/simple-full.txt" "$WORK/legacy" "$WORK/scans" --images
```

The verifier builds in a separate temporary directory. It validates the known [Bell](geometry.md) and artificial examples, checks the two regenerated masked reading sheets by hash before applying stored judgments, recomputes the original [spoke test](../order-clues/spokes.json), and checks data equality for **82 files** including decompressed JSON and byte-identical TSVs. Original-language corpora, full editions, scans and temporary packets stay with their source or the local reader. The recorded AI judgments, manual image classifications and user-supplied research question are inputs, not independently regenerated observations.

## Reader assignments and source checks

Three image comparisons used the [Cambridge print](../geometry/circle/README.md) at 220 dpi on page 18 of the chapter PDF (save as ch2.pdf), the [Afnán plate](https://bahai-library.com/bab_haykal_3) (plate3.jpg) and the [larger folded image](https://bahai-library.com/bahaullah_daira_haykal) (other.jpg). [blinds.py](blinds.py) includes the SHA-256 digests, centre points, angles, shuffles and viewing sizes. Use Poppler and Swift with CoreGraphics locally.

```sh
swiftc inspect.swift -o "$WORK/lens"
python3.12 -B blinds.py --lenses "$WORK/lens" "$WORK/scans" "$WORK/masked"
```

The two images for each reader form a pair. Count positions left to right in each line of five, then top to bottom. The number in row i of the assignment list names the counterpart on sheet B of symbol i on sheet A. [assignments.json](assignments.json) is the recorded response. The four conspicuous shapes are held out of this shuffle. Every literal character in the restoration comes from an already transcribed line. The independent proof is of the ordering of the marks only, conditional on these readings.

### Reading the tables

- In [sentence results](sentences.md) and [the paragraph checks](results/paragraphs.json) the word **matched** means the alphabets preserve value classes and the three fixed letters in the plan. In [the copies](refrains.md) the labels indicate response families, not exact vocalization. In comparisons of writing, **PI** denotes the [pinned inventory](../partial-inventory/snapshot.json). BB, BH and AB are its catalogue labels. Quoted material, headings and surrounding editor text can have another author.
- The compact [phrase positions](results/pieces-positions.json.gz) are grouped by record pair. Each entry has the primary list of blocks and a second list if the uncontested cores differ. Each block gives paragraph, joined-word start in the first record, paragraph, joined-word start in the second and length. The [gap coordinates](results/variant-gaps.json) use the core chain numbering in [parallels.tsv](results/parallels.tsv). Starts are one-based. In [quotes19-positions.json.gz](results/quotes19-positions.json.gz) a row gives record, paragraph, start, end, candidate index, exact-spacing flag, then left and right extension flags within the source verse, and left and right across the chapter. Candidate indices are zero-based encounter order in [caption.py](caption.py). Resolve them through coordinates in [quotes19.json](results/quotes19.json).
- The [external checks](witnesses.tsv) are source locations and file digests for manual inspection. The first loop over BRL paragraphs and the matched-spelling checks can include different punctuation and page matter. The more general spelling-frequency survey includes all paragraphs of those editions. Never use a raw frequency as a count of independent authorship decisions.

## Rebuild the later image measurements

The normal run uses the recorded reader responses, including [Tehran signs](savuj-assignments.json), [Tehran letters](savuj-letters.json), [Ankara digits](ankara-digits.json) and [Ankara and Konya letters](ottoman-letters.json). One of the sixty files, [the image similarity matrix](results/ink.json.gz), is also an input to that run. Regenerate it independently as follows. Save the public PDFs labelled savuj.pdf and cakin.pdf in [witnesses.tsv](witnesses.tsv) in the scans directory. Leave the Cambridge PDF and other.jpg there too. No complete image is distributed here. For this part I used pypdf 6.21.4, Pillow 13.0.0 and NumPy 2.3.5.

```sh
S="$WORK/scans"
python3 -B pictures.py "$S" "$S"
mkdir -p "$WORK/measured"
python3 -B ink.py "$S" "$WORK/measured"
cmp "$WORK/measured/ink.json.gz" results/ink.json.gz
python3 -B savuj.py --views "$WORK/lens" "$S" "$WORK/signs"
python3 -B blind_letters.py "$WORK/lens" "$S/savuj.jpg" "$WORK/tehran"
python3 -B tiles.py "$WORK/lens" "$S/cak19-0.jpg" "$WORK/digits"
python3 -B ottoman.py "$WORK/lens" "$S" "$WORK/inner"
```

The extraction checks file hashes before and after pulling the embedded objects. It requires PDF page 11, image 0 of the Tehran study and page 19, images 0 and 1 of the two Turkish figures. The separate byte comparison passed in the environment above. On a different build of zlib or NumPy, compare the decoded matrices if the compressed bytes differ.

## Repeat the count and letter checks

The final part of [verify.py](verify.py) regenerates the indicator tables for [names](name_band.py), [the question](fifteen.py), [repeated letters](two_scales.py), [remainders](remainder.py) and [the two languages](witr.py). It uses the reduced original-language cache for vocabulary and the full source archive for digits and pointings. Each file reports its own denominator. A record without normalized tokens may have a heading or digits in the original. Running the following writes a **private** local sheet of prefixes for new readers. It does not substitute for the already posted forecast.

```sh
mkdir -p "$WORK/masked-text"
python3.12 -B remainder.py "$WORK/original.tsv" "$WORK/related.tsv" "$WORK/masked-text" "$WORK/masked-text/prefixes.tsv"
python3.12 -B witr.py "$WORK/original.tsv" "$WORK/related.tsv" "$PI" "$WORK/masked-text"
```

In the exported index, rows are numbered from one in display order. Offsets in the masks are one-based token numbers. The digest is SHA-256 of up to 40 following normalized tokens separated by a single space, encoded as UTF-8. Row 104 is the check in [the recorded forecast](six-plan.md). As with the images, keep local source text out of a public commit.

## Recreate the proposed readings

The [fifteen-letter challenge](orders.md) does not prescribe a topic or an answer. To inspect the 24 anonymized strings locally use the same inputs as the full run, with a fresh output directory and the prior question record. The last argument of unseen.py writes the blinded text. Do not inspect its JSON key before independent scoring.

```sh
out=$(mktemp -d)
cp results/fifteen.json "$out/"
python3.12 -B unseen.py "$WORK/volumes" "$WORK/original.tsv" "$WORK/related.tsv" "$out" "$out/blind-letters.tsv"
python3.12 -B judgments.py "$out"
```

The stored [anonymous calls](letter-divisions.json) record a yes or no and a list of proposed word lengths. Joining the unaltered strings to the two recorded orders must recreate the shown SHA-256 digests. The joint check counts a continuous sequence of at least four agreed words across the midpoint when both readers accept a connection. A rerun with different readers should be recorded separately.

For the [word forms](patterns.md), [alif sequence](openings.md) and edition comparison, follow the eight calls of [verify.py](verify.py) from triples through alternatives, with the question data and unseen.json.gz already present. Explicitly keep the same paths for the two staged inventory files, the fourteen volumes, the PI collection and Tanzil Simple. [Opening scans](opening-images.json) are separately recorded inputs for the textual discussion. Their hashes identify the copies read and the crops shown to readers. They are outside the 82-file computation. No calculation transcribes a scan by itself.


## Reconstruct the six names

Run the following from this directory for an independent whole-chart enumeration using only the Python standard library. The default input is [the earlier grid](../last-gate/key.json). The output keeps the failed length restriction as well as the corrected one.

~~~sh
python3 -B -S chart_audit.py
python3 -B -S title_figure.py --check
~~~

The full verifier also extracts all 361 labels from the PI transcription of BB00016 using the frame **قل الله X فوق** at each numbered location. The [image notes](title-images.json) are source checks on the prayers, not part of the 82 regenerated outputs. A masked reading is an observation. Running the calculation again does not supply a second reader.

For just the eleven new numerical files, use the following with the staged files above and NumPy installed. The chart, alphabet, identification of related works and stock vocabulary are taken from the same checkout. The last two legacy readings use the original legacy text directory supplied to verify.py.

~~~sh
out=$(mktemp -d)
LEGACY="$WORK/legacy"
for script in six_orders nineteen_titles greatest omissions mean title_order repeat_titles anchored_end
do
  python3.12 -B "${script}.py" "$WORK/volumes" "$WORK/original.tsv" "$WORK/related.tsv" "$WORK/simple-full.txt" "$out"
done
python3.12 -B chart.py "$out"
python3.12 -B title_place.py "$WORK/original.tsv" "$out"
python3.12 -B two_means.py "$WORK/volumes" "$WORK/original.tsv" "$WORK/related.tsv" "$WORK/simple-full.txt" "$LEGACY" "$out"
~~~

The plans for the [shared titles](greatest-plan.md), [mean](mean-plan.md), [shape](connected-plan.md), [spelling correction](spelling-correction.md), [position](position-plan.md), [invocations](two-means-plan.md), [order](title-order-plan.md), [repetition](repeat-plan.md) and [endings](anchored-end-plan.md) describe the known examples and the comparisons that followed. The [results](title-tests.md) and [order tests](title-order.md) record the limits on inference.

## The six names and the calendar

A stand-alone check reads the saved chart and the first twenty pairs recorded in the litany. It needs only the Python standard library. It enumerates every subset directly, using its own abjad table and coordinate comparisons. It derives both tips and the order before comparing the result with the quotation.

```sh
python3 -B -S gate_audit.py
```

For a full replay use the original-language TSV and Tanzil file specified above. The scripts verify saved data by default. Keep this order since later checks also read earlier results. Each output is the script stem with hyphens in place of underscores in results/ and the suffix .json.gz, except that gate_audit.py has no output file.

```sh
set -e
for script in gate_month cycle_four month_stride calendar_copies adjacent_turn start_title
do
  python3.12 -B "$script.py" "$WORK/original.tsv"
done
python3.12 -B magnitude.py
python3.12 -B hereafter.py "$WORK/original.tsv" "$WORK/simple-full.txt"
```

The [derivation](gate-month.md) and [transfer and witness report](calendar-evidence.md) record how each plan relates to the next. The pair selection in second-list-plan.md runs inside month_stride.py. The manuscript checks are separate from this numerical replay.
