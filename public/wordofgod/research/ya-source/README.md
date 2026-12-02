# Does the Báb say to change yāʾ to alif?

I found no such instruction in the Arabic and Persian writings searched. The one passage in which the searchable exports place the names **الياء** and **الألف** within twelve words is a transcription error. Two manuscript copies of *Qayyúmu’l-Asmáʾ* chapter 48 read **الباء** (*bāʾ*). The clause describes the limits of previous knowledge. [INBA 3, p. 90, PDF p. 94](https://www.datocms-assets.com/74307/1659043985-inba_v003.pdf#page=94) · [Second manuscript, Bayanic image 081, left p. 162, line 10](https://bayanic.com/lib/scan/sacred/Point/Qayum/Qayyum081.jpg)

## The apparent match

The INBA 3 Word file, export line 2663, and the Ocean of Lights typeset text read **ألفا من الياء معطوفا**. The two manuscript images instead have **ألفا من الباء معطوفا**, approximately “an alif bent [or derived] from the bāʾ.” Each image has one dot under the medial consonant, identifying **ب**. The masculine accusative **معطوفا** agrees with **ألفا**. The expression follows **لا يعلمون من علم الكتاب**, “they did not know of the knowledge of the Book.” It forms part of an adaptation of Qurʾán 3:164 about a messenger teaching the Book and wisdom. The resemblance of the two dotted glyphs explains how a digital search surfaced **الياء**. [INBA 3 facsimile](https://www.datocms-assets.com/74307/1659043985-inba_v003.pdf#page=94) · [Second manuscript](https://bayanic.com/lib/scan/sacred/Point/Qayum/Qayyum081.jpg) · [Ocean of Lights typeset text, p. 137](https://oceanoflights.org/file/bab-inba-003_ar.pdf#page=137) · [Qurʾán 3:164](https://quran.com/3/164)

## What the Báb says about the letters

| Passage | What the source says |
| --- | --- |
| *Treatise on the Seven Stages of Creation*, INBA 53, p. 42 | The manuscript explicitly says **الياء حرف العشرة**, “yāʾ is the letter of ten.” The same page calls it the last letter of **علي** (*ʿAlī*) and gives it symbolic roles. [Manuscript p. 42, PDF p. 44](https://www.datocms-assets.com/74307/1659040814-inba_v053.pdf#page=44) |
| *Epistle on Letters and Their Points of Articulation*, INBA 53, pp. 400–402 | The epistle discusses alif called hamza by reciters and later describes the point of articulation of unvocalized yāʾ. The earlier **التبديل لخلق الله** concerns altering God’s creation in a discussion of pronunciation. [Manuscript p. 401, PDF p. 403](https://www.datocms-assets.com/74307/1659040814-inba_v053.pdf#page=403) · [Arabic transcript](https://oceanoflights.org/bab-inba-053-400-402-ar/) |
| *Kitáb al-Asmáʾ*, INBA 29, p. 552 | The manuscript says **أمرنا عدل الياء**, “We have directed the equivalent of yāʾ.” The passage discusses sending or distributing amounts represented by letters, with nearby references to lām and wāw. [Manuscript p. 552, PDF p. 277, left page](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=277) |
| *Lawḥ-i Ḥurúfát*, beginning **بسم الله الاعلم الاعلم** | The Báb explicitly directs readers to write and calculate letter tables. He assigns the first temple to alif, the tenth to yāʾ, and the eleventh to alif and yāʾ together. The assignment uses their abjad values, one and ten. [Arabic and Persian text](https://oceanoflights.org/bab-japa-11-16-fa/) |
| *Commentary on Súrat al-Tawḥíd*, INBA 69, p. 6 | The Báb discusses different symbolic stations for bent and unbent alifs. The folio supplies context for the unusual description in *Qayyúmu’l-Asmáʾ*. [Manuscript p. 6, PDF p. 8](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=8) |

In Arabic, alif maqṣūra **ى** writes a final long *ā* in the shape of dotless yāʾ. This orthographic convention applies at the ends of words. The name pairs under discussion, such as **جليل** and **جلال**, vary in the middle of the word. The Báb’s *Book of Names* uses these and other visibly related spellings as derived forms of a shared root. In one opening the three families occur in the order J-L-L, J-M-L, F-Ḍ-L, with additional material between some groups. Each of the three groups begins with a medial alif form, inserts another cognate, and ends with a medial yāʾ form. The text demonstrates the morphology directly. [Arabic grammar, §4](https://www.ghazali.org/books/haywood-65.pdf#page=19) · [INBA 29, pp. 407–408, PDF p. 205](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=205) · [Measured first-mode grammar](../names-order/README.md)

## Search scope

The automated survey covered **974,933 Arabic-script token instances** across 13 sources, including two versions of the Persian Bayán and overlapping collections. These counts include repeated texts and minor editorial material in Word exports. The scan returned 72 candidate rows, covering 34 possible spellings of the letter name yāʾ, 28 grammatical or letter-shape descriptors, and 10 alif contexts with change vocabulary and a nearby letter term. One of the 34 also met the proximity rule for alif. No candidate joined an explicit instruction to replace yāʾ with alif, or the reverse. Manually inspected sources include the letter table in the *Lawḥ-i Ḥurúfát*, outside the automated count. The surveyed editions cover several major works and collections. Untranscribed and other manuscript material remains outside this test. [Per-source coverage and checksums](coverage.csv) · [Search program](search.py)

The search uses NFKC, removes combining marks, tatwīl, and joining controls, and normalizes the common alif forms, Arabic and Persian kāf, and Persian yeh. It keeps final **ى** distinct from **ي**. It locates names of both letters in either order, changing vocabulary such as **تبديل**, **قلب**, **تغيير**, **حذف**, and **برگرد** in Persian contexts, along with terms for weak letters and shortened or soft alifs. The window extends 12 tokens on each side of a candidate. The filter is broad enough to admit ordinary words that resemble letter names and theological words that resemble grammatical operations. The counts describe text retrieval. Assessing a candidate requires its surrounding words and, for the pivotal one, the manuscript images.

The input names and source links are listed in the [coverage table](coverage.csv). Use `textutil -convert txt -stdout FILE.doc` for each Word file. For INBA 1 keep the export before the editorial notice beginning “Following consultation with the Research Department”. For INBA 14 omit sections introduced by the standalone markers `ص ٣٢` through `ص ٣٧`; the scan custodian identifies an attribution issue within that span. For McCants’s edition take the HTML between the end of the “Semi-Critical Edition” heading and the start of the Notes heading, remove tags, and decode HTML entities. Run from the repository root.

```sh
python3 research/ya-source/search.py --out candidates.csv /path/to/prepared/*.txt
```


## Close search including bare یا

A second pass used the same 13 inputs and their recorded checksums. It treated every standalone **یا** as a possible letter name, including prefixed forms such as **ويا** and **فيا**. It also searched for marked and inflected forms such as **اليا**, **الياء**, **ياءً**, **یای**, and **یایی**, and forms of alif such as **ألفاً** and **الفی**. The search allowed up to five intervening Arabic-script words in either direction. This includes the proposed Persian constructions **یا را … الف**, **یا به الف**, and **الفی … یایی**. A candidate could qualify without a nearby substitution verb.

Nine token pairs qualified when allowing up to five intervening words. Five qualified at up to three. Across the nine, seven use **یا** vocatively, one uses **فيا** in an exclamation, and one is the *Qayyúmu’l-Asmáʾ* chapter 48 transcription error discussed above. The two *Persian Bayán* transcriptions give the same **يا الله** invocation after a count of four thousand. There was no plain **یا** functioning as a letter name or Persian “or” among these pairs. There was no replacement instruction or match for the proposed Persian constructions in this window. [All nine reviewed pairs](near-spelling-readings.csv) · [Supplementary search program](near_spellings.py)

The close search restricts spelling patterns and distance to the ranges given here. Its scope is the same published and transcribed material as the earlier survey.

```sh
python3 -B research/ya-source/near_spellings.py /path/to/prepared --out near-pairs.csv
```
