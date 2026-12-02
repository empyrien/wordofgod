# Does the Báb’s model reply recur in the Kitáb-i-Badíʿ?

The exact opening-word prediction missed. The Báb’s model reply begins **اننى** (“indeed I”). Bahá’u’lláh’s *Kitáb-i-Badíʿ* begins **مکتوبت** (“your letter”) after the superscription **هو الله المستعان**. The longer prediction also missed in the complete electronic transcription. None of the three distinctive phrases appeared verbatim. The book does reuse the model’s Qur’ánic opening formula and explicitly says that the Báb, the current Manifestation and the next speak the same words. [Public protocol, committed before the test](https://github.com/empyrien/wordofgod/blob/eb75a27f068bfccb083e68c5eb1c5af3e8bad09c/research/bayan-reply/protocol.md) · [Persian Bayán III.13, p. 94](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=98) · [Kitáb-i-Badíʿ, printed p. 1](https://bahai-library.com/bahailib/343.pdf#page=11)

In III.13 the Báb envisages a written question about what was revealed in the Bayán and provides a model reply in Arabic. The study fixed three phrases across that reply. A concerns the benefit the believers prepare for themselves. B identifies the speaker with the earlier Point of the Bayán. C likens earlier proofs to a mirror pointing to the sun. The test asked whether they appear in that order within 700 words in a later reply. The target is Bahá’u’lláh’s response to Mírzá Mihdí’s objections, written in the voice of Áqá Muḥammad-ʿAlí. That framing gives two different first-person speakers for the comparison. [Frozen wording and scope](protocol.md) · [Ocean of Lights catalogue](https://oceanoflights.org/catalog/BH00004_kitab-i-badi/)

| Text | Normalized tokens | A | B | C | Ordered A–B–C within 700 words | Opening formula as a phrase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Persian Bayán III.13 model reply | 238 | 1 | 1 | 1 | 1 | 1 |
| Kitáb-i-Badíʿ | 87,712 | 0 | 0 | 0 | 0 | 3 |
| Qur’án | 77,458 | 0 | 0 | 0 | 0 | 1 |
| Kitáb-i-Íqán | 36,217 | 0 | 0 | 0 | 0 | 0 |
| Gems of Divine Mysteries | 10,267 | 0 | 0 | 0 | 0 | 0 |
| Epistle to the Son of the Wolf | 28,189 | 0 | 0 | 0 | 0 | 1 |

The table scores normalized text, with the three target formula occurrences counted in the online transcription. The primary anchors have no complete matches even when dialogue and explicitly quoted material are included. The longest initial prefixes in the target match two of four tokens for A, two of six for B, and one of seven for C. All five alternative orders are empty because no individual anchor is present. The source check recovers the stipulated order once. [Full results and input hashes](results.json)

## Does the Báb give a name that identifies a destination?

The Báb gives a more explicit book-to-book clue immediately before His model reply. In Persian Bayán III.13 He relates **جواد** (*Jawád*, “the Generous”) in the Bayán to the same name in the future Manifestation, just as **وهاب** (*Wahháb*, “the Bestower”) in the Qur’án relates to it in the Bayán. The word is specified in advance. The destination and the next word are open. Counting the bare and article-prefixed forms of *Jawád* in the 875 Additional Tablets gives 108 occurrences in 71 entries with **49 different following words**, and one occurrence at paragraph end. Some are divine epithets and at least one addresses a person named Jawád. All three Qur’anic occurrences of *al-Wahháb* end their verses. A repeated divine name can locate a vocabulary family across books without selecting a unique next word. [Persian Bayán III.13, p. 93](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=97) · [Qur’án 3:8](https://quran.com/3/8) · [Divine epithet](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668426/1#867371342) · [Personal salutation](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668206/1#509435922) · [Occurrence data](names.json) · [Counting method](names.py)

## Who says the shared phrase?

| Target passage | What the passage does |
| --- | --- |
| Printed pp. 36–37, online p. 75 | The correspondent says that all things associated with God voice the formula by virtue of that association. [Start of the sentence in the print edition](https://bahai-library.com/bahailib/343.pdf#page=46) |
| Printed p. 37, online p. 75 | A quotation attributed to the Point of the Bayán has the particles of the room in which he dwells voice the formula. The printed edition’s footnote identifies the quotation as **Persian Bayán II.16**. [Print edition and footnote](https://bahai-library.com/bahailib/343.pdf#page=47) |
| Printed p. 75, online p. 154 | The correspondent introduces the formula as speech of the current Manifestation, adds that the Point said it before and that the next will say the same, and then likens repeated revelations to the rising of one sun. [Print edition](https://bahai-library.com/bahailib/343.pdf#page=85) |

The phrase is the address to Moses in Qur’án 20:14. The *Epistle to the Son of the Wolf* quotes it within the longer passage about Moses at the fire. The third occurrence in *Kitáb-i-Badíʿ* shows that the reply discusses the repeated use of this wording by successive Manifestations. That passage names the Point and the Bayán but gives no chapter citation identifying III.13 as the source. The first two occurrences have their own immediate contexts, and the second has an explicit reference to another Bayán chapter. [Qur’án 20:14](https://quran.com/20/14) · [Epistle passage](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/epistle-son-wolf/#563968785) · [Kitáb-i-Badíʿ, p. 75](https://bahai-library.com/bahailib/343.pdf#page=85)

## Themes and their positions

On printed p. 134 the correspondent says that the benefit of following God’s counsel accrues to the person who follows it, and that God remains independent if they turn away. It is a close conceptual parallel to A, although its subject is heeding the counsel. The nearby solar mirror comparison on p. 133 begins 182 normalized word positions earlier, and the two passages treat the relative authority of rival claimants’ utterances and the verses of the Manifestation. The same analogy appears on p. 35, where verses of the “mirrors” are likened to a reflection of the sun. [Printed pp. 133–134](https://bahai-library.com/bahailib/343.pdf#page=143) · [Printed p. 35](https://bahai-library.com/bahailib/343.pdf#page=45)

Printed pp. 74–75 quote the objection conditionally phrased as the claimant asserting he is the Point of the Bayán. The reply invokes the Báb’s own formulation of reciprocal identity and explains that Manifestations are united in one respect and appear with different laws and earthly identities in another. The correspondent then attributes the same divine formula to the Báb and the current Manifestation. The opponent’s reported hypothetical claim, the quoted words of the Báb, and the correspondent’s explanation supply context for B. They supply no explicit first-person identification by Bahá’u’lláh as the earlier Point in that passage. The examined examples do not establish the full conceptual sequence. The work was searched for candidate passages and spot-checked, so the descriptive conceptual outcome is **not verified**. [Printed pp. 74–75](https://bahai-library.com/bahailib/343.pdf#page=84)

## Editions and reproducibility

The registered Bahá’í-Verlag scan, SHA-256 `73ea193bf1c72217db016c2a3bd5e92f44f04bd906e30d0c7d66eede9e12cf71`, has 225 PDF pages, with the main text on printed pp. 1–200. PDFKit returned no text layer. The lexical search therefore uses the full Ocean of Lights transcription as a locator. The print edition was checked at the opening and closing, the three formula loci, and the pages cited above for the thematic comparison. The two presentations have different pagination and some differences in spelling and phrasing. The absence of the three exact anchors is a result for the searchable transcription; it has no page-by-page negative verification in the scan. The transcript contains 410 distinct nonempty page labels, including several skipped or irregular labels, and its final words agree with printed p. 200. The Báb’s model opening and all three source anchors were also checked in the image of INBA 62 p. 94. [Print edition](https://bahai-library.com/bahailib/343.pdf) · [Transcription](https://oceanoflights.org/bahaullah-st-016-fa/) · [Last page of the printed body](https://bahai-library.com/bahailib/343.pdf#page=210) · [INBA 62 p. 94](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=98)

Download the INBA 62 Word transcription, the Qur’án data, the official XHTML control texts and the Ocean of Lights HTML. On macOS, use the following commands from the repository root. [INBA 62 Word transcription](https://www.datocms-assets.com/74307/1662999340-inba_typed-bwc-062.doc) · [Qur’án JSON 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) · [Íqán XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-iqan/kitab-i-iqan.xhtml) · [Gems XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/gems-divine-mysteries/gems-divine-mysteries.xhtml) · [Epistle XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/epistle-son-wolf/epistle-son-wolf.xhtml)

```sh
textutil -convert txt -encoding UTF-8 -stdout 1662999340-inba_typed-bwc-062.doc > inba062.txt
python3 research/bayan-reply/scan.py results.json \
  --source inba062.txt --quran quran.json --iqan kitab-i-iqan.xhtml \
  --gems gems-divine-mysteries.xhtml --epistle epistle-son-wolf.xhtml \
  --target badi-ocean.html
```
