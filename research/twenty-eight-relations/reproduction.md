# Checking the results

[Research map](README.md) · [Plans and history](https://github.com/empyrien/wordofgod/commits/research/order-clues/research/twenty-eight-relations/) · [Isolated build](replay.py) · [Local checks](audit.py)

## Quick check with no external data

In research/twenty-eight-relations run the following with ordinary Python 3.12. No downloads, compiler or external libraries are needed for this check. Leave assertions enabled.

~~~sh
python3 -B audit.py
~~~

The audit parses all 74 JSON files and 411,199 data rows in 308 CSV tables, including gzip files. It recalculates the letter values, 22 operations, rank steps, pairs, later actions, offices and selected predictions from the rows. It constructs the two lines independently from the fourteen given names, tries deleting *each* position, checks the single solution, verifies each rule applied to prose and compares the actual changed pairs in their original context. It enumerates all 147,440 choices of three minority labels among 97 records using the stored scores. The exact one-sided tail of 86,064 includes the observed case. The earlier simulation remains in stable.json.

## Full build from source collections

The full run used Python 3.12.14 with NumPy 2.3.5 available. Keep the adjacent research directories. On a system supporting symbolic links, prepare these local inputs without modifying the source texts. A run does not fetch new editions or send any text to a service.

| Argument | Input directory or file |
|---|---|
| --collection | The [PI Browser collection](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) at c6ce6b9, metadata.tar and the 16 original archives. [Hashes](../partial-inventory/snapshot.json). |
| --prayers | The ten files in the [OpenITI devotional manifest](../order-clues/prayer-sources.json) saved under the final component of each URL. |
| --history | The five Arabic works in [earlier.json](../points-and-direction/earlier.json), likewise under their URL basenames. |
| --quran | [Tanzil](https://tanzil.net/download/) Simple 1.1 text, one line per verse with chapter and verse numbers separated by vertical bars. The 6,236 numbered lines are verified in [sources.py](../points-and-direction/sources.py). The corresponding Simple Clean lines are also accepted. Preserve the original notice and source file. |
| --school | DOCX files under the basenames in [school-sources.json](../points-and-direction/school-sources.json), from the [Shaykh Aḥmad](https://oceanoflights.org/table/shaykh-ahmad-al-ahsai-books-ar/) and [Siyyid Káẓim](https://oceanoflights.org/table/seyed-kazim-rashti-books-ar-ar/) catalogues. Some files are repackaged on delivery. The title, normalized words, individual coordinates and counts must match. [Reader](../points-and-direction/school.py). |
| --volumes | Fourteen [Bahá’í Reference Library volumes](../alignments/volumes.json), each saved under its manifest key followed by .xhtml. |
| --typed | [INBA 3, typed version](https://www.datocms-assets.com/74307/1662988390-inba-typed-bwc-003.doc), exported to UTF-8 text as in the [preceding study](../forty-two-verses/protocol.md). Supply the text file. |
| --john | [Arabic Van Dyck, VPL archive](https://ebible.org/Scriptures/arb-vd_vpl.zip). Supply the zip file. The program verifies the 91 selected verses in [crown_test.py](crown_test.py). |

For the typed document on macOS use the following command. The DOC has SHA-256 6c1e08fa3c45b97abddaaa579fd436a2c64e524cb789ebd9e18a9309228f4cd3. The resulting TXT has SHA-256 7d3ac420bb478e3b39873c6dc12775dc2e10483b033e9c26f6d737d093937189. The VPL zip used had SHA-256 d9faefd0a1ff8373277ee1a03899c1f6bff0e0d01f6949840711d6501217aecf.

~~~sh
textutil -convert txt -encoding UTF-8 -output inba3s.txt inba3.doc
~~~

Set the variables to local paths. Use one job on a machine with limited memory.

~~~sh
python3 -B replay.py --jobs 4 \
  --collection "$original" --prayers "$prayers" --history "$history" \
  --quran "$quran" --school "$school" --volumes "$volumes" \
  --typed "$PWD/inba3s.txt" --john "$john"
~~~

The example assumes the converted text is in the working directory. Keep source files out of commits. The driver places copies of the programs in a new temporary directory, runs dependent steps in order, calls the audit and compares **382** outputs to the committed ones. It compares decompressed bytes for gzip files. Default mode does not overwrite any result. Only use --write to deliberately rebuild reference outputs. A match says that the same inputs reproduce the tables. The readings of manuscript images in the reports require a separate visual check.

## Reading a row

* [Inventory](../partial-inventory/inventory.py) includes public works with an original and a manuscript or publication citation after withheld IDs are removed. PI paragraph and word positions start at one. The 651 BB records have 1,639,670 normalized tokens. The 11,661 BH records include three with no remaining Arabic-script tokens, giving 11,658 with words and 4,516,307 tokens. Some headings, quoted words and editorial matter are still present. A record is a catalogue item. One passage can occur in more than one record.
* [Normalization](../blind/predict.py) uses NFKC, folds common alifs, Persian yāʾ and kāf, final ى and ۀ, removes marks, tatweel and joiners, and separates other nonletters. Arabic-script tokens can be in Arabic or Persian. Numeral screens use the underlying characters separately. Spellings are not repaired to improve the result. Tables give the normalized form unless expressly marked otherwise. No translation determines a position.
* [Other panels](../points-and-direction/voice.json) include 10,902 ‘Abdu’l-Bahá records with 2,104,133 tokens in the primary comparison, ten devotional works with 1,171,641, and five OpenITI historical works with 16,275,290. Some readers split separated runs of a commentary ID and counts can differ slightly. ET01–05 are al-Ṭabarī, al-Ṭūsī, al-Ṭabrisī, Fayḍ Kāshānī and al-Majlisī. A historical coordinate gives the text, volume, trailing page label and normalized token on that page. The named works include quotations, notes, reports from other periods and parallel accounts. Their results are descriptive comparisons.
* [Shaykhí files](../points-and-direction/school.json) have 150 SA and 149 SK labels and 1,952,797 and 2,429,979 tokens respectively. The first four DOCX paragraphs are skipped without renumbering the rest. SA035, SA076 and SA078 have just eight tokens apiece and SA076 and SA078 have the same normalized words. The files are incomplete and overlap. A failure to find a passage in this collection cannot exclude it in the manuscript tradition.

A dot in a coordinate such as 191.35 separates paragraph and word position, both one-based. It is not a decimal fraction. A title, a name, a word and a person can each give a different sequence. For example, the final م ح م د in BB00014 ¶191 is one person with four written letters in separate tokens. The main search, specific repairs and manual readings are reported separately.

The plans record known exposures. A test can be new on an old collection. A predeclared search for a passage, a later explanation of an unexpected hit and a prediction of a variant in a previously unseen image are distinct kinds of evidence. Numbers of overlapping windows do not count independent witnesses. The probabilities reported are conditional on the comparisons stated in each report. None measures the probability that an author intended an undisclosed reading.
