# What follows the stopping cue in Persian Hidden Word 77?

Bahá’u’lláh describes the first two letters of an undisclosed name. A voice stops the account, and the language changes from Persian to Arabic. **The search found no complete copy of the Arabic sentence** in the Báb’s *Qayyúmu’l-Asmáʾ* or in the Qur’án. The best overlaps were two and three words respectively. The same comparison recovered two known Qur’ánic quotations elsewhere in the Persian *Hidden Words*. [Persian Hidden Word 77](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/3#120726111) · [Authorized English translation](https://www.bahai.org/library/authoritative-texts/bahaullah/hidden-words/3#815379093)

The sentence reads **انّا کنّا شهدآء علی ما فعلوا و حینئذ کانوا یفعلون**. It affirms witness to what they have done and are doing. The passage prints ten whitespace-separated words. Joining the conjunction و to the following word, as in ordinary Arabic spelling, gives nine comparison tokens. The account does not print the two letters of the name.

| Arabic span in the Persian work | Báb’s Qayyúmu’l-Asmáʾ, 4,595 segments | Qur’án, 6,236 verses |
|---|---|---|
| 77, complete sentence, 9 tokens | No complete match. Longest run 2 tokens, tied across 27 segments. | No complete match. Longest run 3 tokens, at [3:135](https://quran.com/3/135). |
| 51, انتم الفقرآء, 2 tokens | No complete match. Longest run 1 token, across 42 segments. | Both tokens at [35:15](https://quran.com/35/15), the only full match. |
| 51, و اللّه هو الغنیّ, 3 tokens | No complete match. Longest run 2 tokens, across 14 segments. | All three tokens at [35:15](https://quran.com/35/15), the only full match. |

**What the partial matches say.** In Qur’án 3:135 the shared words are على ما فعلوا, “in/on what they did.” The verse speaks of people who seek forgiveness and do not persist in what they have done. Persian Hidden Word 77 speaks of bearing witness. In the Báb’s commentary five pairs tie for longest match. In normalized spelling these are انا كنا (4 segments), كنا شهداء (2), شهداء علي (3), علي ما (17), and ما فعلوا (1). No three successive words match. These short expressions do not establish the source of the sentence. [Qur’án 3:135 in context](https://quran.com/3/135) · [Every tied reference and token position](results.json)

**What the positive controls recover.** Persian Hidden Word 51 contrasts human need and divine sufficiency. It embeds two excerpts of the same Qur’ánic verse in Persian prose. Qur’án 35:15 includes إلى الله between the two quoted spans and الحميد after the second. The *Hidden Words* does not reproduce the two spans as one continuous quotation. Its detached و before اللّه corresponds to the attached conjunction in وَٱللَّهُ. The comparison preserves that conjunction. It also keeps the free hamza in الفقرآء and removes the vocalization and alif marks that differ between editions. Both excerpts match fully under these stated rules. [Persian Hidden Word 51](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/3#893468464) · [Authorized English translation of 51](https://www.bahai.org/library/authoritative-texts/bahaullah/hidden-words/3#937503023) · [Qur’án 35:15](https://quran.com/35/15)

The result weighs against a verbatim quotation from either reference at this particular language switch. It leaves open other works of the Báb, paraphrase, spelling variants beyond the listed equivalences, and the rhetorical use of Arabic. The two short controls demonstrate that the procedure recognizes these known excerpts. They do not estimate a false-match rate.

## Coverage and reproduction

The search covered all 111 chapter bodies of the INBA 3 transcription, split at its asterisks, and all 114 Qur’án surahs in quran-json 3.1.2. Matches stayed inside a single segment or verse. INBA 3 includes Qur’ánic wording within the commentary, so the two reference texts overlap in places. The Afnan Library cautions that most of its searchable transcriptions have yet to be proofread. [Afnan Library catalogue](https://afnanlibrary.org/qayyum-al-asma/) · [Transcription notice](https://afnanlibrary.org/inba/) · [Published Qur’án dataset](https://github.com/risan/quran-json)

Download the three inputs and run the following commands from the repository root. The first command exports the Afnan Library Word document as UTF-8 on macOS. The original Word file has SHA-256 `6c1e08fa3c45b97abddaaa579fd436a2c64e524cb789ebd9e18a9309228f4cd3`. The script checks all three input hashes before comparing any passages. The JSON records all reference units tied for the longest match, including multiple occurrences in the same unit. [Official Hidden Words XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/hidden-words.xhtml) · [INBA 3 Word transcription](https://www.datocms-assets.com/74307/1662988390-inba-typed-bwc-003.doc) · [Pinned Qur’án JSON](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) · [Fixed procedure](protocol.md) · [Comparison script](compare.py)

```sh
textutil -convert txt -encoding UTF-8 -stdout 1662988390-inba-typed-bwc-003.doc > inba003.txt
python3 research/switches/compare.py --hidden hidden-words.xhtml --inba inba003.txt --quran quran.json
```
