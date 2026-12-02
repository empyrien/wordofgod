# Following the words the Báb changed

Could the differences between a Qur’án verse and the Báb’s paraphrase tell a reader what to look for in Bahá’u’lláh? Using the six verified parallels in the commentary on Joseph, we looked for five-word phrases in which four words are shared and one differs. Each changed phrase had to be absent as a complete phrase from the Qur’án. Then we searched for both versions in the 875 entries of Bahá’u’lláh’s original-language *Additional Tablets*. The Báb’s chapter order fixed the six possible positions of a reading. [Six Arabic parallels](../bab-sequences/README.md) · [Search rule](protocol.md)

| Chapter of the Báb’s commentary | 62 | 63 | 64 | 65 | 66 | 67 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Eligible pairs of five-word phrases | 1 | 2 | 2 | 2 | 1 | 1 |
| Altered phrases found in Additional Tablets | 0 | 0 | 0 | 0 | 0 | 0 |
| Corresponding Qur’ánic versions found | 0 | 0 | 0 | 0 | 0 | 0 |

The method produced candidates for all six positions, and found no word to read at any position. Some candidate windows overlap, and a five-word match is a stringent condition. The known five-word Qur’ánic expression in 2:156 provided a follow-up check of the target search. It appeared in thirty distinct paragraphs under the same normalization. This control was added after seeing the six empty positions. It verifies that the search can detect a quotation which actually occurs in the target. [All candidate windows and source locators](results.json) · [Qur’án 2:156](https://quran.com/2/156)

This test uses a much smaller set of passages than the earlier contributor’s survey of Qur’ánic changes. It tests the specific proposition that Bahá’u’lláh’s wording identifies the Báb’s changed words in order. The wording in these six positions supplied no such link. [Earlier quotation review](../quotation-review.md)

Use the original INBA 3 export, Qur’án 3.1.2 and official *Additional Tablets* XHTML linked in the [commentary study](../bab-sequences/README.md) and [collection study](../names-transfer/README.md). From the repository root, run the following command.

```sh
python3 research/changed-words/pointers.py inba003.txt quran.json additional-tablets-bahaullah.xhtml changed-words.json
```
