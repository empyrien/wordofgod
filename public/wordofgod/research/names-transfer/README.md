# Testing the three word forms in Bahá’u’lláh’s Additional Tablets

The Báb’s *Book of Names* supplied a precise prediction. The letters of one root enter three different word forms in a fixed order. The s–k–n example reads سكّاناً ساكناً سكيناً. We asked whether the same three forms, with any root, recur together in Bahá’u’lláh’s *Additional Tablets*. We wrote the transfer rule before running the search on that collection. [Prediction](protocol.md) · [Historical example](https://hurqalya.ucmerced.edu/node/4171/) · [Bahá’í Reference Library](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/)

| Corpus | Words searched | Triples in predicted order | Triples in five other orders combined |
| --- | ---: | ---: | ---: |
| INBA 29 transcription of the Báb, search confined to individual lines | 158,201 | 60, across 49 roots | 0 |
| Original-language Additional Tablets, search confined to paragraphs | 914,029 | 0 | 0 |

The target edition contained 875 entries and 10,084 nonempty paragraphs under the extraction rule. In fact, no single entry contained all three required spellings for any one root, even scattered through the text. A test of their order in this collection therefore has no qualifying examples. The triplet’s value in reconstructing an incomplete transcription of the Báb does not establish that it can recover a passage from Bahá’u’lláh. This comparison covers the published collection at the recorded checksum. It leaves open other works and other forms of relationship.

Counting anywhere in a line of INBA 29 answers a different question from predicting the first words after a particular clause at a section opening. A line break can divide a triple. The comparison also includes mixed Arabic and Persian in *Additional Tablets*, with numbers and footnote paragraphs excluded. A collection entry can include quotations and secretarial prose. The word totals describe the files searched. [Section-opening study](../names-order/README.md)

Run the following command from the repository root. The inputs are the official whole-collection XHTML and the same UTF-8 export of Afnan’s INBA 29 used in the opening recount. The output includes every match, token location, and SHA-256. [INBA 29](https://afnanlibrary.org/inba-volume-29/) · [Download Additional Tablets](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml)

```sh
python3 research/names-transfer/transfer.py additional-tablets-bahaullah.xhtml inba29.txt transfer-results.json
```
