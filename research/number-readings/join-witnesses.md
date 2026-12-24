# What the pages say

The [three selected cases](joins.md) have two different kinds of evidence. A manuscript can support a passage's wording even when readers of two transcriptions would arrive at different words by counting. The page checks below are readings of selected lines. I have not counted a whole manuscript, established a genealogy of copies or identified an autograph.

## Who supplied the numbers?

**Arabic selection about ʿAlí, path 133.** The supplying text is Persian. [BH00236 ¶31](https://portlandiator.github.io/PI_browser/?id=BH00236&paragraph=31&lang=original) begins the count at **مطابقست** in the phrase **مطابقست با اراده**. See [INBA 31, p. 195, line 12, right-hand page](https://www.datocms-assets.com/74307/1659043611-inba_v031.pdf#page=101) for the wording around **مرقوم داشته‌اند … با اراده باید بآن**. Page 196, on the left, closes the letter with **خادم** and a date in Rajab. A new letter begins partway down that page. The Afnán references in the later letter are not a second witness to the first.

The inventory groups the document with Bahá’u’lláh's Tablets. In this passage **انتهی** at the end of ¶29 appears to close quoted material. The deferential report **مکرّر عرض شده** in ¶31 and the first-person greeting in ¶32 are consistent with the voice of the writer of the covering letter. Claude also read those lines separately, without the arithmetic. The conservative attribution is **letter signed Khádim, BH00236 ¶31**. Neither the hand nor the identity of the person meant by “the will” is settled by the excerpt. [Source excerpts](first-consult/voice-prompt.txt) · [Comment in full](first-consult/voice.md)

**Persian selection about mysteries, path 2325.** The sequence begins with the second letter of **البدآء** in [BB00172 ¶12](https://portlandiator.github.io/PI_browser/?id=BB00172&paragraph=12&lang=original), a prayer in reply to Mullá ʿAbdu’l-Kháliq. Compare **البدآء بأن یجری** with [INBA 91, p. 100 near the third line](https://www.datocms-assets.com/74307/1659041036-inba_v091.pdf#page=102). The phrase is recognizable. The digital convention of counting a separate written hamza as one should not be inferred from a single handwritten mark.

**Persian selection about minerals, path 2917.** The source changes to **البدآء لامتیاز الاشقیآء** in [BB00040 ¶45](https://portlandiator.github.io/PI_browser/?id=BB00040&paragraph=45&lang=original). The Báb's *Kitáb-i-Shahádat* introduces testimonies drawn from others' writings in [¶7](https://portlandiator.github.io/PI_browser/?id=BB00040&paragraph=7&lang=original). The heading immediately before the supplying passage is **الکتاب الثامن**, “the eighth book.” Attribute the sequence to the quoted testimony. [INBA 64, pp. 30–33](https://www.datocms-assets.com/74307/1659042201-inba_v064.pdf#page=33) is catalogued as an excerpt. The passage on [p. 33](https://www.datocms-assets.com/74307/1659042201-inba_v064.pdf#page=36) ends with language about secrets and hidden depths corresponding to ¶23. The eighth testimony remains unverified in that copy.

Both Persian cases use **لبداء**. There are 747 numerical starts for **30 2 4 1**, 227 with a further **1**, and 199 that spell those five particular letters. The 227 starts have 15 different sixth values. If we omit just the fifth letter, hamza, the two readings lose **ولکن** and depart immediately after the opening. This sensitivity calculation does not correct either source. [Counts](first-witness/prefixes.csv) · [Spelling and next step](first-witness/sixth.csv) · [Counterfactual](first-witness/hamza.csv)

## Where do the selected words come from?

* In the *Súriy-i-Faḍl*, [INBA 83, p. 247](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=249), the address to Dhabíḥ is followed by the expression **و لن یعزب منها علم**. Near the foot of [p. 249](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=251) the name comes in **نفس ربّک الّذی سمّی بعلیّ قبل نبیل**. See [p. 250](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=252) for the light, the cloud of bounty and rain. These are already connected images.
* In the sixth Tablet on alchemy, [INBA 36, pp. 356–357](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=357), the passage about the small and great worlds spans a page break. The bodies, kinds of minerals and noblest minerals occur in different expressions toward the bottom of [p. 358](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=359). The later **اصل** begins **اصل این امر قویم** near the top of [p. 360](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=361). It is not the completion of a sentence about mines on p. 358.

## Do the positions transfer?

Start at the same phrases in the [Arabic transcription](https://oceanoflights.org/bahaullah-st-115-ar/) and [Persian transcription](https://oceanoflights.org/bahaullah-st-197-06-fa/). Preserve every original numerical address. Count a match only when the normalized word at that address agrees with the inventory.

| Selection | First 4 | First 10 | First 16 | First 22 |
|---|---:|---:|---:|---:|
| 133 · ʿAlí | 0 | 1 | 1 | 1 |
| 2325 · mysteries | 2 | 3 | 3 | Beyond the text |
| 2917 · minerals | 2 | 2 | 2 | 2 |

In Arabic, **و فیه** becomes **وفيه** at word 12. In Persian, **اگرچه** becomes **اگر چه** at word 33. The same Persian **صغیر** now occupies position 37 rather than 36. The surrounding letters still agree. Further on, the relative shift changes. **اصل** moves from 859 to 836. Simply advancing or retreating one place cannot repair the whole route.

[Plan](join-editions-plan.md) · [Text hashes](first-witness/editions.csv) · [All lengths](first-witness/comparison.csv) · [Step by step](first-witness/steps.csv) · [Code](join_editions.py)

The column `context_at` locates an exact match with eight letters on either side when unique. “Within” means the old word now lies inside a longer token. This column explains a displacement. It is never used to select words.

| Manuscript | PDF SHA-256 |
|---|---|
| INBA 31 | `03e910035faad4ed2ca9a048da8cc40b7b2ae94e22b76061c70c1bb446d84ef9` |
| INBA 36 | `3439f138322e84670372e1b33e05262e15b32e4357625e5292a3fc5c9bece9c1` |
| INBA 64 | `27f3b3c6da1787307a85cdfa610bfefe2c49d8a7d0a3e2b6672cad4fe3462490` |
| INBA 83 | `26f610c797008f99665f757995c9ac5b6fc758d7471e99b04f302a3cdb1ea75d` |
| INBA 91 | `70102102467af16c00476b5566e4115fe49c7451b7a4a27469d99970f91803cb` |
