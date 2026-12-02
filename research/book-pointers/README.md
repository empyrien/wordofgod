# Do the numbers identify a position, or the value of a word?

The Báb explicitly links a verse beginning **شهد الله انه لا** (“God bears witness that there is no …”) to the invocation **بسم الله الأمنع الأقدس** in Arabic Bayán III.10–11. We tested two different uses of word values in Bahá’u’lláh’s texts. Using the four invocation words as addresses failed to recover the opening. Using the known opening’s four values as a search signature identified its wording in 51 places across 32 entries in the *Additional Tablets*. This second result calibrates a search for known text. The opening is already in Qur’án 3:18. [Arabic Bayán](https://oceanoflights.org/bab-bayan-arabic-003-fa/) · [Qur’án 3:18](https://quran.com/3/18) · [Advance protocol on GitHub](https://github.com/empyrien/wordofgod/commit/eb75a27f068bfccb083e68c5eb1c5af3e8bad09c)

## A. Four numbers as positions in a tablet

We chose Bahá’u’lláh’s *Commentary on the Disconnected Letters* because it treats the Báb and letter symbolism directly. We fixed the opening word of the commentary proper, **الحمد**, as position 1. We counted written words in the primary printed edition. The addresses 102, 66, 192 and 196 come from the four words of the Báb’s invocation, in their given order. [Catalogue entry BH00020](https://bahai-library.com/inventory/BH00020/) · [Arabic text of the commentary](https://oceanoflights.org/bahaullah-st-029-ar/)

| Address | Prediction | *Má’idiy-i-Ásmání*, vol. 4 | INBA 36 manuscript, conjunction attached |
| ---: | --- | --- | --- |
| 102 | شهد | أفاق | أفاق |
| 66 | الله | هواء | هواء |
| 192 | انه | طراز | في |
| 196 | لا | فيما | الأزلية |

The four addresses returned zero of the four predicted words. In context **أفاق** means that the Pen recovered consciousness. Taking all 24 orders of the four selections gives zero correct words in any position. Using the four words of the Qur’anic basmala for the addresses also scored zero. A test text deliberately seeded at the Bayán addresses recovered all four expected words. [Printed p. 49](https://reference.bahai.org/fa/t/b/MAS4/mas4-49.html) · [Printed p. 50](https://reference.bahai.org/fa/t/b/MAS4/mas4-50.html) · [Results](results.json)

The Ocean of Lights text transcribes that same printed edition. We therefore checked a separate manuscript. On INBA 36 manuscript p. 212, **هواء** and **أفاق** occur on body lines 6 and 9. The next page includes an extra **عنه**, shifting the later **طراز** and **فيما** to 193 and 197 under the attached-conjunction count. Treating a separated conjunction as its own word gives **الالهية** and **الالف** at 192 and 196. The electronic INBA 36 export omits nearly the whole of manuscript p. 213. The machine record labels that export explicitly. The manuscript column above is a direct collation. A missing page or a single extra word can invalidate a distant absolute address. [INBA 36, p. 212](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=213) · [P. 213](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=214)

## B. Four numbers as word values

The values of **شهد الله انه لا** are **309, 66, 56, 31**. Value 309 alone identifies five different spellings in the commentary and 45 in the larger *Additional Tablets* collection. The latter include Arabic **شهد**, Persian **شده**, and **قدرة**, illustrating how equality of values can cross both meanings and languages.

| Search within paragraphs | Different spellings valued at 309 | Consecutive four-value matches | What they read |
| --- | ---: | ---: | --- |
| *Commentary on the Disconnected Letters* | 5 | 0 | No reading |
| 875 *Additional Tablets* | 45 | 51 | All **شهد الله انه لا** |

In the 875 entries, the other 23 permutations of those values produced zero matching windows. The 51 occurrences are repetitions of a scriptural formula. Choosing a known formula and supplying its values gives no test of how often other sequences of numbers are intended as messages. The [blinded four-word benchmark](../word-bags/README.md) tests what the same search can recover when the decoder genuinely lacks the words and their order. [First example in the official text](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/820815877/1#247859983) · [All matches and alternate orders](results.json)

## Reproduction

Save the [Ocean of Lights HTML](https://oceanoflights.org/bahaullah-st-029-ar/), export the [INBA 36 Word file](https://www.datocms-assets.com/74307/1662926654-inba_typed_036.docx) with `textutil -convert txt -stdout`, and download the [official Additional Tablets XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml). Run from the repository root.

```sh
python3 research/book-pointers/score.py commentary.html vol36.txt additional-tablets-bahaullah.xhtml
```

The [program](score.py) reports the hashes of the exact inputs. In the 914,029 normalized words of the comparison collection, 46 contain a letter outside the fixed numerical map. Such words cannot satisfy a registered signature and prevent a window from matching across them.
