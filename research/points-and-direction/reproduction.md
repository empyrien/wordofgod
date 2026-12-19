# How to reproduce the comparison

The repository contains the programs, source manifests, ordered positions and numerical results. It does not bundle the source collections. The superscribed and handwritten forms in the reports are separate visual readings. Re-running a program verifies what it did with the transcription, not the interpretation of the source.

## Without downloading source texts

In research/points-and-direction run

~~~sh
python3 -B audit.py
~~~

This uses only the standard library and the committed outputs. It checks the structure of 196 tables, recalculates the key numerical examples and diagnostics and compares two implementations of the multiplier search, including all 175 selected BH starts. See [the checks](audit.py). No internet access or compiler is needed for this step.

## Recompute from the original texts

The full calculation used Python 3.12.14, NumPy 2.3.5 and a C++17 compiler called c++ (Apple Clang 21). Keep the other research directories in the checkout. The driver uses temporary directories, symlinks and executable temporary binaries. It has no download step. Use unmodified local sources from the following public collections.

| Argument | Input directory or file |
|---|---|
| --collection | The [PI Browser collection](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) at c6ce6b9, metadata.tar and the 16 original archives. [Hashes](../partial-inventory/snapshot.json). |
| --updated | The [later collection](https://github.com/portlandiator/PI_browser/tree/3d000ce1471d5a85b8904fcece5e9aa2d7994618/data/collection) in a second directory. [Hashes](newer.json). |
| --prayers | The ten files in the [OpenITI devotional manifest](../order-clues/prayer-sources.json) saved under the final component of each URL. |
| --history | The five Arabic works in [earlier.json](earlier.json), likewise under their URL basenames. |
| --quran | [Tanzil](https://tanzil.net/download/) Simple 1.1 text, one line per verse with chapter and verse numbers separated by vertical bars. The 6,236 numbered lines are verified in [sources.py](sources.py). The corresponding Simple Clean lines are also accepted. Preserve the original notice and source file. |
| --school | DOCX files under the basenames in [school-sources.json](school-sources.json), from the [Shaykh Aḥmad](https://oceanoflights.org/table/shaykh-ahmad-al-ahsai-books-ar/) and [Siyyid Káẓim](https://oceanoflights.org/table/seyed-kazim-rashti-books-ar-ar/) catalogues. Some files are repackaged on delivery. The title, normalized words, individual coordinates and counts must match. [Reader](school.py). |
| --volumes | Fourteen [Bahá’í Reference Library volumes](../alignments/volumes.json), each saved under its manifest key followed by .xhtml. |
| --typed | The 27 Word files and corresponding UTF-8 line files from [the earlier check](../calendar-turn/review.md), using [these hashes](../calendar-turn/sources.json). On macOS use the following command once per file. |

~~~sh
textutil -convert txt -encoding UTF-8 -stdout "$f" > "$f.txt"
~~~

With the input paths set locally, run the following from this directory. Use one job on a memory-limited system.

~~~sh
python3 -B replay.py --jobs 3 \
  --collection "$original" --updated "$later" \
  --prayers "$prayers" --history "$history" --quran "$quran" \
  --school "$school" --volumes "$volumes" --typed "$typed"
~~~

[replay.py](replay.py) builds every output in isolation and finishes by running audit.py. It compares plain files byte for byte and checks decompressed contents for gzip. It fails if a source differs, a generator is missing or the results change. The reference run verified **243 outputs with zero differences**. Only an explicit --write changes the results. Run without Python optimization to keep source assertions active.

## What was counted

* [Inventory](../partial-inventory/inventory.py) includes public works with an original and a manuscript or publication citation after withheld IDs are removed. PI paragraph and word positions start at one. The 651 BB records have 1,639,670 normalized tokens. The 11,661 BH records include three with no remaining Arabic-script tokens, giving 11,658 with words and 4,516,307 tokens. Some headings, quoted words and editorial matter are still present. A record is a catalogue item. One passage can occur in more than one record.
* [Normalization](../blind/predict.py) uses NFKC, folds common alifs, Persian yāʾ and kāf, final ى and ۀ, removes marks, tatweel and joiners, and separates other nonletters. Arabic-script tokens can be in Arabic or Persian. Numeral screens use the underlying characters separately. Spellings are not repaired to improve the result. Tables give the normalized form unless expressly marked otherwise. No translation determines a position.
* [Other panels](voice.json) include 10,902 ‘Abdu’l-Bahá records with 2,104,133 tokens in the primary comparison, ten devotional works with 1,171,641, and five OpenITI historical works with 16,275,290. Some readers split separated runs of a commentary ID and counts can differ slightly. ET01–05 are al-Ṭabarī, al-Ṭūsī, al-Ṭabrisī, Fayḍ Kāshānī and al-Majlisī. A historical coordinate gives the text, volume, trailing page label and normalized token on that page. The named works include quotations, notes, reports from other periods and parallel accounts. Their results are descriptive comparisons.
* [Shaykhí files](school.json) have 150 SA and 149 SK labels and 1,952,797 and 2,429,979 tokens respectively. The first four DOCX paragraphs are skipped without renumbering the rest. SA035, SA076 and SA078 have just eight tokens apiece and SA076 and SA078 have the same normalized words. The files are incomplete and overlap. A failure to find a passage in this collection cannot exclude it in the manuscript tradition.
* Reference Library coordinates use the ordinal of the XHTML paragraph. Book boundaries can fall inside a volume. The compiled volumes, additional PI release and typed files are **checks**. We do not pool them as independent trials. The [later release](delta.json) leaves all 651 BB records unchanged. It has 18 additional BH records, one change of normalized wording and three changes on the surface. It adds no new eligible instance of the central life–death turn.

## How to audit a claim

The [study guide](README.md) links each result to the relevant tables. Files ending in -plan.md and the initial [plan](plan.md) state what had already been seen. The test series includes follow-ups to positive examples, failed searches, exploratory controls and known passages. A committed plan can place a question before a particular comparison even when the text was already known. Timing is recorded by the [commit history](https://github.com/empyrien/wordofgod/commits/research/order-clues/research/points-and-direction/). There is no single predeclared probability calculation covering the entire project.

A result in a column named “correct” generally means the specified string or order was observed. A candidate motion flag is a lexical match, which may be incidental. For instance a verb for revealing a Tablet can match “send down.” Use the cited prose to check the subject. Several comparisons hold the actual passages fixed and permute letter values across the entire panel. These measure the frequency of a precise arithmetic event under that model. They are not the probability that an author intended something. No catalogue text has been revised by these programs.
