# What follows the second closing?

At [BH00027 ¶4](https://portlandiator.github.io/PI_browser/?id=BH00027&paragraph=4&lang=original) an Arabic prayer ends with **العليم الحكيم**. At ¶5 the correspondence resumes in Persian. In [INBA 42, p. 164, last lines](https://afnanlibrary.org/d/inba_v042/?page=166) the prayer continues. Read on to [p. 165, first line](https://afnanlibrary.org/d/inba_v042/?page=167). The two titles occur a second time just before the return to Persian.

| Shared prayer | Further petition in 42 | Shared Persian letter |
|---|---|---|
| … العليم الحكيم | صلّ اللهمّ يا إلهي … المقتدر العليم الحكيم | يا محبوب فؤادي … |
| 194 letters | 150 letters | 149 letters |

The first prayer asks for help for one servant. The further petition asks God to bless those who remember and praise Him, accept their service and grant them the good of every world. These are paraphrases. The figures measure the **local comparison**, not the lengths of the whole prayer and letter.

The two closings share nine consecutive words, with an additional title before the final pair in the second. Pass from immediately after the first pair to immediately after the second. The result matches all **343** normalized letters of the electronic reading. The extra passage takes up **42 words** in the companion transcription, counting detached conjunctions. Three nearby choices of where to start and stop give exactly the same result. The number of the volume and the token count happen to agree. Neither was a prediction.

[Interactive comparison](../epistle-context/map.html#petition) · [Exact cut positions](focus/checks.json) · [What happens much later in the letter](../letter-packet/README.md)

## What kind of difference?

A reader can skip between similar endings. A compiler can shorten a prayer. A longer version could also have arisen through expansion. The evidence identifies the exact words that differ. It cannot establish the direction of change.

* [The public transcription of this same collection](https://bahai-library.com/inba/_typed_pdf/%D9%85%D8%AC%D9%85%D9%88%D8%B9%D9%87%20%DA%A9%D8%AA%D8%A7%D8%A8%D9%87%D8%A7%DB%8C%20%D8%B3%D8%A8%D8%B2-%D8%AC42.pdf#page=40) is another way to inspect the long reading. An AI reader given the manuscript images without the proposed passage identified the two closings and the language change. Several words in the middle were uncertain. The exact token count comes from the typed file.
* The [catalogue](https://bahai-library.com/inventory/BH00027/) also cites [INBA 51, p. 544](https://afnanlibrary.org/d/inba_v051/?page=547). This preserves an address later in the correspondence, near ¶¶43–47. [Khúshih-Há, vol. 8](https://bahai-library.com/kharman_adab_honar_8) p. 7 proved to be still another selection. [The full issue, PDF p. 16](https://web.archive.org/web/20250625092109id_/https://bahai-library.com/pdf/k/kharman_adab_honar_complete_8.pdf#page=16) prints the passage corresponding to ¶¶67–72 and the closing marker at ¶73. Neither citation supplies a second copy of the initial prayer. The complete issue has 207 pages, 25,210,340 bytes and SHA-256 `c27d3f70af50c8e10a28e827773f9f219bdc8cf34e24db52d7636b2eee8a81bd`. A truncated earlier download could not resolve this. British Library Or 15724.206x remains unchecked.
* Read [¶¶5–7](https://portlandiator.github.io/PI_browser/?id=BH00027&paragraph=5&lang=original) before attributing any sentence. The correspondent describes presenting a letter and then introduces words spoken in response. A prayer before that transition may belong to the covering letter. The catalogue prefix alone cannot identify its speaker.

## How we looked

Claude Code pointed out that the [earlier detector](../manuscript-extension/README.md) required a close match to an entire item. A long addition could disqualify that very item. We [fixed a new search](plan.md) before comparing. On controlled insertions of 12, 24, 60 and 200 words into passages of 80 and 360 words, eight of eight were found. Only two had passed the old whole-item criterion. A moved block, a note and a repeat also triggered the new search. [Artificial controls](screen/artificial.csv)

The screen looked for exact normalized letters of at least twenty complete record words on each side, with **12 to 600** additional words between them in a companion transcription. A diagnostic search allowed one or two replaced record words at the join. The [33 files](screen/volumes.json) have 2,123,306 prepared words. The electronic collection has 23,212 records with usable forms and 8,260,106 words. [Counts](screen/summary.json) · [Raw locations](screen/locations.csv)

After seeing the coordinates, before reading the proposed additions, we [specified how to rank them](review.md). Require a 24-letter string on each side seen in at most three electronic families. Mark every word covered by any matching twelve-word stretch in the collection. Keep differences with at least twelve consecutive uncovered words. Small spelling changes can defeat an exact match.

| Search | Rows | Locations after combining overlaps | Locations meeting both conditions |
|---|---:|---:|---:|
| Exact adjacency | 31 | 29 | 12 |
| One or two displaced words | 13 | 13 | 6 |
| Union | 44 | 41 | 17 |

[Every comparison](comparison/all.csv) · [Count audit](comparison/counts.json) · [Public inventory update](current/delta.json). The later snapshot added 18 records and changed six texts. None changed the 33 candidate hosts or supplied the sought matches. This is a comparison of two releases, without any claim that either is a complete edition.

## Reading the other cases

* **1–2. [A covering letter with its own date](amin.md)**. What looked like 161 additional words between two parts of BH00109 includes a signed close, a date and collation marks. The two related volumes preserve a second date later.
* **30. Lawḥ-i-Yúsuf 2**, distinct from the [other Tablet to Yúsuf](../return-of-titles/yusuf.md). In [INBA 38, p. 143](https://afnanlibrary.org/d/inba_v038/?page=145) the description of resurrection has more language involving graves, high and low, the sun and stars. The detector counts 20 complete additional words, a fragment and five replaced letters. All of [¶18 in the Reference Library](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/490420650/1#358354852) agrees with the shorter electronic reading after normalization. See also [Ocean of Lights](https://oceanoflights.org/bahaullah-st-084-2-fa/) and [Amr va Khalq](https://oceanoflights.org/bahaullah-pub24-101-fa/). Retain this as a variant. The AI image check supports the topic, not a critical edition.
* **13, 14, 25.** The [postscript and date in 31](https://afnanlibrary.org/d/inba_v031/?page=37), an apparent editorial intervention in 36, and [marginal writing in 19](https://afnanlibrary.org/d/inba_v019/?page=19) resembling another part of BH01585 warrant separate treatment.
* **5, 23, 31** have close coverage in BH00477, BH02777 and BH00100 respectively. **12, 16, 20, 21, 24, 29** have substantial local overlap. **41–43** involve one mixed, repeated stretch with a parallel in BH10736. The other rows lack a sufficiently long uncovered sequence. These are triage judgments. We did not authenticate every page.

[Can we predict shorter readings in the opposite direction?](../return-of-titles/README.md) · [Reproduction](../reading-followup/README.md#replay). No claim of statistical significance or newly revealed language follows from a search for variant readings.
