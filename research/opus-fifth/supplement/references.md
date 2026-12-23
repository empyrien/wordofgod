# Checking for quotations before judging unfamiliar wording

This comparison file was fixed before the fifth study opened any archive. The [fifth study](../plan.md) concerns the original language of the Báb and Bahá’u’lláh. Its first two tests do not use these external texts. At the prescribed **search** step only, look for the same telling words within forty words of these sources. A match is grounds to remove a claim of unknown wording pending inspection. The source reader also sees the wording without any book attribution. The following are comparisons, not an inventory of every book either author may have read.

| Local name | Public source | Scope |
|---|---|---|
| Quran | [quran-json 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) | 114 sūrahs and 6,236 numbered verses, Arabic only. This file has the checksum in the [earlier study](../../before-the-quotation/sources.py). |
| VanDyck | [eBible USFM](https://ebible.org/Scriptures/arb-vd_usfm.zip) | 66 books, 1,189 chapters, 31,104 verse lines, Arabic only. The archive now differs from the earlier study. Its modified date is December 22, 2026 and its SHA-256 starts 89338970. The older tokenization gives 433,851 words rather than 433,830. Neither an identical reading nor recovery of the earlier edition can be assumed. Verify the contents by the full numbered-verse digest even if the ZIP changes again. This edition is a later parallel, not evidence that the earlier author read this translation. |
| Kafi | [al-Kāfī, OpenITI](https://github.com/OpenITI/0350AH/blob/cb02146e194af22c78031b7cf90abfabaf02d1a9/data/0329IbnYacqubKulayni/0329IbnYacqubKulayni.Kafi/0329IbnYacqubKulayni.Kafi.Shia001122Vols-ara1.mARkdown) | One collection of traditions. The [version record](https://github.com/OpenITI/0350AH/blob/cb02146e194af22c78031b7cf90abfabaf02d1a9/data/0329IbnYacqubKulayni/0329IbnYacqubKulayni.Kafi/0329IbnYacqubKulayni.Kafi.Shia001122Vols-ara1.yml) distinguishes the source text from headings. |
| IT01–IT10 | [OpenITI prayer texts](../../order-clues/prayer-sources.json) | All ten pinned texts. Remove the document header, headings, page identifiers and continuation signs in both OpenITI groups. Notes and varied readings can remain. |
| Twelve files by poet | [Ganjoor, text folder](https://github.com/ganjoor/ganjoor-tex/tree/d1f89705d6ad8bff40a6221c03cec90d3bcc3a5e/txt) | 13,828 plain text files. Omit the first title line and the blank line after it, concatenate in path order within poet and keep the concordance. The selection includes work ascribed to Ḥāfiẓ, Saʿdī, Rūmī, ʿAṭṭār and eight other poets. These are the texts available in this collection, not complete critical editions. |

Use a fresh local directory. Keep the source files, extracts and line locations out of Git. The [manifest](manifest.csv) records the SHA-256 of every normalized input file *before* the study's word routine. Only whitespace delimitation, headings and formatting have been handled at this point.

```sh
python3 -B supplement/references.py "$quran_json" "$usfm_zip" "$kafi" "$ganjoor_repo" "$prayers_dir" "$new_dir"
diff supplement/manifest.csv "$new_dir/manifest.csv"
python3 -B packet.py search --run "$run" --collection "$collection" --texts "$new_dir"/editions/*.txt --to "$outside"
```

For reproducibility, `ganjoor_repo` is a checkout of d1f89705d6ad8bff40a6221c03cec90d3bcc3a5e with its original txt/ directory. The script checks the entire path-and-content manifest, ignoring unrelated material such as TeX and fonts. Each OpenITI file needs its original name. Reserve the new directory for local files only. Each match gives a filename and line. Inspect the corresponding entries in positions.csv and the original text for a crossing of a poem, book, passage or note boundary. Report an apparent crossing as ambiguous and retain its exclusion in the mechanical analysis. Nothing about a failed lookup establishes novelty.
