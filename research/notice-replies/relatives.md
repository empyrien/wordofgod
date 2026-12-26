# The man, his mother and his wife

A search for a genuine continuation missed just one of forty when tested on the long texts themselves. Looking at the [failure](joins/joins.csv) exposed a heading problem, and pointed to a useful comparison between a letter and the individual Tablets it mentions.

## Compare three presentations

1. **The short form.** At the foot of [INBA 18, p. 448](https://afnanlibrary.org/d/inba_v018/?page=225), on the left leaf, the request mentions the man in abbreviated form, his mother and his wife. The dual blessing follows the two women. The report says that for each a Tablet was revealed and sent. At [the top of p. 449](https://afnanlibrary.org/d/inba_v018/?page=226), on the right leaf, the writer expresses a wish for them and resumes the surrounding letter. The copy is continuous here. The typed file has no usable page labels. From the phrase meaning “for each” to the resumption there are 23 tokens under its particular divisions.
2. **The long form.** The [Bahá’í Reference Library](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668194/1) and [BH00180 ¶¶16–25](https://portlandiator.github.io/PI_browser/?id=BH00180&paragraph=16&lang=original) give three texts before resuming the letter. The short version’s wish and the three replies have different wording. Treat this as a difference of presentation. Neither file establishes how it arose.
3. **Separate publication.** The mother’s and wife’s texts are individually numbered in *Áthár-i-Qalam-i-A‘lá*. In the combined volume III covering the earlier volumes 5–7 go by item numbers. The inventory’s older AQA7 references to pp. 50 and 56 do not give the same page numbers in this book. We inspected the headings of items 353–373. No matching opening for the man’s address turned up there. One can verify his full text in the [Reference Library](https://www.bahai.org/r/480894028).

| Recipient in ¶16 | Fuller inventory text | Prepared words | Minimum normalized changes to the separately filed body | Printed volume III |
|---|---|---:|---|---|
| Mírzá Asadu’lláh, abbreviated A–S | ¶¶17–18 | 164 | No separate complete match in the set | No corresponding opening among the 21 items checked |
| His mother | ¶¶20–21 | 175 | 1 in 651 letters · [BH05200](https://portlandiator.github.io/PI_browser/?id=BH05200&paragraph=1&lang=original) | [No. 360, p. 683](https://bahai-library.com/bahailib/567.pdf#page=722) |
| His wife | ¶¶23–24 | 173 | 4 between 676 and 680 letters · [BH05152](https://portlandiator.github.io/PI_browser/?id=BH05152&paragraph=2&lang=original) | [No. 366, p. 691](https://bahai-library.com/bahailib/567.pdf#page=730) |

The sum of 512 uses the longer inventory’s tokenization, including the invocations but excluding headings and the reporter’s final stop. The bodies in the official digital edition give respectively 0, 1 and 0 normalized letter differences. The printed items are numbered six apart and preserve the words. The explicit family relationships come from the surrounding correspondence. They are not independently proven by the names of the printed items.

## What went wrong?

The shorter record for the wife starts with a **nine-token heading** followed by the invocation. The first automatic alignment began partway into the longer introduction, not at the invocation. The string from the last 24 outside tokens and first 24 separately filed tokens needed 22 edits in 176 letters, 12.5%. The fixed cutoff was 12%. Starting both at the invocation instead gives 2 in 169 letters. The complete body agreement supports the identification. This second alignment was made after seeing the miss and does not alter the original score.

[Plan](relatives-plan.md) · [Matched bodies](relatives/bodies.csv) · [Context check](relatives/context.csv) · [All whole-text matches](relatives/parallels.csv) · [Original and revised joins](relatives/summary.json) · [Official comparison](stress/official.csv)

There were no other full matches for the man’s 164-word address under the same tolerance in 49 companion volumes and 23,211 other inventory records. The official edition contains it **inside the same long correspondence**. Looking at individual recipient names, body text, headings and manuscript location as separate fields prevents a missing heading from being mistaken for a missing reply. This example prompted the [test on 57 candidate locations including this control](README.md).
