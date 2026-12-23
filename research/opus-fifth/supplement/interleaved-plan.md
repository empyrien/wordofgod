# A real example of commentary interleaved with its source

Before the first use of the Writings in this study, I checked the [lead’s recollection](../plan.md) against an edition and a manuscript. The distinction matters. In this genre the writer can expect a reader to find the quoted text, and a copyist can show where to look.

The [edition introduction, p. 20](https://books.rafed.net/view/3205/page/20) calls *al-Rawḍa al-bahiyya* a **شرح مزجي**. Compare one short passage about the preparation of the dead, without inferring any religious law for another community.

| Source | What is visible |
|---|---|
| [Al-Shahīd al-Awwal, *al-Lumʿa*, line 151](https://github.com/OpenITI/0800AH/blob/5510794124fa4810c19e67582b38260e98b6baea/data/0786ShahidAwwal/0786ShahidAwwal.LumcaDimashqiyya/0786ShahidAwwal.LumcaDimashqiyya.Shia000120-ara1#L151) | ويجب تغسيل كل مسلم أو بحكمه |
| [Al-Shahīd al-Thānī, *al-Rawḍa*, line 1443](https://github.com/OpenITI/0975AH/blob/377aca6821abe781be15baa7d81abf07cb2aed98/data/0965ShahidThani/0965ShahidThani.RawdaBahiyya/0965ShahidThani.RawdaBahiyya.Zaydiyya0000218-ara1#L1443) | ( ويجب تغسيل كل ) **ميت** ( مسلم أو بحكمه ) |
| [Other edition, line 7455](https://github.com/OpenITI/0975AH/blob/377aca6821abe781be15baa7d81abf07cb2aed98/data/0965ShahidThani/0965ShahidThani.RawdaBahiyya/0965ShahidThani.RawdaBahiyya.Shia000153Vols-ara1#L7455) | Same inserted word between the two parenthesized groups |
| [Princeton, Islamic Manuscripts, New Series 58, image 19, right side](https://iiif-cloud.princeton.edu/iiif/2/d6%2F18%2F4a%2Fd6184a53074d492b97bbcfa8efa92540%2Fintermediate_file/full/full/0/default.jpg) | [Detail, right page around the seventh line](https://iiif-cloud.princeton.edu/iiif/2/d6%2F18%2F4a%2Fd6184a53074d492b97bbcfa8efa92540%2Fintermediate_file/1568,650,918,285/full/0/default.jpg). A line over the right group ends before **ميت**. Another is visible to its left. |

The extra word makes “deceased” explicit. Removing it restores the base wording. The physical evidence here is for lines, without inferring their original colour from a monochrome reproduction. See [Princeton’s record](https://arks.princeton.edu/ark:/88435/mp48sg37m). The modern editions show more about the placement of أو than I would infer from this hand. They are witnesses to one commentary. This is evidence for a literary technique. The manuscript gives us no reason to attribute that technique to the Báb or Bahá’u’lláh.

## Comparison fixed before the main scores

The study has an optional `book` check. A commentary may weave the source among its own words without repeating them after a gloss marker. We expect the base wording to be recoverable from parenthesized spans much more often than from an equal number of unselected words in the same places. Separately, compare test 1 in the short edition (Zaydiyya) with the same test in the base text, and repeat on the edition with extensive notes (Shia). These three *descriptive* readings use the same order statistic as test 1. One book is one vote. They cannot by themselves pass the study’s gates. Use the identical program, only after the prescribed stage, and keep all zero counts. No edition will be substituted for any other source. No change to the outside search or to the success rules.

To check that the material is in fact interleaved, use fixed blocks of 300 whitespace words in the Zaydiyya text beginning at its first book of purification. Discard a short last block. In each block keep the words printed in unnested parentheses. Count **windows of six** consecutive kept words which stand in the independent *Lumʿa* as printed, with their starting positions, and which cross at least one omitted word. No lemmatization, dropping common words, prefix changes or transposition. For the contrast shift the keep pattern circularly by 1 through 299 places in the same block. Retain the word order and exclude windows spanning the outer block boundary. Report observed, mean, maximum, the proportion matching, number of blocks helped and one example with its locator. The two places above were used to choose the method. Exclude the entire purification book and report it separately. This test verifies that the editorial marks preserve actual wording. It cannot estimate how well the main experiment can recover an *unmarked* text. Keep this demonstration out of the primary study results.

## Exact sources

Download without changing the encoding and save as indicated. The first two editions below are distinct works, and the last is another version of the second work.

* [lumah](https://raw.githubusercontent.com/OpenITI/0800AH/5510794124fa4810c19e67582b38260e98b6baea/data/0786ShahidAwwal/0786ShahidAwwal.LumcaDimashqiyya/0786ShahidAwwal.LumcaDimashqiyya.Shia000120-ara1) · SHA-256 `aed79ce0ebc0720ae18e5f0dd0577efd58ba29158e7845481291f4f2077164e6`
* [rawdaS](https://raw.githubusercontent.com/OpenITI/0975AH/377aca6821abe781be15baa7d81abf07cb2aed98/data/0965ShahidThani/0965ShahidThani.RawdaBahiyya/0965ShahidThani.RawdaBahiyya.Shia000153Vols-ara1) · SHA-256 `e67a49871267fa299ce2211d8f82d8dc409c73267f7d6beeca0a20d44aa8df08`
* [rawdaZ](https://raw.githubusercontent.com/OpenITI/0975AH/377aca6821abe781be15baa7d81abf07cb2aed98/data/0965ShahidThani/0965ShahidThani.RawdaBahiyya/0965ShahidThani.RawdaBahiyya.Zaydiyya0000218-ara1) · SHA-256 `a309bfed26587848734386b16c8e4008ad74e16291e90303323a85012e3160b5`

Use all lines after the OpenITI header. Remove inline page and milestone codes, separate the remaining words by non-Arabic characters, ignoring short vowels, tatwīl and an isolated heading mark. Fold forms of alif and yāʾ. For the test with parentheses, preserve word positions before subsetting and record block offsets in the source. Keep running matter such as footnotes. They are a qualification on the comparison.

### Implementation detail checked before the full census

The [definition of a telling word](../fifth_texts.py) requires it in two works. For each comparison pass **two files together** to the unchanged book helper, first the base with Zaydiyya, then the base with Shia. Passing one at a time would guarantee no eligible words. Do not count different editions of one commentary as distinct works. Keep the votes for each file identifiable alongside the pooled counts. These are too few books to decide the formal hypothesis.
